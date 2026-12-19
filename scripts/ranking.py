#!/usr/bin/env python3
"""Rank snapshot candidates against the fleet without downloading or running models.

Update candidates.json from primary sources during a Refresh, then run this
script and copy its output to the report. Sizes/scores are dated estimates,
not live benchmarks. PyYAML is the only non-stdlib dependency.
"""

import argparse
import json
from pathlib import Path

import yaml

from aa import TOLERANCE
from gguf_kv import CONTEXTS

ROOT = Path(__file__).resolve().parent.parent


def load_data(root=ROOT):
    fleet = yaml.safe_load((root / "machines.yaml").read_text())
    data = json.loads((root / "candidates.json").read_text())
    candidates = data["models"]
    for model in candidates:
        cache = model["kv_bytes"]
        values = [cache[str(ctx)] for ctx in CONTEXTS]
        if any(type(v) is not int or v < 0 for v in values) or values != sorted(values):
            raise ValueError(f"Invalid KV profile: {model['name']}")
    for model in candidates + data["variants"]:
        for tag, info in model["tags"].items():
            if type(info["weight_bytes"]) is not int or info["weight_bytes"] <= host_bytes(info):
                raise ValueError(f"Invalid weight bytes: {tag}")
    return fleet, candidates


def machines_for_tier(fleet, tier):
    return [
        (machine, memory)
        for machine in fleet["machines"]
        for memory in machine["memory_gb"]
        if machine["tiers"].get(memory) == tier
    ]


CONTEXT = 65536  # OpenCode's minimum, per Ollama's OpenCode integration docs
MIN_GENERAL_CONTEXT = 4096  # Ollama's default context below 24 GiB of GPU memory
GB = 1_000_000_000  # preserve the fleet's decimal GB budgets, including reserves


def kv_bytes(tag, ctx):
    if "kv_bytes" in tag:
        return tag["kv_bytes"][str(ctx)]
    # Legacy linear profiles for standalone synthetic examples only.
    return round(tag["kv64k_gb"] * GB * ctx / CONTEXT)


def in_vram(machine, size, tag, ctx):
    vram = machine.get("gpu_vram_gb", 0) * GB
    return size <= vram - 3 * GB and size + kv_bytes(tag, ctx) <= vram


def bandwidth(machine, size, tag, ctx, high=False):
    if in_vram(machine, size, tag, ctx):
        return machine["gpu_bandwidth_gbs"]
    ram = machine["bandwidth_gbs"]
    return (max(ram) if high else min(ram)) if isinstance(ram, list) else ram


def tag_size(tag):
    return tag["weight_bytes"] if "weight_bytes" in tag else round(tag["size_gb"] * GB)


def host_bytes(tag):
    return round(tag.get("host_table_gb", 0) * GB)


def speed(model, size, bw):
    read_gb = size * (model["active"] / model["total"]) if model["active"] else size
    return 0.6 * bw / read_gb


# Host-backed n-gram tables (2026-12-10; Qwen4, Qwen3.8-Flash-Next): llama.cpp keeps the table
# memory-mapped on the CPU and reads a few rows per token, and Ollama's MLX runner maps it from
# disk (mlxrunner/model/qwen4_exp/ple_host.go). So the table is neither GPU memory nor bytes read
# per token. Exception: Ollama 0.40.21's MLX load check still adds it up and refuses loads that
# don't fit with it (#20177; fixed by PR 19667, not in a release), marked "load_check_full".
def fit_size(tag):
    size = tag_size(tag)
    return size if tag.get("load_check_full") else size - host_bytes(tag)


def tag_speed(model, tag, bw):
    table = host_bytes(tag)
    if not table:
        return speed(model, tag_size(tag) / GB, bw)
    body = {**model, "total": model["total"] - model["table_params"]}
    return speed(body, (tag_size(tag) - table) / GB, bw)


def context_budget(tier, machine, memory, tag, size, ctx):
    """Memory for weights + context, assuming the Mac GPU limit is raised."""
    if tier.startswith("Mac"):
        return memory * GB * 4 // 5 if memory <= 36 else (memory - 16) * GB
    if in_vram(machine, size, tag, ctx):
        return machine["gpu_vram_gb"] * GB
    return (memory - 10) * GB


def fits_context(tier, machines, tag, size, ctx):
    required = size + kv_bytes(tag, ctx)
    return all(required <= context_budget(tier, m, mem, tag, size, ctx) for m, mem in machines)


def max_context(tier, machines, tag, size):
    """Largest standard num_ctx (<= 64k) whose context fits every machine."""
    for ctx in reversed(CONTEXTS):
        if ctx <= CONTEXT and fits_context(tier, machines, tag, size, ctx):
            return ctx
    return 0


def choose_tag(model, tier, machines, use):
    mac = tier.startswith("Mac")
    options = []
    for name, tag in sorted(model["tags"].items()):
        if "kv_bytes" in model:
            tag = {**tag, "kv_bytes": model["kv_bytes"]}
        if use == "coding" and "tb" in model:
            if model.get("tag_flag", {}).get(name, model.get("flag", False)):
                continue
            score = model["tag_tb"].get(name, model["tb"])
            if score is None or score < 20:
                continue
        if tag["format"] == "mlx" and not mac:
            continue
        if mac and tag.get("mac") is False:  # e.g. nemotron-3.5-bolt:74b, which Ollama doesn't support on Apple silicon
            continue
        size = fit_size(tag)
        if use == "general" and mac and any(mem <= 36 and size > mem * GB * 3 // 5 for _, mem in machines):
            continue
        ctx = max_context(tier, machines, tag, size)
        required = CONTEXT if use == "coding" or (mac and min(mem for _, mem in machines) > 36) else MIN_GENERAL_CONTEXT
        if ctx < required:
            continue
        speeds = [tag_speed(model, tag, bandwidth(machine, size, tag, ctx)) for machine, _ in machines]
        if max(speeds) < 15:
            continue
        maximum = max(tag_speed(model, tag, bandwidth(machine, size, tag, ctx, high=True)) for machine, _ in machines)
        options.append((name, tag, size, speeds, maximum))
    if not options:
        return None
    fastest = max(options, key=lambda option: min(option[3]))
    chosen = fastest
    if mac:
        eligible = [
            option for option in options
            if option[1]["format"] == "mlx"
            and min(option[3]) >= min(fastest[3]) * 0.9
            and all(fast < 15 or preferred >= 15
                    for fast, preferred in zip(fastest[3], option[3]))
        ]
        if eligible:
            chosen = min(eligible, key=lambda option: (
                "nvfp4" not in option[0], -min(option[3])
            ))
    # A vendor's score for a particular quantized tag is not transferable.
    if use == "coding" and model["tag_tb"]:
        best_score = max(options, key=lambda option: model["tag_tb"].get(option[0], model["tb"]))
        if model["tag_tb"].get(best_score[0], model["tb"]) - model["tag_tb"].get(chosen[0], model["tb"]) > 3:
            chosen = best_score
    return chosen, min(fastest[3])


# Vendor Terminal-Bench 2.1 scores count only when the vendor states AA's harness (Terminus 2);
# scores from Claude Code, OpenCode or an unstated harness aren't comparable (2026-11-04).
# Third-party scores (a credible tester other than the vendor or AA, e.g. a quantizer's model
# card) count on the same condition and are flagged "(third-party)" (the user's call, 2026-12-10).
AA_HARNESS = "terminus-2"


def coding_source(model):
    """Who measured the model's Terminal-Bench score: "AA", "vendor" or "third-party"."""
    return model.get("tb_source") or ("vendor" if model["score_source"] == "vendor" else "AA")


def coding_scores(model):
    """(model score, per-tag scores) usable for coding; non-AA scores need AA's harness."""
    if coding_source(model) != "AA" and model.get("tb_harness") != AA_HARNESS:
        return None, {}
    return model["tb"], model["tag_tb"]


# A tier's General table switches from GS to GS5 once this many models that pass its filter
# have a GS5 (the user's call, 2026-11-27); the two scales are never mixed in one table.
GS5_SWITCH = 5
SCORE_LABEL = {"gs": "GS", "gs5": "GS5", "tb": "TB"}


def rank(fleet, candidates, tier, use):
    if use == "general":
        rows = _rank(fleet, candidates, tier, use, "gs5", full=True)
        if len(rows) >= GS5_SWITCH:
            return _top(rows)
        return _rank(fleet, candidates, tier, use, "gs")
    return _rank(fleet, candidates, tier, use, "tb")


def _rank(fleet, candidates, tier, use, key, full=False):
    machines = machines_for_tier(fleet, tier)
    if not machines:
        raise ValueError(f"No machines in {tier}")
    rows = []
    for model in candidates:
        if use == "coding":
            tb, tag_tb = coding_scores(model)
            model = {**model, "tb": tb, "tag_tb": tag_tb}
        result = choose_tag(model, tier, machines, use)
        if result is None:
            continue
        (tag, data, size, speeds, maximum), fastest_speed = result
        score = model.get(key) if use == "general" else model["tag_tb"].get(tag, model["tb"])
        if score is None:
            continue
        rows.append({
            "tag": tag, "score": score, "kind": SCORE_LABEL[key], "speed_min": min(speeds), "speed_max": maximum,
            "machine_speeds": speeds, "rank_speed": fastest_speed,
            "vendor": use == "coding" and (coding_source(model) == "vendor" or tag in model["tag_tb"]),
            "third_party": use == "coding" and coding_source(model) == "third-party" and tag not in model["tag_tb"],
            # Tags of one model can use different parsers (e.g. an MLX tag with a parser,
            # a GGUF tag with none), so a tag-level flag overrides the model's.
            "flag": use == "coding" and model.get("tag_flag", {}).get(tag, model["flag"]),
            "max_context": max_context(tier, machines, data, size),
            "arena": model.get("arena") if use == "general" else None,
        })
    rows.sort(key=lambda row: (-row["score"], row["tag"]))
    tolerance = TOLERANCE["tb21" if key == "tb" else key]
    changed = True
    while changed:
        changed = False
        for i in range(len(rows) - 1):
            a, b = rows[i:i + 2]
            if round(a["score"] - b["score"], 1) <= tolerance and b["rank_speed"] > a["rank_speed"]:
                rows[i:i + 2] = b, a
                changed = True
    return rows if full else _top(rows)


def _top(rows):
    top = rows[:5]
    if top and not any(all(s >= 15 for s in row["machine_speeds"]) for row in top):
        fallback = next((row for row in rows[5:] if all(s >= 15 for s in row["machine_speeds"])), None)
        if fallback:
            top[-1] = fallback
    return top


# Third-party quantized builds (the user's calls, 2026-12-10 and 2026-12-11): an experimental table
# per tier, not ranked against the picks. Only builds of models that are picks somewhere in the
# report; a build is listed where it fits for General use or for coding at 64k on every Machine and
# reaches 15 tok/s on one of them. Top 5 per tier: builds with an adjusted score (the quantizer
# measured one of the report's own benchmarks on the build and the full model; the pick's score x
# build/full) first, by that score; then by the base model's best rank in the tier, then by the
# quantizer's measured recovery, then by speed.
VARIANTS_PER_TIER = 5
VARIANTS_PER_MODEL = 2  # so one model's builds can't fill a tier's table


def picked_models(fleet, candidates):
    """Base model names that are picks in any tier, with their best rank per tier."""
    tags = {tag: model["name"] for model in candidates for tag in model["tags"]}
    ranks = {}
    for tier in fleet["tiers"]:
        for use in ("general", "coding"):
            for i, row in enumerate(rank(fleet, candidates, tier, use), 1):
                key = (tier, tags[row["tag"]])
                ranks[key] = min(ranks.get(key, i), i)
    return {name for _, name in ranks}, ranks


def adjusted_score(build, candidates):
    base = next(model for model in candidates if model["name"] == build["base"])
    if build.get("tb_build") is None or not base.get("tb"):
        return None
    return round(base["tb"] * build["tb_build"] / build["tb_full"], 1)


def variant_rows(fleet, candidates, variants, tier):
    machines = machines_for_tier(fleet, tier)
    picked, ranks = picked_models(fleet, candidates)
    bases = {model["name"]: model for model in candidates}
    rows = []
    for build in variants:
        if build["base"] not in picked:
            continue
        if "kv_bytes" in bases[build["base"]]:
            build = {**build, "kv_bytes": bases[build["base"]]["kv_bytes"]}
        fits = {}
        for use in ("general", "coding"):
            result = choose_tag({"tag_tb": {}, **build}, tier, machines, use)
            if result and (use == "coding" or max_context(tier, machines, result[0][1], result[0][2]) >= MIN_GENERAL_CONTEXT):
                fits[use] = result[0]
        if not fits:
            continue
        tag, data, size, speeds, maximum = fits.get("coding") or fits["general"]
        adjusted = adjusted_score(build, candidates) if "coding" in fits else None
        rows.append({"build": build, "tag": tag, "speed_min": min(speeds), "speed_max": maximum,
                     "uses": [u for u in ("general", "coding") if u in fits], "adjusted": adjusted,
                     "base_rank": ranks.get((tier, build["base"]))})
    # Task results against the full model rank before output-similarity tables (KL divergence,
    # top-1 agreement), the user's call 2026-12-11.
    rows.sort(key=lambda row: (row["adjusted"] is None, -(row["adjusted"] or 0),
                               row["build"].get("stat_kind", "task") != "task",
                               row["base_rank"] is None, row["base_rank"] or 0,
                               -row["build"].get("recovery", row["build"].get("top1", 0)), -row["speed_min"], row["tag"]))
    top, per_model = [], {}
    for row in rows:
        if per_model.get(row["build"]["base"], 0) < VARIANTS_PER_MODEL:
            per_model[row["build"]["base"]] = per_model.get(row["build"]["base"], 0) + 1
            top.append(row)
    return top[:VARIANTS_PER_TIER]


def formatted_variant(row):
    build = row["build"]
    uses = " and ".join({"general": "General", "coding": "coding (64k)"}[u] for u in row["uses"])
    adjusted = f"TB {row['adjusted']:.1f} (third-party)" if row["adjusted"] is not None else "—"
    install = build.get("install", row["tag"])
    install = f"`{install}`" if install != "download + Modelfile" else install
    return (f"| `{row['tag']}` | `{build['base']}`, {build['quant']} | {tag_size(build['tags'][row['tag']]) / GB:.1f} GB | "
            f"{formatted_speed(row)} | {uses} | {adjusted} | {build['results']} | {install} |")


def formatted_arena(row):
    """LMArena text rating shown beside GS (not part of it); a dash where LMArena has none."""
    arena = row.get("arena")
    return f"{arena['rating']} ±{arena['ci']}" if arena else "—"


def formatted_speed(row):
    low, high = round(row["speed_min"]), round(row["speed_max"])
    return f"~{low}" if low == high else f"{low}-{high}"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--json", action="store_true", help="emit picks as JSON")
    args = parser.parse_args()
    fleet, candidates = load_data()
    result = {
        tier: {use: rank(fleet, candidates, tier, use) for use in ("general", "coding")}
        for tier in fleet["tiers"]
    }
    if args.json:
        print(json.dumps(result, indent=2))
        return
    for tier, uses in result.items():
        for use, rows in uses.items():
            print(f"== {tier} | {use}")
            for i, row in enumerate(rows, 1):
                label = row["kind"]
                flag = " (vendor)" if row["vendor"] else " (third-party)" if row.get("third_party") else ""
                flag += " ⚠" if row["flag"] else ""
                print(f"  {i} {row['tag']:48} {label} {row['score']:.1f}{flag}  {formatted_speed(row)}")


if __name__ == "__main__":
    main()
