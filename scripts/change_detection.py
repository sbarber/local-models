"""Pure change-detection checks shared by the CLI and unit tests."""

import hashlib
import re

from aa import row, valid_score


INPUTS = {"fleet_sha256": "machines.yaml", "candidates_sha256": "candidates.json",
          "gdp_v10_sha256": "aa_gdp_pdf_v1_0.json"}


def content_hash(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def neutrino_changes(state, metadata):
    """Watch Fermion's release independently of Ollama ranking eligibility."""
    revision = metadata.get("sha")
    if not isinstance(revision, str) or not re.fullmatch("[0-9a-f]{40}", revision):
        raise ValueError("Missing or invalid Neutrino-2 revision")
    if revision == state.get("neutrino_2_revision"):
        return []
    return [f"Fermion Research Neutrino-2 updated ({revision[:12]}): review the unranked watch section"]


def score_changes(models, candidates):
    live = {m["name"]: row(m) for m in models}
    if not live or len(live) != len(models):
        raise ValueError("Empty or ambiguous AA leaderboard")
    reasons = []
    for candidate in candidates:
        name = candidate.get("aa_name")
        if not name:
            # Surface plausible new variants for manual mapping, never assign scores by fuzzy match.
            family, _, size = candidate["name"].partition(":")
            family = family.removesuffix("-preview")
            def compact(value):
                return re.sub("[^a-z0-9]", "", value.lower())
            for label, scores in live.items():
                if (compact(family) in compact(label) and compact(size) in compact(label)
                        and any(scores[k] is not None for k in ("gs", "gs5", "tb21"))):
                    reasons.append(f"Review possible AA match for {candidate['name']}: {label}")
            continue
        if name not in live:
            reasons.append(f"AA no longer lists {name}")
            continue
        actual = live[name]
        for field, key in (("gs", "gs"), ("gs5", "gs5"), ("tb21", "tb")):
            if key == "tb" and (candidate["score_source"] == "vendor" or candidate.get("tb_source")):
                if actual[field] is not None:
                    reasons.append(f"AA {name} now has independent TB 2.1: {actual[field]} (published {candidate[key]})")
                continue
            if actual[field] != candidate.get(key):
                reasons.append(f"AA {name} {key}: {candidate[key]} -> {actual[field]}")
    return reasons


def gdp_v11_coverage(models, candidates):
    """How many candidates with a GS5 (on pinned GDP.pdf v1.0) AA has scored on GDP.pdf v1.1.

    GS5 moves to Index v5.1's GDP.pdf v1.1 once it covers most of them (the user's call,
    2026-12-18)."""
    live = {m["name"]: m for m in models}
    names = {c["aa_name"] for c in candidates if c.get("aa_name") and c.get("gs5") is not None}
    covered = sorted(n for n in names if valid_score(live.get(n, {}).get("gdpPdfAllPass")))
    return covered, len(names)


def updated_models(library, refreshed):
    """Models updated after `refreshed`: a date (YYYY-MM-DD, whole day counted as seen)
    or a UTC time (YYYY-MM-DD HH:MM), so same-day updates after a Refresh are caught."""
    from datetime import datetime

    if len(refreshed) > 10:
        since, key = datetime.strptime(refreshed.replace(" UTC", ""), "%Y-%m-%d %H:%M"), lambda u: u
    else:
        since, key = datetime.strptime(refreshed, "%Y-%m-%d").date(), lambda u: u.date()
    changed = []
    for model in library:
        if not model.get("updated"):
            raise ValueError(f"Missing Ollama update timestamp: {model['name']}")
        updated = datetime.strptime(model["updated"].replace(" UTC", ""), "%b %d, %Y %I:%M %p")
        # A cloud badge doesn't imply cloud-only (e.g. Gemma has local tags).
        if key(updated) > since:
            changed.append(model["name"])
    return changed


def summary(reasons, skipped):
    code = 10 if reasons else 1 if skipped else 0
    return code, {"status": {0: "no_changes", 1: "check_incomplete", 10: "refresh_recommended"}[code],
                  "complete": not skipped, "changes": reasons, "failed_sources": skipped}
