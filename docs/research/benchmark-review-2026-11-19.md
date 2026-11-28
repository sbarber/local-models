# Benchmark review for local-model rankings

**Research date: 2026-11-19.** Research only: no model downloads, inference, policy changes, ranking changes, or publication. Numerical rank/speed/fit sensitivity is outside this note.

## Decision summary — recommendations, not measured outcomes

- **Retain HLE + AA-LCR provisionally for local General use discrimination**, but describe GS as an expert-Q&A/long-document proxy, not a comprehensive measure of chat, writing, factual reliability, or short-context deployments. The coverage and methodology below support this limited interpretation [1][2].
- **Retain AA TB2.1 provisionally for local coding discrimination**, not because it still covers current paid models: it covers **37/61 candidates but only 3/67 current paid rows**. Preserve historical benchmark comparisons, or explicitly leave the current paid comparison unavailable; do not infer an unscored paid model's score [1][3].
- **Do not switch the entire candidate pool to TB4.0/FrontierCode-AA 2.0**: local coverage and floor effects remain severe. These are useful secondary evidence for the larger candidates, not interchangeable replacements for TB2.1 [1][2].
- **HLE-Diamond and Omniscience v1.1 remain watch-list additions**, not substitutes with enough coverage for the existing pool. IFBench is a plausible instruction-following supplement but has the same current-paid coverage problem [1][2].
- **Treat vendor fallbacks and quantized deployments as lower-confidence evidence.** Matching the name “Terminus 2” removes one confounder, not all of them; it does not establish AA-equivalent measurement. No statistical confidence interval can be inferred from the small cross-vendor discrepancy table below [2][5][6][7].
- **No validation runs are proposed.** Under the no-run policy, OpenCode/Ollama transfer remains unvalidated; improve provenance and qualify confidence instead of promising deployment-level equivalence.

## Scope and reproducible counting — sourced observations and derived arithmetic

The local input read for this review has **61 candidates**, **53 exact `aa_name` mappings**, with 40 mapped current AA rows and 13 mapped deprecated rows. These counts refer to the working-tree snapshot, not necessarily the subsequently published revision [0].

The eight candidates without an AA mapping are `ornith:9b`, `ornith:35b`, `ornith-1.5:9b`, `ornith-1.5:35b`, `ornith-1.5:122b`, `flint:40b`, `mimo-v2.6:9b`, and `ripple-preview:65b` [0]. LFM3-1.7B and LFM3-VL-2B **are mapped**, but have neither HLE nor LCR, leaving **51/61 complete GS inputs** [0][1]. Mapping is exact size/variant/effort, not substring or family matching.

Sources for counting: today's already-fetched `.cache/aa_models.json`, plus today's live leaderboard `initialModels` (287 rows), keeping its nested `scores`. Thirteen deprecated candidate release pages were read to confirm their flat score representation; no cache or `aa.py` changes were made [1][3].

“Paid” means `isOpenWeights` false and creator exactly OpenAI, Anthropic, Google, SpaceXAI, or xAI. “Current” means not deprecated. This gives **67 current / 276 total paid rows**, including effort variants, not 67/276 unique releases [1][3]. Missing/null is excluded, never converted to zero. Candidate distributions include deprecated candidates because the candidate pool does.

Normalization used explicitly, not guessed from camelCase:

| Live `scores` slug | Flat model-page/cache field |
|---|---|
| `humanitys-last-exam` | `hle` |
| `artificial-analysis-long-context-reasoning` | `lcr` |
| `hle-diamond` | `hleDiamond` |
| `omniscience-accuracy` | `omniscienceAccuracy` |
| `terminalbench-2-1` | `terminalBench21` |
| `terminalbench-4-0` | `terminalBench40` |
| `frontiercode-2-0` | `frontierCode20` |
| `gdp-pdf` | `gdpPdfAllPass` |
| `ifbench` / `gpqa-diamond` | `ifbench` / `gpqa` |

These are observed AA payload fields [1][3]. Current flat-cache extraction alone misses FrontierCode/GDP.pdf/IFBench values; deprecated rows retain additional flat fields. Absence from the flattened current cache is not absence from AA's raw data.

### Coverage and distributions

All numbers below are **derived from AA data**, not new evaluations. Format is **scored count; min / median / max**, on a 0–100 scale. Paid totals include deprecated rows, without assuming score availability for every row [1][3].

| Evaluation | Candidates (/61) | Current paid (/67) | All paid (/276) |
|---|---|---|---|
| HLE | 51; 1.1 / 10.1 / 38.0 | 42; 8.6 / 42.9 / 74.3 | 235; 1.8 / 27.9 / 74.3 |
| AA-LCR | 51; 0 / 41.7 / 83.3 | 43; 39.7 / 80.0 / 84.7 | 204; 20.0 / 76.7 / 85.3 |
| GS = (2 HLE + LCR)/3 | 51; 3.7 / 21.1 / 51.9 | 42; 18.9 / 55.3 / 77.3 | 203; 9.3 / 48.3 / 77.3 |
| HLE-Diamond | 27; 2.8 / 4.6 / 16.3 | 61; 6.3 / 47.3 / 80.2 | 92; 4.5 / 44.5 / 80.2 |
| Omniscience penalty, defined below | 17; 10.9 / 29.7 / 39.4 | 59; 34.8 / 63.4 / 82.0 | 89; 33.6 / 63.4 / 82.0 |
| Terminal-Bench 2.1 | 37; 0 / 25.8 / 86.1 | 3; 34.8 / 53.6 / 73.8 | 79; 3.7 / 78.3 / 91.4 |
| Terminal-Bench 4.0 | 31; 0 / 0 / 25.3 | 61; 0 / 51.0 / 65.2 | 136; 0 / 26.3 / 65.2 |
| FrontierCode-AA 2.0 | 16; 0 / 0 / 27.1 | 59; 1.6 / 34.5 / 49.1 | 85; 0.4 / 32.7 / 49.1 |
| IFBench | 42; 17.6 / 56.6 / 80.4 | 3; 71.4 / 75.4 / 77.1 | 116; 31.0 / 55.3 / 83.3 |
| GDP.pdf All-pass | 32; 0 / 2.2 / 15.6 | 61; 5.8 / 25.6 / 33.4 | 137; 2.0 / 23.2 / 33.4 |
| GPQA Diamond | 49; 11.1 / 68.8 / 92.3 | 5; 82.3 / 83.8 / 94.1 | 187; 27.7 / 82.2 / 96.3 |

Omniscience arithmetic: with correct fraction C and AA's top-level net index OI, incorrect fraction W = C − OI/100. The project's proposed −0.5 penalty is **100 × (C − 0.5W + 0.5)/1.5**; this is a project rescaling, **not AA's official net score**. The paper defines OI = 100(C−W), with partial answers and abstentions neutral, and discusses −0.5 as an alternative [4].

**Do not compute W as `1 − omniscience-non-hallucination`.** The paper's hallucination denominator excludes correct answers: W/(1−C), so W = (1−non-hallucination) × (1−C), where defined [4]. The OI-based calculation avoids this denominator trap. A refuse-all system has 33.3 on the project-rescaled penalty, but zero unscaled benefit; a high score cannot alone establish useful knowledge coverage.

Distribution details that matter for decisions [1][3]:

- TB4.0: **25/31 exact zeros; 29/31 ≤5**. Only Qwen3.8-Flash-Next (25.3) and Qwen3.8 27B Medium (5.1) exceed 5.
- FrontierCode2.0: **10/16 exact zeros; 13/16 ≤5**. The three above 5 are Qwen3.8-Flash-Next (27.1), Qwen3.8 27B Medium (11.5), and Nemotron 3.5 Super VL (6.1).
- HLE-Diamond: **18/27 ≤5**; maximum apart from Flash-Next is Muse Glimmer High (9.1). HLE versus Diamond numbers are not longitudinally interchangeable [2].
- GDP.pdf: **24/32 ≤5**. Useful professional-document intent, but incomplete coverage and demanding all-pass grading.
- The only current paid TB2.1 rows are **GPT-5.5 Instant (June 2026) 34.8, Gemini 3.5 Flash-Lite 53.6, Gemini 3.1 Pro Preview 73.8**. Newer GPT-6.2 Astra/Sol have no TB2.1; missing is not evidence of inferior performance.

**Consequence (inference):** current-only TB2.1 nearest-neighbour labels have large gaps and can suggest misleading precision. Most historical matches are deprecated because the available comparison set is historical, not because those are the best current products. On GS, 42 current paid rows remain available, but their minimum is 18.9 versus local minima below 10; low-end candidates lack a close current reference.

## Official definitions and harness reliability — sourced facts

AA's current model Intelligence Index is **v5.0.1**; its four categories each have 25% weight. Its General category uses HLE-Diamond and Omniscience v1.1, not our GS. AA states that metrics may not apply directly to every use case [2].

| Evaluation | What AA actually runs |
|---|---|
| HLE | 2,158 text-only questions, no tools, original HLE equality-judge prompt, GPT-5.6 Luna Medium judge, pass@1. AA warns that curation used several older paid models adversarially, potentially biasing comparisons involving those models [2]. |
| AA-LCR **v1.1** | 100 questions across seven document categories; approximately 100k `cl100k_base` input tokens per question; minimum 128K context; GPT-5.6 Luna Medium equality judge. v1.1 adds a system prompt and corrects 16 keys; AA says v1.0 scores are not directly comparable [2][11]. |
| HLE-Diamond | 1,000 cleaned questions: 500 reasoning/500 knowledge, including 272 image questions. Image-capable models receive images; text-only models are graded on all questions without those images. No tools; official HLE prompt; GPT-5.6 Luna Medium judge [2][12]. |
| Omniscience v1.1 | 3,000 questions across 42 topics; no tools; GPT-5.6 Luna Medium grader; correct/incorrect/partial/not-attempted categories. Removes public and saturated v1 questions, adds/corrects questions; explicitly not comparable to v1 [2][4]. |
| TB2.1 | All 89 tasks, **Terminus 2**, E2B sandbox, three repeats averaged as pass@1; all tests must pass. 250 episodes; two-hour timeout or longer upstream timeout. Environment/instruction fixes distinguish it from earlier terminal task versions [2]. |
| TB4.0 | 66 tasks, **mini-swe-agent**, three repeats, pass@1; separate verifier containers; 500 steps; upstream resources/timeouts; full transcript with no context compaction/summarization [2]. |
| FrontierCode-AA 2.0 | 132 Cognition maintainer-authored repository changes, **Stirrup**, three attempts, 500 turns; held-out tests and rubric, GPT-6 Luna Medium judge. Any blocking failure or solution-lookup scanner flag zeros the attempt; remaining rubric criteria produce weighted credit [2][13]. |
| IFBench | 294 questions, five repeats, rule/extraction grading, pass@1; instruction constraints rather than autonomous coding [2]. |
| GDP.pdf | 100 tasks, five repeats, 4,592 source pages, complete OCR/extracted text and adapted page images when supported; single-turn without tools. GPT-5.6 Luna Medium judges each criterion; all-pass requires all criteria. Surge's raw-PDF/Gemini-judge results are not directly comparable [2]. |
| GPQA Diamond | 198 graduate-science four-option questions; regex extraction, pass@1; a science signal, not a coding-agent signal [2]. |

**Version correction:** AA's history puts the LCR v1.1 upgrade in **September 2026 (Index v4.2)** and TB2.1's replacement by TB4.0 in **September 2026 (v4.3)**, not both at October's v5.0 transition [2]. The live LCR slug does not include its version. Recommendation: record v1.1 explicitly and avoid comparing historical v1.0/vendor “AA-LCR” numbers without checking the recipe.

AA generally uses temperature 0 for non-reasoning and 0.6 for reasoning models, unless the lab recommends another setting; output limits vary with model capabilities, and API failures are retried up to 30 times. This is a standardized evaluation programme, **not one identical agent harness across all evaluations** [2].

## First-party vendor calibration — sourced scores, not confidence intervals

Differences below are arithmetic **vendor minus AA**, for the specified candidate effort rows [1][5][7][8].

| Vendor / comparator | Vendor TB2.1 | AA TB2.1 | Difference |
|---|---:|---:|---:|
| Ornith: Qwen3.6 35B-A3B | 52.5 | 44.9 | +7.6 |
| Ornith: Qwen3.5 9B | 21.3 | 29.2 | −7.9 |
| Ornith: Gemma 4 31B | 42.1 | 43.4 | −1.3 |
| NVIDIA Bolt card: Qwen3.6 35B-A3B BF16 | 44.38 | 44.9 | −0.52 |
| NVIDIA Bolt card: Gemma 4 26B-A4B BF16 | 37.22 | 39.0 | −1.78 |
| NVIDIA Bolt card: Nemotron 3.5 Lightning BF16 | 23.46 | 24.3 | −0.84 |
| Liquid/OpenCode: Qwen3.5 4B BF16 | 13.48 | 25.8 | −12.32 |
| Liquid/OpenCode: Qwen3.5 9B BF16 | 17.98 | 29.2 | −11.22 |

- **Ornith:** the Terminus-2 rows are 67.8/64.2 for Ornith 1.5/1.0 35B and 46.2/43.1 for 1.5/1.0 9B. The nearby narrative's 68.5/47.0 are the **Claude Code** rows, not Terminus 2. Vendor Terminus runs use `parser=json`, temperature 1, top-p 1, 128K context, four-hour timeout, 32 CPUs/48GB RAM, five runs, a modified Qwen template and Harbor changes for vLLM `reasoning_content` [5].
- **Inference:** discrepancies of opposite sign around eight points show that a blanket vendor correction is unjustified. **±8 is an observed discrepancy scale, not a statistical CI, guaranteed error bound, or calibrated interval for Ornith itself.** Neither sampling errors nor independent matched replications are available here.
- **Flint:** Recursive reports TB2.1 **54.9 BF16 / 53.7 NVFP4**, SWE-bench Pro v2 **89.7 / 88.5**, and Verified **74.2 / 74.1**. These are vendor results, not independent AA scores. The chart's Qwen3.8 comparator is developer-reported 73.0, not our AA Medium 65.2, illustrating why comparator rows cannot automatically calibrate the vendor [6].
- Flint uses Terminus 2 for Terminal-Bench and mini-swe-agent for SWE-bench, temperature 1/top-p .95/top-k 20, at least five attempts averaged as pass@1. It disallows successful solutions obtained through web retrieval; comparison developer scores may not share that rule. Its BF16 kit uses SGLang; preserve `reasoning_content` and its template. **No measured INT4 score was found in the card/chart**; neither BF16 nor NVFP4 evidence measures Ollama MLX INT4 or GGUF Q4_1 [6].
- **NVIDIA Super:** BF16/NVFP4 TB2.1 **66.70/60.80**, a **5.90-point observed precision-specific gap**. The official reproducibility recipe specifies 89 tasks × eight repeats, Terminus 2, a pinned task commit, temperature 1/top-p .95 and OpenSandbox; the serving recipe uses vLLM and its specific parsers/cache dtypes [9][10]. Thus “same agent as AA” still leaves repeat count, sandbox and serving differences.
- **NVIDIA Bolt:** the IQ2 card directly measures **TB2.1 50.98, HLE 25.30, AA-LCR 64.06** on the 24GB quantized checkpoint. It describes quantization-aware distillation, IQ2_XXS experts plus other tensors at higher precision; this is not evidence that arbitrary two-bit quantization preserves quality [7][8]. Its vendor HLE/LCR imply a project-weighted GS of **38.2** (derived), but the policy does not accept vendor GS and this is not an independent AA score.
- The Bolt card's three close competitor TB values offer limited calibration evidence, not proof that all NVIDIA results or builds match AA. The card/report inspected here do not themselves give a Bolt-specific Terminal-Bench agent recipe; the explicit Super recipe must not silently be attributed to Bolt [7][8][10].

## Other official coding boards — useful decision sources, not substitutes

| Source checked today | Candidate relevance / freshness / limitation |
|---|---|
| **SWE-rebench** [14] | Displayed window remains 2026-05-15–2026-07-01, 111 problems/65 repositories. Three scored exact candidates: Qwen3.6 27B 31.2, Qwen3.6 35B-A3B 24.7, Qwen3.5 35B-A3B 17.1; many other rows are N/A in this window. Good repository-work cross-check, not a fleet-wide rank source. The old window does not prove the whole project is inactive: the first-party V2 collection links a dataset updated within the last month [15]. |
| **Official Terminal-Bench** [16] | Default board is **4.1**, 65 submitted model-agent rows, with release entries through Nov 17. Among exact candidates it includes Nemotron 3.5 Super VL with mini-swe-agent at **0.3%**. Mixed agents include Claude Code/Codex/mini-swe-agent; this is not AA's TB2.1. Requests to the old 2.1 URL and `?version=4` returned the current board in this review; historical-version coverage is **unverified**, not zero. |
| **Official SWE-bench** [17] | Embedded Verified board: 180 submissions, latest date Feb 26, 2026. Exact candidate rows: Devstral Small 2 (display “Small 2512”) 56.4, Devstral 2 (“2512”) 53.8, gpt-oss-120b 26.0. Mixed systems; no broad coverage of newer small candidates. Compare agent/model variants, not headline ranks. |
| **Scale SWE-bench Pro** [18] | Public board has **gpt-oss-120b 16.20**, correcting the historical note's tentative zero-candidate count. No Ornith/Flint/current small Qwen3.5–3.8 rows were displayed. Page distinguishes 731 public / 276 private / 858 held-out tasks; limits differ for grayed rows and starred mini-swe-agent runs. No reliable leaderboard-update date was exposed; do not call it current solely because it renders. |
| **BFCL v4** [19] | Official page says last updated **2026-04-12**; CSV has 109 rows. Exact candidate Qwen3 4B Instruct-2507 is represented; Granite 4.0 350M is not the H-350M candidate. Measures function calls, including multi-turn/web/memory, not codebase changes. Do not transfer its serving-format results to the Ollama parser. |
| **AA Coding Agent Index** [20] | Current **v2.1** uses FrontierCode-AA 2.0 + **TB4.1** + SWE-Atlas-QnA-AA, equal weights, three attempts. Separate agent runs, not model-index TB4.0 runs. Useful for agent choice and harness confounding; exact candidate coverage in the dynamic chart was **not normalized/verified**, so the historical “zero” is not repeated. |

**Recommendation:** keep these as explicitly named secondary cross-checks. SWE-rebench offers realistic local-size repository evidence; TB4/FrontierCode reveal limitations of the stronger local models; BFCL diagnoses a different capability. No board checked supplies a broad, current, exact-build OpenCode/Ollama quality ranking.

## Quantization, serving and context transfer — limitations and recommendations

1. **Precision is an experimental condition, not just a file-size setting.** Super's 5.9-point TB difference and Flint's separate BF16/NVFP4 results directly show why BF16 → Q4_K_M/MLX INT4 transfer is an assumption. NVFP4, INT4, Q4_K_M and IQ2_XXS are not one interchangeable “low-bit” treatment; the vendor's native quantization/training and tensor mix matter [6][7][8][9]. Recommendation: name the measured precision and mark unmeasured deployment precision explicitly.
2. **Agent scores measure model × scaffold × serving × budget × task environment.** Ornith's template/Harbor changes, Liquid's BF16 vLLM OpenCode runs capped at 100 turns, AA's Terminus-2 episodes and NVIDIA's pinned recipes differ [2][5][10][21]. Liquid's approximately 11–12-point cross-run gaps do not isolate a causal OpenCode penalty; there are multiple simultaneous differences.
3. **A compatible `/v1` API is not an identical inference system.** Ollama's OpenAI-compatible API does not offer per-request context-size changes; its OpenCode guide requires at least 64K. Tool rendering/parsing, preserved thinking history, sampling, truncation/compaction and effective output allowance can all differ from evaluation recipes [6][10][21][22][23]. Recommendation: do not label tool support as verified agent-task success.
4. **GS has a concrete long-context mismatch.** One-third of GS is LCR, whose input is ~100k tokens and requires 128K context, while these tiers can be configured at 64K or below. At those contexts, the evaluated workload cannot be reproduced as given [2][11][22][23]. Inference: LCR may be a reasoning proxy, but it is not evidence of the same deployment's long-document capability. A 128K-capable model architecture does not establish that the tier's memory budget provides 128K in practice.
5. **General use coverage is conceptual as well as numerical.** Expert HLE plus long-document LCR do not directly evaluate writing preference or factual abstention. Diamond also introduces image availability differences; GDP.pdf changes input delivery by endpoint capability [2]. Recommendation: separate model-quality proxy, human-preference information and factuality evidence rather than collapsing mismatched/missing signals to one supposedly equivalent score.
6. **No local validation is available here.** Recommendations remain based on third-party/vendor scores and configuration evidence, not measured OpenCode 2.x + Ollama performance on the fleet. The historical note's smoke-test suggestion and broad “4-bit loses little” conclusion are not adopted. Likewise, a single equal score is not evidence of independent performance equivalence across tasks, harnesses or quantizations.

## Sources

[0] Project-owned input definitions and candidate snapshot (local working tree read Nov 19): https://github.com/sbarber/local-models/blob/main/candidates.json ; https://github.com/sbarber/local-models/blob/main/GLOSSARY.md ; https://github.com/sbarber/local-models/blob/main/report.md
[1] AA live model leaderboard/payload: https://artificialanalysis.ai/leaderboards/models
[2] AA definitions, implementation and version history: https://artificialanalysis.ai/methodology/intelligence-benchmarking
[3] AA release directory and representative deprecated candidate score pages: https://artificialanalysis.ai/models/releases ; https://artificialanalysis.ai/models/qwen3-5-27b ; https://artificialanalysis.ai/models/devstral-2 ; https://artificialanalysis.ai/models/qwen3-6-27b
[4] AA authors' Omniscience paper, metric equations and proposed −0.5 alternative: https://arxiv.org/html/2511.13029v1#S2.SS4 ; https://arxiv.org/html/2511.13029v1#S5
[5] Ornith announcement, full tables and evaluation settings: https://ornith.ai/ornith_1_5.html
[6] Recursive Flint card and precision-labelled chart: https://huggingface.co/RecursiveSI/flint ; https://huggingface.co/RecursiveSI/flint/resolve/main/assets/flint_benchmarks_nvfp4.png
[7] NVIDIA Bolt IQ2 GGUF card: https://huggingface.co/nvidia/NVIDIA-Nemotron-3.5-Bolt-74B-A9B-24GB-GGUF
[8] NVIDIA Bolt blog and technical report: https://research.nvidia.com/labs/nemotron/Nemotron-3.5-Bolt-24GB/ ; https://research.nvidia.com/labs/nemotron/files/NVIDIA-Nemotron-3.5-Bolt-74B-A9B-24GB-Technical-Report.pdf
[9] NVIDIA Super precision table/card: https://build.nvidia.com/nvidia/nemotron-3.5-super-vl-120b-a12b.md ; https://huggingface.co/nvidia/NVIDIA-Nemotron-3.5-Super-VL-120B-A12B-BF16
[10] NVIDIA evaluation recipe and reproduction conditions: https://github.com/NVIDIA-NeMo/Gym/blob/main/nemotron_recipes/super-3.5/terminal-bench-2.1.yaml ; https://github.com/NVIDIA-NeMo/Gym/blob/main/nemotron_recipes/super-3.5/reproducibility.md
[11] AA LCR dataset: https://huggingface.co/datasets/ArtificialAnalysis/AA-LCR
[12] HLE owners' implementation/dataset: https://github.com/centerforaisafety/hle ; https://huggingface.co/datasets/cais/hle-diamond
[13] FrontierCode owner / AA harness: https://cognition.com/blog/frontier-code-2.0 ; https://github.com/ArtificialAnalysis/Stirrup
[14] SWE-rebench official board: https://swe-rebench.com/
[15] Nebius V2 dataset collection: https://huggingface.co/collections/nebius/swe-rebench-v2
[16] Official Terminal-Bench board and task repository: https://www.tbench.ai/ ; https://github.com/harbor-framework/terminal-bench
[17] SWE-bench official board/embedded submission data: https://www.swebench.com/ ; https://github.com/swe-bench/SWE-bench
[18] Scale Pro official board: https://labs.scale.com/leaderboard/swe_bench_pro
[19] BFCL official board and CSV: https://gorilla.cs.berkeley.edu/leaderboard.html ; https://gorilla.cs.berkeley.edu/data_overall.csv
[20] AA agent board: https://artificialanalysis.ai/agents/coding
[21] Liquid LFM3 card, evaluation table and footnotes: https://huggingface.co/LiquidAI/LFM3-1.7B
[22] Ollama OpenCode integration: https://docs.ollama.com/integrations/opencode
[23] Ollama API/context configuration: https://docs.ollama.com/api/openai-compatibility ; https://docs.ollama.com/context-length
