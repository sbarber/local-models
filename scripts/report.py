#!/usr/bin/env python3
"""Build the report from report.md; verify tables, STATE, citations and ranks.

Usage: python3 scripts/report.py --check   # read-only; fails on stale/inconsistent output
       python3 scripts/report.py --build   # update STATE and regenerate HTML
"""

import argparse
import json
import re
import subprocess
import sys
from pathlib import Path

import ranking
from change_detection import INPUTS, content_hash

ROOT = Path(__file__).resolve().parent.parent
STATE = re.compile(r"<!-- STATE[^\n]*\n.*?\nEND STATE -->", re.S)
SOURCES = re.compile(r'<li id="ref-(\d+)">')
CITATIONS = re.compile(r"\[\\\[(\d+)\\\]\]\(#ref-(\d+)\)")
TIER = re.compile(r"(?m)^### .*\{#(tier-[\w-]+)\}\n")
ROW = re.compile(r"^\|\s*(\d+)\s*\|\s*`([^`]+)`\s*\|\s*(GS5|GS|TB) ([\d.]+)(.*?)\|\s*([^|]+)\|[^|\n]*\|(?:([^|\n]*)\|)?[ \t]*$", re.M)


NAMED_CITATION = re.compile(r"\[\\\[(@?\w+)\\\]\]\(#ref-(@?\w+)\)")
NAMED_SOURCE = re.compile(r'<li id="ref-(@?\w+)">.*?</li>', re.S)


def renumber(source):
    """Number sources by first citation; new ones may use ref-@name placeholders."""
    split = "## Sources {#sources}"
    body, refs = source.split(split, 1)
    items = {m.group(1): m.group(0) for m in NAMED_SOURCE.finditer(refs)}
    order = []
    for label, target in NAMED_CITATION.findall(body):
        if label != target:
            raise ValueError(f"Citation label {label} links to ref-{target}")
        if target not in items:
            raise ValueError(f"Citation {target} has no source")
        if target not in order:
            order.append(target)
    unused = [key for key in items if key not in order]
    if unused:
        raise ValueError(f"Uncited sources: {unused}")
    number = {key: str(i) for i, key in enumerate(order, 1)}
    body = NAMED_CITATION.sub(lambda m: f"[\\[{number[m.group(1)]}\\]](#ref-{number[m.group(2)]})", body)
    start, end = refs.index('<ol class="refs">'), refs.index("</ol>") + len("</ol>")
    listing = '<ol class="refs">\n' + "\n".join(
        items[key].replace(f'id="ref-{key}"', f'id="ref-{number[key]}"', 1) for key in order
    ) + "\n</ol>"
    return body + split + refs[:start] + listing + refs[end:]


sections_text = {}


def tables(source):
    """Read rank/score/speed rows from the human-authored Markdown tables."""
    sections = {}
    for heading in TIER.finditer(source):
        end = source.find("\n---", heading.end())
        text = source[heading.end():end if end >= 0 else len(source)]
        sections_text[heading.group(1)] = text
        sections[heading.group(1)] = {}
        for use, title in (("general", "**General use**"), ("coding", "**Agentic coding**")):
            if title not in text:
                raise ValueError(f"Missing {use} table in {heading.group(1)}")
            table = text.split(title, 1)[1].split("\n\n", 2)[1]
            sections[heading.group(1)][use] = [
                (int(n), tag, kind, float(score), "vendor" in rest, "third-party" in rest, "⚠" in rest, speed.strip(),
                 arena.strip() if arena else None)
                for n, tag, kind, score, rest, speed, arena in ROW.findall(table)
            ]
    return sections


def check_context(source, fleet, candidates, ranked):
    config = source.split("{#config-context}", 1)[1].split("{#config-gpu-limit}", 1)[0]
    defaults = re.findall(r"(?m)^\| (Macs up to 36 GB; all Dells|Macs 48 GB\+) \| `(\d+)`", config)
    if defaults != [("Macs up to 36 GB; all Dells", "65536"), ("Macs 48 GB+", "131072")]:
        raise ValueError("Context defaults must match 64k and 128k fit checks")
    if ("PARAMETER num_ctx 131072" not in config or '"context": 131072' not in source
            or "| `OLLAMA_CONTEXT_LENGTH` | `65536` |" not in source):
        raise ValueError("Context examples disagree with defaults")
    exceptions = {}
    for tag, tiers, ctx in re.findall(r"(?m)^\| `([^`]+)` \| ([^|]+) \| `(\d+)` \|$", config):
        for tier in re.split(r", (?=Mac |Latitude |Windows |Pro Max )", tiers):
            if (tier, tag) in exceptions:
                raise ValueError(f"Duplicate context exception: {tier} {tag}")
            exceptions[tier, tag] = int(ctx)
    tags = {name: {**tag, "kv_bytes": model["kv_bytes"]}
            for model in candidates for name, tag in model["tags"].items()}
    expected = {}
    for tier, use, pick in ranked:
        machines = ranking.machines_for_tier(fleet, tier)
        name = pick["tag"]
        tag = tags[name]
        large = tier.startswith("Mac") and min(mem for _, mem in machines) >= 48
        ctx = 131072 if large else pick["max_context"]
        if ctx < ranking.CONTEXT:
            expected[tier, name] = ctx
        if use == "coding" and (ctx < ranking.CONTEXT or (tier, name) in exceptions):
            raise ValueError(f"Reduced coding context: {tier} {name}")
        if not ranking.fits_context(tier, machines, tag, ranking.fit_size(tag), ctx):
            raise ValueError(f"Recommended context {ctx} does not fit: {tier} {name}")
    if expected != exceptions:
        raise ValueError(f"Context exceptions differ from rankings: expected {expected}")


def validate(source):
    match = STATE.search(source)
    if match is None or not source.rstrip().endswith(match.group(0)):
        raise ValueError("The STATE comment must appear at the end of report.md")
    refs = [int(n) for n in SOURCES.findall(source)]
    if refs != list(range(1, len(refs) + 1)):
        raise ValueError("Sources must be consecutively numbered from 1")
    body = source[:source.index('## Sources {#sources}')]
    for label, pattern in (("refreshed", r"\*\*Updated:\*\* ([\d-]+)"),
                           ("opencode_stable", r"OpenCode ([\d.]+) "),
                           ("ollama_stable", r"Ollama ([\d.]+) ")):
        visible = re.search(pattern, body.split("<nav", 1)[0])
        state = re.search(rf"(?m)^{label}: v?(\S+)$", match.group())
        if not visible or not state or visible[1] != state[1]:
            raise ValueError(f"Report header disagrees with STATE: {label}")
    for line in body.splitlines():
        if ROW.fullmatch(line) and (("low confidence" in line) != ("(vendor)" in line or "(third-party)" in line)):
            raise ValueError(f"Wrong confidence label: {line}")
    seen = []
    for label, target in CITATIONS.findall(body):
        if label != target or int(label) not in refs:
            raise ValueError(f"Broken citation [{label}](#ref-{target})")
        if int(target) not in seen:
            seen.append(int(target))
    if seen != refs:
        raise ValueError("Sources must appear in citation order and all be cited")

    fleet, candidates = ranking.load_data()
    headings = tables(body)
    if len(headings) != len(fleet["tiers"]):
        raise ValueError("Number of tier headings differs from machines.yaml")
    lines = []
    ranked = []
    for tier in fleet["tiers"]:
        section = next((section for key, section in headings.items() if key.endswith(tier_id(tier))), None)
        if section is None:
            raise ValueError(f"Missing tier heading for {tier}")
        for use in ("general", "coding"):
            expected = ranking.rank(fleet, candidates, tier, use)
            actual = section[use]
            if len(actual) != len(expected):
                raise ValueError(f"{tier} {use}: expected {len(expected)} picks, found {len(actual)}")
            for i, (row, pick) in enumerate(zip(actual, expected), 1):
                ranked.append((tier, use, pick))
                n, tag, kind, score, vendor, third_party, flag, display_speed, arena = row
                if (n, tag, kind, score, vendor, third_party, flag, display_speed, arena) != (
                    i, pick["tag"], pick["kind"], pick["score"],
                    pick["vendor"], pick.get("third_party", False), pick["flag"], ranking.formatted_speed(pick),
                    ranking.formatted_arena(pick) if use == "general" else None
                ):
                    raise ValueError(f"{tier} {use} #{i}: table differs from ranking; got {row}, expected {pick}")
                suffix = (" vendor" if vendor else "") + (" third-party" if third_party else "") + (" flag" if flag else "")
                lines.append(f"{tier} | {use} | {i} | {tag} | {kind} {score:.1f}{suffix}")
    check_context(body, fleet, candidates, ranked)
    variants = json.loads((ROOT / "candidates.json").read_text()).get("variants", [])
    for tier in fleet["tiers"]:
        key = next(key for key in headings if key.endswith(tier_id(tier)))
        text = sections_text[key]
        expected = [ranking.formatted_variant(row) for row in ranking.variant_rows(fleet, candidates, variants, tier)]
        title = "**Third-party quantized builds (experimental)**"
        actual = []
        if title in text:
            block = text.split(title, 1)[1].split("\n\n", 2)[1]
            actual = [line for line in block.splitlines() if line.startswith("| `")]
        if actual != expected:
            raise ValueError(f"{tier}: third-party builds table differs; expected {expected}, got {actual}")
    prefix, existing = match.group(0).split("[picks]\n", 1)
    for label, path in INPUTS.items():
        entry = f"{label}: {content_hash(ROOT / path)}"
        if re.search(rf"(?m)^{label}: .*?$", prefix):
            prefix = re.sub(rf"(?m)^{label}: .*?$", entry, prefix)
        else:
            prefix += entry + "\n"
    state = prefix + "[picks]\n" + "\n".join(lines) + "\nEND STATE -->"
    if "--" in state[4:-4]:
        raise ValueError("STATE cannot contain -- inside the HTML comment")
    return source[:match.start()] + state + source[match.end():]


def tier_id(tier):
    # Explicit names are human-readable; the id-to-tier mapping lives here, not in report.md.
    return {
        "Mac M1 8 GB": "mac-m1-8", "Mac 8 GB": "mac-8",
        "Mac M1 16 GB": "mac-m1-16", "Mac 16-24 GB": "mac-16-24",
        "Mac 32-36 GB": "mac-32-36", "Mac 48-96 GB": "mac-48-96",
        "Mac 128 GB": "mac-128", "Latitude 7350": "latitude",
        "Windows 32 GB": "win-32", "Pro Max 16 Plus, 8-16 GB GPU": "pm16p-8-16",
        "Pro Max 16 Plus, 24 GB GPU": "pm16p-24",
    }[tier]


def render(source):
    return subprocess.run(
        ["pandoc", "-f", "gfm+attributes", "-t", "html5", "-s", "--metadata",
         "pagetitle=Local Models Report", "-H", str(ROOT / "scripts/report-style.html")],
        input=source, text=True, capture_output=True, check=True,
    ).stdout


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    action = parser.add_mutually_exclusive_group(required=True)
    action.add_argument("--check", action="store_true")
    action.add_argument("--build", action="store_true")
    args = parser.parse_args()
    path = ROOT / "report.md"
    source = path.read_text()
    corrected = validate(renumber(source))
    rendered = render(corrected)
    output = ROOT / "local-models-report.html"
    if args.check:
        if source != corrected:
            raise ValueError("STATE does not match tables; run --build")
        if not output.exists() or output.read_text() != rendered:
            raise ValueError("HTML differs from report.md; run --build")
        print("Report, rankings, STATE and citations match")
    else:
        path.write_text(corrected)
        output.write_text(rendered)
        print(f"Built {output}")


if __name__ == "__main__":
    try:
        main()
    except (ValueError, subprocess.CalledProcessError) as exc:
        sys.exit(str(exc))
