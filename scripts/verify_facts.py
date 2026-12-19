#!/usr/bin/env python3
"""Check report facts against live sources, so the audit only covers what scripts can't.

Checks: exact layer/shard sizes and architecture KV estimates at six contexts; AA scores
match the snapshot; every Equivalent paid model matches the nearest-paid rule;
every linked Ollama issue's state matches what the report says about it; LMArena ratings
shown beside GS match the leaderboard dataset.

Usage: scripts/verify_facts.py [--offline]   # default refreshes AA and checks live sources
Exit code: 0 = all checks pass, 1 = mismatches or a source could not be read.
"""
import argparse
import concurrent.futures
import json
from datetime import datetime, timezone
import re
import subprocess
import sys
import urllib.request
from pathlib import Path

import aa
import measurements
from change_detection import score_changes

ROOT = Path(__file__).resolve().parent.parent
ROW = re.compile(r"^\|\s*(\d+)\s*\|\s*`([^`]+)`\s*\|\s*(GS5|GS|TB) ([\d.]+)[^|]*\|[^|]+\|\s*([^|]+?)\s*\|(?:[^|\n]*\|)?[ \t]*$", re.M)
ISSUE = re.compile(r"github\.com/ollama/ollama/issues/(\d+)")
WATCHED = re.compile(r"(?m)^open_watched_issues:\s*(.*)$")


def table_rows(source):
    """(tag, kind, score, equivalent) for every row of the tier tables."""
    body = source.split("## Model reference", 1)[0]
    return [(tag, kind, float(score), equivalent) for _, tag, kind, score, equivalent in ROW.findall(body)]


def size_gb(text):
    """Tags-page size such as '17GB' or '366MB' in GB."""
    number, unit = re.fullmatch(r"([\d.]+)\s*([GMT]B)", text).groups()
    return float(number) * {"MB": 0.001, "GB": 1, "TB": 1000}[unit]


def equivalent_name(text):
    """(name, marked deprecated) from an Equivalent paid model cell."""
    text = re.sub(r",\s*low confidence$", "", text.strip())
    deprecated = text.endswith(", deprecated")
    return re.sub(r",\s*deprecated$", "", text).lower(), deprecated


def check_equivalents(rows, models):
    problems = []
    for tag, kind, score, equivalent in rows:
        key = {"GS": "gs", "GS5": "gs5", "TB": "tb21"}[kind]
        expected = aa.nearest_paid(models, key, score)[0]
        name, deprecated = equivalent_name(equivalent)
        if name != expected["name"].lower() or deprecated != bool(expected["deprecated"]):
            label = expected["name"] + (", deprecated" if expected["deprecated"] else "")
            problems.append(f"{tag} {kind} {score}: report says '{equivalent}', nearest paid is '{label}'")
    return problems


def issue_line_problems(source, states):
    """A closed issue must be described as closed or fixed on its line; an open one mustn't."""
    problems = []
    watched = WATCHED.search(source)
    for number in (watched.group(1).split(",") if watched else []):
        number = number.strip()
        if number and states.get(number) != "open":
            problems.append(f"#{number} is in open_watched_issues but is {states.get(number)}")
    visible = source.split("<!-- STATE", 1)[0]
    for line in visible.splitlines():
        for clause in re.split(r"; |(?<=\.) ", line):
            for number in set(ISSUE.findall(clause)):
                closed_words = re.search(r"\bclosed\b|\bfixed (?:in|by|on)\b", clause, re.I)
                if states.get(number) == "open" and closed_words:
                    problems.append(f"#{number} is open but described as closed")
                if states.get(number) == "closed" and not closed_words:
                    problems.append(f"#{number} is closed, but its line doesn't say so: {clause[:100]}")
    return problems


def issue_numbers(source):
    """Issues linked in the report plus those tracked only in STATE (e.g. unverified tool-call reports)."""
    watched = WATCHED.search(source)
    tracked = {n.strip() for n in watched.group(1).split(",") if n.strip()} if watched else set()
    return set(ISSUE.findall(source)) | tracked


def github_token():
    try:
        return subprocess.run(["gh", "auth", "token"], capture_output=True, text=True, check=True).stdout.strip()
    except (OSError, subprocess.CalledProcessError):
        return ""


def issue_state(number, token):
    request = urllib.request.Request(f"https://api.github.com/repos/ollama/ollama/issues/{number}",
                                     headers={"Accept": "application/vnd.github+json",
                                              **({"Authorization": f"Bearer {token}"} if token else {})})
    with urllib.request.urlopen(request, timeout=60) as response:
        return number, json.loads(response.read())["state"]


def check_tags(data, pool):
    live = measurements.sizes(data, pool)
    return [f"{tag}: live {live[tag]} bytes, snapshot {info['weight_bytes']}"
            for model in data["models"] + data["variants"] for tag, info in model["tags"].items()
            if info["weight_bytes"] != live[tag]]


def check_kv(data, pool):
    profiles = measurements.profiles(data, pool)
    return [f"{model['name']}: KV profile differs from GGUF header" for model in data["models"]
            if model["kv_bytes"] != profiles[model["name"]]]


ARENA = ("https://datasets-server.huggingface.co/rows?dataset=lmarena-ai/leaderboard-dataset"
         "&config=text_style_control&split=latest&offset={}&length=100")


def resolve_arena(rows):
    groups = {}
    for row in rows:
        groups.setdefault(row["model_name"], []).append(row)
    result = {}
    for name, matches in groups.items():
        if len(matches) > 1:
            matches.sort(key=lambda r: r["vote_count"], reverse=True)
            if matches[0]["vote_count"] == matches[1]["vote_count"]:
                raise ValueError(f"Ambiguous LMArena rows for {name}: tied vote counts")
            print(f"LMArena: {name}: {len(matches)} entries, using {matches[0]['vote_count']} votes", file=sys.stderr)
        result[name] = matches[0]
    return result


def arena_ratings():
    """Overall-category LMArena text (style control) ratings; overall rows come first."""
    ratings, offset = [], 0
    while True:
        with urllib.request.urlopen(ARENA.format(offset), timeout=60) as response:
            rows = [r["row"] for r in json.loads(response.read())["rows"]]
        overall = [r for r in rows if r["category"] == "overall"]
        ratings.extend(overall)
        if not rows or len(overall) < len(rows):
            if not ratings or len({row["leaderboard_publish_date"] for row in ratings}) != 1:
                raise ValueError("Empty or inconsistent LMArena snapshot")
            return resolve_arena(ratings)
        offset += 100


def check_arena(candidates, date):
    live = arena_ratings()
    problems = []
    if next(iter(live.values()))["leaderboard_publish_date"] != date:
        problems.append(f"LMArena publication date differs from {date}")
    for model in candidates:
        arena = model.get("arena")
        if not arena:
            continue
        row = live.get(arena["name"])
        if row is None:
            problems.append(f"{model['name']}: LMArena no longer lists {arena['name']}")
            continue
        ci = round((row["rating_upper"] - row["rating_lower"]) / 2)
        if (round(row["rating"]), ci) != (arena["rating"], arena["ci"]):
            problems.append(f"{model['name']}: LMArena {round(row['rating'])} ±{ci}, snapshot {arena['rating']} ±{arena['ci']}")
    return problems


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    modes = parser.add_mutually_exclusive_group()
    modes.add_argument("--fetch", action="store_true", help="refresh AA (default)")
    modes.add_argument("--offline", action="store_true", help="only compare AA data from an existing local cache")
    args = parser.parse_args()
    source = (ROOT / "report.md").read_text()
    data = json.loads((ROOT / "candidates.json").read_text())
    candidates = data["models"]
    if args.offline and not Path(aa.CACHE).is_file():
        parser.error("Offline check requires a populated AA cache")
    models = json.loads(Path(aa.CACHE).read_text()) if args.offline else aa.fetch()
    stamp = datetime.fromtimestamp(Path(aa.CACHE).stat().st_mtime, timezone.utc)
    print(f"AA {'offline cache only' if args.offline else 'live'}, cache written {stamp.isoformat()}")
    rows = table_rows(source)
    if not rows:
        parser.error("No ranked rows found")
    results = {}
    with concurrent.futures.ThreadPoolExecutor(8) as pool:
        checks = {
            "AA scores": lambda: score_changes(models, candidates),
            "Equivalent paid models": lambda: check_equivalents(rows, models),
        }
        if not args.offline:
            token = github_token()
            date = re.search(r"(?m)^lmarena_publish_date: (\S+)", source)[1]
            checks.update({
                "Tags and sizes": lambda: check_tags(data, pool),
                "KV cache 4k–128k": lambda: check_kv(data, pool),
                "LMArena ratings": lambda: check_arena(candidates, date),
                "Issue states": lambda: issue_line_problems(
                    source, dict(pool.map(lambda n: issue_state(n, token), sorted(issue_numbers(source))))),
            })
        for name, check in checks.items():
            try:
                results[name] = check()
            except Exception as exc:  # a source that can't be read is a failed check, not a pass
                results[name] = [f"could not check: {exc.__class__.__name__}: {exc}"]
    failed = False
    for name, problems in results.items():
        print(f"{'FAIL' if problems else 'OK  '} {name}")
        for problem in problems:
            print(f"     - {problem}")
        failed = failed or bool(problems)
    sys.exit(1 if failed else 0)


if __name__ == "__main__":
    main()
