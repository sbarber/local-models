#!/usr/bin/env python3
"""Scrape the Artificial Analysis (AA) leaderboard and match local models to paid ones.

No API key: the model table is embedded in the page's Next.js RSC payload.

Usage:
  scripts/aa.py fetch                      # download + cache to .cache/aa_models.json, print summary
  scripts/aa.py show "Qwen3.8 27B" ...     # print scores for models whose name contains each string
  scripts/aa.py nearest "Qwen3.8 27B (Medium)"   # nearest paid models on TB 2.1 and General score
  scripts/aa.py fingerprint                # stable summary used by check-changes.sh
  scripts/aa.py freeze-gdp-v10             # pin GDP.pdf v1.0 scores (Index v5.0.2) from the Wayback Machine

Scores are printed as AA shows them (0-100). "E" = intelligence index estimated by AA.
GS = General score: weighted mean of HLE and AA-LCR (see GS_WEIGHTS);
GS5 = weighted mean of HLE-Diamond and GDP.pdf v1.0, pinned (see GS5_WEIGHTS);
blank when any input is missing (GS5 also below the HLE-Diamond floor).
"""
import gzip
import json
import os
import re
import sys
import tempfile
import time
from pathlib import Path
import urllib.error
import urllib.request
from concurrent.futures import ThreadPoolExecutor

URL = "https://artificialanalysis.ai/leaderboards/models"
RELEASES = "https://artificialanalysis.ai/models/releases"
METHODOLOGY = "https://artificialanalysis.ai/methodology/intelligence-benchmarking"
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CACHE = os.path.join(ROOT, ".cache", "aa_models.json")
PAID_CREATORS = {"OpenAI", "Anthropic", "Google", "SpaceXAI", "xAI"}
GDP_V10_FILE = os.path.join(ROOT, "aa_gdp_pdf_v1_0.json")
GDP_V10_CUTOFF = "20261218010324"  # last Wayback capture of the leaderboard still on Index v5.0.2


def _get(url):
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    with urllib.request.urlopen(req, timeout=60) as r:
        body = r.read()
    if body[:2] == b"\x1f\x8b":  # the Wayback Machine serves some raw captures gzipped
        body = gzip.decompress(body)
    return body.decode("utf-8", "ignore")


def _rsc(url, get=None):
    html = (get or _get)(url)
    chunks = re.findall(r'self\.__next_f\.push\(\[1,(".*?")\]\)</script>', html, flags=re.S)
    if not chunks:
        raise ValueError(f"AA page format changed: no self.__next_f chunks found in {url}. Update scripts/aa.py.")
    return "".join(json.loads(c) for c in chunks)


# Since late October 2026 the leaderboard nests scores in a "scores" object with kebab-case
# eval slugs; model pages keep the flat camelCase fields. Map the slugs onto the flat names
# (checked value-for-value against a model page's "models" array on 2026-10-26).
SCORE_SLUGS = {
    "humanitys-last-exam": "hle",
    "hle-diamond": "hleDiamond",
    "critpt": "critpt",
    "omniscience-accuracy": "omniscienceAccuracy",
    "artificial-analysis-long-context-reasoning": "lcr",
    "gpqa-diamond": "gpqa",
    "terminalbench-hard": "terminalbenchHard",
    "terminalbench-2-1": "terminalBench21",
    "terminalbench-4-0": "terminalBench40",
    "terminalbench-4-1": "terminalBench41",
    "gdp-pdf": "gdpPdfAllPass",
}


def flatten_scores(m):
    scores = m.pop("scores", None)
    if isinstance(scores, dict):
        for slug, field in SCORE_SLUGS.items():
            m.setdefault(field, scores.get(slug))
    return m


def _scored_array(txt, key, url):
    i = txt.find(f'"{key}":[{{')
    if i < 0:
        raise ValueError(f'AA page format changed: no "{key}":[ array in {url}. Update scripts/aa.py.')
    arr, _ = json.JSONDecoder().raw_decode(txt[i + len(key) + 3:])
    arr = [flatten_scores(m) for m in arr if isinstance(m, dict)]  # a model page refers to itself by "$" reference
    if not (arr and "intelligenceIndex" in arr[0] and "terminalBench21" in arr[0]):
        raise ValueError(f'AA page format changed: "{key}" array in {url} has no score fields. Update scripts/aa.py.')
    return arr


def _releases():
    """Every release on the releases page: slug, deprecated flag, creator, model names."""
    txt = _rsc(RELEASES)
    for i in (m.start() for m in re.finditer(r'"releases":\[\{', txt)):
        arr, _ = json.JSONDecoder().raw_decode(txt[i + len('"releases":'):])
        arr = [r for r in arr if isinstance(r, dict)]
        for r in arr:  # since December 2026: "isDeprecated" and "modelCount" instead of "deprecated" and "modelNames"
            r.setdefault("deprecated", r.get("isDeprecated"))
        if any(r.get("deprecated") for r in arr):
            return arr
    raise ValueError(f'AA page format changed: no "releases" array with deprecated releases in {RELEASES}. Update scripts/aa.py.')


def _slug(m):
    return (m.get("release") or {}).get("slug") or m.get("slug")


def _release_models(release):
    page = f"https://artificialanalysis.ai/models/{release['slug']}"
    arr = _scored_array(_rsc(page), "initialModels", page)
    rows = [m for m in arr if _slug(m) == release["slug"]]
    expected = set(release.get("modelNames") or [])
    found = {m["name"] for m in rows}
    if not rows or expected - found or len(rows) < (release.get("modelCount") or 0):
        raise ValueError(f"AA release page {page} missing scored rows: {sorted(expected - found) or [release['slug']]}")
    for m in rows:
        m.setdefault("modelCreatorName", (m.get("creator") or {}).get("name")
                     or (release.get("creator") or {}).get("name"))
    return rows


def atomic_json(path, data, indent=None):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    stream = tempfile.NamedTemporaryFile("w", dir=path.parent, delete=False)
    temp = Path(stream.name)
    try:
        with stream:
            json.dump(data, stream, indent=indent, allow_nan=False)
            stream.write("\n")
        temp.replace(path)
    finally:
        temp.unlink(missing_ok=True)


def fetch():
    # Since October 2026 the leaderboard embeds only current models ("initialModels").
    # Since November 2026 deprecated models are scored only on their own model page
    # (its "initialModels" array lists the release's variants plus comparison models);
    # the releases page lists every deprecated release with its model names.
    models = _scored_array(_rsc(URL), "initialModels", URL)
    known = {m["name"] for m in models}
    if len(known) != len(models):
        raise ValueError("Duplicate AA leaderboard names")
    current = {_slug(m) for m in models}
    releases = [r for r in _releases() if r["slug"] not in current]
    with ThreadPoolExecutor(max_workers=12) as pool:
        for rows in pool.map(_release_models, releases):
            for m in rows:
                if m["name"] not in known:
                    known.add(m["name"])
                    models.append(m)
    for key in ("hle", "lcr", "hleDiamond", "gdpPdfAllPass", "terminalBench21"):
        if not any(valid_score(m.get(key)) for m in models):
            raise ValueError(f"AA has no usable {key} values; retaining previous cache")
        if any(m.get(key) is not None and not valid_score(m[key]) for m in models):
            raise ValueError(f"Invalid AA {key} data; retaining previous cache")
    atomic_json(CACHE, models)
    return models


def _get_patient(url, tries=8):
    """_get with backoff on the Wayback Machine's 429/5xx responses."""
    for i in range(tries):
        try:
            return _get(url)
        except urllib.error.HTTPError as e:
            if e.code not in (429, 500, 502, 503, 504) or i == tries - 1:
                raise
        except (urllib.error.URLError, TimeoutError):
            if i == tries - 1:
                raise
        time.sleep(min(120, 10 * 2 ** i))


def _wayback(url, cutoff):
    """Raw Wayback capture of url, the last one at or before cutoff (YYYYMMDDhhmmss)."""
    cdx = _get_patient(f"https://web.archive.org/cdx/search/cdx?url={url}&to={cutoff}&filter=statuscode:200&fl=timestamp")
    stamps = cdx.split()
    if not stamps:
        return None, None
    return f"https://web.archive.org/web/{stamps[-1]}id_/{url}", stamps[-1]


def save_archive(out):
    global _GDP_V10
    if out["missing_release_pages"] or not out["scores"] or out["cutoff"] != GDP_V10_CUTOFF:
        raise ValueError(f"Incomplete or unexpected GDP capture: {out['missing_release_pages']}")
    if not all(valid_score(value) for value in out["scores"].values()):
        raise ValueError("Invalid GDP score")
    path = Path(GDP_V10_FILE)
    if path.exists():
        old = json.loads(path.read_text())
        if (old["cutoff"] != out["cutoff"] or old["leaderboard"] != out["leaderboard"]
                or not old["release_pages"].items() <= out["release_pages"].items()
                or not old["scores"].items() <= out["scores"].items()):
            raise ValueError("Refusing to remove or change pinned GDP scores or sources")
    atomic_json(path, out, indent=1)
    _GDP_V10 = None


def freeze_gdp_v10(cutoff=GDP_V10_CUTOFF):
    """Pin GDP.pdf v1.0 all-pass scores from the Wayback Machine's last Index v5.0.2 captures.

    Current models come from the leaderboard capture; deprecated releases from their own model
    page captures, for the candidates' releases and every paid creator's release (the
    Equivalent paid model pool)."""
    board, _ = _wayback(URL, cutoff)
    if not board:
        raise ValueError("No archived AA leaderboard")
    txt = _rsc(board, _get_patient)
    if "v5.0.2" not in txt:
        sys.exit(f"{board} is not an Index v5.0.2 capture")
    rows = _scored_array(txt, "initialModels", board)
    scores = {m["name"]: m.get("gdpPdfAllPass") for m in rows}
    current = {_slug(m) for m in rows}
    with open(os.path.join(ROOT, "candidates.json")) as f:
        wanted = {c.get("aa_name") for c in json.load(f)["models"]}
    slugs = sorted({_slug(m) for m in load() if m.get("deprecated") and _slug(m) not in current
                    and (m["name"] in wanted or (not m.get("isOpenWeights") and m.get("modelCreatorName") in PAID_CREATORS))})

    def page(slug):
        url, _ = _wayback(f"https://artificialanalysis.ai/models/{slug}", cutoff)
        if not url:
            return slug, None, []
        arr = _scored_array(_rsc(url, _get_patient), "initialModels", url)
        return slug, url, [m for m in arr if _slug(m) == slug]

    pages, missing = {}, []
    with ThreadPoolExecutor(max_workers=2) as pool:
        for slug, url, found in pool.map(page, slugs):
            if not found:
                missing.append(slug)
                continue
            pages[slug] = url
            for m in found:
                scores.setdefault(m["name"], m.get("gdpPdfAllPass"))
    out = {
        "note": "GDP.pdf v1.0 all-pass (AA Intelligence Index v5.0.2), pinned from Wayback Machine captures "
                "because Index v5.1 (December 2026) replaced it with GDP.pdf v1.1, which AA says isn't comparable. "
                "GS5 uses these values until v1.1 covers most candidates (the user's call, 2026-12-18). "
                "Regenerate with scripts/aa.py freeze-gdp-v10.",
        "cutoff": cutoff,
        "leaderboard": board,
        "release_pages": pages,
        "missing_release_pages": missing,
        "scores": {k: v for k, v in sorted(scores.items()) if v is not None},
    }
    save_archive(out)
    return out


_GDP_V10 = None


def gdp_v10(name):
    global _GDP_V10
    if _GDP_V10 is None:
        _GDP_V10 = {}
        if os.path.exists(GDP_V10_FILE):
            with open(GDP_V10_FILE) as f:
                _GDP_V10 = json.load(f)["scores"]
    return _GDP_V10.get(name)


def load():
    if os.path.exists(CACHE):
        with open(CACHE) as f:
            return json.load(f)
    return fetch()


def pct(x):
    return None if x is None else round(x * 100, 1)


# General score (GS): HLE 10 and AA-LCR 5, two of the non-agentic, non-coding evals of the
# Intelligence Index up to v4.3.2, kept by AA as legacy columns after v5.0 (October 2026).
# - AA-Omniscience is left out (the user's call, 2026-11-02): v5.0 replaced v1 with v1.1, which
#   isn't comparable, and dropped the v1 data. If v1.1 comes to cover the candidates, the penalty
#   score below (+1 correct, 0 abstain, -OMNI_PENALTY wrong, rescaled to 0-1; arXiv 2511.13029
#   section 5) is the form to restore, at weight 15. Not AA's accuracy + non-hallucination split:
#   non-hallucination ignores correct answers, so a model that abstains on everything scores 100%.
# - CritPt is left out (the user's call, 2026-11-04): 27 of 50 candidates score 0 on it, and at
#   weight 5 it added at most 2.8 GS points.
OMNI_PENALTY = 0.5
GS_WEIGHTS = {"hle": 10, "lcr": 5}

# GS5 (the user's call, 2026-11-27; docs/research/benchmark-selection-2026-11-27.md): AA stopped
# running HLE and AA-LCR on models released from 2026-11-10, so GS can't rank new models. GS5 uses
# two Index v5.0.2 evals at AA's own weights, in the same 2:1 ratio as GS: HLE-Diamond 10 and
# GDP.pdf (all-pass) 5. Both are near their floor for small models, so a model with HLE-Diamond at
# or below GS5_HLE_D_FLOOR has no GS5. The two scales differ about 3x and are never mixed in one
# table: ranking.py picks one per tier (GS5_SWITCH).
# Index v5.1 (December 2026) replaced GDP.pdf v1.0 with v1.1 ("not directly comparable") and AA
# re-ran it on only a few candidates, so GS5 keeps the v1.0 scores pinned in GDP_V10_FILE until
# v1.1 covers most candidates (the user's call, 2026-12-18; check_changes.py reports coverage).
# gdpPdfAllPass is the live (v1.1) column; gdpPdfV10 is the pinned one.
GS5_WEIGHTS = {"hleDiamond": 10, "gdpPdfV10": 5}
GS5_HLE_D_FLOOR = 0.060
# Within this many points a current paid model is preferred over a deprecated one, and
# neighbouring picks are swapped by speed (ranking.py). GS5 spreads about a third as wide as GS.
TOLERANCE = {"gs": 3, "gs5": 1, "tb21": 3}


def omni_penalty(m):
    """Omniscience penalty score, 0-1. Wrong-answer share = accuracy - Omniscience Index/100."""
    c, oi = m.get("omniscienceAccuracy"), m.get("omniscience")
    if not isinstance(c, (int, float)) or not isinstance(oi, (int, float)):
        return None
    wrong = c - oi / 100
    return (c - OMNI_PENALTY * wrong + OMNI_PENALTY) / (1 + OMNI_PENALTY)


def valid_score(value):
    return type(value) in (int, float) and 0 <= value <= 1


def general_score(m):
    vals = {k: (omni_penalty(m) if k == "omniPenalty" else m.get(k)) for k in GS_WEIGHTS}
    if not all(map(valid_score, vals.values())):
        return None
    return round(100 * sum(vals[k] * w for k, w in GS_WEIGHTS.items()) / sum(GS_WEIGHTS.values()), 1)


def general_score5(m):
    vals = {"hleDiamond": m.get("hleDiamond"),
            "gdpPdfV10": m["gdpPdfV10"] if "gdpPdfV10" in m else gdp_v10(m.get("name"))}
    if not all(map(valid_score, vals.values())) or vals["hleDiamond"] <= GS5_HLE_D_FLOOR:
        return None
    return round(100 * sum(vals[k] * w for k, w in GS5_WEIGHTS.items()) / sum(GS5_WEIGHTS.values()), 1)


def row(m):
    ii = m.get("intelligenceIndex")
    return {
        "name": m["name"],
        "creator": m.get("modelCreatorName"),
        "open": m.get("isOpenWeights"),
        "deprecated": m.get("deprecated"),
        "gs": general_score(m),
        "gs5": general_score5(m),
        "ii": None if ii is None else round(ii, 1),
        "ii_est": m.get("intelligenceIndexIsEstimated"),
        "tb21": pct(m.get("terminalBench21")),
        "tbh": pct(m.get("terminalbenchHard")),
        "gpqa": pct(m.get("gpqa")),
        "price": (m.get("price1mInputTokens"), m.get("price1mOutputTokens")),
    }


def fmt(r):
    def score(value):
        return "" if value is None else value

    ii = "" if r["ii"] is None else f'{r["ii"]}{"E" if r["ii_est"] else ""}'
    p = r["price"]
    price = "" if p[0] is None else f"${p[0]:g}/{p[1]:g}"
    dep = " (deprecated)" if r["deprecated"] else ""
    return (f'{r["name"][:52]:52} GS={score(r["gs"]):5} GS5={score(r.get("gs5")):5} II={ii:6} TB2.1={score(r["tb21"]):5} '
            f'TBH={score(r["tbh"]):5} GPQA={score(r["gpqa"]):5} {price}{dep}')


def nearest_paid(models, key, score):
    """Paid models ordered as Equivalent paid models for a score ("gs", "gs5" or "tb21")."""
    paid = [row(m) for m in models
            if not m.get("isOpenWeights") and m.get("modelCreatorName") in PAID_CREATORS]
    candidates = [p for p in paid if p[key] is not None]

    # Within the score's tolerance (3 points; 1 for GS5): prefer current over deprecated,
    # then closest. Beyond it: closest wins outright.
    def rank(p):
        d = round(abs(p[key] - score), 1)
        # Name breaks exact ties, so the choice doesn't depend on AA's list order.
        if d <= TOLERANCE[key]:
            return (0, bool(p["deprecated"]), d, p["name"])
        return (1, False, d, p["name"])

    return sorted(candidates, key=rank)


def nearest(models, name, n=3):
    target = [row(m) for m in models if m["name"].lower() == name.lower()]
    if not target:
        sys.exit(f"No exact AA name match for {name!r}. Use `show` to find the exact name.")
    t = target[0]
    print(fmt(t))
    for key, label in (("tb21", "Agentic coding: Terminal-Bench 2.1"),
                       ("gs", "General use: General score"),
                       ("gs5", "General use: GS5")):
        if t[key] is None:
            print(f"  {label}: no score for this model")
            continue
        print(f"  {label} = {t[key]}; nearest paid:")
        for p in nearest_paid(models, key, t[key])[:n]:
            print("    " + fmt(p))


def main():
    cmd = sys.argv[1] if len(sys.argv) > 1 else "fetch"
    if cmd == "fetch":
        models = fetch()
        print(f"{len(models)} models cached to {CACHE}")
    elif cmd == "show":
        models = load()
        for q in sys.argv[2:]:
            for m in models:
                if q.lower() in m["name"].lower():
                    print(fmt(row(m)))
    elif cmd == "nearest":
        models = load()
        for q in sys.argv[2:]:
            nearest(models, q)
    elif cmd == "freeze-gdp-v10":
        out = freeze_gdp_v10()
        print(f"{len(out['scores'])} GDP.pdf v1.0 scores pinned to {GDP_V10_FILE}; "
              f"{len(out['release_pages'])} release pages, missing: {out['missing_release_pages']}")
    elif cmd == "fingerprint":
        models = fetch()
        method = _get(METHODOLOGY)
        v = re.search(r"(?:Intelligence Index|Version)[^0-9v]{0,40}v?(\d+\.\d+(?:\.\d+)?)", method)
        open_top = sorted((row(m) for m in models if m.get("isOpenWeights") and m.get("intelligenceIndex")),
                          key=lambda r: -r["ii"])[:15]
        print(json.dumps({
            "aa_index_version": v.group(1) if v else "unknown",
            "aa_model_count": len(models),
            "aa_open_names": sorted(r["name"] for r in (row(m) for m in models if m.get("isOpenWeights"))),
            "aa_top_open": [r["name"] for r in open_top],
        }))
    else:
        sys.exit(__doc__)


if __name__ == "__main__":
    main()
