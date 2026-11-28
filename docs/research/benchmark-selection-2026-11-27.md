# Benchmark selection after AA Index v5.0.2

**2026-11-27.** Research only. No models were downloaded or run, and no repo file other than this one was changed. Data: the AA cache fetched today (`.cache/aa_models.json`, 768 rows) merged with today's live leaderboard payload (292 current rows with nested `scores`) and the release dates from AA's releases page [2][3][4]; `candidates.json` (working tree, 62 candidates, 54 mapped to AA); the `[picks]` block of `report.md` (23 General models, 15 Coding models); LMArena `text_style_control` published 2026-11-22 [9]. "Paid" follows `scripts/aa.py` (`PAID_CREATORS`: OpenAI, Anthropic, Google, SpaceXAI, xAI; not open weights), which gives **67 current paid rows** (64 without SpaceXAI's 3, the count used in the brief). Counts and statistics computed from these files are marked (derived) where they first appear in each section.

## Decision summary

**Why now.** AA no longer runs the legacy evals on new models. Of the 24 models with an Intelligence Index released between 2026-11-10 and today, **0 have HLE, AA-LCR, Terminal-Bench 2.1, IFBench or GPQA, and 24/24 have HLE-Diamond, Omniscience v1.1, GDP.pdf, FrontierCode-AA 2.0 and TB4.1** (derived) [2][3]. The last HLE/AA-LCR rows are for models released on 2026-11-09, and the last AA TB2.1 row is for one released on 2026-11-05. So GS and AA TB2.1 can't rank any future model. The v5 replacements, however, cover only half the pool and sit near their floor for local-size models.

### General use: keep GS, and switch a tier to GS5 once it has enough scored models

- **Score.** Each tier's General table uses one of two scores:
  - **GS** = `hle` 10 + `lcr` 5, unchanged (`GS_WEIGHTS`). Both inputs are required.
  - **GS5** = `hleDiamond` 10 + `gdpPdfAllPass` 5. These are AA's own v5.0.2 Index weights for the two evals [1], in the same 2:1 ratio of reasoning/knowledge to long-document work as GS. Both inputs are required. A model with `hleDiamond` ≤ 0.060 has no GS5 (the floor; see Discrimination).
- **Rule for each tier, checked every Refresh.** A tier's General table switches to GS5 when **at least 5 models that pass its General filter have a GS5**. Otherwise it stays on GS. Never mix the two scales in one table. A model without the tier's score is not ranked in that tier.
- **Tie tolerance.** The Ranking rule 4 swap tolerance becomes **1 point for GS5 tables** and stays at 3 for GS. GS5's spread among candidates is about a third of GS's: 2.0-16.1 vs 3.7-51.9 (derived).
- **Equivalent paid model.** Match on the score the tier uses. GS5 covers **61/67** current paid rows; GS covers 42/67 (derived). For GS5, the "prefer current within N points" window becomes 1 point.
- **Today's effect (simulated).**
  - **3 of 11 tiers switch:** Mac 48-96 GB, Mac 128 GB and Pro Max 16 Plus 24 GB GPU.
  - **2 winners change**, both to Inkling 2 Mini. **46/55 pick rows are unchanged.**
  - Small tiers keep GS. They have to: no v5 eval separates models below ~14B (derived).
- **Changes needed.**
  - `scripts/aa.py`: add `"gdp-pdf": "gdpPdfAllPass"` to `SCORE_SLUGS`, since the flat cache lacks GDP.pdf for current models. Add `GS5_WEIGHTS` and the floor, a `gs5` field in `row()`, and a GS5 mode for `nearest`.
  - `candidates.json`: record `gs5` for each candidate.
  - `scripts/ranking.py`: per-tier score choice and per-score tolerance, plus a test.
  - GLOSSARY "General score": define GS and GS5 and the tier rule.
  - SKILL step 6: say that AA stopped running HLE/AA-LCR on new models, and replace the "ask the user when HLE-Diamond covers most candidates" sentence with the tier rule.
  - Report tables: label the score column GS or GS5 for each tier.
- **Unchanged.** LMArena stays beside the score, not in it. The Omniscience penalty is not used: 15 of 19 candidates score below the 33.3 that a model refusing every question would get (derived).
- **Simpler fallback if you want one scale in the whole report.** Keep GS everywhere. The cost: Inkling 2 Mini, and every model released from now on, is unranked for General, and the General picks can never change (see Transition).

### Agentic coding: keep AA Terminal-Bench 2.1 and the vendor Terminus 2 fallback

- **Score.** `terminalBench21` (AA, Terminus 2), with the floor of 20. Vendor TB2.1 scores still count only with `tb_harness: terminus-2`, flagged `(vendor)`. No change to fields or code.
- **Why not switch.**
  - On AA TB4.1, FrontierCode-AA 2.0 and the AA coding index, **only 1 candidate reaches 20** (Qwen3.8-Flash-Next). Switching would leave 8 of the 9 coding tiers that have picks today with none.
  - TB4.1 and TB2.1 are uncorrelated across candidates (Spearman −0.06, n=29). Qwen3.6 27B scores 60.7 on TB2.1 and 0 on TB4.1 (derived).
- **Going forward.** AA adds no new TB2.1 rows, so a new model can be ranked for coding only through a vendor Terminus 2 TB2.1 score. Vendors still publish TB2.1, but not always with Terminus 2: Inkling 2 Mini's 71.6 was run in pi [5], so it doesn't count.
- **Equivalent paid model.** Only **3 current paid rows** have TB2.1, and 13 of the 15 coding picks already match a deprecated paid model (derived). Keep `nearest` as it is, but print AA's deprecated status in the Equivalent paid cell, because a deprecated model may no longer be offered. None of the newest paid models (GPT-6.2, Gemini 4, Claude Fable 5.2) can ever be a coding equivalent.
- **Runbook fix (required).** SKILL step 6 says the coding column is "the AA Terminal-Bench column with the best coverage of both candidates and paid models". Read literally, that now selects TB4.1 (34 candidates, 61 current paid), not TB2.1 (37, 3). Replace it with "`terminalBench21`, fixed; TB4.1 is not used because 28 of 34 candidates score 0".
- **When to re-check.** When at least 5 candidates score ≥ 20 on AA TB4.1 or FrontierCode-AA 2.0 (today 1), or when no new vendor card reports a Terminus 2 TB2.1 score.

## Methodology facts (primary sources)

- **Index v5.0.2** (November 2026) has 9 evals. General is AA-Omniscience v1.1 (15%) plus HLE-Diamond (10%). Knowledge Work includes GDP.pdf (5%). Coding is FrontierCode-AA 2.0 (15%) plus TB4.1 (10%). v5.0.2 replaced TB4.0 with TB4.1 (same 66 tasks, updated verifiers; earlier TB4.0 runs were rescored rather than re-run) and regraded FrontierCode-AA 2.0 [1].
- **Legacy status** [1]:
  - HLE and AA-LCR were "removed from the Intelligence Index in v5.0".
  - TB2.1 was "superseded by Terminal-Bench 4.0 in v4.3" (September 2026).
  - For IFBench, GPQA Diamond and τ³-Banking AA says it continues to run them on new releases. It makes **no such statement for HLE, AA-LCR or TB2.1**.
  - The data does not bear out the IFBench and GPQA statement: 0 of the 67 Index models released since 2026-10-01 have IFBench, and 1 has GPQA. IFBench was effectively absent from August on (derived).
- **HLE-Diamond** has 1,000 questions, of which 272 are image questions. Models without image input are graded on all 1,000 questions, with the text only. Each question is run once. AA: "scores on the two are not directly comparable" with HLE [1][11].
- **GDP.pdf** has 100 tasks × 5 repeats (500 attempts). The headline score is All-pass (every rubric criterion must pass). Image-capable models also receive page images [1][12].
- **Omniscience v1.1** is "not directly comparable with v1". The Index uses accuracy (10%) and 1 − hallucination rate (5%) [1]. The project's penalty score (+1 correct / 0 abstain / −0.5 wrong, rescaled) gives a model that abstains on everything **33.3** [10] (derived).
- **TB2.1**: 89 tasks, Terminus 2, E2B sandbox, 3 repeats. **TB4.1**: 66 tasks, mini-swe-agent, 500 steps, no context compaction [1].

### Which evals new AA rows carry, by release date (derived)

| Released | AA rows | with Index | HLE | AA-LCR | TB2.1 | TB4.1 | HLE-D | Omni v1.1 | GDP.pdf | FC 2.0 | IFBench | GPQA |
|:---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 2026-08 | 39 | 18 | 39 | 39 | 36 | 32 | 25 | 23 | 33 | 18 | 0 | 36 |
| 2026-09 | 65 | 51 | 63 | 63 | 24 | 63 | 59 | 53 | 64 | 51 | 0 | 23 |
| 2026-10 | 36 | 33 | 24 | 24 | 1 | 35 | 33 | 33 | 35 | 33 | 1 | 1 |
| 2026-11-01..09 | 10 | 10 | 7 | 7 | 1 | 10 | 10 | 10 | 10 | 10 | 0 | 0 |
| 2026-11-10..27 | 26 | 24 | **0** | **0** | **0** | 24 | 24 | 24 | 24 | 24 | 0 | 0 |

Examples since 2026-11-10 with v5 evals only: Inkling 2 Mini, ERNIE 5.5 Flash Preview, Ling-3.2-air (open weights); GPT-6.2 Astra/Sol, Gemini 4 Hydrogen/Neon, Qwen4 Max (paid). Tencent Hy4 (2026-11-03) also has only the v5 evals [2][3].

AA doesn't backfill older models. 14 non-deprecated candidates still lack HLE-Diamond 7 weeks into v5. Among them are qwen3.5:4b, gemma4:12b, granite4:1b-h, minicpm-v4.6 and nemotron-3.5-bolt:74b (derived). Whether AA will ever add v5 evals to existing or deprecated rows is (unverified).

## Coverage and spread

Format: scored count; min / median / max (0-100). Candidates: 54 AA-mapped. Picks: the 23 General models and the 10 AA-mapped Coding models in `[picks]`. New: the 24 Index models released 2026-11-10..27. All figures (derived) [2][4].

### General use

| Score | Candidates | ≤ 5 | General picks (/23) | Current paid (/67) | New (/24) |
|:---|:---|---:|---:|:---|---:|
| HLE | 51; 1.1 / 10.1 / 38.0 | 15 | 23 | 42; 8.6 / 42.9 / 74.3 | 0 |
| AA-LCR | 51; 0 / 41.7 / 83.3 | 2 | 23 | 42; 39.7 / 80.0 / 84.7 | 0 |
| **GS** (HLE 10 + LCR 5) | 51; 3.7 / 21.1 / 51.9 | 3 | **23** | **42**; 18.9 / 55.4 / 77.3 | **0** |
| HLE-Diamond | 28; 2.8 / 4.7 / 16.3 | 18 | 12 | 61; 6.3 / 47.3 / 80.2 | 24 |
| GDP.pdf All-pass | 34; 0 / 2.5 / 16.8 | 25 | 16 | 61; 5.8 / 25.6 / 33.4 | 24 |
| **GS5** (HLE-D 10 + GDP 5) | 28; 2.0 / 3.9 / 16.1 | 19 | **12** | **61** | **24** |
| GS5 above the HLE-D floor (> 6.0) | 9 | n/a | 6 | 61 | 24 |
| Omniscience penalty | 19; 10.9 / 29.7 / 39.4 | 0 | 9 | 59; 34.8 / 63.4 / 82.0 | 24 |
| HLE-D 10 + Omni penalty 15 | 18; 8.4 / 19.3 / 28.8 | 0 | 8 | 59 | 24 |
| IFBench | 42; 17.6 / 56.6 / 80.4 | 0 | 17 | 3 | 0 |
| GPQA Diamond | 49; 11.1 / 68.8 / 92.3 | 0 | 21 | 5 | 0 |
| MLCR-AA | 15; 0 / 3.9 / 20.6 | 10 | 8 | 51 | 19 |
| AA Intelligence Index v5 | 15; 1.7 / 4.8 / 28.5 | 8 | 6 | 59 | 24 |
| LMArena text, style control (/62) | 20; 1289 / 1368.5 / 1452 (CI half-width 4-15) | n/a | 9 | 133 proprietary rows [9] | appears within days (Inkling 2 Mini: released 11-20, rated by 11-22) |

General picks without HLE-Diamond (11): qwen3.5:2b, qwen3.5:4b, qwen3.5:27b, qwen3.5:35b-a3b, qwen3.6:27b, gemma4:12b, nemotron-3.5-bolt:74b, granite4:1b-h, qwen3:4b-thinking-2507, qwen3:30b-a3b-thinking-2507, minicpm-v4.6. LMArena rates 2 of the 25 candidates with ≤ 9B total parameters (derived).

### Agentic coding

| Score | Candidates (/62) | Zeros | ≥ 20 | Coding picks (/15) | Current paid (/67) | New (/24) |
|:---|:---|---:|---:|---:|:---|---:|
| **TB2.1, AA** | 37; 0 / 25.8 / 86.1 | 3 | 21 | 9 | **3**; 34.8 / 53.6 / 73.8 (79 incl. deprecated) | **0** |
| TB2.1, AA + vendor Terminus 2 | 44 | 3 | 28 | **15** | 3 | vendor cards only |
| TB4.1 (AA) | 34; 0 / 0 / 24.2 | **28** | 1 | 9 (1 ≥ 20) | 61; 0 / 51.0 / 66.2 | 24 |
| TB4.0 (AA, superseded) | 34; 0 / 0 / 25.3 | 27 | 1 | 9 | 61 | 24 |
| FrontierCode-AA 2.0 | 16; 0 / 0 / 27.1 | 9 | 1 | 6 | 59; 1.6 / 34.5 / 49.1 | 24 |
| AA coding category, FC 15 + TB4.1 10 | 16; 0 / 0.1 / 26.0 | 8 | 1 | 6 | 59 | 24 |
| Terminal-Bench-Science 0.1 | 19; 0 / 0 / 7.1 | 16 | 0 | 6 | 59 | 24 |
| AutomationBench-AA | 29; 0.2 / 1.5 / 55.9 | 0 | n/a | 8 | 61 | 24 |
| τ³-Banking | 28; 3.7 / 9.1 / 47.4 | 0 | n/a | 8 | 3 | 0 |

Nonzero TB4.1 among candidates: Qwen3.8-Flash-Next 24.2, Qwen3.8 27B 5.6, Inkling 2 Mini 5.6, and 0.5 each for Qwen3.5 9B, Muse Glimmer and Nemotron 3.5 Lightning. Nonzero FrontierCode-AA 2.0: Flash-Next 27.1, Inkling 2 Mini 15.1, Qwen3.8 27B 11.3, Nemotron 3.5 Super VL 6.1, Mistral Medium 3.5 1.8, Muse Glimmer 1.3, North Mini Code 0.2 (derived) [2].

## Discrimination and validity (derived unless cited)

- **HLE-Diamond has a floor around 5-6.**
  - Every candidate ≤ 14B scores 2.8-5.1. Ministral 3 3B (5.1) beats Qwen3.5 9B (4.8) and gpt-oss-120b (3.8), and the non-candidate K2 Horizon 0.9B scores 6.0.
  - Ranking small models on it orders noise. With HLE-D alone, LFM3 1.7B tops the Mac 8 GB, M1 8 GB, M1 16 GB and Latitude tiers.
  - Above the floor, HLE-D's ordering matches GS's: Spearman 0.77 with GS on 25 candidates, and **0.90 for GS5**.
  - Sampling error is about ±0.9 points at a score of 10% (1,000 questions, one run; binomial SE).
- **GDP.pdf All-pass is near its floor too.** 25 of 34 candidates score ≤ 5. It adds spread only among the strongest candidates, Flash-Next 15.6 and Inkling 2 Mini 16.8 [5].
- **The Omniscience penalty fails for local models.**
  - 15 of 19 candidates score below 33.3, the score of a model that refuses everything.
  - LFM3 1.7B (35.1) outranks Gemma 4 31B (23.8) and Qwen3.8 27B (27.3).
  - Spearman with GS is 0.34 (n=16).
  - It measures abstention as much as knowledge, which makes it the wrong tool for ranking chat quality at this scale. AA's accuracy + non-hallucination split stays excluded, as the user decided.
- **Image questions bias HLE-D and GDP.pdf.** Image-capable models get the images in both [1]. That favours multimodal candidates (unverified magnitude at local-scale scores).
- **LMArena** is the most valid signal for chat and writing preference. It tracks GS (Spearman 0.76, n=19) and rates new models within days. But it rates almost no small models, and its 95% CIs of up to ±15 (Inkling 2 Mini) span several ranks.
- **TB4.x is mostly zeros below the frontier.**
  - 28 of 34 candidates score 0 on TB4.1, including Qwen3.6 27B (TB2.1 60.7) and Gemma 4 31B (TB2.1 43.4).
  - Whether that is task difficulty or mini-swe-agent format failures is (unverified).
  - TB4.1 has no ordering relationship with TB2.1 among candidates (Spearman −0.06, n=29).
- **Crosswalks are too inaccurate.**
  - Predicting GS from HLE-D + GDP.pdf, fitted on 74 open-weight models and tested leave-one-out on 25 candidates: **mean absolute error 6.9, max 16.0**. It pushes small models up to about 24-27.
  - Predicting TB2.1 from TB4.1: R² 0.40, residual SD 22.5.
  - Both errors are far above the 3-point tie tolerance, so estimating a legacy score from v5 evals was rejected.

## Transition options against today's data

Simulated by running `ranking.rank` on deep copies of `candidates.json` with the score replaced; fit, speed, Mac tag choice and filters are unchanged. Baseline: 11 tiers, 55 General rows; 9 Coding tiers with picks, 35 rows. Model identity is compared, not tags (derived).

| Option (General) | Rankable candidates (/62) | General picks rankable (/23) | Current paid usable | Winner changes (/11) | Pick rows kept (/55) | What goes wrong |
|:---|---:|---:|---:|---:|---:|:---|
| Baseline / (a0) keep GS everywhere | 51 | 23 | 42 | 0 | 55 | Inkling 2 Mini and every new model unranked; deadlock (below) |
| (a) GS, else raw GS5 for models without GS (mixed scales) | 54 | 23 | 42 / 61 | 0 | 55 | Inkling 2 Mini's 15.7 lands below every GS pick: new models are buried, not ranked |
| (b1) switch wholesale to HLE-Diamond | 28 | 12 | 61 | 10 | 14 | LFM3 1.7B #1 in 4 small tiers |
| (b2) switch wholesale to GS5, tolerance 1 | 28 | 12 | 61 | 9 | 22 | small tiers ranked on floor noise |
| (b3) HLE-D 10 + Omni penalty 15 | 18 | 8 | 59 | 10 | 13 | rewards abstaining small models |
| (c) HLE 10 + LCR 5 + HLE-D 10 + Omni 15, missing inputs dropped, weights renormalised | 54 | 23 | 63 | 5 | 33 | score depends on which inputs exist; LFM3 1.7B (22.6) beats Qwen3 4B Thinking (16.6) |
| (d) LMArena rating | 20 | 9 | 133 (LMArena's own rows) | 10 | 17 | 4 small tiers get 1 pick each; 36 rows total |
| **(e) per tier: GS5 when ≥ 5 eligible models have GS5 above the HLE-D floor, else GS** | 51 (GS tiers) / 9 (GS5 tiers) | 23 in GS tiers | 42 / 61 | **2** | **46** | two scales in one report; small tiers still frozen |

- **Why mixing scales is unacceptable.** GS and GS5 differ by a factor of about 3 for the same model: Flash-Next has GS 51.9 and GS5 16.1. And no conversion is accurate (see Crosswalks above). So any table that mixes them orders models by which benchmark era AA ran on them, not by quality.
- **Why (e) is acceptable.** Each table uses one scale and its paid equivalent is matched on that scale.
- **The deadlock in (a0).** The 11 picks without HLE-D are mostly deprecated or not backfilled on AA. The runbook keeps previous picks as candidates, and no new model can get a GS. So under GS-only the General picks can never change, and a "switch when GS5 covers the picks" trigger would never fire.
- **Sensitivity of (e).**
  - Lowering the switch threshold from 5 to 4 also switches Mac 32-36 GB.
  - A floor of 5.0 instead of 6.0 lets Ministral 3 3B (5.1) count.
  - Both thresholds are project choices (derived), not sourced constants.

**Option (e) picks for the 3 tiers that switch** (GS5 value; the rest unchanged, derived):

| Tier | Current picks (GS) | Picks under option (e) (GS5) |
|:---|:---|:---|
| Mac 48-96 GB | qwen3.5:27b 41.8, qwen3.6:27b 41.2, muse-glimmer:30b 42.4, qwen3.5:35b-a3b 38.0, qwen3.6:35b-a3b 38.7 | **inkling-2-mini 15.7**, muse-glimmer:30b 9.4, qwen3.8:27b 8.7, qwen3.6:35b-a3b 6.8, gemma4:31b 6.8 |
| Mac 128 GB | qwen3.8-flash-next 51.9, qwen3.5:122b-a10b 42.3, nemotron-3.5-super 43.5, qwen3.5:27b 41.8, qwen3.6:27b 41.2 | qwen3.8-flash-next 16.1, **inkling-2-mini 15.7**, nemotron-3.5-super 8.5, muse-glimmer:30b 9.4, qwen3.8:27b 8.7 |
| Pro Max 16 Plus, 24 GB GPU | qwen3.5:27b 41.8, qwen3.6:27b 41.2, muse-glimmer:30b 42.4, qwen3.5:35b-a3b 38.0, qwen3.6:35b-a3b 38.7 | **inkling-2-mini 15.7**, muse-glimmer:30b 9.4, qwen3.8:27b 8.7, qwen3.6:35b-a3b 6.8, gemma4:31b 6.8 |

Tiers that stay on GS and their number of eligible models with GS5 above the floor: Mac 32-36 GB 4, Pro Max 8-16 GB GPU 3, Windows 32 GB 2, and 0 in the 5 small tiers (derived).

Paid equivalents under GS5 are all current paid models: Inkling 2 Mini and Flash-Next → Claude Haiku 5.5 (Medium) 16.3; Muse Glimmer → GPT-6 Luna (Low) 9.8. On GS, Flash-Next's equivalent is Claude Sonnet 5.5 (Medium). So the equivalent depends on the scale: a GS5 tier's equivalent is not comparable with a GS tier's. On GS today, 14 of the 23 General picks match a current paid model and 9 a deprecated one; 2 gaps exceed 3 points (granite4:1b-h and minicpm-v4.6 → GPT-4.1 nano, 3.6) (derived).

**Coding options** (derived):

| Option | Rankable candidates (≥ 20) | Tiers with any pick (/11) | Winner changes (/9) | Pick rows kept (/35) |
|:---|---:|---:|---:|---:|
| **Baseline: TB2.1 AA + vendor Terminus 2** | 28 | 9 | 0 | 35 |
| TB2.1 AA only (no vendor) | 21 | 9 | 5 | 17 |
| TB4.1 / FrontierCode-AA 2.0 / FC 15 + TB4.1 10 | 1 | 1 (Mac 128 GB: Flash-Next only) | 8 | 1 |

Under AA-only TB2.1, the first picks become Qwen3.5 9B (Mac 16-24 GB), Qwen3.8 27B (Mac 32-36, Mac 48-96, Pro Max 24 GB) and Qwen3.6 35B-A3B (Pro Max 8-16 GB). This matches the 11-19 sensitivity review [13]. Paid equivalents on TB2.1: 13 of 15 coding picks match a deprecated paid row; only flint (Gemini 3.5 Flash-Lite) and north-mini-code (GPT-5.5 Instant) match current ones.

## Non-AA sources checked

| Source | Status on 2026-11-27 | Verdict |
|:---|:---|:---|
| LMArena text, style control [9] | Published 2026-11-22. 20 candidates, 133 proprietary OpenAI/Google/Anthropic/xAI rows | Keep beside the score. Not a ranking score: 2 of 25 small candidates rated, and 10 of 11 winners would change |
| Terminal-Bench 4.1 official board [7] | 54 rows, released through 2026-11-17. Mostly vendor harnesses (Claude Code, Codex, Antigravity CLI, Copilot). Only candidate: Nemotron 3.5 Super VL 0.3% (mini-swe-agent) | Submitter-run, mixed harnesses, no local coverage. Reject |
| AA Coding Agent Index v2.1 [6] | FC-AA 2.0 + TB4.1 + SWE-Atlas-QnA-AA, equal weights. Agent × model variants ("65 models"), frontier-focused | Measures harness and model pairs; candidate coverage (unverified, client-rendered). Reject |
| SWE-rebench [8] | Still shows the 2026-05-15..2026-07-01 window. Candidate rows: Qwen3.5/3.6 27B and 35B-A3B, Gemma 4 31B, gpt-oss, Devstral | Stale, no models newer than mid-2026. Reject |
| SWE-bench Verified / Pro, DeepSWE | New results come from vendor cards (e.g. Inkling 2 Mini: SWE-bench Verified bash-only 79.2, SWE-bench Pro v2 Hard 77.9, DeepSWE 48.2, mini-swe-agent) [5]. Official boards per the 11-19 review [13] | Vendor-run. Reject as a primary score |
| BFCL v4 | Last updated 2026-04-12 per the 11-19 review [13]; not re-checked today | Stale. Reject |
| Vendor model cards [5] | Inkling 2 Mini reports v5 evals (HLE-D 15.2, Omniscience −8.6, GDP.pdf 16.8, FC 2.0 15.1, TB4.0 5.6) and TB2.1 in pi, **no HLE or AA-LCR**. Its comparator TB2.1 values for Gemma 4 31B (43.4) and Muse Glimmer (51.7) equal AA's, so they may be copied from AA rather than rerun in pi (unverified) | A vendor fallback for GS would find no inputs on new cards. Keep the Terminus 2-only vendor rule for TB2.1 |

## Alternatives rejected

- **Switch General wholesale to HLE-Diamond, GS5 or HLE-D + Omniscience (b).** It drops 11 of 23 picks and ranks small tiers on floor noise (9-10 winner changes).
- **Combined score that renormalises over missing inputs (c).** Availability drives the rank. AA-era bias replaces quality.
- **Keep legacy scores and use new ones for new models (a).** The scales differ about 3× and crosswalk error is about 7 points (MAE), so new models are either buried or placed by noise.
- **LMArena as the General score (d).** Best validity for chat, but it rates almost no small models (4 small tiers would get 1 pick each) and its CIs are wide. It does stay in the report.
- **Omniscience penalty in any General score.** It rewards abstention at local scale (15/19 below the refuse-all score).
- **IFBench and GPQA.** Not on any Index model released since 2026-10 despite AA's stated policy [1]. Only 3-5 current paid rows. GPQA is saturated (median 68.8).
- **TB4.1, FrontierCode-AA 2.0, AA coding category, Coding Agent Index.** 1 candidate reaches 20, and the ordering is unrelated to TB2.1.
- **Relaxing the vendor harness rule** to admit pi or OpenCode scores. Liquid's OpenCode runs were 11-12 points below AA's on the same models [13]. Not reopened.

## Risks

- **GS5 is compressed.** The 1-point tolerance and the 6.0 HLE-D floor are derived choices. One-run HLE-D has an SE of about 0.9 points, so adjacent GS5 ranks are often within noise.
- **Two scales in one report.** Readers may compare GS and GS5 numbers across tiers; label each table. A tier can flip back to GS if a GS5 model drops out (a filter or a bug flag); say so in the Diff.
- **Image-input advantage** in HLE-D and GDP.pdf favours multimodal models such as Inkling 2 Mini and Gemma 4 (unverified magnitude).
- **Validity conflict for Inkling 2 Mini.** GS5 15.7 (≈ Flash-Next), but LMArena 1367 ± 15, below Qwen3.5 27B (1409) and Gemma 4 26B (1438). Show both.
- **Small tiers stay frozen.** No independent eval discriminates new ≤ 9B models. New small models can't be ranked for General until AA adds such an eval or the project accepts vendor scores for GS (not recommended).
- **Coding depends on vendors.** New coding entrants need a vendor Terminus 2 TB2.1 score. The ±8-point vendor discrepancy noted on 11-19 still applies [13]. If vendors move to TB4.x or other harnesses, the coding pool freezes like the General pool did.
- **AA may change course.** It may backfill v5 evals, rescore, or deprecate more rows. Its stated policy on IFBench/GPQA already differs from its data. Re-run this check at each Index version change.

## Reproduction

Scratch scripts in `/tmp/opencode/bench-research/` (throwaway):

- `fetch_live.py` and `fetch_rel.py`: today's leaderboard RSC payload and releases list, through `scripts/aa.py` `_rsc`.
- `build.py`: merges current rows (nested `scores`, mapped to the flat field names) with deprecated rows from the cache, joining release dates by `release.slug`. 768 rows; HLE values agree with the cache for every current row.
- `coverage.py`, `more.py`, `table.py`: the coverage tables.
- `recency2.py`: the release-date table.
- `xwalk.py` and `xw2.py`: the crosswalk fits.
- `sim.py`, `sim2.py`, `sim3.py`: rankings with `ranking.rank` on deep copies.
  - A 1-point tolerance is emulated by multiplying GS5 by 3.
  - Coding variants replace `tb` and clear `tag_tb`.
- `equiv.py`: paid equivalents, using the `nearest_paid` ordering (within the window, prefer current, then closest).

## References

1. Artificial Analysis, Intelligence Benchmarking methodology, v5.0.2: eval list, weights, legacy status, HLE-Diamond, GDP.pdf, Omniscience v1.1, TB2.1/4.0/4.1 implementation, version history. Read 2026-11-27. https://artificialanalysis.ai/methodology/intelligence-benchmarking
2. Artificial Analysis leaderboard payload (`initialModels`, 292 current rows, nested `scores`), fetched 2026-11-27: https://artificialanalysis.ai/leaderboards/models
3. Artificial Analysis releases page (540 releases with `releaseDate`), fetched 2026-11-27: https://artificialanalysis.ai/models/releases
4. Artificial Analysis deprecated model pages, as cached by `scripts/aa.py fetch` on 2026-11-27 (`.cache/aa_models.json`, 476 deprecated rows), e.g. https://artificialanalysis.ai/models/qwen3-6-27b
5. Thinking Machines, Inkling 2 Mini model card (release 2026-11-20; evaluation table incl. HLE-Diamond, AA-Omniscience v1.1, GDP.pdf, FrontierCode v2.0, Terminal-Bench v4.0 and v2.1 "in pi v0.83.0"): https://huggingface.co/thinkingmachines/Inkling-2-Mini
6. Artificial Analysis, Coding Agent benchmarks (Coding Agent Index v2.1): https://artificialanalysis.ai/agents/coding
7. Terminal-Bench 4.1 leaderboard, read 2026-11-27: https://www.tbench.ai/
8. SWE-rebench leaderboard (window 15/05/2026-01/07/2026), read 2026-11-27: https://swe-rebench.com/
9. LMArena leaderboard dataset, config `text_style_control`, split `latest`, category `overall`, published 2026-11-22: https://huggingface.co/datasets/lmarena-ai/leaderboard-dataset
10. AA-Omniscience paper (metric definitions; −0.5 penalty alternative): https://arxiv.org/abs/2511.13029
11. HLE-Diamond dataset: https://huggingface.co/datasets/cais/hle-diamond
12. GDP.pdf paper: https://arxiv.org/abs/2607.11192
13. Project notes: [Benchmark review 2026-11-19](benchmark-review-2026-11-19.md), [Ranking review 2026-11-19](ranking-review-2026-11-19.md), [Benchmarks 2026-11-04](benchmarks.md) (SWE-bench, BFCL, vendor calibration, AA-only sensitivity).
