"""Offline regression tests for ranking, score detection and report integrity."""

import json
import sys
import unittest
from pathlib import Path
from unittest import mock
from urllib.error import HTTPError

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
import aa  # noqa: E402
import change_detection  # noqa: E402
import ranking  # noqa: E402
import report  # noqa: E402


class RankingTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.fleet, cls.candidates = ranking.load_data()

    def test_every_machine_has_one_existing_tier(self):
        used = set()
        for machine in self.fleet["machines"]:
            for memory in machine["memory_gb"]:
                tier = machine["tiers"][memory]
                self.assertIn(tier, self.fleet["tiers"])
                entry = (machine["name"], memory)
                self.assertNotIn(entry, used)
                used.add(entry)
        for tier in self.fleet["tiers"]:
            self.assertTrue(ranking.machines_for_tier(self.fleet, tier))

    def test_registry_snapshot_has_explicit_tags(self):
        for model in self.candidates:
            self.assertTrue(model["tags"])
            for tag, info in model["tags"].items():
                self.assertIn(":", tag)
                self.assertGreater(info["weight_bytes"], 0)
                self.assertIn(info["format"], ("gguf", "mlx"))

    def test_two_bit_tags_are_vendor_qad_releases_only(self):
        for model in self.candidates:
            for tag, info in model["tags"].items():
                if info.get("bits", 4) < 4:
                    self.assertTrue(info.get("vendor_qad", "").startswith("https://"), tag)
                    others = [t for t in model["tags"].values() if t is not info]
                    self.assertTrue(all(t.get("bits", 4) < 4 for t in others), tag)

    def test_near_tie_prefers_mlx_but_faster_build_determines_rank(self):
        m = {"name": "sample", "total": 4, "active": None, "gs": 25.0, "tb": 30.0,
             "score_source": "AA", "tag_tb": {}, "flag": False,
             "tags": {"sample:gguf": {"format": "gguf", "size_gb": 4, "kv64k_gb": 0},
                      "sample:nvfp4": {"format": "mlx", "size_gb": 4.3, "kv64k_gb": 0}}}
        machine = ({"bandwidth_gbs": 200}, 16)
        chosen, fastest = ranking.choose_tag(m, "Mac 16 GB", [machine], "general")
        self.assertEqual(chosen[0], "sample:nvfp4")
        self.assertEqual(fastest, 30)

    def test_keep_gguf_if_mlx_loses_usable_speed(self):
        model = {"name": "sample", "total": 4, "active": None, "gs": 25.0, "tb": 30.0,
                 "score_source": "AA", "tag_tb": {}, "flag": False,
                 "tags": {"sample:gguf": {"format": "gguf", "size_gb": 4, "kv64k_gb": 0},
                          "sample:nvfp4": {"format": "mlx", "size_gb": 4.3, "kv64k_gb": 0}}}
        chosen, _ = ranking.choose_tag(model, "Mac 16 GB", [({"bandwidth_gbs": 100}, 16)], "general")
        self.assertEqual(chosen[0], "sample:gguf")

    def test_vendor_score_is_specific_to_tag(self):
        model = {"name": "sample", "total": 4, "active": None, "gs": 25.0, "tb": 67.0,
                 "score_source": "vendor", "tag_tb": {"sample:nvfp4": 60.0}, "flag": False,
                 "tags": {"sample:gguf": {"format": "gguf", "size_gb": 4.2, "kv64k_gb": 0},
                          "sample:nvfp4": {"format": "mlx", "size_gb": 4.0, "kv64k_gb": 0}}}
        chosen, _ = ranking.choose_tag(model, "Mac 16 GB", [({"bandwidth_gbs": 200}, 16)], "coding")
        self.assertEqual(chosen[0], "sample:gguf")

    def test_tag_marked_not_for_mac_is_skipped_on_macs(self):
        model = {"name": "sample", "total": 4, "active": None, "gs": 25.0, "tb": 30.0,
                 "score_source": "AA", "tag_tb": {}, "flag": False,
                 "tags": {"sample:gguf-nvfp4": {"format": "gguf", "size_gb": 3, "kv64k_gb": 0, "mac": False},
                          "sample:q4": {"format": "gguf", "size_gb": 4, "kv64k_gb": 0}}}
        chosen, _ = ranking.choose_tag(model, "Mac 16 GB", [({"bandwidth_gbs": 200}, 16)], "general")
        self.assertEqual(chosen[0], "sample:q4")
        chosen, _ = ranking.choose_tag(model, "Windows 32 GB", [({"bandwidth_gbs": 200}, 32)], "general")
        self.assertEqual(chosen[0], "sample:gguf-nvfp4")

    def test_confirmed_tool_call_bug_excludes_from_coding(self):
        machines = [{"name": "mac", "memory_gb": [16], "bandwidth_gbs": 200, "tiers": {16: "Mac 16 GB"}}]
        fleet = {"tiers": {"Mac 16 GB": {}}, "machines": machines}
        model = {"name": "sample", "total": 4, "active": None, "gs": 25.0, "tb": 30.0,
                 "score_source": "AA", "tag_tb": {}, "flag": False,
                 "tags": {"sample:q4": {"format": "gguf", "size_gb": 4, "kv64k_gb": 0}}}
        self.assertTrue(ranking.rank(fleet, [model], "Mac 16 GB", "coding"))
        model["flag"] = True
        self.assertEqual(ranking.rank(fleet, [model], "Mac 16 GB", "coding"), [])
        self.assertTrue(ranking.rank(fleet, [model], "Mac 16 GB", "general"))

    def test_vendor_score_needs_aa_harness(self):
        machines = [{"name": "mac", "memory_gb": [16], "bandwidth_gbs": 200, "tiers": {16: "Mac 16 GB"}}]
        fleet = {"tiers": {"Mac 16 GB": {}}, "machines": machines}
        model = {"name": "sample", "total": 4, "active": None, "gs": 25.0, "tb": 40.0,
                 "score_source": "vendor", "tag_tb": {}, "flag": False, "tb_harness": "claude-code",
                 "tags": {"sample:q4": {"format": "gguf", "size_gb": 4, "kv64k_gb": 0}}}
        self.assertEqual(ranking.rank(fleet, [model], "Mac 16 GB", "coding"), [])
        self.assertTrue(ranking.rank(fleet, [model], "Mac 16 GB", "general"))
        model["tb_harness"] = "terminus-2"
        self.assertEqual(ranking.rank(fleet, [model], "Mac 16 GB", "coding")[0]["score"], 40.0)

    def test_general_switches_to_gs5_with_enough_scored_models(self):
        def model(i, gs5):
            return {"name": f"m{i}", "total": 4, "active": None, "gs": 30.0 - i, "gs5": gs5, "tb": None,
                    "score_source": "AA", "tag_tb": {}, "flag": False,
                    "tags": {f"m{i}:q4": {"format": "gguf", "size_gb": 2 + i / 10, "kv64k_gb": 0}}}
        fleet = {"tiers": {"Mac 16 GB": {}},
                 "machines": [{"name": "mac", "memory_gb": [16], "bandwidth_gbs": 400, "tiers": {16: "Mac 16 GB"}}]}
        four = [model(i, 10.0 + i if i < 4 else None) for i in range(6)]
        rows = ranking.rank(fleet, four, "Mac 16 GB", "general")
        self.assertEqual({row["kind"] for row in rows}, {"GS"})
        five = [model(i, g) for i, g in enumerate((10.0, 12.0, 14.0, 16.0, 20.5, 21.0))]
        rows = ranking.rank(fleet, five, "Mac 16 GB", "general")
        self.assertEqual({row["kind"] for row in rows}, {"GS5"})
        # 1-point tolerance: 21.0 and 20.5 swap for speed (m4 is smaller than m5); 16.0 stays below.
        self.assertEqual([row["tag"] for row in rows][:2], ["m4:q4", "m5:q4"])

    def test_third_party_score_needs_aa_harness_and_is_flagged(self):
        m = {"name": "tp", "total": 4, "active": None, "gs": None, "gs5": 12.0, "tb": 50.0,
             "score_source": "AA (2026-12-10)", "tb_source": "third-party", "tb_harness": "terminus-2",
             "tag_tb": {}, "flag": False, "tags": {"tp:q4": {"format": "gguf", "size_gb": 2, "kv64k_gb": 0}}}
        fleet = {"tiers": {"Mac 16 GB": {}},
                 "machines": [{"name": "mac", "memory_gb": [16], "bandwidth_gbs": 400, "tiers": {16: "Mac 16 GB"}}]}
        row = ranking.rank(fleet, [m], "Mac 16 GB", "coding")[0]
        self.assertTrue(row["third_party"])
        self.assertFalse(row["vendor"])
        self.assertFalse(ranking.rank(fleet, [{**m, "tb_harness": "unstated"}], "Mac 16 GB", "coding"))

    def test_coding_floor_and_fast_fallback(self):
        machines = [{"name": "low", "memory_gb": [16], "bandwidth_gbs": 100,
                     "tiers": {16: "Mac 16 GB"}}]
        fleet = {"tiers": {"Mac 16 GB": {}}, "machines": machines}
        models = []
        for i in range(6):
            models.append({"name": str(i), "total": 4, "active": None, "gs": 30 - i,
                           "tb": 30 - i, "score_source": "AA", "tag_tb": {}, "flag": False,
                           "tags": {f"sample:{i}": {"format": "gguf", "size_gb": 5 if i < 5 else 3, "kv64k_gb": 0}}})
        self.assertEqual(ranking.rank(fleet, models, "Mac 16 GB", "coding")[-1]["tag"], "sample:5")
        models[5]["tb"] = 19
        self.assertTrue(all(row["tag"] != "sample:5" for row in ranking.rank(fleet, models, "Mac 16 GB", "coding")))


class ContextTests(unittest.TestCase):
    MODEL = {"name": "dense", "total": 4, "active": None, "gs": 20.0, "tb": 30.0,
             "score_source": "AA", "tag_tb": {}, "flag": False,
             "tags": {"dense:q4": {"format": "gguf", "size_gb": 2.5, "kv64k_gb": 9.66}}}

    def fleet(self, memory):
        machines = [{"name": "mac", "memory_gb": [memory], "bandwidth_gbs": 400,
                     "tiers": {memory: "Mac test"}}]
        return {"tiers": {"Mac test": {}}, "machines": machines}

    def test_coding_counts_64k_context_with_raised_mac_limit(self):
        # 2.5 GB weights fit 60% of 8 GB, but weights + 64k context (12.2 GB) don't fit 80%.
        fleet = self.fleet(8)
        self.assertTrue(ranking.rank(fleet, [self.MODEL], "Mac test", "general"))
        self.assertFalse(ranking.rank(fleet, [self.MODEL], "Mac test", "coding"))
        self.assertTrue(ranking.rank(self.fleet(16), [self.MODEL], "Mac test", "coding"))

    def test_general_reports_largest_context_that_fits(self):
        row = ranking.rank(self.fleet(8), [self.MODEL], "Mac test", "general")[0]
        self.assertEqual(row["max_context"], 16384)

    def test_general_needs_room_for_default_context(self):
        model = {**self.MODEL, "tags": {"dense:q4": {"format": "gguf", "size_gb": 4.8, "kv64k_gb": 60}}}
        self.assertFalse(ranking.rank(self.fleet(8), [model], "Mac test", "general"))

    def test_vram_speed_requires_selected_context_in_vram(self):
        machine = {"gpu_vram_gb": 24, "gpu_bandwidth_gbs": 896, "bandwidth_gbs": 100}
        tag = {"kv64k_gb": 8}
        self.assertEqual(ranking.bandwidth(machine, 17 * ranking.GB, tag, 32768), 896)
        self.assertEqual(ranking.bandwidth(machine, 17 * ranking.GB, tag, 65536), 100)

    def test_host_backed_table_is_not_gpu_memory_unless_load_check_counts_it(self):
        model = {"name": "ple", "total": 50, "active": 3, "table_params": 20, "gs": 20.0, "tb": None,
                 "score_source": "AA", "tag_tb": {}, "flag": False,
                 "tags": {"ple:q4": {"format": "gguf", "size_gb": 36, "kv64k_gb": 1, "host_table_gb": 12}}}
        # 36 GB file, 24 GB without the table: fits 48 GB - 16 GB only when the table is left out.
        fleet = self.fleet(48)
        self.assertTrue(ranking.rank(fleet, [model], "Mac test", "general"))
        mlx = {**model, "tags": {"ple:nvfp4": {"format": "mlx", "size_gb": 36, "kv64k_gb": 1,
                                               "host_table_gb": 12, "load_check_full": True}}}
        self.assertFalse(ranking.rank(fleet, [mlx], "Mac test", "general"))
        # Bytes read per token leave the table out: (36 - 12) x 3 / (50 - 20) = 2.4 GB.
        self.assertAlmostEqual(ranking.tag_speed(model, model["tags"]["ple:q4"], 400), 0.6 * 400 / 2.4)

    def test_variants_keep_picked_models_order_by_adjusted_score_then_base_rank(self):
        fleet = self.fleet(64)
        base = {"name": "pick", "total": 4, "active": None, "gs": 30.0, "tb": 60.0,
                "score_source": "AA", "tag_tb": {}, "flag": False,
                "tags": {"pick:q4": {"format": "gguf", "size_gb": 3, "kv64k_gb": 1}}}
        def build(name, base_name, **extra):
            return {"name": name, "base": base_name, "quant": "q", "total": 4, "active": None,
                    "results": "r", "tags": {name: {"format": "gguf", "size_gb": 2, "kv64k_gb": 1}}, **extra}
        builds = [build("a:x", "pick", recovery=99.0), build("b:x", "pick", tb_build=57.0, tb_full=60.0, recovery=95.0),
                  build("c:x", "unpicked", recovery=100.0)]
        rows = ranking.variant_rows(fleet, [base], builds, "Mac test")
        self.assertEqual([r["tag"] for r in rows], ["b:x", "a:x"])  # c: base model isn't a pick
        self.assertEqual(rows[0]["adjusted"], 57.0)  # 60 x 57/60

    def test_variants_put_task_results_before_similarity_and_cap_per_model(self):
        fleet = self.fleet(64)
        base = {"name": "pick", "total": 4, "active": None, "gs": 30.0, "tb": 60.0,
                "score_source": "AA", "tag_tb": {}, "flag": False,
                "tags": {"pick:q4": {"format": "gguf", "size_gb": 3, "kv64k_gb": 1}}}
        def build(name, **extra):
            return {"name": name, "base": "pick", "quant": "q", "total": 4, "active": None, "results": "r",
                    "tags": {name: {"format": "gguf", "size_gb": 2, "kv64k_gb": 1}}, **extra}
        builds = [build("sim:x", stat_kind="similarity", top1=99.9),
                  build("task1:x", stat_kind="task", recovery=97.0),
                  build("task2:x", stat_kind="task", recovery=99.0)]
        rows = ranking.variant_rows(fleet, [base], builds, "Mac test")
        self.assertEqual([r["tag"] for r in rows], ["task2:x", "task1:x"])  # similarity after task; 2 per model

    def test_looped_layers_hold_context_per_visit(self):
        import gguf_kv
        arch = "loopy"
        meta = {"general.architecture": arch, f"{arch}.block_count": 4,
                f"{arch}.attention.head_count_kv": 1, f"{arch}.attention.head_count": 1,
                f"{arch}.attention.key_length": 128, f"{arch}.attention.value_length": 128}
        plain = gguf_kv.kv_gb(meta)
        looped = gguf_kv.kv_gb({**meta, f"{arch}.loop.start": 1, f"{arch}.loop.end": 3, f"{arch}.loop.count": 3})
        # Layers 0 and 3 once, layers 1 and 2 three times each: 8 visits instead of 4.
        self.assertAlmostEqual(looped, plain * 2)


class FactCheckTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        import verify_facts
        cls.vf = verify_facts
        cls.source = (ROOT / "report.md").read_text()
        cls.models = json.loads((ROOT / "tests/fixtures/aa_models.json").read_text())

    def test_reads_every_table_row(self):
        rows = self.vf.table_rows(self.source)
        state = self.source.split("[picks]\n", 1)[1].split("\nEND STATE", 1)[0].splitlines()
        self.assertEqual(len(rows), len(state))

    def test_sizes_from_tags_page(self):
        self.assertEqual(self.vf.size_gb("17GB"), 17)
        self.assertAlmostEqual(self.vf.size_gb("366MB"), 0.366)

    def test_wrong_equivalent_is_reported(self):
        paid = [{"name": "Paid A", "isOpenWeights": False, "modelCreatorName": "OpenAI",
                 "hle": .2, "critpt": .1, "omniscienceAccuracy": .2, "omniscience": 0, "lcr": .3},
                {"name": "Paid B", "isOpenWeights": False, "modelCreatorName": "OpenAI",
                 "hle": .9, "critpt": .9, "omniscienceAccuracy": .9, "omniscience": 80, "lcr": .9}]
        score = aa.row(paid[0])["gs"]
        self.assertEqual(self.vf.check_equivalents([("x:y", "GS", score, "Paid A, low confidence")], paid), [])
        self.assertTrue(self.vf.check_equivalents([("x:y", "GS", score, "Paid B")], paid))

    def test_deprecated_equivalent_must_be_marked(self):
        paid = [{"name": "Paid A", "isOpenWeights": False, "modelCreatorName": "OpenAI", "deprecated": True,
                 "hle": .2, "lcr": .3}]
        score = aa.row(paid[0])["gs"]
        self.assertTrue(self.vf.check_equivalents([("x:y", "GS", score, "Paid A")], paid))
        self.assertEqual(self.vf.check_equivalents([("x:y", "GS", score, "Paid A, deprecated, low confidence")], paid), [])

    def test_closed_issue_must_be_described_as_closed(self):
        line = "- watch [\\#1](https://github.com/ollama/ollama/issues/1) on Macs\n"
        self.assertTrue(self.vf.issue_line_problems(line, {"1": "closed"}))
        fixed = "- [\\#1](https://github.com/ollama/ollama/issues/1) was fixed in 0.40.4\n"
        self.assertEqual(self.vf.issue_line_problems(fixed, {"1": "closed"}), [])
        watched = "<!-- STATE\nopen_watched_issues: 2\nEND STATE -->"
        self.assertTrue(self.vf.issue_line_problems(watched, {"2": "closed"}))


class ReportTests(unittest.TestCase):
    def test_existing_source_matches_html_and_state_picks(self):
        source = (ROOT / "report.md").read_text()
        self.assertEqual(report.validate(source), source)
        self.assertEqual(report.render(source), (ROOT / "local-models-report.html").read_text())
        state_picks = source.split("[picks]\n", 1)[1].split("\nEND STATE", 1)[0].splitlines()
        self.assertEqual(sum(len(use) for tier in report.tables(source).values() for use in tier.values()), len(state_picks))

    def test_rank_error_is_caught(self):
        source = (ROOT / "report.md").read_text()
        import re
        tampered = re.sub(r"\| 1 \| `[^`]+`", "| 1 | `not-a-real-tag`", source, count=1)
        with self.assertRaisesRegex(ValueError, "table differs from ranking"):
            report.validate(tampered)

    def test_arena_column_is_checked(self):
        import re
        source = (ROOT / "report.md").read_text()
        tampered = re.sub(r"\| (\d{4}) ±(\d+) \|$", r"| 9999 ±\2 |", source, count=1, flags=re.M)
        self.assertNotEqual(tampered, source)
        with self.assertRaisesRegex(ValueError, "table differs from ranking"):
            report.validate(tampered)

    def test_broken_citation_is_caught(self):
        source = (ROOT / "report.md").read_text()
        with self.assertRaisesRegex(ValueError, "Broken citation"):
            report.validate(source.replace("(#ref-1)", "(#ref-999)", 1))


class ChangeDetectionTests(unittest.TestCase):
    def test_neutrino_release_watch(self):
        metadata = {"sha": "a" * 40}
        state = {"neutrino_2_revision": metadata["sha"]}
        self.assertEqual(change_detection.neutrino_changes(state, metadata), [])
        for previous in ({}, {"neutrino_2_revision": "b" * 40}):
            self.assertIn("Neutrino-2", change_detection.neutrino_changes(previous, metadata)[0])
        for broken in ({}, {"sha": None}, {"sha": "invalid"}):
            with self.assertRaises(ValueError):
                change_detection.neutrino_changes(state, broken)

    def test_score_change_even_if_index_version_is_unchanged(self):
        candidates = json.loads((ROOT / "candidates.json").read_text())["models"]
        models = json.loads((ROOT / "tests/fixtures/aa_models.json").read_text())
        self.assertEqual(change_detection.score_changes(models, candidates), [])
        model = next(m for m in models if m["name"] == "Granite 4.2 3B")
        model["hle"] = (model["hle"] or 0) + 0.05
        self.assertTrue(any("Granite 4.2 3B gs" in c for c in change_detection.score_changes(models, candidates)))

    def test_library_update_without_tools_badge(self):
        models = [{"name": "no-badge", "capabilities": ["thinking"],
                   "updated": "Oct 16, 2026 2:00 PM UTC"},
                  {"name": "also-local", "capabilities": ["cloud", "tools"],
                   "updated": "Oct 16, 2026 2:00 PM UTC"}]
        self.assertEqual(change_detection.updated_models(models, "2026-10-15"), ["no-badge", "also-local"])
        self.assertEqual(change_detection.updated_models(models, "2026-10-16 13:00 UTC"), ["no-badge", "also-local"])
        self.assertEqual(change_detection.updated_models(models, "2026-10-16 14:30 UTC"), [])

    def test_hash_ignores_file_timestamp_but_detects_same_day_edit(self):
        import tempfile
        with tempfile.TemporaryDirectory() as tmp:
            p = Path(tmp) / "fleet"
            p.write_text("old")
            before = change_detection.content_hash(p)
            self.assertEqual(before, change_detection.content_hash(p))
            p.write_text("new")
            self.assertNotEqual(before, change_detection.content_hash(p))

    def test_nested_leaderboard_scores_are_flattened(self):
        m = aa.flatten_scores({"name": "x", "intelligenceIndex": 20,
                               "scores": {"terminalbench-2-1": 0.3, "humanitys-last-exam": 0.1,
                                          "hle-diamond": 0.2}})
        self.assertEqual((m["terminalBench21"], m["hle"], m["lcr"]), (0.3, 0.1, None))
        self.assertEqual(m["hleDiamond"], 0.2)
        self.assertNotIn("scores", m)

    def test_deprecated_release_page_keeps_only_its_own_rows(self):
        own = {"name": "Old (High)", "release": {"slug": "old"}, "intelligenceIndex": 1, "terminalBench21": 0.2}
        other = {"name": "Comparison", "release": {"slug": "new"}, "intelligenceIndex": 1, "terminalBench21": 0.3}
        with mock.patch.object(aa, "_rsc", return_value='"initialModels":' + json.dumps([own, other])):
            rows = aa._release_models({"slug": "old", "creator": {"name": "Lab"}})
        self.assertEqual([m["name"] for m in rows], ["Old (High)"])
        self.assertEqual(rows[0]["modelCreatorName"], "Lab")

    def test_release_page_failure_cannot_silently_drop_scores(self):
        release = {"slug": "old", "modelNames": ["Old (High)"]}
        error = HTTPError("https://example.test", 429, "rate limited", {}, None)
        self.addCleanup(error.close)
        with mock.patch.object(aa, "_rsc", side_effect=error):
            with self.assertRaises(HTTPError):
                aa._release_models(release)

    def test_release_page_missing_own_rows_is_incomplete(self):
        comparison = {"name": "Comparison", "release": {"slug": "new"},
                      "intelligenceIndex": 1, "terminalBench21": 0.3}
        release = {"slug": "old", "modelNames": ["Old (High)"]}
        with mock.patch.object(aa, "_rsc", return_value='"initialModels":' + json.dumps([comparison])):
            with self.assertRaisesRegex(ValueError, "Old \\(High\\)"):
                aa._release_models(release)

    def test_release_page_short_of_model_count_is_incomplete(self):
        own = {"name": "Old (High)", "release": {"slug": "old"}, "intelligenceIndex": 1, "terminalBench21": 0.2}
        with mock.patch.object(aa, "_rsc", return_value='"initialModels":' + json.dumps([own])):
            with self.assertRaises(ValueError):
                aa._release_models({"slug": "old", "modelCount": 2})

    def test_releases_reads_is_deprecated(self):
        page = '"releases":' + json.dumps([{"slug": "old", "isDeprecated": True, "modelCount": 1},
                                           {"slug": "new", "isDeprecated": False, "modelCount": 1}])
        with mock.patch.object(aa, "_rsc", return_value=page):
            self.assertEqual([r["deprecated"] for r in aa._releases()], [True, False])

    def test_incomplete_release_does_not_replace_score_cache(self):
        from tempfile import TemporaryDirectory
        with TemporaryDirectory(dir="/tmp/opencode" if Path("/tmp/opencode").is_dir() else None) as directory:
            cache = Path(directory) / "aa.json"
            cache.write_text("previous valid scores")
            current = {"name": "Current", "release": {"slug": "current"},
                       "intelligenceIndex": 1, "terminalBench21": 0.2}
            with mock.patch.object(aa, "CACHE", str(cache)), \
                 mock.patch.object(aa, "_rsc", return_value='"initialModels":' + json.dumps([current])), \
                 mock.patch.object(aa, "_releases", return_value=[{"slug": "old", "modelNames": ["Old"]}]):
                with self.assertRaisesRegex(ValueError, "Old"):
                    aa.fetch()
            self.assertEqual(cache.read_text(), "previous valid scores")

    def test_general_score_needs_no_omniscience(self):
        # GS = HLE 10, AA-LCR 5; AA-Omniscience (2026-11-02) and CritPt (2026-11-04) left out.
        m = {"name": "x", "hle": 0.2, "critpt": 0.5, "lcr": 0.5}
        self.assertEqual(aa.general_score(m), 30.0)
        self.assertIsNone(aa.general_score({**m, "lcr": None}))

    def test_gs5_uses_v5_evals_with_floor(self):
        # GS5 = HLE-Diamond 10, GDP.pdf 5 (2026-11-27); none at or below the HLE-Diamond floor.
        m = {"name": "x", "hleDiamond": 0.12, "gdpPdfV10": 0.06}
        self.assertEqual(aa.general_score5(m), 10.0)
        self.assertIsNone(aa.general_score5({**m, "hleDiamond": 0.06}))
        self.assertIsNone(aa.general_score5({**m, "gdpPdfV10": None}))

    def test_gs5_keeps_pinned_gdp_v10_not_live_v11(self):
        # Index v5.1 replaced GDP.pdf v1.0 with v1.1; GS5 keeps the pinned v1.0 scores (2026-12-18).
        pinned = json.loads((ROOT / "aa_gdp_pdf_v1_0.json").read_text())["scores"]
        name = "Inkling 2 Mini"
        live = {"name": name, "hleDiamond": 0.152, "gdpPdfAllPass": 0.9}
        self.assertEqual(aa.general_score5(live), round(100 * (0.152 * 10 + pinned[name] * 5) / 15, 1))
        self.assertIsNone(aa.general_score5({"name": "not pinned", "hleDiamond": 0.2, "gdpPdfAllPass": 0.3}))

    def test_gdp_v11_coverage_counts_gs5_candidates(self):
        candidates = [{"aa_name": "A", "gs5": 10.0}, {"aa_name": "B", "gs5": 8.0}, {"aa_name": "C", "gs5": None}]
        models = [{"name": "A", "gdpPdfAllPass": 0.2}, {"name": "B", "gdpPdfAllPass": None}, {"name": "C", "gdpPdfAllPass": 0.1}]
        self.assertEqual(change_detection.gdp_v11_coverage(models, candidates), (["A"], 2))

    def test_gs5_prefers_current_paid_only_within_one_point(self):
        paid = [{"name": "Old", "isOpenWeights": False, "modelCreatorName": "OpenAI", "deprecated": True,
                 "hleDiamond": 0.10, "gdpPdfV10": 0.10},
                {"name": "New", "isOpenWeights": False, "modelCreatorName": "OpenAI",
                 "hleDiamond": 0.125, "gdpPdfV10": 0.10}]
        self.assertEqual(aa.nearest_paid(paid, "gs5", 10.0)[0]["name"], "Old")  # New is 1.7 away
        self.assertEqual(aa.nearest_paid(paid, "gs5", 10.8)[0]["name"], "New")

    def test_zero_score_prints_as_zero(self):
        entry = {"name": "Zero", "gs": 0.0, "ii": 0, "ii_est": False, "tb21": 0.0,
                 "tbh": 0.0, "gpqa": 0.0, "price": (None, None), "deprecated": False}
        self.assertIn("TB2.1=  0.0", aa.fmt(entry))
        self.assertIn("GS=  0.0", aa.fmt(entry))


if __name__ == "__main__":
    unittest.main()
