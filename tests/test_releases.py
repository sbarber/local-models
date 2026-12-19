"""Regression cases from the 2026-12 report and program audits. No network."""
import contextlib
import io
import json
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch, MagicMock

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import aa
import change_detection as changes
import gguf_kv
import measurements
import ranking
import report
import verify_facts as facts


class ScoreTests(unittest.TestCase):
    def test_missing_hle_never_borrows_gdp(self):
        with patch.object(aa, "_GDP_V10", {"A": .128}):
            self.assertIsNone(aa.general_score5({"name": "A"}))

    def test_malformed_scores(self):
        for field in ("hleDiamond", "gdpPdfV10"):
            for bad in (True, None, "0.2", -0.1, 1.1, float("nan")):
                with self.subTest(field=field, bad=bad):
                    self.assertIsNone(aa.general_score5({"hleDiamond": .12, "gdpPdfV10": .1, field: bad}))

    def test_archive_cannot_lose_scores_or_sources(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "pinned.json"
            old = dict(cutoff=aa.GDP_V10_CUTOFF, leaderboard="archive", release_pages={"a": "url"},
                       scores={"x": .1, "y": .2}, missing_release_pages=[])
            path.write_text(json.dumps(old))
            with patch.object(aa, "GDP_V10_FILE", path):
                for change in (dict(missing_release_pages=["z"]), dict(scores={"x": .1}),
                               dict(scores={"x": .1, "y": .3}), dict(release_pages={}),
                               dict(cutoff="wrong"), dict(leaderboard="other")):
                    with self.subTest(change=change), self.assertRaises(ValueError):
                        aa.save_archive({**old, **change})
                    self.assertEqual(json.loads(path.read_text()), old)

    def test_failed_write_keeps_previous_file(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "cache.json"
            path.write_text("old")
            with self.assertRaises(TypeError):
                aa.atomic_json(path, {"bad": object()})
            self.assertEqual(path.read_text(), "old")
            self.assertEqual(list(path.parent.iterdir()), [path])

    def test_independent_score_even_zero(self):
        for source in ("vendor", "third-party"):
            candidate = dict(name="m", aa_name="M", score_source="vendor", tb_source=source, tb=65)
            self.assertEqual(changes.score_changes([{"name": "M"}], [candidate]), [])
            for value in (0, .8):
                reasons = changes.score_changes([{"name": "M", "terminalBench21": value}], [candidate])
                self.assertIn("independent", reasons[0])

    def test_unmapped_vendor_needs_manual_review(self):
        candidate = {"name": "ornith-1.5:35b"}
        reasons = changes.score_changes([dict(name="Ornith 1.5 35B (High)", terminalBench21=.5)], [candidate])
        self.assertIn("Review", reasons[0])
        self.assertNotIn("aa_name", candidate)

    def test_ambiguous_aa_rows_rejected(self):
        with self.assertRaises(ValueError):
            changes.score_changes([{"name": "a"}, {"name": "a"}], [])

    def test_effort_specific_coverage(self):
        rows = [{"name": "Model (High)", "gdpPdfAllPass": None},
                {"name": "Model (Xhigh)", "gdpPdfAllPass": .3}]
        candidates = [{"aa_name": "Model (High)", "gs5": 11}]
        self.assertEqual(changes.gdp_v11_coverage(rows, candidates), ([], 1))

    def test_missing_live_benchmark_preserves_cache(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "cache.json"
            path.write_text("previous")
            rows = [dict(name="A", hle=.1, lcr=.1, hleDiamond=.1, terminalBench21=.2)]
            with patch.object(aa, "CACHE", str(path)), patch.object(aa, "_rsc", return_value=""), \
                    patch.object(aa, "_scored_array", return_value=rows), patch.object(aa, "_releases", return_value=[]):
                with self.assertRaisesRegex(ValueError, "gdpPdfAllPass"):
                    aa.fetch()
            self.assertEqual(path.read_text(), "previous")

    def test_paid_only_change(self):
        paid = [dict(name=n, isOpenWeights=False, modelCreatorName="OpenAI", terminalBench21=s)
                for n, s in [("A", .5), ("B", .51)]]
        rows = [("x:y", "TB", 50, "A")]
        self.assertFalse(facts.check_equivalents(rows, paid))
        paid[0]["terminalBench21"] = .3
        self.assertTrue(facts.check_equivalents(rows, paid))


class FitTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.fleet, cls.candidates = ranking.load_data()

    def test_order_independent(self):
        reverse = [{**m, "tags": dict(reversed(list(m["tags"].items())))} for m in reversed(self.candidates)]
        for tier in self.fleet["tiers"]:
            for use in ("general", "coding"):
                self.assertEqual(ranking.rank(self.fleet, self.candidates, tier, use),
                                 ranking.rank(self.fleet, reverse, tier, use))

    def test_unflagged_build_survives(self):
        model = next(m for m in self.candidates if m["name"] == "qwen3.8:27b")
        for override in ({"tag_flag": {"qwen3.8:27b-nvfp4": True}},
                         {"tag_tb": {"qwen3.8:27b-nvfp4": 19}}):
            rows = ranking.rank(self.fleet, [{**model, **override}], "Mac 48-96 GB", "coding")
            self.assertEqual(rows[0]["tag"], "qwen3.8:27b-q4_K_M")

    def test_one_byte_vram_boundary(self):
        machine = {"gpu_vram_gb": 24}
        size = 21 * ranking.GB
        tag = {"kv_bytes": {"65536": 3 * ranking.GB}}
        self.assertTrue(ranking.in_vram(machine, size, tag, 65536))
        self.assertFalse(ranking.in_vram(machine, size + 1, tag, 65536))
        tag["kv_bytes"]["65536"] += 1
        self.assertFalse(ranking.in_vram(machine, size, tag, 65536))

    def test_sliding_window_context_is_not_linear(self):
        meta = {"general.architecture": "test", "test.block_count": 2,
                "test.attention.head_count_kv": 8, "test.attention.key_length": 128,
                "test.attention.sliding_window": 4096, "test.attention.sliding_window_pattern": [1, 0]}
        with patch.object(gguf_kv, "header", return_value=meta):
            profile = gguf_kv.profile("m:q4")
        self.assertEqual(profile["32768"], 150994944)
        self.assertGreater(profile["32768"], profile["65536"] / 2)
        size = 22 * ranking.GB - 145000000
        self.assertEqual(ranking.max_context("Windows", [({}, 32)], {"kv_bytes": profile}, size), 16384)

    def test_shard_count_and_size(self):
        rows = [{"rfilename": f"M-Q4-0000{i}-of-00002.gguf", "size": 11} for i in (1, 2)]
        self.assertEqual(measurements.file_size("M:Q4", rows), 22)
        for bad in (rows[:1], [], [rows[0], rows[0]]):
            with self.assertRaises(ValueError):
                measurements.file_size("M:Q4", bad)

    def test_range_request_errors(self):
        for status, header, block in [(200, "", b"ignored"), (206, "bytes 1-3/4", b"GGU"),
                                      (206, "bytes 0-3/4", b""), (206, "bytes 0-3/4", b"GG")]:
            response = MagicMock(status=status, headers={"Content-Range": header})
            response.__enter__.return_value = response
            response.read.return_value = block
            with patch("urllib.request.urlopen", return_value=response), self.assertRaises(ValueError):
                gguf_kv.Reader("https://example.test").read(4)
            if status == 200:
                response.read.assert_not_called()

    def test_header_limit_before_network(self):
        with patch("urllib.request.urlopen") as get, self.assertRaises(ValueError):
            gguf_kv.Reader("https://example.test").read(gguf_kv.HEADER_LIMIT + 1)
        get.assert_not_called()


class VerificationTests(unittest.TestCase):
    def test_context_and_header_tampering(self):
        source = (ROOT / "report.md").read_text()
        for old, new in [("`32768`", "`999999`"), ("PARAMETER num_ctx 131072", "PARAMETER num_ctx 1"),
                         ('"context": 131072', '"context": 9'), (", low confidence", ""),
                         ("**Updated:** 2026-", "**Updated:** 1999-"), ("OpenCode 2.", "OpenCode 1.")]:
            modified = source.replace(old, new, 1)
            self.assertNotEqual(source, modified)
            with self.subTest(old=old), self.assertRaises(ValueError):
                report.validate(modified)

    def test_archive_hash_in_state(self):
        source = (ROOT / "report.md").read_text()
        self.assertIn("gdp_v10_sha256: " + changes.content_hash(ROOT / "aa_gdp_pdf_v1_0.json"), source)

    def test_offline_mode_avoids_all_network_requests(self):
        with patch.object(sys, "argv", ["verify_facts.py", "--offline"]), \
                patch.object(aa, "CACHE", ROOT / "tests/fixtures/aa_models.json"), \
                patch.object(facts, "check_equivalents", return_value=[]), \
                patch("urllib.request.urlopen") as network, patch.object(facts, "github_token") as auth, \
                contextlib.redirect_stdout(io.StringIO()), self.assertRaises(SystemExit) as exit_status:
            facts.main()
        self.assertEqual(exit_status.exception.code, 0)
        network.assert_not_called()
        auth.assert_not_called()

    def test_arena_vote_count_beats_row_order(self):
        a, b = [{"model_name": "Q", "vote_count": n} for n in (562, 41107)]
        with contextlib.redirect_stderr(io.StringIO()):
            for rows in ([a, b], [b, a]):
                self.assertEqual(facts.resolve_arena(rows)["Q"], b)
        with self.assertRaises(ValueError):
            facts.resolve_arena([b, b])

    def test_open_issue_marked_closed(self):
        self.assertTrue(facts.issue_line_problems("closed https://github.com/ollama/ollama/issues/12",
                                                 {"12": "open"}))

    def test_missing_timestamp_is_incomplete(self):
        with self.assertRaises(ValueError):
            changes.updated_models([{"name": "new", "updated": None}], "2026-12-18")

    def test_structured_status(self):
        for reasons, skipped, expected in [([], [], 0), (["x"], [], 10), ([], ["y"], 1), (["x"], ["y"], 10)]:
            code, result = changes.summary(reasons, skipped)
            self.assertEqual(code, expected)
            self.assertEqual(result["complete"], not skipped)
            self.assertEqual(result["failed_sources"], skipped)
            self.assertEqual(result["changes"], reasons)
