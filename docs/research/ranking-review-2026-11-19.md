# Ranking review and sensitivity analysis

**2026-11-19.** Review of the published snapshot at commit `579ac23cadde6aa12f5db50350696e63936f8ac3`. Research only: no models pulled or run; no ranking rules, candidate data, or published report changed. See [benchmark review](benchmark-review-2026-11-19.md) for current benchmark coverage and primary-source methodology.

## Conclusions

1. **The published rankings reproduce the documented rules.** All 32 offline tests, report validation, and live fact checks passed. This verifies calculations and source agreement, not actual deployment speed or task success. [1][2]
2. **Several winners are conditional, not robust recommendations.** A uniform 25% reduction in estimated speed changes seven tier/use-case winners; removing vendor coding scores changes five. These are hypothetical sensitivity scenarios, not measured error bars. [1][2]
3. **Mac 128 GB's Qwen3.8-Flash-Next is comparatively robust on quality and speed in these scenarios.** It remains first for both use cases when speed estimates change by ±25%, and first for coding without vendor scores. Its memory fit is less robust to additional reservations. This does not validate its quantized deployment or special embedding-memory behavior. [1][2][7]
4. **Ornith's leading coding ranks depend on vendor evidence.** Show the best AA-scored alternative alongside vendor-first results as a possible reporting improvement, rather than imply that a small cross-source score difference establishes superiority. No ranking-policy change is made here. [1][2][3]
5. **General score is a task proxy, not a comprehensive chat/writing rank.** Retain the separate LMArena signal; do not imply that GS measures preference or factual reliability. Its LCR component was evaluated with much longer inputs than many advised deployment contexts. [3][4]

## Baseline and methods

Inputs: **61 candidates, 11 Hardware tiers, 22 tier × use-case cells, 90 displayed pick rows**. Coding contributes 35 rows, 18 marked vendor. Four cells' first pick is below an estimated 15 tok/s on the slowest Machine, while meeting the documented filter on at least one Machine. Across all picks, 23/90 have a slow-end estimate below 15. These are derived counts, not benchmark measurements. [1][2]

Computed `ranking.rank(fleet, candidates, tier, use)` for each cell. Compared **model identity**, not tag spelling: a GGUF/MLX substitution alone is not a model-ranking change. A winner change includes a cell becoming empty or acquiring its first pick. A membership change means a different set of models, not just reordered models. [1]

Sensitivity scenarios, one assumption at a time:

- **Speed ±25%:** multiply the existing speed function by 0.75 or 1.25. The 15 tok/s filter, fit rules, tag preference, three-point swaps and fast fallback remain active. The factors are illustrative, not sourced confidence bounds.
- **Extra 4/8 GB memory:** subtract this amount from `context_budget` for every Machine and memory configuration. This deliberately conservative stress case models extra memory reservations within the model budget. It is not a claim that each engine necessarily uses that extra amount, nor that normal apps exceed the existing OS reserve.
- **AA-only coding:** remove model-level vendor TB values and all tag-specific vendor values; keep AA TB2.1 and all other rules unchanged.
- **Vendor −8:** subtract eight points from every vendor model/tag TB value. This is a uniform stress case, **not a recommended calibration**: observed vendor-versus-AA comparator differences have opposite signs, and eight points is not a statistical interval. [3]

| Hypothetical assumption | Changed cells (/22) | Changed winners (/22) | Changed model sets (/22) |
|---|---:|---:|---:|
| Speed 25% lower | 9 | 7 | 9 |
| Speed 25% higher | 7 | 5 | 7 |
| Reserve 4 GB extra | 11 | 6 | 11 |
| Reserve 8 GB extra | 18 | 14 | 18 |
| AA-only coding | 6 | 5 | 6 |
| Vendor coding scores minus 8 | 5 | 3 | 5 |

All table values are arithmetic over the pinned snapshot and ranking implementation. [1][2]

### Where lower speed changes the first pick

| Tier/use case | Baseline first pick | First pick with estimates 25% lower |
|---|---|---|
| Mac M1 8 GB, General | Qwen3 4B Thinking 2507 | Granite 4 1B-H |
| Mac 8 GB, General | Qwen3.5 4B | Qwen3 4B Thinking 2507 |
| Mac 8 GB, coding | Qwen3.5 4B | None |
| Mac M1 16 GB, General | Qwen3 4B Thinking 2507 | Granite 4 1B-H |
| Mac 32–36 GB, General | Qwen3.5 27B | Gemma 4 26B-A4B |
| Latitude 7350, General | Qwen3.5 4B | Qwen3 4B Thinking 2507 |
| Latitude 7350, coding | Qwen3.5 4B | None |

This identifies threshold dependence, not proof that the baseline recommendations are wrong. Dense models in a broad tier may pass only on its faster Machines. [1][2]

### Vendor-first coding versus independently scored alternatives

| Tier | Published first pick | First pick when vendor coding scores are excluded |
|---|---|---|
| Mac 16–24 GB | Ornith 1.5 9B | Qwen3.5 9B |
| Mac 32–36 GB | Ornith 1.5 35B | Qwen3.8 27B |
| Mac 48–96 GB | Ornith 1.5 35B | Qwen3.8 27B |
| Mac 128 GB | Qwen3.8-Flash-Next | Qwen3.8-Flash-Next |
| Pro Max 16 Plus, 8–16 GB GPU | Ornith 1.5 35B | Qwen3.6 35B-A3B |
| Pro Max 16 Plus, 24 GB GPU | Ornith 1.5 35B | Qwen3.8 27B |

These alternatives retain the same estimated fit/speed filters; they are not independently measured on the fleet. Five winners change; Mac 128 GB's membership changes but its winner does not. [1][2]

## Practical confidence flags

### Broad tiers can hide large speed differences

| First pick | Tier/use case | Estimated tok/s, slowest–fastest |
|---|---|---:|
| Qwen3.5 9B | Mac 16–24 GB, General | 9.09–27.91 |
| Ornith 1.5 9B | Mac 16–24 GB, coding | 9.09–27.91 |
| Qwen3.5 27B INT4 | Mac 32–36 GB, General | 4.47–17.14 |
| Qwen3.5 27B INT4 | Mac 48–96 GB, General | 10.17–22.88 |

Derived unrounded model estimates. A first-place quality/fit recommendation is not necessarily the most usable interactive choice on the tier's slowest Machine. Recommendation: emphasize the already-required fast fallback and machine-specific caution. The coefficient 0.6 and active/total parameter approximation remain uncalibrated on the fleet. They model output bandwidth cost, not prompt processing, reasoning length, tool latency or end-to-end completion time. [1][2][5]

### Weight-plus-KV fit can leave little budget headroom

Illustrative **remaining space inside the model budget**, after the chosen tag's rounded weights and f16 KV at 64K, on the tightest Machine. This is not free physical RAM: the existing OS/app reservation is already outside this budget. [1][2]

| Pick / tier | Estimated budget headroom |
|---|---:|
| Qwen3.5 4B, Mac 8 GB | 0.95 GB |
| Qwen3.5 4B, Latitude 7350 | 0.55 GB |
| Qwen3 4B Thinking 2507, Mac M1 16 GB | 0.64 GB |
| Ornith 1.5 35B, Mac 32–36 GB | 1.26 GB |
| Qwen3.8-Flash-Next, Mac 128 GB | 5.49 GB |

The fit model does not explicitly reserve every compute buffer, runtime allocation, prompt-cache state, image-processing allocation or transient load peak. Ollama may fall back to CPU offload when GPU memory is insufficient; its docs recommend avoiding offload for performance. Recommendations: call these estimated fits, and do not promise exact maximum context or zero swapping. The 4/8 GB stress cases are not prescriptions to reduce every machine's usable memory by those amounts. [1][2][5][6]

Flash-Next is an important special case: disk size, the n-gram table and GPU-resident weights are not identical quantities. The report already explains this. Its rejection under the extra-8-GB scenario is only rejection by this conservative estimator, not evidence that the actual MLX process cannot run it. [2][7]

### Score weighting and near-ties

A separate exploratory run replaced GS = `(2 × HLE + LCR)/3` with equal HLE/LCR weights, keeping fit, speed and sorting rules. **Five of 11 General tables changed membership, but none changed first place.** HLE-only changed all 11 General tables and five winners. This is not a recommendation to use HLE alone: doing so changes the score range and makes the fixed three-point speed preference relatively stronger. [1][2][3]

The three-point tolerance is a declared quality-versus-speed preference, not a measured confidence interval. Repeated adjacent swaps implement that preference exactly; do not read final rank order as a strict score ordering or as evidence of statistically significant differences. Quantization-specific differences can exceed three points: NVIDIA reports Super's TB2.1 as 66.70 BF16 versus 60.80 NVFP4 under matched non-model conditions. That does not measure Q4_K_M or every INT4 build. [1][3][8]

## Recommended next decisions — require approval, not applied

- **Keep existing GS and TB2.1 provisionally**, with narrower wording about what they establish. Neither has a demonstrably superior fleet-wide replacement today. [3]
- **Consider a separate AA-only coding shortlist**, so vendor-first recommendations and independently scored alternatives are easy to distinguish.
- **Do not add HLE-Diamond or Omniscience yet solely to include GPT-6.2.** HLE-Diamond covers 27/61 candidates, Omniscience 17/61; many local models would lose a usable score. Keep newer paid models unscored on legacy comparisons rather than invent a cross-benchmark conversion. [3]
- **Do not tighten fit reserves or change the speed coefficient from these scenarios alone.** Without fleet measurements, such changes are policy choices, not corrections proven by the review.
- **Record benchmark version, evaluated precision, harness and context as provenance.** In particular, label LCR v1.1; scores from v1.0 are explicitly not comparable. [3][4]

## Reproduction

Baseline commands: `python3 scripts/ranking.py --json`, `python3 scripts/report.py --check`, `python3 -m unittest discover -s tests -v`, `python3 scripts/verify_facts.py`. Only the final command fetches metadata/source facts; none runs a model. [1]

Sensitivity calculation: deep-copy candidates for score scenarios; use `unittest.mock.patch.object` to replace `ranking.speed` with `lambda *a: original_speed(*a) * factor` and `ranking.context_budget` with `lambda *a: original_budget(*a) - reserve`; run `ranking.rank` over each tier/use case. Compare ordered candidate names through the tag-to-candidate mapping. For AA-only, set vendor model `tb` to `None` and clear all `tag_tb`; for vendor −8, discount those same vendor values. The reviewed outputs were saved temporarily under `/tmp/opencode/ranking-sensitivity-2026-11-19.json`; the pinned inputs, transformations and counts above are the durable record.

## Sources

[1] Project-owned implementation and policy, pinned reviewed revision: https://github.com/sbarber/local-models/blob/579ac23cadde6aa12f5db50350696e63936f8ac3/scripts/ranking.py ; https://github.com/sbarber/local-models/blob/579ac23cadde6aa12f5db50350696e63936f8ac3/.opencode/skills/refresh-local-models/SKILL.md

[2] Project-owned dated scores, hardware inputs and published picks: https://github.com/sbarber/local-models/blob/579ac23cadde6aa12f5db50350696e63936f8ac3/candidates.json ; https://github.com/sbarber/local-models/blob/579ac23cadde6aa12f5db50350696e63936f8ac3/machines.yaml ; https://github.com/sbarber/local-models/blob/579ac23cadde6aa12f5db50350696e63936f8ac3/report.md

[3] Companion primary-source review: [Benchmark review, 2026-11-19](benchmark-review-2026-11-19.md). Underlying score source: https://artificialanalysis.ai/leaderboards/models ; methodology: https://artificialanalysis.ai/methodology/intelligence-benchmarking ; vendor calibration: https://ornith.ai/ornith_1_5.html

[4] AA LCR v1.1 dataset, input length and version comparison warning: https://huggingface.co/datasets/ArtificialAnalysis/AA-LCR

[5] Ollama context and performance guidance: https://docs.ollama.com/context-length ; https://docs.ollama.com/faq

[6] Ollama stable runner implementation: https://github.com/ollama/ollama/blob/v0.40.16/llm/llama_server.go ; https://github.com/ollama/ollama/blob/v0.40.16/mlxrunner/prefix_cache.go

[7] Flash-Next model architecture and memory explanation: https://ollama.com/library/qwen3.8-flash-next ; https://github.com/ollama/ollama/pull/18078

[8] NVIDIA precision-specific benchmark table: https://build.nvidia.com/nvidia/nemotron-3.5-super-vl-120b-a12b.md
