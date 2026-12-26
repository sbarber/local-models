# Local Models Report

**Updated:** 2026-12-26 · **Stack:** OpenCode 2.6.7 [\[1\]](#ref-1) + Ollama 0.40.26 [\[2\]](#ref-2)

<nav class="toc">
<strong>Contents</strong>
<ul>
<li><a href="#summary">Summary</a></li>
<li><a href="#how-to-read-this">How to read this</a></li>
<li><a href="#how-the-tiers-are-drawn">How the tiers are drawn</a></li>
<li><a href="#top-models-by-tier">Top models by tier</a>
<ul>
<li><a href="#tier-mac-m1-8">Mac M1, 8 GB</a></li>
<li><a href="#tier-mac-8">Mac 8 GB</a></li>
<li><a href="#tier-mac-m1-16">Mac M1, 16 GB</a></li>
<li><a href="#tier-mac-16-24">Mac 16-24 GB</a></li>
<li><a href="#tier-mac-32-36">Mac 32-36 GB</a></li>
<li><a href="#tier-mac-48-96">Mac 48-96 GB</a></li>
<li><a href="#tier-mac-128">Mac 128 GB</a></li>
<li><a href="#tier-latitude">Latitude 7350</a></li>
<li><a href="#tier-win-32">Windows 32 GB</a></li>
<li><a href="#tier-pm16p-8-16">Pro Max 16 Plus, 8-16 GB GPU</a></li>
<li><a href="#tier-pm16p-24">Pro Max 16 Plus, 24 GB GPU</a></li>
</ul></li>
<li><a href="#model-reference">Model reference</a></li>
<li><a href="#config-changes">Config changes</a>
<ul>
<li><a href="#config-server">1. Ollama server settings</a></li>
<li><a href="#config-context">2. Per-model context fix</a></li>
<li><a href="#config-gpu-limit">3. Mac GPU memory limit</a></li>
<li><a href="#config-tags">4. Tag choice</a></li>
<li><a href="#config-opencode">5. OpenCode 2.x</a></li>
</ul></li>
<li><a href="#neutrino-2">Neutrino-2 (unranked)</a></li>
<li><a href="#watched-issues">Watched issues</a></li>
<li><a href="#sources">Sources</a></li>
</ul>
</nav>

## Summary

- **Mac tables list the best build of each model, MLX or GGUF.** On Apple silicon Ollama runs two kinds of build: GGUF (through llama.cpp, the same files as on Windows) and MLX (Apple's machine-learning framework) [\[3\]](#ref-3)[\[4\]](#ref-4). Each Mac pick uses whichever build fits the tier and is estimated faster; when the two are within 10%, the MLX build is listed, because Ollama reports its NVFP4 builds about 20% faster than `q4_K_M` [\[5\]](#ref-5) ([tag choice](#config-tags)).
- **For coding, `ornith-1.5:35b` ranks \#1 on Macs with 32-96 GB and on the Pro Max 16 Plus, on its vendor's own score only** (TB 67.8) [\[6\]](#ref-6). Treat Ornith's scores as rough: on models AA also tests, Ornith's own Terminal-Bench numbers can differ from AA's, e.g. 52.5 for Qwen 3.6 35B-A3B against AA's 44.9 [\[6\]](#ref-6)[\[7\]](#ref-7). On Mac 128 GB, `qwen3.8-flash-next:125b-a6b-nvfp4` leads coding (TB 86.1).
- **Mistral 5 Nano leads General use on Mac 128 GB and both Pro Max 16 Plus tiers** (GS5 24.3). AA tested Max reasoning effort; Ollama defaults to High [\[7\]](#ref-7)[\[8\]](#ref-8). **Check the license before deployment:** Mistral requires a separate commercial license if you or an affiliate operate a Model as a Service business or combined revenue exceeds US$1 billion in any consecutive 12 months. Temporary internal testing and evaluation without third-party access are exempt [\[9\]](#ref-9).
- **Four tiers rank General use on GS5, the rest on GS.** AA hasn't scored models released since 2026-11-10 on HLE or AA-LCR, the two evals behind GS [\[7\]](#ref-7), so GS can't rank them. GS5 requires both HLE-Diamond and GDP.pdf v1.0. A model with only GDP.pdf v1.1 lacks a GS5. Four tiers have at least 5 eligible models with a GS5: Mac 48-96 GB, Mac 128 GB and both Pro Max 16 Plus tiers ([how to read this](#how-to-read-this)). GS and GS5 use different scales, so don't compare them across tables.
- **Inkling 2 Mini is General \#1 on Mac 48-96 GB, \#2 on both Pro Max 16 Plus tiers and \#3 on Mac 128 GB** (GS5 15.7). It's Thinking Machines' 26B MoE that runs 12 of its 24 layers three times per token [\[10\]](#ref-10). Its LMArena rating (1368 ±7) is below the ratings of Muse Glimmer and Qwen3.8 27B [\[11\]](#ref-11), so for writing and chat the evidence is mixed.
- **Two MoE models rank high in the larger tiers.** Recursive's `flint-1.1` is coding \#2 on Macs with 32-96 GB and on both Pro Max 16 Plus tiers, and \#3 on Mac 128 GB, on its vendor's score (TB 64.5, Terminus 2) [\[12\]](#ref-12). Alibaba's `qwen4:35b-a3b` is General \#2 on Mac 48-96 GB, \#3 on both Pro Max 16 Plus tiers and \#4 on Mac 128 GB (GS5 11.0 at High effort) [\[7\]](#ref-7), and a coding pick (\#4-5) on Macs with 32-96 GB and both Pro Max 16 Plus tiers on a third-party score (TB 61.8 at Xhigh) [\[13\]](#ref-13).
- **Most tiers also list up to 5 third-party quantized builds, as an experiment.** These are other quantizers' builds of models picked in this report, from IST Austria's DASLab and Unsloth, with the quantizer's own published measurements for each build. They're listed beside the two main tables, not ranked against the picks ([how to read this](#how-to-read-this), [install](#config-tags)).
- **Coding picks count the memory for 64k of context, OpenCode's minimum.** On Macs up to 36 GB they assume you raise macOS's GPU memory limit to about 80% of RAM ([section 3](#config-gpu-limit)). With that, the Ornith 35B MoE models fit the 32-36 GB coding table. A few General picks on small machines need a context below 64k ([section 2](#config-context)).
- **Below 32 GB, local agentic coding is weak.** The best picks score near Gemini 2.5 Pro or Claude 4.5 Haiku. On base M1 Macs (8 or 16 GB), no coding candidate passes the filters, so use a cloud model for coding there.
- **One config change matters more than model choice: context length.** Ollama defaults to 4k context below 24 GiB of GPU memory, OpenCode needs 64k or more, and Ollama's OpenAI-compatible `/v1` endpoint, which OpenCode uses, can't change it per request [\[14\]](#ref-14)[\[15\]](#ref-15)[\[16\]](#ref-16). Every pick below needs the [context fix](#config-context), MLX builds included.

------------------------------------------------------------------------

## How to read this

- **Hardware tier**: a group of machines that can run the same models. Each tier heading lists the machines in it.
- **Use cases**: **General use** is chat, writing and reasoning. **Agentic coding** is software development with the model in OpenCode: you give it a task, and the model reads, edits and runs code through OpenCode's tools to carry it out.
- **Scores** come from Artificial Analysis (AA) [\[7\]](#ref-7), which tests open and paid models with one harness:
  - General use: each tier's table uses one of two scores, never both, and the table's Score column says which.
    - **General score (GS)**, built from AA's per-eval scores: the weighted mean of **HLE 10 and AA-LCR 5**. HLE is expert-level questions across many subjects; AA-LCR is reasoning over sets of long documents (about 100k tokens). Both were non-agentic, non-coding evals in AA's Intelligence Index up to v4.3.2; Index v5.0 (October 2026) moved them to AA's legacy evaluations [\[17\]](#ref-17), and AA hasn't scored models released since 2026-11-10 on them [\[7\]](#ref-7).
    - **GS5**: the weighted mean of **HLE-Diamond 10 and GDP.pdf 5**, AA's own weights for these two evals in Index v5.0.2 and v5.1.1 [\[17\]](#ref-17). Index v5.1 (December 2026) upgraded GDP.pdf to v1.1, run as an agent on the original PDF and graded by agentic judges, and AA says its scores aren't directly comparable with v1.0 [\[17\]](#ref-17). AA has scored only a few of the models here on v1.1, so GS5 uses the archived GDP.pdf v1.0 results [\[7\]](#ref-7). A model first scored on v1.1 has no GS5. HLE-Diamond is a cleaned 1,000-question version of HLE; GDP.pdf is reasoning over long professional PDF documents, scored as the share of its 500 attempts (100 tasks, 5 runs each) that meet every criterion [\[17\]](#ref-17). Among models here up to 14B parameters with published HLE-Diamond results, scores range from 2.8 to 5.2 [\[7\]](#ref-7). A model with an HLE-Diamond score of 6.0 or less gets no GS5 (this report's threshold, not AA's).
    - **Which one a tier uses:** GS5 once at least 5 models that pass the tier's filters have a GS5, otherwise GS (this report's threshold). For the same model, GS5 is between a seventh and a third of GS (e.g. `qwen3.5:122b-a10b` GS 42.3, GS5 6.0; `qwen3.8-flash-next` GS 51.9, GS5 16.1) [\[7\]](#ref-7), so never compare numbers across the two.
    - A model missing the tier's score isn't ranked in it. Paid equivalents use the same score.
  - **Left out:** AA-Omniscience, because v5.0 replaced v1 with v1.1, whose scores aren't comparable [\[17\]](#ref-17), AA's data no longer holds v1 results, and only a few of the models here have a v1.1 score yet [\[7\]](#ref-7). So neither score has a factual-recall or hallucination component. CritPt (research-level physics), because most of the models here score 0 on it [\[7\]](#ref-7).
  - Why not the full Index: v5.1.1 weights Knowledge Work, Coding, Science and General at 25% each, and most of it is agentic or coding evals [\[17\]](#ref-17), which the Agentic coding table already covers. GS and GS5 are on different scales from the Index, so don't compare the numbers.
  - **LMArena** (General tables only, not part of GS or GS5): the model's rating on LMArena's text leaderboard with style control, which discounts long or heavily formatted answers. It comes from people's votes on which of two anonymous answers they prefer, so it's the closest measure of how good a model feels to chat and write with. The ± is half the width of LMArena's confidence interval. Higher is better; two models whose ranges overlap aren't clearly different. A dash means LMArena hasn't rated the model, which is true of most small models here. LMArena lists Mistral 5 Nano at Max reasoning effort and some models as specific quantized builds, e.g. NVIDIA's NVFP4 Nemotron models [\[11\]](#ref-11).
  - Agentic coding: **AA Terminal-Bench 2.1**, run with AA's Terminus 2 agent [\[17\]](#ref-17). Index v5.1.1 uses Terminal-Bench 4.1 instead [\[17\]](#ref-17). Only four candidates reach 20 on that version at the efforts used here: Mistral 5 Flash (44.4), Muse Glimmer 1.5 (34.8), Mistral 5 Nano (33.8) and Qwen3.8 Flash Next (24.2) [\[7\]](#ref-7). The two versions are scored separately. AA hasn't scored models released since 2026-11-10 on Terminal-Bench 2.1 [\[7\]](#ref-7), so such models can be ranked for coding only on a vendor's or third party's Terminus 2 score.
  - Vendor-reported scores are used only when AA has none, and are flagged **(vendor)**. A vendor's Terminal-Bench 2.1 score counts only if the vendor says it used Terminus 2, the agent AA uses; scores run with another agent, such as Claude Code or OpenCode, or with an unnamed one, aren't used. The same model can score quite differently in different agents: Liquid's runs of Qwen 3.5 4B and 9B in OpenCode came out 11-12 points below AA's [\[18\]](#ref-18)[\[7\]](#ref-7).
  - **Third-party scores** come from a credible tester other than the vendor or AA, under the same Terminus 2 condition, and are flagged **(third-party)**. Today there's one: `qwen4:35b-a3b`'s Terminal-Bench 2.1 score of 61.8, measured by IST Austria's DASLab on the full-precision model, in a single run at Xhigh reasoning effort, above the High effort Ollama runs it at [\[13\]](#ref-13)[\[19\]](#ref-19). A single run is less certain than a vendor's average over several.
  - **Effort rows:** where AA scores a model at several reasoning settings, the report uses the one Ollama runs by default: Medium for Qwen 3.8, and thinking on for Gemma 4 and the other thinking models [\[20\]](#ref-20).
- **Equivalent paid model**: a paid model whose score on the same benchmark is close. Among paid models within 3 points (1 point for GS5), current models come before deprecated ones, then the closest score. Models AA marks deprecated are labelled **deprecated**; their provider may no longer offer them. Most Agentic coding equivalents are deprecated models: AA still publishes Terminal-Bench 2.1 scores for them, but hasn't scored many current paid models on that benchmark, including GPT-6.2 Astra and Sol [\[7\]](#ref-7). An equivalent is a benchmark comparison, not a suggestion to subscribe to that model. It's marked **low confidence** when the local model's score is vendor-reported or third-party: the paid model's score comes from AA, so the two weren't measured by the same tester, and differences in how they were run can easily exceed 3 points [\[18\]](#ref-18)[\[7\]](#ref-7).
- **Third-party quantized builds (experimental)**: a third table in most tiers, with up to 5 other quantizers' builds of models that are picks somewhere in this report, at most 2 per model. A build is listed when it's a plain quantization (no fine-tunes, uncensored or pruned versions) of the same model architecture Ollama supports, and its quantizer publishes, in a table, either task results measured on that build against the full model with the number of runs or samples, or how closely the build's outputs match a full-precision reference (mean KL divergence and top-1 agreement: the share of tokens where the build's most likely next token matches the reference's). Today the builds come from IST Austria's DASLab and Unsloth [\[13\]](#ref-13)[\[21\]](#ref-21)[\[22\]](#ref-22)[\[23\]](#ref-23)[\[24\]](#ref-24)[\[25\]](#ref-25). It's listed where it fits for General use or for coding at 64k of context and reaches 15 tok/s on at least one machine.
  - **Order:** a build whose quantizer measured Terminal-Bench 2.1 with Terminus 2, on both the build and the full model, comes first, with an **adjusted score**: the model's score here times the build's share of the full model's result (today only `fabricaai/qwen4-gsq`). Then builds with task results, then builds with only output-matching figures; within each, by their model's rank in the tier, then by how close the build stays to the full model, then by speed.
  - **Install:** the Install column names an ollama.com upload where one holds the quantizer's file: an exact copy, or for `fabricaai/qwen4-gsq:iq3_s-bf16` a single merged file whose tensors match IST Austria's two files. Otherwise download the file(s) from the quantizer's Hugging Face repo and create the model with a Modelfile that adds Ollama's built-in renderer and parser for that model ([tag choice](#config-tags)).
  - **The quantizers disagree about each other's numbers.** Unsloth estimates that IST Austria ran its Qwen3.8 27B math results once, with a smaller context budget, and that over 14 runs such builds recover 93-96% of the full model, not 100% [\[26\]](#ref-26). IST Austria's Qwen4 and Inkling cards average 3-10 runs for AIME25, GPQA-Diamond and LiveCodeBench; its Qwen4 card ran Terminal-Bench 2.1 and DeepSWE once [\[13\]](#ref-13)[\[21\]](#ref-21). Treat small differences between builds as noise.
  - These builds aren't ranked against the picks: their results use other benchmarks, run by the quantizer. Output-matching figures show how faithful a build is, not how well it does real work.
- **Est. tok/s**: estimated output speed, computed as 0.6 × memory bandwidth ÷ GB of weights read per token. It's a rough estimate, **never measured** (unsourced). The range runs from the slowest to the fastest machine in the tier. MLX and GGUF builds use the same formula; Ollama's reported MLX speed-up isn't added.
- **Builds (Macs only):** each model is ranked once, as its best build for the tier. Its score belongs to the model, so the build only changes fit and speed. The build that fits and is estimated fastest is listed, but an MLX build within 10% of it is listed instead, unless that would cost the pick its 15 tok/s on any machine. Ranking uses the fastest build's speed, so the choice of build never moves a pick down. The Model reference lists the other build of each model.
- **Ranking rules:**
  - Every pick must support tool calls in Ollama, fit on every machine in the tier, and reach about 15 tok/s on at least one of them.
  - **Context memory:** coding picks must fit their weights plus 64k of context, OpenCode's minimum [\[15\]](#ref-15). General picks on Macs up to 36 GB and on the Dells are fit on their weights and must leave room for at least Ollama's default 4k context [\[14\]](#ref-14); where 64k won't fit, [section 2](#config-context) gives the largest context that does.
  - Tool support means Ollama reports it: either the model has the `tools` badge, or its model file carries a chat template that handles tools, which Ollama 0.40 also counts as tool support and runs through llama.cpp's own template code [\[27\]](#ref-27)[\[28\]](#ref-28). Ornith 1.5 and Granite 4.2 qualify the second way. MLX builds get tool support from their Ollama tool-call parser, the same one as their GGUF build [\[27\]](#ref-27)[\[29\]](#ref-29).
  - Coding picks need TB ≥ 20.
  - **Tool-call bugs:** a model is excluded from coding when an Ollama maintainer has confirmed a bug in its Ollama tool-call **parser** (the code that turns the model's output into tool calls) that breaks or drops tool calls in normal use: they reproduced or acknowledged it, or linked their own fix. A confirmed bug elsewhere, such as in the code that writes earlier tool calls back into the prompt, is noted as a caution instead (see Flint and Gemma 4). Unconfirmed bug reports aren't listed. No model here has a confirmed parser bug that meets this exclusion rule. Before adopting a coding pick, run a short OpenCode session that reads, edits and runs code, and watch for failed or missing tool calls.
  - When two models are within 3 points (1 point for GS5, whose scores spread about a third as wide), the one that's faster on the tier's slowest machine ranks higher.
  - Each tier keeps at least one pick that's fast on every machine in it, if one exists.

## How the tiers are drawn

Each tier heading below lists the machines it covers.

- **Macs use unified memory.** A model must fit the smallest machine in its tier.
  - **Up to 36 GB:** for General use, a model's weights should take no more than about 60% of RAM (estimate). For coding, the weights plus the memory for 64k of context must fit in 80% of RAM, which assumes you raise macOS's GPU memory limit to about that ([section 3](#config-gpu-limit)); the rest is left for macOS and apps (estimate).
  - **48 GB and up:** for both use cases, the weights plus the memory for 64k of context must fit in RAM minus 16 GB, which keeps 16 GB for macOS and apps (estimate). Context memory is computed from each model's file at Ollama's default precision; hybrid models that keep context in only some layers need much less. Models above macOS's default GPU memory cap need the cap raised ([section 3](#config-gpu-limit)).
- **N-gram tables don't count as GPU memory.** `qwen4` and `qwen3.8-flash-next` carry a large n-gram embedding table that both of Ollama's engines leave memory-mapped from disk and read a few rows of per token: llama.cpp keeps it on the CPU, and Ollama's MLX runner maps it from the model files [\[30\]](#ref-30)[\[31\]](#ref-31). So fit and speed leave the table out (for `qwen4:35b-a3b-q4_K_M`, 23 GB of its 37 GB count), and the table needs only disk space and, ideally, spare RAM for the operating system to cache it (estimate). Ollama's MLX load check also leaves the table out [\[31\]](#ref-31).
- **18 GB and 24 GB Macs share a tier with 16 GB Macs.** A tier lists only models that fit every machine in it.
- **Base M1 Macs (8 and 16 GB) have their own tiers.** Their bandwidth is so low that they get different picks from other Macs with the same memory.
- **The Latitude 7350, Pro 14 Premium and Pro Max 16 have no discrete GPU, or only a 6-8 GB one.** Their RAM bandwidth is about 90-137 GB/s, versus 150-614 on Pro/Max Macs.
  - Small dense models and larger **MoE models** can reach usable speed on them. MoE (mixture of experts) means only a few billion parameters are read for each token.
  - Bandwidth figures: Apple specs [\[32\]](#ref-32); NVIDIA [\[33\]](#ref-33); Dell RAM speeds [\[34\]](#ref-34), with bandwidth computed as MT/s × 16 bytes, i.e. a 128-bit bus (estimate). Dell's manuals give the memory bus width as 64-bit; the report reads that as per channel, with two channels (unsourced). If the total bus is 64-bit, every Dell speed estimate that runs from system RAM halves. The base M1's ~67 GB/s isn't published by Apple; it's derived from Apple's "M2 has 50% more" (unsourced).
- **The Pro Max 16 Plus tiers depend on the GPU.**
  - A model runs entirely in VRAM if it's no bigger than VRAM minus 3 GB; its selected context must also fit in VRAM beside it. Only the 24 GB RTX PRO 5000 can hold a 27B dense model that way.
  - **Windows and Dell RAM:** a model run from system RAM must fit in RAM minus 10 GB (estimate); that includes the selected context.
  - Otherwise Ollama splits the model between the GPU and system RAM, and RAM speed sets the pace.

------------------------------------------------------------------------

## Top models by tier

Each tier has one table per use case; ranks run 1-5 within each. Windows tables list GGUF builds. Mac tables list each model's best build for the tier, GGUF or MLX ([builds](#how-to-read-this), [tag choice](#config-tags)): MLX tags end in `-nvfp4` or `-int4`, except `flint:40b-a2b-gguf-nvfp4`, which is GGUF; every other tag is GGUF. Builds are 4-bit except `granite4:1b-h-q8_0` (8-bit; it has no 4-bit GGUF tag). General tables also show each model's LMArena rating, for reference only; a dash means LMArena hasn't rated it ([how to read this](#how-to-read-this)).

### MacBook Pro M1, 8 GB {#tier-mac-m1-8}

**Confidence:** General scores are from Artificial Analysis. Coding has no qualifying local pick. All speeds are estimates, not measurements on these machines.

**General use**

| \# | Model | Score | Est. tok/s | Equivalent paid model | LMArena |
|:---|:---|:---|:---|:---|:---|
| 1 | `qwen3:4b-thinking-2507-q4_K_M` | GS 16.6 | ~16 | GPT-6 Luna (Non-reasoning) | — |
| 2 | `granite4.2:3b-q4_K_M` | GS 12.5 | ~18 | GPT-5.4 nano (Non-reasoning), deprecated | 1290 ±12 |
| 3 | `granite4:1b-h-q8_0` | GS 5.7 | ~26 | GPT-4.1 nano, deprecated | — |
| 4 | `minicpm-v4.6:q4_K_M` | GS 5.7 | ~25 | GPT-4.1 nano, deprecated | — |
| 5 | `qwen3.5:2b-q4_K_M` | GS 8.7 | ~21 | GPT-4.1 nano, deprecated | — |

**Agentic coding**

No pick.

- **Use a cloud model for agentic coding.** No coding candidate reaches the TB 20 floor and 15 tok/s on this chip.
- **`qwen3:4b-thinking-2507-q4_K_M` is \#1 for General** (GS 16.6), more than 3 points ahead of `granite4.2:3b-q4_K_M` (GS 12.5). Every pick here scores low (GS 5.7-16.6).
- **None of these picks has an LMArena rating**, except Granite 4.2 3B, which is near the bottom of the models here (1290 ±12) [\[11\]](#ref-11).
- **`granite4.2:3b-q4_K_M` has no `tools` badge in Ollama** but carries a tool-calling chat template in its model file, so Ollama supports tools with it [\[35\]](#ref-35)[\[27\]](#ref-27).
- **`minicpm-v4.6:q4_K_M` (General \#4)** (GS 5.7). It's a 1.6 GB model that also reads images, built on Qwen3.5-0.8B [\[36\]](#ref-36). It has no `tools` badge, but its model file's chat template handles tools, so Ollama supports tools with it [\[27\]](#ref-27).

------------------------------------------------------------------------

### Mac 8 GB: M2 / M3 {#tier-mac-8}

**Confidence:** General scores are from Artificial Analysis. Coding scores are from Artificial Analysis. All speeds are estimates, not measurements on these machines.

**General use**

| \# | Model | Score | Est. tok/s | Equivalent paid model | LMArena |
|:---|:---|:---|:---|:---|:---|
| 1 | `qwen3.5:4b-q4_K_M` | GS 27.6 | ~18 | GPT-5.6 Terra (Non-reasoning), deprecated | — |
| 2 | `qwen3:4b-thinking-2507-q4_K_M` | GS 16.6 | ~24 | GPT-6 Luna (Non-reasoning) | — |
| 3 | `granite4.2:3b-q4_K_M` | GS 12.5 | ~27 | GPT-5.4 nano (Non-reasoning), deprecated | 1290 ±12 |
| 4 | `qwen3.5:2b-q4_K_M` | GS 8.7 | ~31 | GPT-4.1 nano, deprecated | — |
| 5 | `nemotron-3-nano:4b-nvfp4` | GS 10.5 | ~20 | Grok 4 Fast (Non-reasoning), deprecated | — |

**Agentic coding**

| \# | Model | Score | Est. tok/s | Equivalent paid model |
|:---|:---|:---|:---|:---|
| 1 | `qwen3.5:4b-q4_K_M` | TB 25.8 | ~18 | Gemini 2.5 Pro, deprecated |

- **Agentic coding is weak here.** `qwen3.5:4b-q4_K_M` is the only model above the TB 20 floor (≈ Gemini 2.5 Pro). Consider a cloud model for serious coding work.
- **`qwen3.5:4b-q4_K_M` is \#1 for General** (GS 27.6), more than 10 points ahead of every other pick. Picks 2-5 score GS 8.7-16.6.
- **`nemotron-3-nano:4b-nvfp4` (General \#5, GS 10.5)** It's NVIDIA's 4B hybrid Mamba-2 model; its MLX build (2.9 GB) is within 10% of the GGUF build `nemotron-3-nano:4b-q4_K_M` (2.8 GB), so the MLX build is listed. `qwen3.5:2b-q4_K_M` ranks above it because they're within 3 points and the 2B is faster.
- **The Qwen 3.5 4B and 2B picks are GGUF builds:** their MLX builds (`-nvfp4`, 4.0 and 2.5 GB) are more than 10% bigger, so slower.

------------------------------------------------------------------------

### MacBook Pro M1, 16 GB {#tier-mac-m1-16}

**Confidence:** General scores are from Artificial Analysis. Coding has no qualifying local pick. All speeds are estimates, not measurements on these machines.

**General use**

| \# | Model | Score | Est. tok/s | Equivalent paid model | LMArena |
|:---|:---|:---|:---|:---|:---|
| 1 | `qwen3:4b-thinking-2507-q4_K_M` | GS 16.6 | ~16 | GPT-6 Luna (Non-reasoning) | — |
| 2 | `granite4.2:3b-q4_K_M` | GS 12.5 | ~18 | GPT-5.4 nano (Non-reasoning), deprecated | 1290 ±12 |
| 3 | `granite4:1b-h-q8_0` | GS 5.7 | ~26 | GPT-4.1 nano, deprecated | — |
| 4 | `minicpm-v4.6:q4_K_M` | GS 5.7 | ~25 | GPT-4.1 nano, deprecated | — |
| 5 | `qwen3.5:2b-q4_K_M` | GS 8.7 | ~21 | GPT-4.1 nano, deprecated | — |

**Agentic coding**

No pick.

**Third-party quantized builds (experimental)**

| Build | Quantization of | Size | Est. tok/s | Fits | Adjusted score | Quantizer's results on this build | Install |
|:---|:---|:---|:---|:---|:---|:---|:---|
| `unsloth/Qwen4-35B-A3B-GGUF:UD-IQ1_M` | `qwen4:35b-a3b`, Unsloth UD-IQ1_M | 22.3 GB | ~44 | coding (64k) | — | Accuracy 93.4% against 95.3% for the full model on GSM8K, MATH-500, CRUXEval-O and MMLU-Pro (300 questions, 4 samples each; effort not stated) | download + Modelfile |
| `slimlim/Inkling-2-Mini-GSQ-RCO-Q2_K_XL:latest` | `inkling-2-mini`, GSQ-RCO Q2_K_XL (3.0 bits) | 9.8 GB | ~20 | coding (64k) | — | 98.0% of the full model's AIME25, GPQA-Diamond and LiveCodeBench average, at Xhigh effort; no Terminal-Bench score | `slimlim/Inkling-2-Mini-GSQ-RCO-Q2_K_XL:latest` |
| `unsloth/Qwen4-35B-A3B-GGUF:UD-IQ1_S` | `qwen4:35b-a3b`, Unsloth UD-IQ1_S | 21.3 GB | ~49 | coding (64k) | — | Accuracy 89.6% against 95.3% for the full model on GSM8K, MATH-500, CRUXEval-O and MMLU-Pro (300 questions, 4 samples each; effort not stated) | download + Modelfile |
| `unsloth/Inkling-2-Mini-GGUF:UD-Q2_K_XL` | `inkling-2-mini`, Unsloth UD-Q2_K_XL | 9.8 GB | ~20 | coding (64k) | — | Mean KL divergence 0.0595, top-1 agreement 91.6% against Unsloth's full-precision reference (original NVFP4 experts, BF16 elsewhere) | `robit/inkling-2-mini:q2-k-xl` |

- **Use a cloud model for agentic coding.** No coding candidate reaches both the TB 20 floor and 15 tok/s on this chip. The fastest one, `qwen3.5:4b-q4_K_M`, estimates about 12 tok/s.
- **This machine has its own tier because the base M1 is slow** (~67 GB/s, unsourced).
- **General picks are the same as on the M1 8 GB**; with 16 GB they have room for a 64k context ([section 2](#config-context)).
- **Unsloth's 1-bit Qwen4 builds (`UD-IQ1_M`, `UD-IQ1_S`) fit for coding but have no coding score of their own,** so they aren't picks, and the cloud advice above stands. They keep their 11.5 GB n-gram table on disk [\[22\]](#ref-22); with the weights, that's more than 16 GB of RAM, so many of the per-token table reads may go to the SSD; how much that slows them is unmeasured. Unsloth found such small builds sometimes loop and advises `min_p` 0.01 and `presence_penalty` 1.5 for them [\[22\]](#ref-22): add `PARAMETER min_p 0.01` and `PARAMETER presence_penalty 1.5` to the Modelfile.

------------------------------------------------------------------------

### Mac 16-24 GB: M1 Pro / M2 / M2 Pro / M3 / M3 Pro / M4 / M4 Pro / M5 / M5 Pro / M6 {#tier-mac-16-24}

**Confidence:** General scores are from Artificial Analysis. Coding includes vendor-reported scores; see (vendor) in the table. All speeds are estimates, not measurements on these machines.

**General use**

| \# | Model | Score | Est. tok/s | Equivalent paid model | LMArena |
|:---|:---|:---|:---|:---|:---|
| 1 | `qwen3.5:9b-q4_K_M` | GS 33.3 | 9-28 | GPT-5.4 nano (Medium), deprecated | — |
| 2 | `gemma4:12b-nvfp4` | GS 31.7 | 8-24 | Claude 4.5 Haiku (Reasoning), deprecated | — |
| 3 | `qwen3.5:4b-q4_K_M` | GS 27.6 | 18-55 | GPT-5.6 Terra (Non-reasoning), deprecated | — |
| 4 | `granite4.2:8b-q4_K_M` | GS 21.5 | 11-34 | GPT-6 Luna (Non-reasoning) | 1290 ±11 |
| 5 | `qwen3:4b-thinking-2507-q4_K_M` | GS 16.6 | 24-74 | GPT-6 Luna (Non-reasoning) | — |

**Agentic coding**

| \# | Model | Score | Est. tok/s | Equivalent paid model |
|:---|:---|:---|:---|:---|
| 1 | `ornith-1.5:9b` | TB 46.2 (vendor) | 9-28 | Claude 4.5 Haiku (Reasoning), deprecated, low confidence |
| 2 | `ornith:9b-q4_K_M` | TB 43.1 (vendor) | 11-33 | GPT-5.6 Luna (Low), deprecated, low confidence |
| 3 | `qwen3.5:9b-q4_K_M` | TB 29.2 | 9-28 | Gemini 2.5 Pro, deprecated |
| 4 | `qwen3.5:4b-q4_K_M` | TB 25.8 | 18-55 | Gemini 2.5 Pro, deprecated |
| 5 | `gemma4:12b-nvfp4` | TB 27.3 | 8-24 | Gemini 2.5 Pro, deprecated |

**Third-party quantized builds (experimental)**

| Build | Quantization of | Size | Est. tok/s | Fits | Adjusted score | Quantizer's results on this build | Install |
|:---|:---|:---|:---|:---|:---|:---|:---|
| `unsloth/Qwen4-35B-A3B-GGUF:UD-IQ1_M` | `qwen4:35b-a3b`, Unsloth UD-IQ1_M | 22.3 GB | 66-204 | coding (64k) | — | Accuracy 93.4% against 95.3% for the full model on GSM8K, MATH-500, CRUXEval-O and MMLU-Pro (300 questions, 4 samples each; effort not stated) | download + Modelfile |
| `slimlim/Inkling-2-Mini-GSQ-RCO-Q2_K_XL:latest` | `inkling-2-mini`, GSQ-RCO Q2_K_XL (3.0 bits) | 9.8 GB | 30-92 | coding (64k) | — | 98.0% of the full model's AIME25, GPQA-Diamond and LiveCodeBench average, at Xhigh effort; no Terminal-Bench score | `slimlim/Inkling-2-Mini-GSQ-RCO-Q2_K_XL:latest` |
| `unsloth/Qwen4-35B-A3B-GGUF:UD-IQ1_S` | `qwen4:35b-a3b`, Unsloth UD-IQ1_S | 21.3 GB | 74-226 | coding (64k) | — | Accuracy 89.6% against 95.3% for the full model on GSM8K, MATH-500, CRUXEval-O and MMLU-Pro (300 questions, 4 samples each; effort not stated) | download + Modelfile |
| `unsloth/gemma-4-12B-it-qat-GGUF:UD-Q4_K_XL (QAT)` | `gemma4:12b`, Unsloth UD-Q4_K_XL conversion of Google's QAT release | 6.7 GB | 9-27 | General and coding (64k) | — | Mean KL divergence 0.133, top-1 agreement 88.8% against Google's BF16 QAT checkpoint (named in Unsloth's text, not its table) | `fynnhaupt2/unsloth-gemma-4-12b-it-qat-gguf:UD-Q4_K_XL` |
| `unsloth/Inkling-2-Mini-GGUF:UD-Q2_K_XL` | `inkling-2-mini`, Unsloth UD-Q2_K_XL | 9.8 GB | 30-92 | coding (64k) | — | Mean KL divergence 0.0595, top-1 agreement 91.6% against Unsloth's full-precision reference (original NVFP4 experts, BF16 elsewhere) | `robit/inkling-2-mini:q2-k-xl` |

- **`gemma4:12b-nvfp4` is an MLX build**, 7.7 GB against 7.2 GB for its GGUF build `gemma4:12b-it-qat`. They're within 10%, so the MLX build is listed; the estimate is up to about 2 tok/s lower than the GGUF build's. The GGUF build is a plain Q4_0 conversion of Google's QAT release; see the Windows 32 GB notes.
- **Check Gemma 4 tool calls.** Malformed arguments can cause a call to fail or disappear. See [Watched issues](#watched-issues).
- **`qwen3.5:9b-q4_K_M` is listed as its GGUF build** (6.6 GB). Its MLX build `qwen3.5:9b-nvfp4` (7.2 GB) is within 10%, but on the M6 with 24 GB it would estimate under 15 tok/s, where the GGUF build estimates just over 15. One report says `gemma4:12b-mlx` (the same weights as `12b-nvfp4`) generates more slowly than the larger `gemma4:26b-mlx` ([\#17362](https://github.com/ollama/ollama/issues/17362), unconfirmed); if Gemma 12B is slow on your Mac, use `gemma4:12b-it-qat`.
- **`qwen3.5:9b-q4_K_M` is \#1 for General** (GS 33.3), and `gemma4:12b-nvfp4` is \#2 (GS 31.7), more than 3 points ahead of the faster `qwen3.5:4b-q4_K_M` (GS 27.6).
- **`qwen3:4b-thinking-2507-q4_K_M` is General \#5** (GS 16.6). `granite4.2:8b-q4_K_M` (\#4) has a tool-calling chat template but no `tools` badge [\[27\]](#ref-27).
- **On base M2/M3/M4 chips, the 8B, 9B and 12B models estimate 8-14 tok/s.** `qwen3.5:4b-q4_K_M` and `qwen3:4b-thinking-2507-q4_K_M` are fast on every machine in this tier.
- **LMArena rates only Granite 4.2 8B here** (1290 ±11) [\[11\]](#ref-11).
- **Both Ornith picks are ranked on vendor scores, not independent ones.**
- **Unsloth's 1-bit Qwen4 builds (`UD-IQ1_M`, `UD-IQ1_S`) keep their 11.5 GB n-gram table on disk** [\[22\]](#ref-22). With the weights, that's more than the RAM of the 16 and 18 GB Macs, so many of the per-token table reads may go to the SSD there; how much that slows them is unmeasured. Unsloth found such small builds sometimes loop and advises `min_p` 0.01 and `presence_penalty` 1.5 for them [\[22\]](#ref-22): add `PARAMETER min_p 0.01` and `PARAMETER presence_penalty 1.5` to the Modelfile.

------------------------------------------------------------------------

### Mac 32-36 GB: M1 Pro / M1 Max / M2 Pro / M2 Max / M3 Pro / M3 Max / M4 / M4 Max / M5 / M5 Max / M6 {#tier-mac-32-36}

**Confidence:** General scores are from Artificial Analysis. Coding includes vendor-reported scores; see (vendor) in the table. All speeds are estimates, not measurements on these machines.

**General use**

| \# | Model | Score | Est. tok/s | Equivalent paid model | LMArena |
|:---|:---|:---|:---|:---|:---|
| 1 | `qwen3.5:27b-int4` | GS 41.8 | 4-17 | Claude Haiku 5.5 (Low) | 1409 ±4 |
| 2 | `muse-glimmer:30b-nvfp4` | GS 42.4 | 4-16 | Claude Haiku 5.5 (Low) | 1425 ±10 |
| 3 | `qwen3.6:27b-q4_K_M` | GS 41.2 | 4-16 | Claude Haiku 5.5 (Low) | — |
| 4 | `gemma4:26b-nvfp4` | GS 34.8 | 29-111 | GPT-5.5 Instant (June 2026) | 1438 ±7 |
| 5 | `qwen3.5:9b-q4_K_M` | GS 33.3 | 11-42 | GPT-5.4 nano (Medium), deprecated | — |

**Agentic coding**

| \# | Model | Score | Est. tok/s | Equivalent paid model |
|:---|:---|:---|:---|:---|
| 1 | `ornith-1.5:35b` | TB 67.8 (vendor) | 37-142 | GPT-5.6 Luna (High), deprecated, low confidence |
| 2 | `flint-1.1:40b-a2b-nvfp4` | TB 64.5 (vendor) | 49-186 | GPT-5.5 (Low), deprecated, low confidence |
| 3 | `ornith:35b-q4_K_M` | TB 64.2 (vendor) | 40-152 | GPT-5.5 (Low), deprecated, low confidence |
| 4 | `qwen3.8:27b-nvfp4` | TB 65.2 | 4-15 | GPT-5.5 (Low), deprecated |
| 5 | `qwen4:35b-a3b-q4_K_M` | TB 61.8 (third-party) | 38-144 | GPT-5.6 Terra (Low), deprecated, low confidence |

**Third-party quantized builds (experimental)**

| Build | Quantization of | Size | Est. tok/s | Fits | Adjusted score | Quantizer's results on this build | Install |
|:---|:---|:---|:---|:---|:---|:---|:---|
| `fabricaai/qwen4-gsq:iq3_s-bf16` | `qwen4:35b-a3b`, GSQ-RCO IQ3_S (3.5 bits), plus the n-gram table at BF16 (41 GB, kept off the GPU) | 57.6 GB | 52-199 | General and coding (64k) | TB 59.6 (third-party) | Terminal-Bench 2.1 59.6 (Terminus 2, one run) against 61.8 for the full model; 98.4% of the full model's five-benchmark average; all at Xhigh effort | `fabricaai/qwen4-gsq:iq3_s-bf16` |
| `unsloth/Qwen4-35B-A3B-GGUF:UD-IQ4_XS` | `qwen4:35b-a3b`, Unsloth UD-IQ4_XS | 32.0 GB | 42-161 | coding (64k) | — | Accuracy 95.2% against 95.3% for the full model on GSM8K, MATH-500, CRUXEval-O and MMLU-Pro (300 questions, 4 samples each; effort not stated) | download + Modelfile |
| `slimlim/Inkling-2-Mini-GSQ-RCO-Q2_K_XL:latest` | `inkling-2-mini`, GSQ-RCO Q2_K_XL (3.0 bits) | 9.8 GB | 36-138 | General and coding (64k) | — | 98.0% of the full model's AIME25, GPQA-Diamond and LiveCodeBench average, at Xhigh effort; no Terminal-Bench score | `slimlim/Inkling-2-Mini-GSQ-RCO-Q2_K_XL:latest` |
| `unsloth/gemma-4-26B-A4B-it-qat-GGUF:UD-Q4_K_XL (QAT)` | `gemma4:26b-a4b`, Unsloth UD-Q4_K_XL conversion of Google's QAT release | 14.2 GB | 33-126 | General and coding (64k) | — | Mean KL divergence 0.098, top-1 agreement 85.6% against Google's BF16 QAT checkpoint (named in Unsloth's text, not its table) | download + Modelfile |
| `unsloth/Inkling-2-Mini-GGUF:UD-Q4_K_XL` | `inkling-2-mini`, Unsloth UD-Q4_K_XL | 18.3 GB | 19-74 | General and coding (64k) | — | Mean KL divergence 0.0107, top-1 agreement 98.0% against Unsloth's full-precision reference (original NVFP4 experts, BF16 elsewhere) | `robit/inkling-2-mini:q4-k-xl` |

- **`qwen3.5:9b-q4_K_M` is General \#5** (GS 33.3). It estimates 11-42 tok/s, faster than the dense 27B and 30B picks. It's listed as its GGUF build because on the M6 with 32 GB the GGUF build estimates just over 15 tok/s and the MLX build `qwen3.5:9b-nvfp4` just under.
- **`flint-1.1:40b-a2b-nvfp4` (coding \#2) is Recursive's Flint 1.1**, the same 39.8B MoE base as Flint 1.0 with new post-training for coding and tool use [\[12\]](#ref-12). It's a MoE with about 2.5B active, so it's fast on every machine here (49-186 tok/s), unlike the dense coding picks. It ranks above `ornith:35b-q4_K_M` (TB 64.2) because they're within 3 points and Flint is faster.
- **Flint 1.1's score is its vendor's, for the full-precision model:** TB 64.5 with Terminus 2, AA's agent [\[12\]](#ref-12). Recursive publishes no Terminal-Bench score for a 4-bit build. It reports that NVFP4 (simulated in BF16) cost 1.2 points of solve rate, averaged over six coding agents, against 3.4 points for Flint 1.0 [\[12\]](#ref-12). Its weights plus 64k of context (25.5 GB, estimate) only just fit 80% of a 32 GB Mac, so they need the raised GPU memory limit ([section 3](#config-gpu-limit)); its GGUF build `flint-1.1:40b-a2b-q4_K_M` (24 GB) plus context doesn't fit (estimate).
- **Watch [\#19191](https://github.com/ollama/ollama/issues/19191) with Flint.** In the report, after one tool call with a whole-number argument (a timeout in milliseconds), later calls return that argument as a string, `"30000.0"`, and an agent that checks arguments against the tool's schema rejects every such call. The reporter traces it to Ollama's `flint` renderer, which writes earlier arguments back into the prompt as decimals. An Ollama collaborator has opened a fix that says it fixes this report ([PR 19252](https://github.com/ollama/ollama/pull/19252), not merged as of 2026-12-11). Flint 1.1 uses the same `flint` renderer [\[29\]](#ref-29). Until a release ships the fix, test Flint in OpenCode before relying on it.
- **General: `qwen3.5:27b-int4` is \#1** (GS 41.8). This MLX build is 16 GB, smaller than the 17-18 GB of the other dense picks, so it's slightly faster, and it ranks above `qwen3.6:27b-q4_K_M` (GS 41.2) and `muse-glimmer:30b-nvfp4` (GS 42.4), which are within 3 points.
- **On LMArena, `gemma4:26b-nvfp4` rates as well as the top General picks** (1438 ±7; Muse 1425 ±10, close to it; `qwen3.5:27b` 1409 ±4, clearly lower), though its GS is lower [\[11\]](#ref-11). For writing and chat it's a strong choice, and it's the fast one.
- **`qwen3.6:27b` is listed as its GGUF build here.** Its MLX build `qwen3.6:27b-nvfp4` (19 GB) would estimate under 15 tok/s on every machine in this tier.
- **The dense 27B and 30B picks estimate 15+ tok/s only on the M5 Max, and `qwen3.5:27b-int4` also on the M4 Max.** Expect about 4-15 on the other chips.
- **Coding picks here assume the raised GPU memory limit** ([section 3](#config-gpu-limit)): each needs its weights plus 64k of context, 21-26 GB (estimate), within 80% of RAM. With that limit, the two Ornith 35B MoE models and Flint 1.1 fit and lead coding on their vendors' scores [\[6\]](#ref-6)[\[12\]](#ref-12). They're the fast options (37-186 tok/s).
- **`qwen4:35b-a3b-q4_K_M` is coding \#5** (TB 61.8, third-party) and fast on every machine here (38-144 tok/s). Without its n-gram table it needs 23 GB plus 64k of context, so it needs the raised GPU memory limit. The MLX build plus context (25.7 GB, estimate) is just over 80% of a 32 GB Mac. See the Mac 128 GB notes for its effort setting and cautions.
- **The third-party `fabricaai/qwen4-gsq:iq3_s-bf16` build keeps its 41 GB n-gram table on disk**, more than these Macs' RAM, so many of the per-token table reads may go to the SSD; how much that slows it is unmeasured.
- **Watch MLX builds on 32 GB Macs.** Two open reports, neither confirmed: [\#18131](https://github.com/ollama/ollama/issues/18131) (`qwen3.8:27b-mlx`, the same weights as `qwen3.8:27b-nvfp4`, swapping heavily during agent sessions because of MLX's prompt cache) and [\#18269](https://github.com/ollama/ollama/issues/18269) (`muse-glimmer:30b-mlx` getting stuck in "Stopping..." on a 32 GB Mac). If an MLX build swaps heavily or stalls, use the GGUF build of the same model instead: `qwen3.5:27b-q4_K_M`, `muse-glimmer:30b-q4_K_M`, `gemma4:26b-a4b-it-qat` or `qwen3.8:27b-q4_K_M`.
- **`gemma4:26b-nvfp4` is the fast option for General use** (29-111 tok/s), a MoE with 4B active.
- **Check Gemma 4 tool calls.** Malformed arguments can cause a call to fail or disappear. See [Watched issues](#watched-issues).

------------------------------------------------------------------------

### Mac 48-96 GB: M1 Max / M2 Max / M3 Max / M4 Pro / M4 Max / M5 Pro / M5 Max {#tier-mac-48-96}

**Confidence:** General scores are from Artificial Analysis. Coding includes vendor-reported scores; see (vendor) in the table. All speeds are estimates, not measurements on these machines.

**General use**

| \# | Model | Score | Est. tok/s | Equivalent paid model | LMArena |
|:---|:---|:---|:---|:---|:---|
| 1 | `inkling-2-mini:26b-a5b-nvfp4` | GS5 15.7 | 40-89 | Claude Haiku 5.5 (Medium) | 1368 ±7 |
| 2 | `qwen4:35b-a3b-nvfp4` | GS5 11.0 | 80-181 | Gemini 3.5 Flash-Lite | — |
| 3 | `muse-glimmer:30b-nvfp4` | GS5 9.4 | 9-21 | GPT-6 Luna (Low) | 1425 ±10 |
| 4 | `qwen3.8:27b-nvfp4` | GS5 8.7 | 9-20 | Gemini 3.1 Flash-Lite, deprecated | 1435 ±4 |
| 5 | `qwen3.6:35b-a3b-nvfp4` | GS5 6.8 | 83-186 | GPT-6 Luna (Non-reasoning) | — |

**Agentic coding**

| \# | Model | Score | Est. tok/s | Equivalent paid model |
|:---|:---|:---|:---|:---|
| 1 | `ornith-1.5:35b` | TB 67.8 (vendor) | 84-190 | GPT-5.6 Luna (High), deprecated, low confidence |
| 2 | `flint-1.1:40b-a2b-nvfp4` | TB 64.5 (vendor) | 111-249 | GPT-5.5 (Low), deprecated, low confidence |
| 3 | `ornith:35b-q4_K_M` | TB 64.2 (vendor) | 90-203 | GPT-5.5 (Low), deprecated, low confidence |
| 4 | `qwen3.8:27b-nvfp4` | TB 65.2 | 9-20 | GPT-5.5 (Low), deprecated |
| 5 | `qwen4:35b-a3b-nvfp4` | TB 61.8 (third-party) | 80-181 | GPT-5.6 Terra (Low), deprecated, low confidence |

**Third-party quantized builds (experimental)**

| Build | Quantization of | Size | Est. tok/s | Fits | Adjusted score | Quantizer's results on this build | Install |
|:---|:---|:---|:---|:---|:---|:---|:---|
| `fabricaai/qwen4-gsq:iq3_s-bf16` | `qwen4:35b-a3b`, GSQ-RCO IQ3_S (3.5 bits), plus the n-gram table at BF16 (41 GB, kept off the GPU) | 57.6 GB | 118-265 | General and coding (64k) | TB 59.6 (third-party) | Terminal-Bench 2.1 59.6 (Terminus 2, one run) against 61.8 for the full model; 98.4% of the full model's five-benchmark average; all at Xhigh effort | `fabricaai/qwen4-gsq:iq3_s-bf16` |
| `slimlim/Inkling-2-Mini-GSQ-RCO-Q2_K_XL:latest` | `inkling-2-mini`, GSQ-RCO Q2_K_XL (3.0 bits) | 9.8 GB | 82-184 | General and coding (64k) | — | 98.0% of the full model's AIME25, GPQA-Diamond and LiveCodeBench average, at Xhigh effort; no Terminal-Bench score | `slimlim/Inkling-2-Mini-GSQ-RCO-Q2_K_XL:latest` |
| `unsloth/Qwen4-35B-A3B-GGUF:UD-Q5_K_S` | `qwen4:35b-a3b`, Unsloth UD-Q5_K_S | 41.3 GB | 76-170 | General and coding (64k) | — | Accuracy 95.3% against 95.3% for the full model on GSM8K, MATH-500, CRUXEval-O and MMLU-Pro (300 questions, 4 samples each; effort not stated) | download + Modelfile |
| `unsloth/Inkling-2-Mini-GGUF:UD-Q4_K_XL` | `inkling-2-mini`, Unsloth UD-Q4_K_XL | 18.3 GB | 44-99 | General and coding (64k) | — | Mean KL divergence 0.0107, top-1 agreement 98.0% against Unsloth's full-precision reference (original NVFP4 experts, BF16 elsewhere) | `robit/inkling-2-mini:q4-k-xl` |
| `unsloth/gemma-4-12B-it-qat-GGUF:UD-Q4_K_XL (QAT)` | `gemma4:12b`, Unsloth UD-Q4_K_XL conversion of Google's QAT release | 6.7 GB | 24-55 | General and coding (64k) | — | Mean KL divergence 0.133, top-1 agreement 88.8% against Google's BF16 QAT checkpoint (named in Unsloth's text, not its table) | `fynnhaupt2/unsloth-gemma-4-12b-it-qat-gguf:UD-Q4_K_XL` |

- **Every pick here is an MLX build where the model has one.** The Ornith 35B models have no MLX build.
- **`flint-1.1:40b-a2b-nvfp4` (coding \#2) is the fastest coding pick here.** Its score is the vendor's for the BF16 model; see the Mac 32-36 GB notes.
- **Use the extra memory for a 128k context window, not a bigger quantization.** A bigger quantization like `q8_0` or `mxfp8` is slower, and AA has no scores that show what it gains.
- **General is ranked on GS5 here** ([how to read this](#how-to-read-this)). `inkling-2-mini:26b-a5b-nvfp4` (GS5 15.7) leads by 4.7 points; `qwen4:35b-a3b-nvfp4` is \#2 (GS5 11.0), at 80-181 tok/s; see the Mac 128 GB notes for its effort setting and cautions. The other picks score GS5 6.8-9.4.
- **`inkling-2-mini` is Thinking Machines' 26.4B MoE with 3.4B active parameters per pass.** 12 of its 24 layers run three times per token, which Thinking Machines counts as 5.4B effective active parameters [\[10\]](#ref-10); the speed estimate uses 5.4B.
  - Its LMArena rating (1368 ±7) is clearly below Muse Glimmer and Qwen3.8 27B (1425-1435), whose ranges don't overlap it [\[11\]](#ref-11).
  - Thinking Machines warns that it sometimes gets stuck in long reasoning loops, particularly when debugging code, and recommends limits on output tokens and agent turns [\[10\]](#ref-10).
  - The MLX build (20.2 GB) is listed because it's within 10% of the GGUF build `inkling-2-mini:26b-a5b-iq4_NL` (19 GB). If it stalls on your Mac, use the GGUF build.
- **The dense General picks (Muse Glimmer, Qwen3.8 27B) estimate 15+ tok/s only on the M4 Max and M5 Max.**
- **The MoE picks are the fast options:** `inkling-2-mini`, `qwen4` and `qwen3.6:35b-a3b-nvfp4` for general use (40-186 tok/s), and the two Ornith 35B models, Flint 1.1 and `qwen4` for coding (80-249).
- **The top three coding picks are ranked on their vendors' scores alone** [\[6\]](#ref-6)[\[12\]](#ref-12). Ornith's vendor ran its models on vLLM with an adjusted chat template, not on Ollama [\[6\]](#ref-6). `qwen3.8:27b-nvfp4` is the top pick with an independent score.
- **`ornith:35b-q4_K_M` ranks above `qwen3.8:27b-nvfp4`** because they're within 3 points and the MoE is much faster.
- **Two open reports concern `qwen3.6:35b-a3b` on MLX, neither confirmed:** [\#17426](https://github.com/ollama/ollama/issues/17426) (hangs while thinking on an M5 Pro, Ollama 0.32) and [\#15880](https://github.com/ollama/ollama/issues/15880) (thinking loop on an earlier build of `35b-a3b-nvfp4`; the tag has been rebuilt since, most recently on 2026-10-30, when it shrank to 23.1 GB [\[37\]](#ref-37)[\[29\]](#ref-29)). If it stalls, use `qwen3.6:35b-a3b-q4_K_M`.

------------------------------------------------------------------------

### Mac 128 GB: M3 Max / M4 Max / M5 Max {#tier-mac-128}

**Confidence:** General scores are from Artificial Analysis. Coding includes vendor-reported scores; see (vendor) in the table. All speeds are estimates, not measurements on these machines.

**General use**

| \# | Model | Score | Est. tok/s | Equivalent paid model | LMArena |
|:---|:---|:---|:---|:---|:---|
| 1 | `mistral-5-nano:95b-a7b-nvfp4` | GS5 24.3 | 63-97 | GPT-6.1 Terra (Low) | 1419 ±10 |
| 2 | `qwen3.8-flash-next:125b-a6b-nvfp4` | GS5 16.1 | 66-101 | Claude Haiku 5.5 (Medium) | — |
| 3 | `inkling-2-mini:26b-a5b-nvfp4` | GS5 15.7 | 58-89 | Claude Haiku 5.5 (Medium) | 1368 ±7 |
| 4 | `qwen4:35b-a3b-nvfp4` | GS5 11.0 | 118-181 | Gemini 3.5 Flash-Lite | — |
| 5 | `nemotron-3.5-super:120b-a12b-nvfp4` | GS5 8.5 | 30-46 | Gemini 3.1 Flash-Lite, deprecated | 1415 ±10 |

**Agentic coding**

| \# | Model | Score | Est. tok/s | Equivalent paid model |
|:---|:---|:---|:---|:---|
| 1 | `qwen3.8-flash-next:125b-a6b-nvfp4` | TB 86.1 | 66-101 | Claude Opus 5 (Medium), deprecated |
| 2 | `ornith-1.5:35b` | TB 67.8 (vendor) | 124-190 | GPT-5.6 Luna (High), deprecated, low confidence |
| 3 | `flint-1.1:40b-a2b-nvfp4` | TB 64.5 (vendor) | 162-249 | GPT-5.5 (Low), deprecated, low confidence |
| 4 | `ornith:35b-q4_K_M` | TB 64.2 (vendor) | 132-203 | GPT-5.5 (Low), deprecated, low confidence |
| 5 | `nemotron-3.5-super:120b-a12b-q4_K_M` | TB 66.7 (vendor) | 27-41 | GPT-5.5 (Low), deprecated, low confidence |

**Third-party quantized builds (experimental)**

| Build | Quantization of | Size | Est. tok/s | Fits | Adjusted score | Quantizer's results on this build | Install |
|:---|:---|:---|:---|:---|:---|:---|:---|
| `fabricaai/qwen4-gsq:iq3_s-bf16` | `qwen4:35b-a3b`, GSQ-RCO IQ3_S (3.5 bits), plus the n-gram table at BF16 (41 GB, kept off the GPU) | 57.6 GB | 173-265 | General and coding (64k) | TB 59.6 (third-party) | Terminal-Bench 2.1 59.6 (Terminus 2, one run) against 61.8 for the full model; 98.4% of the full model's five-benchmark average; all at Xhigh effort | `fabricaai/qwen4-gsq:iq3_s-bf16` |
| `slimlim/Inkling-2-Mini-GSQ-RCO-Q2_K_XL:latest` | `inkling-2-mini`, GSQ-RCO Q2_K_XL (3.0 bits) | 9.8 GB | 120-184 | General and coding (64k) | — | 98.0% of the full model's AIME25, GPQA-Diamond and LiveCodeBench average, at Xhigh effort; no Terminal-Bench score | `slimlim/Inkling-2-Mini-GSQ-RCO-Q2_K_XL:latest` |
| `unsloth/Qwen4-35B-A3B-GGUF:UD-Q5_K_S` | `qwen4:35b-a3b`, Unsloth UD-Q5_K_S | 41.3 GB | 111-170 | General and coding (64k) | — | Accuracy 95.3% against 95.3% for the full model on GSM8K, MATH-500, CRUXEval-O and MMLU-Pro (300 questions, 4 samples each; effort not stated) | download + Modelfile |
| `unsloth/NemoChonk-Nano-95B-A7B-Preview-GGUF:UD-Q4_K_XL` | `mistral-5-nano`, Unsloth UD-Q4_K_XL | 53.4 GB | 64-98 | General and coding (64k) | — | Mean KL divergence 0.0016, top-1 agreement 98.28% against Unsloth's lossless `UD-Q8_K_XL` reference (MXFP4 experts, BF16 elsewhere) | download + Modelfile |
| `unsloth/NemoChonk-Nano-95B-A7B-Preview-GGUF:UD-Q3_K_XL` | `mistral-5-nano`, Unsloth UD-Q3_K_XL | 49.9 GB | 68-105 | General and coding (64k) | — | Mean KL divergence 0.0081, top-1 agreement 96.28% against Unsloth's lossless `UD-Q8_K_XL` reference (MXFP4 experts, BF16 elsewhere) | download + Modelfile |

- **`mistral-5-nano:95b-a7b-nvfp4` leads General use** (GS5 24.3). Its 53.8 GB MLX build fits with 128k context (estimate). For the difference between AA's Max effort and Ollama's High default, and the commercial license conditions, see the [summary](#summary).
- **`qwen3.8-flash-next:125b-a6b-nvfp4` is coding \#1 and General \#2** (GS5 16.1, TB 86.1) [\[7\]](#ref-7). LMArena hasn't rated it.
  - At 105 GB it fits under the 16 GB-reserve rule. Ollama's MLX runner keeps the model's 26.8 GiB n-gram embedding table memory-mapped and moves only the rows each token uses onto the GPU, so about 70.8 GiB of weights are held in GPU memory [\[38\]](#ref-38). That's below the default GPU memory cap (estimate); check `ollama ps` ([section 3](#config-gpu-limit)).
  - It's an MLX build. Its GGUF build (120 GB, 85 GB without the n-gram table) also fits but estimates about 10% slower.
  - Watch [\#17778](https://github.com/ollama/ollama/issues/17778): `qwen3.8` models return HTTP 500 "no user query found in messages", mostly when the conversation overflows the context. An Ollama collaborator points to Ollama's server-side message pruning and suggests a larger context as the workaround. A fix from an outside contributor ([PR 17894](https://github.com/ollama/ollama/pull/17894)) is open, and an Ollama collaborator has opened [PR 19058](https://github.com/ollama/ollama/pull/19058) to keep the last user message when Ollama trims a long conversation; it isn't linked to the issue.
- **General is ranked on GS5 here** ([how to read this](#how-to-read-this)). `inkling-2-mini:26b-a5b-nvfp4` is \#3 (GS5 15.7), within 1 point of `qwen3.8-flash-next` but slower (58-89 against 66-101 tok/s). See the Mac 48-96 GB notes for its LMArena rating and cautions.
- **`qwen4:35b-a3b-nvfp4` is General \#4** (GS5 11.0) and the fastest General pick here (118-181 tok/s, estimate) [\[7\]](#ref-7). Its third-party coding score (TB 61.8) ranks \#6 or lower here.
  - It's Alibaba's Qwen4-35B-A3B: a 35B MoE with 3B active, plus a 20B n-gram embedding table and a 2B multi-token-prediction layer [\[39\]](#ref-39). Fit and speed leave the n-gram table out ([how the tiers are drawn](#how-the-tiers-are-drawn)).
  - General uses AA's High reasoning effort row [\[7\]](#ref-7), matching Ollama's default [\[19\]](#ref-19). The third-party coding run used Xhigh [\[13\]](#ref-13). LMArena hasn't rated it.
  - Two open reports, unconfirmed, describe the MLX build crashing: once, intermittently, during prompt processing ([\#20175](https://github.com/ollama/ollama/issues/20175)), and at the end of processing a 42k-token prompt on a 128 GB Mac (0.40.22, [\#20594](https://github.com/ollama/ollama/issues/20594)). If it crashes on your Mac, use the GGUF build `qwen4:35b-a3b-q4_K_M` (37 GB).
  - Another unconfirmed report describes the MLX build misreading its own context when several requests run at once, with `OLLAMA_NUM_PARALLEL=4`; one request at a time answered correctly, as did Unsloth's GGUF build of the model ([\#20402](https://github.com/ollama/ollama/issues/20402)). Keep `OLLAMA_NUM_PARALLEL=1` ([section 1](#config-server)).
- **`nemotron-3.5-super` uses a different build for each use case.**
  - General (\#5): the MLX build `120b-a12b-nvfp4` (80 GB) is smaller and faster than the GGUF build (90 GB); GS5 8.5 is AA's score for the model [\[7\]](#ref-7). It ships temperature 1 and top_p 0.95, like the GGUF build [\[29\]](#ref-29).
  - Coding: NVIDIA reports TB 60.8 for the NVFP4 build and 66.7 for the full BF16 model [\[40\]](#ref-40), run with Terminus 2, AA's agent [\[41\]](#ref-41). AA hasn't scored its Terminal-Bench. The 5.9-point gap is more than the 3 points that speed can make up, so coding lists `120b-a12b-q4_K_M` with NVIDIA's BF16 score. At 90 GB it's close to the default GPU memory cap ([section 3](#config-gpu-limit)).
- **The two Ornith 35B models and Flint 1.1 rank high in coding on vendor scores only**; see the Mac 32-36 GB and Mac 48-96 GB notes.

------------------------------------------------------------------------

### Dell Latitude 7350, 16 GB (Core Ultra U, Intel Graphics, no discrete GPU) {#tier-latitude}

**Confidence:** General scores are from Artificial Analysis. Coding scores are from Artificial Analysis. All speeds are estimates, not measurements on these machines.

**General use**

| \# | Model | Score | Est. tok/s | Equivalent paid model | LMArena |
|:---|:---|:---|:---|:---|:---|
| 1 | `qwen3.5:4b-q4_K_M` | GS 27.6 | ~18 | GPT-5.6 Terra (Non-reasoning), deprecated | — |
| 2 | `qwen3:4b-thinking-2507-q4_K_M` | GS 16.6 | ~25 | GPT-6 Luna (Non-reasoning) | — |
| 3 | `granite4.2:3b-q4_K_M` | GS 12.5 | ~27 | GPT-5.4 nano (Non-reasoning), deprecated | 1290 ±12 |
| 4 | `qwen3.5:2b-q4_K_M` | GS 8.7 | ~31 | GPT-4.1 nano, deprecated | — |
| 5 | `nemotron-3-nano:4b-q4_K_M` | GS 10.5 | ~22 | Grok 4 Fast (Non-reasoning), deprecated | — |

**Agentic coding**

| \# | Model | Score | Est. tok/s | Equivalent paid model |
|:---|:---|:---|:---|:---|
| 1 | `qwen3.5:4b-q4_K_M` | TB 25.8 | ~18 | Gemini 2.5 Pro, deprecated |

- **Agentic coding is weak here.** `qwen3.5:4b-q4_K_M` is the only model that passes both the TB 20 floor and the speed filter (≈ Gemini 2.5 Pro). Consider a cloud model for serious coding work.
- **`qwen3.5:4b-q4_K_M` is \#1 for General** (GS 27.6), more than 10 points ahead of the rest. Picks 2-5 score GS 8.7-16.6.
- **`nemotron-3-nano:4b-q4_K_M` (General \#5, GS 10.5)** is NVIDIA's 4B hybrid Mamba-2 model.
- Ollama runs the Intel iGPU through Vulkan, which is on by default when the backend is installed [\[42\]](#ref-42). Ollama's docs don't state Intel iGPU support on Windows (unverified).

------------------------------------------------------------------------

### Windows 32 GB: Dell Pro 14 Premium PA14250/PA14260 (no discrete GPU) · Dell Pro Max 16 MC16250 with RTX PRO 500 (6 GB), 1000 or 2000 (8 GB) · Dell Pro Precision 5 16 PW516261, integrated or RTX PRO 500/1000/2000 {#tier-win-32}

**Confidence:** General scores are from Artificial Analysis. Coding scores are from Artificial Analysis. All speeds are estimates, not measurements on these machines.

**General use**

| \# | Model | Score | Est. tok/s | Equivalent paid model | LMArena |
|:---|:---|:---|:---|:---|:---|
| 1 | `gemma4:26b-a4b-it-qat` | GS 34.8 | 22-34 | GPT-5.5 Instant (June 2026) | 1438 ±7 |
| 2 | `qwen3:30b-a3b-thinking-2507-q4_K_M` | GS 27.3 | 29-44 | GPT-5.6 Terra (Non-reasoning), deprecated | — |
| 3 | `qwen3.5:4b-q4_K_M` | GS 27.6 | 16-69 | GPT-5.6 Terra (Non-reasoning), deprecated | — |
| 4 | `north-mini-code-1.0:q4_K_M` | GS 19.8 | 29-44 | GPT-6 Luna (Non-reasoning) | — |
| 5 | `gpt-oss:20b` | GS 18.9 | 23-35 | GPT-6 Luna (Non-reasoning) | 1318 ±6 |

**Agentic coding**

| \# | Model | Score | Est. tok/s | Equivalent paid model |
|:---|:---|:---|:---|:---|
| 1 | `gemma4:26b-a4b-it-qat` | TB 39.0 | 22-34 | GPT-5.6 Luna (Non-reasoning), deprecated |
| 2 | `north-mini-code-1.0:q4_K_M` | TB 35.6 | 29-44 | GPT-5.5 Instant (June 2026) |
| 3 | `qwen3.5:4b-q4_K_M` | TB 25.8 | 16-69 | Gemini 2.5 Pro, deprecated |

**Third-party quantized builds (experimental)**

| Build | Quantization of | Size | Est. tok/s | Fits | Adjusted score | Quantizer's results on this build | Install |
|:---|:---|:---|:---|:---|:---|:---|:---|
| `fabricaai/qwen4-gsq:iq3_s-bf16` | `qwen4:35b-a3b`, GSQ-RCO IQ3_S (3.5 bits), plus the n-gram table at BF16 (41 GB, kept off the GPU) | 57.6 GB | 39-59 | General and coding (64k) | TB 59.6 (third-party) | Terminal-Bench 2.1 59.6 (Terminus 2, one run) against 61.8 for the full model; 98.4% of the full model's five-benchmark average; all at Xhigh effort | `fabricaai/qwen4-gsq:iq3_s-bf16` |
| `unsloth/Qwen4-35B-A3B-GGUF:UD-IQ4_XS` | `qwen4:35b-a3b`, Unsloth UD-IQ4_XS | 32.0 GB | 32-48 | General and coding (64k) | — | Accuracy 95.2% against 95.3% for the full model on GSM8K, MATH-500, CRUXEval-O and MMLU-Pro (300 questions, 4 samples each; effort not stated) | download + Modelfile |
| `slimlim/Inkling-2-Mini-GSQ-RCO-Q2_K_XL:latest` | `inkling-2-mini`, GSQ-RCO Q2_K_XL (3.0 bits) | 9.8 GB | 27-41 | General and coding (64k) | — | 98.0% of the full model's AIME25, GPQA-Diamond and LiveCodeBench average, at Xhigh effort; no Terminal-Bench score | `slimlim/Inkling-2-Mini-GSQ-RCO-Q2_K_XL:latest` |
| `unsloth/gemma-4-26B-A4B-it-qat-GGUF:UD-Q4_K_XL (QAT)` | `gemma4:26b-a4b`, Unsloth UD-Q4_K_XL conversion of Google's QAT release | 14.2 GB | 25-37 | General and coding (64k) | — | Mean KL divergence 0.098, top-1 agreement 85.6% against Google's BF16 QAT checkpoint (named in Unsloth's text, not its table) | download + Modelfile |
| `unsloth/Inkling-2-Mini-GGUF:UD-Q4_K_XL` | `inkling-2-mini`, Unsloth UD-Q4_K_XL | 18.3 GB | 14-22 | General and coding (64k) | — | Mean KL divergence 0.0107, top-1 agreement 98.0% against Unsloth's full-precision reference (original NVFP4 experts, BF16 elsewhere) | `robit/inkling-2-mini:q4-k-xl` |

- **`gemma4:26b-a4b-it-qat` is \#1 for both use cases** (GS 34.8, TB 39.0), and it also rates highest of these picks on LMArena (1438 ±7) [\[11\]](#ref-11).
- **Check Gemma 4 tool calls.** Malformed arguments can cause a call to fail or disappear. See [Watched issues](#watched-issues).
- **`north-mini-code-1.0:q4_K_M` (\#4) and `gpt-oss:20b` (\#5) are the other General picks**. `gpt-oss:20b` is OpenAI's 21B MoE with 3.6B active [\[43\]](#ref-43), in 4-bit MXFP4 (14 GB) [\[29\]](#ref-29).
- **On the Pro Max 16 and Pro Precision 5 16, only `qwen3.5:4b-q4_K_M` fits in VRAM, and only on the 8 GB cards.** Every other pick runs from system RAM.
- **The Dell Pro Precision 5 Series 16 (PW516261) is in this tier**, with 32 GB of LPDDR5x at 8533 MT/s and integrated graphics or an RTX PRO 500, 1000 or 2000 [\[44\]](#ref-44). Its faster memory (~137 GB/s, estimate assuming a 128-bit bus) gives it the top of each speed range, like the Pro 14 Premium. Whether it is the planned MC16260 isn't confirmed by Dell.
- **`north-mini-code-1.0:q4_K_M` is a coding MoE model trained on OpenCode and three other agent harnesses** [\[45\]](#ref-45).
- **Gemma 4's QAT tags are plain Q4_0 conversions.** `gemma4:26b-a4b-it-qat` and `gemma4:12b-it-qat` are byte-identical to Google's Q4_0 GGUF files as first released [\[46\]](#ref-46)[\[29\]](#ref-29). Unsloth reports that a plain Q4_0 conversion matches Google's QAT checkpoint poorly (its table doesn't name the reference; its text compares against the BF16 QAT checkpoint): top-1 agreement 70.2% for the 26B and 74.1% for the 12B, against 85.6% and 88.8% for its own conversion [\[24\]](#ref-24). Its files are the same size as these tags, but it doesn't name the file it measured. AA's scores are for Google's full model, not for this build [\[7\]](#ref-7). Unsloth's conversion is in this tier's third-party table.

------------------------------------------------------------------------

### Dell Pro Max 16 Plus MB16250, 64 GB, with RTX PRO 1000 or 2000 (8 GB), 3000 (12 GB) or 4000 (16 GB) {#tier-pm16p-8-16}

**Confidence:** General scores are from Artificial Analysis. Coding includes vendor-reported scores; see (vendor) in the table. All speeds are estimates, not measurements on these machines.

**General use**

| \# | Model | Score | Est. tok/s | Equivalent paid model | LMArena |
|:---|:---|:---|:---|:---|:---|
| 1 | `mistral-5-nano:95b-a7b-q4_K_M` | GS5 24.3 | 16-18 | GPT-6.1 Terra (Low) | 1419 ±10 |
| 2 | `inkling-2-mini:26b-a5b-iq4_NL` | GS5 15.7 | 16-18 | Claude Haiku 5.5 (Medium) | 1368 ±7 |
| 3 | `qwen4:35b-a3b-q4_K_M` | GS5 11.0 | 32-36 | Gemini 3.5 Flash-Lite | — |
| 4 | `qwen3.6:35b-a3b-q4_K_M` | GS5 6.8 | 30-34 | GPT-6 Luna (Non-reasoning) | — |
| 5 | `gemma4:26b-a4b-it-qat` | GS5 5.0 | 25-29 | GPT-6 Luna (Non-reasoning) | 1438 ±7 |

**Agentic coding**

| \# | Model | Score | Est. tok/s | Equivalent paid model |
|:---|:---|:---|:---|:---|
| 1 | `ornith-1.5:35b` | TB 67.8 (vendor) | 32-36 | GPT-5.6 Luna (High), deprecated, low confidence |
| 2 | `flint-1.1:40b-a2b-q4_K_M` | TB 64.5 (vendor) | 40-45 | GPT-5.5 (Low), deprecated, low confidence |
| 3 | `ornith:35b-q4_K_M` | TB 64.2 (vendor) | 34-38 | GPT-5.5 (Low), deprecated, low confidence |
| 4 | `qwen4:35b-a3b-q4_K_M` | TB 61.8 (third-party) | 32-36 | GPT-5.6 Terra (Low), deprecated, low confidence |
| 5 | `flint:40b-a2b-gguf-nvfp4` | TB 53.7 (vendor) | 43-48 | Gemini 3.5 Flash-Lite, low confidence |

**Third-party quantized builds (experimental)**

| Build | Quantization of | Size | Est. tok/s | Fits | Adjusted score | Quantizer's results on this build | Install |
|:---|:---|:---|:---|:---|:---|:---|:---|
| `fabricaai/qwen4-gsq:iq3_s-bf16` | `qwen4:35b-a3b`, GSQ-RCO IQ3_S (3.5 bits), plus the n-gram table at BF16 (41 GB, kept off the GPU) | 57.6 GB | 44-50 | General and coding (64k) | TB 59.6 (third-party) | Terminal-Bench 2.1 59.6 (Terminus 2, one run) against 61.8 for the full model; 98.4% of the full model's five-benchmark average; all at Xhigh effort | `fabricaai/qwen4-gsq:iq3_s-bf16` |
| `slimlim/Inkling-2-Mini-GSQ-RCO-Q2_K_XL:latest` | `inkling-2-mini`, GSQ-RCO Q2_K_XL (3.0 bits) | 9.8 GB | 31-268 | General and coding (64k) | — | 98.0% of the full model's AIME25, GPQA-Diamond and LiveCodeBench average, at Xhigh effort; no Terminal-Bench score | `slimlim/Inkling-2-Mini-GSQ-RCO-Q2_K_XL:latest` |
| `unsloth/Qwen4-35B-A3B-GGUF:UD-Q5_K_S` | `qwen4:35b-a3b`, Unsloth UD-Q5_K_S | 41.3 GB | 28-32 | General and coding (64k) | — | Accuracy 95.3% against 95.3% for the full model on GSM8K, MATH-500, CRUXEval-O and MMLU-Pro (300 questions, 4 samples each; effort not stated) | download + Modelfile |
| `unsloth/NemoChonk-Nano-95B-A7B-Preview-GGUF:UD-Q4_K_XL` | `mistral-5-nano`, Unsloth UD-Q4_K_XL | 53.4 GB | 16-18 | General and coding (64k) | — | Mean KL divergence 0.0016, top-1 agreement 98.28% against Unsloth's lossless `UD-Q8_K_XL` reference (MXFP4 experts, BF16 elsewhere) | download + Modelfile |
| `unsloth/NemoChonk-Nano-95B-A7B-Preview-GGUF:UD-Q3_K_XL` | `mistral-5-nano`, Unsloth UD-Q3_K_XL | 49.9 GB | 17-20 | General and coding (64k) | — | Mean KL divergence 0.0081, top-1 agreement 96.28% against Unsloth's lossless `UD-Q8_K_XL` reference (MXFP4 experts, BF16 elsewhere) | download + Modelfile |

- **Mistral 5 Nano leads General use** (GS5 24.3). All five General picks split their weights between GPU and system memory. Nano and Inkling 2 Mini have the lowest estimated speeds in this table. For Nano's reasoning effort and commercial license conditions, see the [summary](#summary).
- **For faster replies, Qwen4 ranks third** and has the highest estimated General speed. Gemma 4 has the highest LMArena rating among the rated picks here [\[11\]](#ref-11).
- **`flint-1.1:40b-a2b-q4_K_M` is coding \#2** (TB 64.5, vendor), above `ornith:35b-q4_K_M` (TB 64.2) because they're within 3 points and Flint is faster. It runs split between the GPU and system RAM on every GPU in this tier; as a MoE with about 2.5B active it still estimates 40-45 tok/s. See the Mac 32-36 GB notes for its score and [\#19191](https://github.com/ollama/ollama/issues/19191).
- **`flint:40b-a2b-gguf-nvfp4` (Flint 1.0) is coding \#5** (TB 53.7, vendor, for that NVFP4 build [\[47\]](#ref-47)) and the fastest coding pick here (43-48 tok/s).
- **`qwen4:35b-a3b-q4_K_M` is coding \#4** (TB 61.8, third-party), above Flint 1.0 because they're more than 3 points apart. It runs split between the GPU and system RAM on every GPU here. See the Mac 128 GB notes for its effort setting and cautions.
- **None of the five coding picks has an AA score.** Four are ranked on vendor scores (the two Ornith models and both Flint versions), all run with Terminus 2, AA's agent [\[6\]](#ref-6)[\[47\]](#ref-47)[\[12\]](#ref-12), and `qwen4` on a third-party score [\[13\]](#ref-13). Treat the coding ranks here as rough.
- **Gemma 4's score is for Google's full model** [\[7\]](#ref-7). The `gemma4:26b-a4b-it-qat` build is a Q4_0 conversion [\[46\]](#ref-46)[\[29\]](#ref-29). See the [Windows 32 GB notes](#tier-win-32) for Unsloth's comparison with the BF16 QAT checkpoint.
- **Check Gemma 4 tool calls.** Malformed arguments can cause a call to fail or disappear. See [Watched issues](#watched-issues).

------------------------------------------------------------------------

### Dell Pro Max 16 Plus MB16250, 64 GB, with RTX PRO 5000 (24 GB) {#tier-pm16p-24}

**Confidence:** General scores are from Artificial Analysis. Coding includes vendor-reported scores; see (vendor) in the table. All speeds are estimates, not measurements on these machines.

**General use**

| \# | Model | Score | Est. tok/s | Equivalent paid model | LMArena |
|:---|:---|:---|:---|:---|:---|
| 1 | `mistral-5-nano:95b-a7b-q4_K_M` | GS5 24.3 | 16-18 | GPT-6.1 Terra (Low) | 1419 ±10 |
| 2 | `inkling-2-mini:26b-a5b-iq4_NL` | GS5 15.7 | ~138 | Claude Haiku 5.5 (Medium) | 1368 ±7 |
| 3 | `qwen4:35b-a3b-q4_K_M` | GS5 11.0 | 32-36 | Gemini 3.5 Flash-Lite | — |
| 4 | `qwen3.8:27b-q4_K_M` | GS5 8.7 | ~30 | Gemini 3.1 Flash-Lite, deprecated | 1435 ±4 |
| 5 | `muse-glimmer:30b-q4_K_M` | GS5 9.4 | ~30 | GPT-6 Luna (Low) | 1425 ±10 |

**Agentic coding**

| \# | Model | Score | Est. tok/s | Equivalent paid model |
|:---|:---|:---|:---|:---|
| 1 | `ornith-1.5:35b` | TB 67.8 (vendor) | 32-36 | GPT-5.6 Luna (High), deprecated, low confidence |
| 2 | `flint-1.1:40b-a2b-q4_K_M` | TB 64.5 (vendor) | 40-45 | GPT-5.5 (Low), deprecated, low confidence |
| 3 | `ornith:35b-q4_K_M` | TB 64.2 (vendor) | 34-38 | GPT-5.5 (Low), deprecated, low confidence |
| 4 | `qwen3.8:27b-q4_K_M` | TB 65.2 | ~30 | GPT-5.5 (Low), deprecated |
| 5 | `qwen4:35b-a3b-q4_K_M` | TB 61.8 (third-party) | 32-36 | GPT-5.6 Terra (Low), deprecated, low confidence |

**Third-party quantized builds (experimental)**

| Build | Quantization of | Size | Est. tok/s | Fits | Adjusted score | Quantizer's results on this build | Install |
|:---|:---|:---|:---|:---|:---|:---|:---|
| `fabricaai/qwen4-gsq:iq3_s-bf16` | `qwen4:35b-a3b`, GSQ-RCO IQ3_S (3.5 bits), plus the n-gram table at BF16 (41 GB, kept off the GPU) | 57.6 GB | ~387 | General and coding (64k) | TB 59.6 (third-party) | Terminal-Bench 2.1 59.6 (Terminus 2, one run) against 61.8 for the full model; 98.4% of the full model's five-benchmark average; all at Xhigh effort | `fabricaai/qwen4-gsq:iq3_s-bf16` |
| `slimlim/Inkling-2-Mini-GSQ-RCO-Q2_K_XL:latest` | `inkling-2-mini`, GSQ-RCO Q2_K_XL (3.0 bits) | 9.8 GB | ~268 | General and coding (64k) | — | 98.0% of the full model's AIME25, GPQA-Diamond and LiveCodeBench average, at Xhigh effort; no Terminal-Bench score | `slimlim/Inkling-2-Mini-GSQ-RCO-Q2_K_XL:latest` |
| `unsloth/Qwen4-35B-A3B-GGUF:UD-Q5_K_S` | `qwen4:35b-a3b`, Unsloth UD-Q5_K_S | 41.3 GB | 28-32 | General and coding (64k) | — | Accuracy 95.3% against 95.3% for the full model on GSM8K, MATH-500, CRUXEval-O and MMLU-Pro (300 questions, 4 samples each; effort not stated) | download + Modelfile |
| `unsloth/NemoChonk-Nano-95B-A7B-Preview-GGUF:UD-Q4_K_XL` | `mistral-5-nano`, Unsloth UD-Q4_K_XL | 53.4 GB | 16-18 | General and coding (64k) | — | Mean KL divergence 0.0016, top-1 agreement 98.28% against Unsloth's lossless `UD-Q8_K_XL` reference (MXFP4 experts, BF16 elsewhere) | download + Modelfile |
| `unsloth/NemoChonk-Nano-95B-A7B-Preview-GGUF:UD-Q3_K_XL` | `mistral-5-nano`, Unsloth UD-Q3_K_XL | 49.9 GB | 17-20 | General and coding (64k) | — | Mean KL divergence 0.0081, top-1 agreement 96.28% against Unsloth's lossless `UD-Q8_K_XL` reference (MXFP4 experts, BF16 elsewhere) | download + Modelfile |

- **Three of the eight models picked here fit in the 24 GB of VRAM**, which runs at 896 GB/s [\[33\]](#ref-33). `qwen4:35b-a3b-q4_K_M` (23 GB without its n-gram table), `mistral-5-nano:95b-a7b-q4_K_M` (53 GB), `ornith-1.5:35b` (23 GB), `ornith:35b-q4_K_M` (21.17 GB) and `flint-1.1:40b-a2b-q4_K_M` (24 GB) are over the VRAM-minus-3 GB limit, so they run split and are estimated from system RAM.
- **`flint-1.1:40b-a2b-q4_K_M` is coding \#2**, above `qwen3.8:27b-q4_K_M` (TB 65.2). The two are within 3 points, and Flint is faster even running split. See the Mac 32-36 GB notes for its score.
- **Mistral 5 Nano leads General use** (GS5 24.3). It runs split between GPU and system memory. See the [summary](#summary) for effort and license conditions. `inkling-2-mini:26b-a5b-iq4_NL` is \#2 (GS5 15.7); at 19 GB it fits in VRAM, so it's also the fastest General pick (~138 tok/s, estimate). See the Mac 48-96 GB notes for its LMArena rating and cautions. `qwen4:35b-a3b-q4_K_M` is \#3 (GS5 11.0); it runs split at 32-36 tok/s. See the Mac 128 GB notes for its effort setting and cautions.
- **The top three coding picks are ranked on vendor scores alone**, and `qwen4:35b-a3b-q4_K_M` (\#5) on a third-party score; see the Mac 48-96 and Mac 128 GB notes. `ornith:35b-q4_K_M` exceeds the 21 GB weight budget by about 0.17 GB, so the estimate uses system RAM bandwidth (34-38 tok/s). `qwen3.8:27b-q4_K_M` is the only coding pick with an AA score.
- **The third-party `fabricaai/qwen4-gsq:iq3_s-bf16` build fits in VRAM** (17 GB without its n-gram table), hence its ~387 tok/s estimate.

------------------------------------------------------------------------

## Model reference

GGUF tag sizes shown here are rounded as on each model's tags page [\[37\]](#ref-37). MLX tag sizes are the sum of the layer sizes in the registry manifest, to one decimal [\[29\]](#ref-29); the tags page rounds them. Fit and speed calculations use unrounded registry layer totals for both formats, including any projector, and the sum of shard sizes for direct downloads. Memory budgets use decimal GB (1,000,000,000 bytes). Cache estimates use the GGUF architecture at each context size from 4k to 128k, including for MLX and experimental versions of that model. Actual runtime allocations may differ. MLX builds are marked (MLX); the tier tables show which build each tier uses. Issues marked "MLX" affect only the MLX build; every MLX build also shares the open MLX reports in [Watched issues](#watched-issues). Licenses are from the Hugging Face model cards [\[48\]](#ref-48) unless noted.

| Model (tags) | Params | Size | License · origin | Known Ollama issues |
|:---|:---|:---|:---|:---|
| `mistral-5-nano:95b-a7b-nvfp4` (MLX) · `mistral-5-nano:95b-a7b-q4_K_M` | 95.2B MoE, 6.7B active [\[8\]](#ref-8) | 53.8 GB · 53 GB | Mistral 5 Ecosystem Open-Weight License · Mistral [\[9\]](#ref-9) | Both tags use the `nemochonk` renderer and parser. The MLX config identifies the file type as `mxfp4` despite the tag suffix [\[8\]](#ref-8). |
| `qwen3.8:27b-nvfp4` (MLX) · `qwen3.8:27b-q4_K_M` | 27B dense | 18.2 GB · 18 GB | Apache-2.0 · Alibaba [\[49\]](#ref-49) | [\#17778](https://github.com/ollama/ollama/issues/17778) (HTTP 500 "no user query found", mostly when the conversation overflows context); MLX: [\#18131](https://github.com/ollama/ollama/issues/18131) (heavy swap on a 32 GB Mac in agent sessions) |
| `qwen3.6:27b-nvfp4` (MLX) · `qwen3.6:27b-q4_K_M` | 27B dense | 18.8 GB · 17 GB | Apache-2.0 · Alibaba | — |
| `qwen3.6:35b-a3b-nvfp4` (MLX) · `qwen3.6:35b-a3b-q4_K_M` | 35B MoE, 3B active | 23.1 GB · 24 GB | Apache-2.0 · Alibaba | [\#17197](https://github.com/ollama/ollama/issues/17197) (default `presence_penalty` suits general use, not coding); MLX: [\#17426](https://github.com/ollama/ollama/issues/17426) (hangs while thinking, M5 Pro, Ollama 0.32), [\#15880](https://github.com/ollama/ollama/issues/15880) (thinking loop on an earlier build). None confirmed |
| `qwen3.5:27b-int4` (MLX) · `qwen3.5:27b-q4_K_M` | 27B dense | 16.1 GB · 17 GB | Apache-2.0 · Alibaba | — |
| `qwen3.5:9b-q4_K_M` · `qwen3.5:9b-nvfp4` (MLX) | 9B dense | 6.6 GB · 7.2 GB | Apache-2.0 · Alibaba | — |
| `qwen3.5:4b-q4_K_M` · `qwen3.5:4b-nvfp4` (MLX) | 4B dense | 3.3 GB · 4.0 GB | Apache-2.0 · Alibaba | — |
| `qwen3.5:2b-q4_K_M` · `qwen3.5:2b-nvfp4` (MLX) | 2B dense | 1.9 GB · 2.5 GB | Apache-2.0 · Alibaba | — |
| `muse-glimmer:30b-nvfp4` (MLX) · `muse-glimmer:30b-q4_K_M` | 30B dense [\[6\]](#ref-6) | 17.3 GB · 18 GB | Apache-2.0 · Meta (license from the Ollama page) | [\#17656](https://github.com/ollama/ollama/issues/17656) (wrong weights), [\#18269](https://github.com/ollama/ollama/issues/18269) (stuck "Stopping..." on a 32 GB Mac) are reported on the `30b-mlx` tag (19.1 GB), which holds the `30b-nvfp4` weights plus a draft model [\[29\]](#ref-29); whether they affect `30b-nvfp4` isn't reported. |
| `gemma4:26b-nvfp4` (MLX) · `gemma4:26b-a4b-it-qat` | 26B MoE, 4B active (25.2B total, 3.8B active on the same page) [\[50\]](#ref-50) | 16.1 GB · 16 GB | Apache-2.0 · Google | `26b-a4b-it-qat` is a plain Q4_0 conversion of Google's QAT release; Unsloth reports such a conversion loses fidelity (see the Windows 32 GB notes) [\[24\]](#ref-24). For malformed tool calls, see [Watched issues](#watched-issues). |
| `gemma4:12b-nvfp4` (MLX) · `gemma4:12b-it-qat` | 12B dense | 7.7 GB · 7.2 GB | Apache-2.0 · Google | [\#16562](https://github.com/ollama/ollama/issues/16562) (reported "basically unusable" on Apple silicon); MLX: [\#17362](https://github.com/ollama/ollama/issues/17362) (`12b-mlx`, the same weights, slower than `26b-mlx`; unconfirmed). `12b-it-qat` is a plain Q4_0 conversion of Google's QAT release; see the Windows 32 GB notes. For malformed tool calls, see [Watched issues](#watched-issues). |
| `north-mini-code-1.0:q4_K_M` · `north-mini-code-1.0:mlx-nvfp4` (MLX) | 30B MoE, 3B active | 19 GB · 19.7 GB | Apache-2.0 + Cohere use policy · Cohere [\[45\]](#ref-45) | — |
| `qwen3:4b-thinking-2507-q4_K_M` | 4B dense | 2.5 GB | Apache-2.0 · Alibaba (license from the Ollama page) | [\#12561](https://github.com/ollama/ollama/issues/12561) (earlier thinking text left out of the prompt; not tool calls) |
| `ornith:9b-q4_K_M` | 9B dense | 5.6 GB | MIT · DeepReinforce [\[51\]](#ref-51) | — |
| `ornith:35b-q4_K_M` | 35B MoE, 3B active [\[6\]](#ref-6) | 21 GB | MIT (license file in the Ollama tag [\[29\]](#ref-29)) · DeepReinforce | — |
| `ornith-1.5:35b` | 35B MoE, 3B active; reads images [\[52\]](#ref-52) | 23 GB | License unsourced · Ornith Team [\[6\]](#ref-6) | No Ollama parser; tool calls go through its chat template |
| `ornith-1.5:9b` | 9B dense; reads images [\[52\]](#ref-52) | 6.6 GB | License unsourced · Ornith Team [\[6\]](#ref-6) | No Ollama parser; tool calls go through its chat template |
| `flint-1.1:40b-a2b-nvfp4` (MLX) · `flint-1.1:40b-a2b-q4_K_M` | 39.8B MoE, about 2.5B active [\[12\]](#ref-12) | 23.6 GB · 24 GB | Apache-2.0 · Recursive [\[12\]](#ref-12) | Uses Ollama's `flint` parser and renderer [\[29\]](#ref-29), so [\#19191](https://github.com/ollama/ollama/issues/19191) (see the Flint 1.0 row) applies. Vendor TB 64.5 is for the BF16 model [\[12\]](#ref-12) |
| `qwen4:35b-a3b-nvfp4` (MLX) · `qwen4:35b-a3b-q4_K_M` | 35B MoE, 3B active, plus a 20B n-gram embedding table and a 2B multi-token-prediction layer; the table stays off the GPU, so fit and speed leave it out (11.5 GB of the MLX build, 14.1 GB of the GGUF build) [\[31\]](#ref-31)[\[30\]](#ref-30); reads images [\[39\]](#ref-39)[\[29\]](#ref-29) | 35.9 GB · 37 GB | Apache-2.0 · Alibaba [\[39\]](#ref-39) | Third-party TB 61.8 (full model, Xhigh, one run) [\[13\]](#ref-13). Uses Ollama's `qwen4` parser [\[29\]](#ref-29). The GGUF tag runs its multi-token-prediction layer for speculative decoding; the speed estimate can't model its gain. MLX: [\#20175](https://github.com/ollama/ollama/issues/20175) (intermittent crash during prompt processing; unconfirmed), [\#20402](https://github.com/ollama/ollama/issues/20402) (context garbled with several requests at once; unconfirmed) |
| `flint:40b-a2b-qat-int4` (MLX) · `flint:40b-a2b-gguf-nvfp4` · `flint:40b-a2b-q4_1` | 39.8B MoE, about 2.5B active [\[47\]](#ref-47) | 22.6 GB · 23 GB · 26 GB | Apache-2.0 · Recursive [\[47\]](#ref-47) | Uses Ollama's `flint` parser. [\#19191](https://github.com/ollama/ollama/issues/19191) (integer tool-call arguments from earlier turns come back as strings such as `"30000.0"`, so clients that check arguments against the tool schema reject the call; reported on `/v1/chat/completions` with the MLX tag on 0.40.8; an Ollama collaborator's fix, [PR 19252](https://github.com/ollama/ollama/pull/19252), is open; in the `flint` renderer, which the GGUF tags also use [\[29\]](#ref-29), not the parser). Vendor TB 53.7 applies to `gguf-nvfp4` only [\[47\]](#ref-47), which Recursive made for NVIDIA GPUs [\[53\]](#ref-53); llama.cpp's Metal backend also runs it [\[54\]](#ref-54) |
| `granite4.2:3b-q4_K_M` | 3B dense | 2.2 GB | Apache-2.0 · IBM (license from the model file) [\[35\]](#ref-35) | [\#16505](https://github.com/ollama/ollama/issues/16505) (Granite speed regression since Ollama 0.30; not tool calls) |
| `qwen3.8-flash-next:125b-a6b-nvfp4` (MLX) · `125b-a6b-q4_K_M` | 125B MoE, 6B active, plus a 51B n-gram embedding table, which stays off the GPU, so speed leaves it out [\[31\]](#ref-31) [\[55\]](#ref-55) | 104.9 GB · 120 GB | Qwen Community License 1.0 per the Ollama page [\[55\]](#ref-55); the `-nvfp4` tag's license file is Apache 2.0 and the `-q4_K_M` tag's is the Qwen Community License 1.0 [\[29\]](#ref-29) · Alibaba | [\#17778](https://github.com/ollama/ollama/issues/17778) (HTTP 500 "no user query found", mostly when the conversation overflows context) |
| `granite4.2:8b-q4_K_M` | 8B dense | 5.3 GB | Apache-2.0 · IBM (license from the model file) [\[35\]](#ref-35) | [\#16505](https://github.com/ollama/ollama/issues/16505) (Granite speed regression since Ollama 0.30; not tool calls) |
| `minicpm-v4.6:q4_K_M` | About 1.2B: SigLIP2-400M vision encoder plus Qwen3.5-0.8B [\[36\]](#ref-36) | 1.6 GB | Apache-2.0 · OpenBMB [\[36\]](#ref-36) | No Ollama parser; tool calls go through its chat template [\[29\]](#ref-29) |
| `granite4:1b-h-q8_0` | 1B (from the tag name) | 1.6 GB | Apache-2.0 · IBM [\[56\]](#ref-56) | [\#12692](https://github.com/ollama/ollama/issues/12692) (wrong memory estimate for Granite 4 hybrid models), [\#16505](https://github.com/ollama/ollama/issues/16505) (Granite speed regression); neither is about tool calls |
| `nemotron-3-nano:4b-nvfp4` (MLX) · `nemotron-3-nano:4b-q4_K_M` | 4B; hybrid Mamba-2/Transformer (model config) [\[29\]](#ref-29) | 2.9 GB · 2.8 GB | NVIDIA Open Model License · NVIDIA (license from the model file) [\[29\]](#ref-29) | Uses the `nemotron-3-nano` parser |
| `gpt-oss:20b` | 21B MoE, 3.6B active [\[43\]](#ref-43); MXFP4 [\[29\]](#ref-29) | 14 GB | Apache-2.0 · OpenAI [\[43\]](#ref-43) | — |
| `qwen3:30b-a3b-thinking-2507-q4_K_M` | 30B MoE, 3B active (from the tag name) | 19 GB | Apache-2.0 · Alibaba (license from the model file) | — |
| `inkling-2-mini:26b-a5b-nvfp4` (MLX) · `inkling-2-mini:26b-a5b-iq4_NL` | 26.4B MoE, 3.4B active per pass, 5.4B effective with 12 of 24 layers run three times; reads images [\[10\]](#ref-10) | 20.2 GB · 19 GB | Apache-2.0 · Thinking Machines [\[10\]](#ref-10) | Uses Ollama's `inkling2` parser [\[29\]](#ref-29). MLX: [\#20209](https://github.com/ollama/ollama/issues/20209) (prompt cache never reused between turns, so each turn re-reads the conversation; unconfirmed). Both tags carry a speculative-decoding draft model; the speed estimate can't model its gain [\[29\]](#ref-29) |
| `gemma4:31b-nvfp4` (MLX) · `gemma4:31b-it-qat` | 31B dense | 19.4 GB · 19 GB | Apache-2.0 · Google | — |
| `nemotron-3.5-super:120b-a12b-nvfp4` (MLX, General) · `120b-a12b-q4_K_M` (coding) | 120B MoE, 12B active; hybrid Mamba-2/Transformer; reads images [\[57\]](#ref-57) | 79.6 GB · 90 GB | OpenMDW 1.1 · NVIDIA [\[57\]](#ref-57) | Uses the `nemotron-3-nano` parser |

**Considered and left out:**

| Model | Reason |
|:---|:---|
| **Muse Glimmer 1.5** · `muse-glimmer-1.5:30b-q4_K` (19 GB) · `muse-glimmer-1.5:30b-nvfp4` (MLX, 19.3 GB) | Meta's 29.6B dense model supports tools and carries an Apache 2.0 license [\[58\]](#ref-58). At Xhigh, AA reports **34.8 on Terminal-Bench 4.1**, HLE-Diamond 24.7 and GDP.pdf v1.1 44.4 [\[7\]](#ref-7). It lacks the legacy GS inputs, GDP.pdf v1.0 for GS5 and a verified Terminal-Bench 2.1 result with Terminus 2. The ranked `muse-glimmer` tags are the original model. |
| `mistral-5-flash:422b-a24b-q4_K_M` · `mistral-5-flash:422b-a24b-nvfp4` | At 232 GB and 233.8 GB respectively, both builds exceed every tier's memory budget [\[59\]](#ref-59). |
| `mistral-5-nano` (coding) | AA reports Terminal-Bench 4.1 at Max effort, with no comparable 2.1 score [\[7\]](#ref-7)[\[8\]](#ref-8). |
| `qwen3` (except `4b-thinking-2507`, `4b-instruct-2507` and `30b-a3b-thinking-2507`), `qwen3-vl`, `qwen3.5:0.8b`, `granite4` (except `1b-h`), `granite4.1`, `granite4.2:30b`, `glm-4.7-flash`, `qwen3-coder-next`, `devstral-small-2`, `ministral-3`, `olmo-3`, `olmo-3.1`, `nemotron-3-nano` (except `4b`), `nemotron-cascade-2`, `nemotron-3.5-lightning`, `lfm2.5:8b` | Evaluated; outranked in every tier |
| `lfm2`, `qwen3:0.6b`, `qwen3:1.7b`, `granite4:350m`, `gemma3n` | Context window below 64k (32k or 40k on their tags pages) [\[37\]](#ref-37) |
| `lfm2.5-thinking` | Sources conflict on context: its tags page lists 125k, but the model description on the same page says 32,768 tokens [\[60\]](#ref-60). Left out to be safe; it would rank \#6 or lower anyway |
| `laguna-xs.2`, `rnj-1` | No AA score; can't be ranked |
| `lfm3` (1.7B) | AA scores it on its Intelligence Index but not on HLE or AA-LCR, so it has no General score [\[7\]](#ref-7). Liquid's Terminal-Bench 2.1 score is 12.9, run in OpenCode rather than Terminus 2 and below the TB 20 coding floor, and Liquid doesn't recommend it for agentic coding [\[18\]](#ref-18)[\[61\]](#ref-61). With a 1.1 GB 4-bit build and a 256k context window it may still suit simple tool-calling agents on 8 GB machines (untested) |
| `lfm3-vl`, `lfm3-audio`, `lfm3-omni` (2B) | Image, speech and image-plus-audio versions of LFM3; no General score (AA scores `lfm3-vl` on its Intelligence Index only) and no vendor Terminal-Bench score [\[7\]](#ref-7). |
| `nemotron3:33b` | Nemotron 3 Nano Omni (TB 6.7); outranked |
| `gpt-oss-safeguard`, `granite4.1-guardian`, `functiongemma`, `glm-ocr`, `embeddinggemma-2`, `embeddinggemma-biomed`, `phonon` (speech) | Not general chat or coding models |
| `molmoweb2` (Ai2 browser agent) | Ollama turns off tool calling and thinking for it: it emits a fixed set of browser actions as text, not caller-defined tools ([server/images.go](https://github.com/ollama/ollama/blob/v0.40.24/server/images.go)) [\[2\]](#ref-2) |
| `gemma3`, `medgemma`, `medgemma1.5`, `translategemma`, `deepseek-ocr` | No tool support in Ollama: no `tools` badge, and no tool handling in the model's chat template |
| `minicpm-v4.5` | Context window below 64k (40k in its model file) |
| `molmo3` | No tool support in Ollama (no `tools` badge), and a 16k context window [\[37\]](#ref-37) |
| `medgemma2` | A health-specific model (Google's MedGemma 2), not a general chat or coding model; AA has no score for it [\[7\]](#ref-7) |
| `qwen4:35b-a3b` outside the tiers it's listed in | Its builds need 23 GB or more of GPU-side memory even without the n-gram table, beyond the 16-24 GB Macs, the Latitude and Windows 32 GB. Mac 32-36 GB ranks General on GS, which it has none of [\[7\]](#ref-7). On Mac 128 GB it ranks \#7 for coding |
| Other GSQ-RCO uploads on ollama.com: `incu6us/qwen3.8-gsq:27b-iq3_s`, `sparksammy/ISTA-DASLab_Qwen3.8-27B-GSQ-RCO-GGUF:IQ3_XXS`, `logicbeat/qwen3.8-27B_GSQ_RCO`, `aiconjured/qwen3.8-flash-next-gsq-rco-gguf-mtp` | The first two are byte-identical to IST Austria DASLab's files, but its Qwen3.8-27B card doesn't state how many runs each result averages. Unsloth's builds are left out where it publishes no per-build table: its Flint 1.1 and Qwen3.8 27B results are only in charts. Its Qwen3.8-Flash-Next table doesn't say what the builds were compared against [\[26\]](#ref-26); its Qwen3.5 35B-A3B table covers files it has since replaced [\[62\]](#ref-62). `fabricaai/qwen4-unsloth:ud-iq3_s-q8` pairs an Unsloth build with an n-gram table precision Unsloth didn't measure. IST Austria's other Qwen4 builds (IQ2_S, Q2_K_XL, IQ3_XXS and the Q3_K_XXS, Q3_K, Q3_K_XL and Q4_K_S "K builds") have no ollama.com upload, and its split files need the n-gram file renamed before Ollama accepts them, so the install steps here don't apply [\[13\]](#ref-13). The other two aren't the files DASLab measured (rewritten with another chat template; tensors converted and a draft model added). DASLab's pruned "Coder" builds and uncensored or abliterated repacks aren't plain quantizations |
| `-mxfp8`, `-int8` and `-mlx-bf16` tags | 8-bit and 16-bit MLX builds. Every model here with an MLX build also has a 4-bit one, which is smaller and faster [\[29\]](#ref-29) |
| `-mlx` tags | Mostly the same weights as the `-nvfp4` tag. Where they differ, the `-mlx` build is bigger, so slower: 8-bit for `qwen3.5:0.8b-mlx` and `2b-mlx`; bigger 4-bit builds for `qwen3.5:9b-mlx` and `gemma4:26b-mlx` (both `gemma4:26b` tags carry a speculative-decoding draft model; the `-mlx` one is larger); and `muse-glimmer:30b-mlx` is the `30b-nvfp4` weights plus a draft model [\[29\]](#ref-29) |
| `-coding-` tags (Qwen 3.5, 3.6) | Builds with sampling settings tuned for coding [\[3\]](#ref-3). Not ranked separately; [section 2](#config-context) gives coding sampling settings for the plain tags |
| `-mtp-` tags (Qwen 3.5, 3.6, 3.8, Gemma 4) and `-dflash` tags (Muse Glimmer; `qwen3.8:27b-dflash2-nvfp4`; `inkling-2-mini:26b-a5b-dflash2-nvfp4`; `qwen4:35b-a3b-dflash2-nvfp4`) | Speculative-decoding builds. The speed estimate can't model their gain, so they're ranked as the plain tags [\[37\]](#ref-37) |
| `inkling-2-mini` on Mac 32-36 GB and Windows 32 GB | These tiers rank General use on GS, and AA has no HLE or AA-LCR score for it [\[7\]](#ref-7). Its Terminal-Bench 2.1 score from Thinking Machines (71.6) was run in the pi agent, not Terminus 2, so it isn't ranked for coding in any tier [\[10\]](#ref-10) |
| `qwen3.5:27b`, `qwen3.6:27b`, `qwen3.5:35b-a3b` (General on Mac 48-96 GB, Mac 128 GB and both Pro Max 16 Plus tiers) | These tiers rank General use on GS5, and AA has no HLE-Diamond score for these models [\[7\]](#ref-7) |
| `gemma4:e2b-it-qat`, `gemma4:e4b-it-qat` | Ranked lower once speed is applied |
| `qwen3.8:27b-nvfp4` (General, Mac 32-36 GB) | General \#6 (GS 35.9, LMArena 1435 ±4): within 3 points of `gemma4:26b-nvfp4` but estimates only 4-15 tok/s there. It's a coding pick in that tier |
| `qwen3.5:4b-q4_K_M` on base M1 Macs | Estimates about 12 tok/s on the M1's ~67 GB/s (unsourced bandwidth), under the 15 tok/s filter |
| `gemma4:26b-nvfp4` (coding, Mac 16-24 GB) | Fits 24 GB Macs for coding with the raised GPU limit, but not the 16 and 18 GB ones; a tier lists only models that fit every machine in it. For malformed tool calls, see [Watched issues](#watched-issues). |
| On Windows 32 GB: `qwen3.5:35b-a3b-q4_K_M` (22 GB), `ornith:35b-q4_K_M` (21 GB), `flint:40b-a2b-gguf-nvfp4` (23 GB), dense 27B models | Qwen (22.07 GB) exceeds the 22 GB budget. Ornith (21.17 GB) fits with 4k but has no General score; adding its 64k cache exceeds the budget (estimate). Flint is over the 22 GB budget. Dense 27B models estimate only 3-5 tok/s |
| On Mac 128 GB: `muse-glimmer:30b-nvfp4` (General), `qwen3.6:35b-a3b-nvfp4`, `gemma4:31b-nvfp4`, `qwen3.5:122b-a10b-q4_K_M` (General, GS5 6.0-6.8), `qwen3.8:27b-nvfp4` (both use cases); `qwen3.6:27b-nvfp4`, `flint`, `gpt-oss:120b`, `qwen3.5:122b-a10b` (coding) | Fit but rank \#6 or lower |
| `nemotron-3.5-bolt:74b-a9b-iq2` | NVIDIA's 2-bit build is unsupported on Apple silicon [\[63\]](#ref-63)[\[64\]](#ref-64). It has no GS5 for the Pro Max 16 Plus tiers [\[7\]](#ref-7). NVIDIA reports Terminal-Bench 2.1 at 51.0 without naming the agent [\[63\]](#ref-63). |
| `laguna-s-2.1`, `laguna-xs-2.1` | No AA score; can't be ranked |
| `mimo-v2.6:9b` (Xiaomi, fine-tuned from Qwen3.5-9B; `9b-q4_K_M` 6.6 GB, `9b-nvfp4` 8.7 GB) | No AA score, so no General score. Xiaomi reports Terminal-Bench 2.1 37.1 but doesn't name the agent it was run with, so it doesn't count [\[65\]](#ref-65)[\[66\]](#ref-66) |
| `ripple-preview:65b` (Ricursive, 65B dense; `65b-q4_K_M` 39 GB, `65b-nvfp4` 45.8 GB) | Ricursive reports Terminal-Bench 2.1 80.5 with Terminus 2, for the BF16 weights [\[67\]](#ref-67), but it's dense: it fits only Mac 128 GB and the Pro Max 16 Plus (split), where it estimates about 2-9 tok/s, under the 15 tok/s filter. No AA score, so no General score |
| `gpt-oss:20b` (coding) / `:120b` | 20b: TB 13.9, below the TB 20 floor for coding; it's a General pick on Windows 32 GB. 120b: TB 26.2, outranked on Mac 128 GB, the only tier it fits. |
| `nemotron-3-super` | Fits only Mac 128 GB; outranked there by its successor `nemotron-3.5-super` |
| `ornith-1.5:122b` (`122b-nvfp4`, `122b-q4_K_M`) | No AA score, and its vendor's Terminal-Bench 2.1 score (81.2) was run with Claude Code, not Terminus 2, AA's agent, so it doesn't count [\[68\]](#ref-68). It would fit Mac 128 GB. Its General use isn't ranked either: no AA HLE or AA-LCR score |
| `qwen3:4b-instruct-2507`, `qwen3-next:80b-a3b-thinking` | Evaluated; outranked in every tier |
| `bonsai-2` | Only 2-bit ternary builds (`q2_0`) and no AA score; can't be ranked [\[37\]](#ref-37) |
| `nemotron-3.5-bolt:e4b` (8B, 4B effective, based on Gemma 4 E4B), `nemotron-3.5-bolt:e2b` (5B, 2B effective, based on Gemma 4 E2B) | No AA score on the evals used here and no NVIDIA Terminal-Bench, HLE, AA-Omniscience or AA-LCR score; can't be ranked [\[64\]](#ref-64)[\[69\]](#ref-69)[\[70\]](#ref-70). |
| Kolibri 1 (Aleph Alpha, 78B MoE, 3.5B active) | Not in the Ollama library; only a community upload exists (`robit/kolibri-1`, 65 GB at 4-bit). No AA score; its vendor's Terminal-Bench 2.1 score (27.7) would be outranked on Mac 128 GB, the only tier it fits [\[71\]](#ref-71) |
| `lfm2.5:24b` | No AA score and no vendor Terminal-Bench score; can't be ranked |
| `mistral-medium-3.5`, `devstral-2` | Fit only Mac 128 GB, where they estimate about 3-5 tok/s; fail the speed filter |
| `ornith-1.5:397b`, `cogito-2.1`, `deepseek-v4.1-flash` | Don't fit any tier |
| `inkling-2-small` | The [local builds](https://ollama.com/library/inkling-2-small/tags) are 394–397 GB, too large for every tier. |
| `glm-5.3`, `glm-5.3-flash`, `glm-5.2`, `kimi-k3`, `kimi-k2.6`, `kimi-k2.7-code`, `deepseek-v4-pro`, `minimax-m3`, `minimax-m2.7`, `mistral-large-3`, `mistral-large-4`, `nemotron-3-ultra`, `muse-spark-open`, `beam`, `minimax-m3.1-flash`, `kimi-k3.1-pro`, `hy4` | Cloud-only in Ollama |
| `nimble`, `nimble-v3`, `tev1`, `clef`, `clef-flash`, `clef-2`, `laya`, `kev`, `strands-decider`, `pplx-decider`, `pplx-decider-flash`, `autotrust-jev`, `d1`, `d1-omni`, `d3`, `d3.1-nano`, `nemotron-3.5-decision` | Decision models: they turn a state and typed questions into decisions (classification, routing, scoring). Not general chat or coding models [\[72\]](#ref-72) |

------------------------------------------------------------------------

## Config changes

### 1. Ollama server settings (all machines) {#config-server}

| Variable | Value | Why |
|:---|:---|:---|
| `OLLAMA_CONTEXT_LENGTH` | `65536` | Fallback for any model without a Modelfile. Default is 4k below 24 GiB of GPU memory [\[14\]](#ref-14). |
| `OLLAMA_FLASH_ATTENTION` | `1` | Already automatic on supported backends; setting it removes doubt [\[73\]](#ref-73) |
| `OLLAMA_KEEP_ALIVE` | `30m` | Default 5m unloads the model during pauses in an agent session [\[73\]](#ref-73) |
| `OLLAMA_NUM_PARALLEL` | `1` | Each parallel request needs its own context memory. Unset, MLX on Macs picks a default from available memory, and other backends use 1 [\[73\]](#ref-73); the fit estimates here assume one request at a time |
| `OLLAMA_KV_CACHE_TYPE` | unset (`f16`), or `q8_0` if memory is tight | `q8_0` roughly halves context memory; per the FAQ, "this usually has no noticeable impact" [\[73\]](#ref-73). |
| `OLLAMA_KV_CACHE_POLICY` | `lean` on Macs with 36 GB or less (estimate); unset (`balanced`) elsewhere | Applies to MLX builds: `lean` frees cached conversation memory sooner for other apps and models. MLX also pages inactive conversations to disk, using up to 10% of the disk by default (`OLLAMA_KV_CACHE_DISK_SIZE`, `0` turns it off) [\[73\]](#ref-73) |

**macOS install:** If a Homebrew install fails to load a library GGUF model, try the [Ollama app](https://ollama.com/download/mac). Reports for Homebrew 0.40.19_1 and 0.40.21 traced failures to missing compatibility code. [Homebrew issue 329058](https://github.com/Homebrew/homebrew-core/issues/329058) describes a likely fix; Ollama [\#20232](https://github.com/ollama/ollama/issues/20232) remains open.

How to set these variables:

- **macOS:** run `launchctl setenv OLLAMA_CONTEXT_LENGTH 65536` (and likewise for the others), then restart the Ollama app [\[73\]](#ref-73). Also set the context length with the app's Settings slider [\[14\]](#ref-14).
- **Windows:**
  1.  Quit Ollama by clicking its icon in the taskbar.
  2.  Open Settings → "Edit environment variables for your account" and add the variables.
  3.  Start Ollama again [\[73\]](#ref-73).
- **Windows GPU extras:**
  - NVIDIA driver must be **551.61 or newer** [\[74\]](#ref-74).
  - If the Intel iGPU causes instability on a Pro Max, keep Vulkan on and set `GGML_VK_VISIBLE_DEVICES` to the NVIDIA GPU's index. `OLLAMA_VULKAN=0` turns Vulkan off completely and is the general fallback [\[42\]](#ref-42).

### 2. Per-model context fix (required) {#config-context}

OpenCode talks to Ollama's `/v1` endpoint, which can't set the context size per request. So bake the context size into a model of your own [\[16\]](#ref-16):

| Machines | `num_ctx` |
|:---|:---|
| Macs up to 36 GB; all Dells | `65536`, the minimum Ollama recommends for OpenCode [\[15\]](#ref-15). On the 24 GB GPU, the 27B models' context at 128k (about 8.6 GB, estimate) wouldn't fit in VRAM beside their weights |
| Macs 48 GB+ | `131072` |

**General picks with less room.** These General picks fit by their weights, but 64k of context wouldn't fit beside them (estimate, with the Mac GPU limit raised as in [section 3](#config-gpu-limit)). Use the largest context that fits:

| Model | Tier | `num_ctx` |
|:---|:---|:---|
| `granite4.2:3b-q4_K_M` | Mac M1 8 GB, Mac 8 GB, Latitude 7350 | `32768` |
| `qwen3:4b-thinking-2507-q4_K_M` | Mac M1 8 GB, Mac 8 GB, Latitude 7350 | `16384` |
| `granite4.2:8b-q4_K_M` | Mac 16-24 GB | `32768` |
| `qwen3:30b-a3b-thinking-2507-q4_K_M` | Windows 32 GB | `32768` |

These are too small for OpenCode, which needs 64k [\[15\]](#ref-15); none of these models is a coding pick in those tiers.

    # Modelfile (example: Mac 48-96 GB)
    FROM qwen3.8:27b-nvfp4
    PARAMETER num_ctx 131072

    ollama create oc-qwen3.8-27b -f Modelfile
    ollama run oc-qwen3.8-27b "Reply with OK"
    ollama ps        # CONTEXT should read 131072; PROCESSOR 100% GPU

**Use the full tag from the tables in `FROM`.** On a Mac, a short tag such as `FROM qwen3.8:27b` resolves to the MLX build, and on Windows to the GGUF build; the full tag tells you which one you get ([tag choice](#config-tags)).

**MLX builds take the same fix.** Ollama passes `num_ctx` to the MLX runner, which reports it as the model's context length [\[75\]](#ref-75). `qwen3.8-flash-next:125b-a6b-nvfp4` ships `num_ctx 262144` [\[29\]](#ref-29); the Modelfile value replaces it, and OpenCode's `limit.context` must match whichever applies ([section 5](#config-opencode)).

**Sampling settings:** most Ollama tags already carry the vendor's recommended values. For example, `qwen3.8` ships with temperature 1, top_p 0.95 and top_k 20, matching its model card [\[49\]](#ref-49). Ollama applies defaults stored in the model itself first (an MLX build's generation defaults, a GGUF file's sampling metadata), then the tag's `PARAMETER` lines, then your Modelfile's and the request's [\[76\]](#ref-76).

**Ornith 1.5:** `ornith-1.5:9b` ships no sampling settings, so Ollama's defaults apply; `ornith-1.5:35b` carries temperature 1, top_p 0.95 and top_k 20 in its GGUF file [\[29\]](#ref-29). The vendor ran most of its benchmarks at temperature 1.0 and top_p 0.95-1.0 (ClawEval at temperature 0.6), and Terminal-Bench at temperature 1.0 and top_p 1.0 [\[6\]](#ref-6). To match the Terminal-Bench scores, add `PARAMETER temperature 1` and `PARAMETER top_p 1` to the Modelfile of either.


**Flint (`flint-1.1` and `flint` tags) ships temperature 1, top_k 20 and top_p 0.95,** the values Recursive used for its scores [\[29\]](#ref-29)[\[12\]](#ref-12)[\[47\]](#ref-47). It needs only the `num_ctx` line. For Flint 1.0 Recursive suggests an output budget of at least 32,768 tokens for hard problems, reasoning included [\[47\]](#ref-47).

**`qwen4:35b-a3b` ships temperature 1, top_p 0.95, top_k 20 and presence_penalty 0,** Qwen's thinking-mode values [\[29\]](#ref-29)[\[39\]](#ref-39). Ollama runs it at High reasoning effort unless a request asks for another level [\[19\]](#ref-19); GS5 uses AA's High row [\[7\]](#ref-7).

**Ornith 1.0 tags (`ornith:9b-q4_K_M`, `ornith:35b-q4_K_M`) ship temperature 0.6, top_k 20 and top_p 0.95** [\[29\]](#ref-29), but the Terminal-Bench scores in the tables were run at temperature 1.0 and top_p 1.0 [\[6\]](#ref-6). To match them, add `PARAMETER temperature 1` and `PARAMETER top_p 1` to the Modelfile.

**Nemotron 3 Nano 4B on the Latitude 7350:** Add `PARAMETER top_p 0.95` to the Modelfile for `nemotron-3-nano:4b-q4_K_M`. The GGUF tag ships `top_p 1`. The Mac `4b-nvfp4` tag already uses NVIDIA's recommended reasoning settings: temperature 1 and top_p 0.95 [\[77\]](#ref-77)[\[29\]](#ref-29).

**Both `nemotron-3.5-super` builds ship temperature 1 and top_p 0.95** [\[29\]](#ref-29), the MLX build in its generation defaults. They need only the `num_ctx` line.

**Both `inkling-2-mini` builds run at temperature 1,** Thinking Machines' generation config: the MLX build in its generation defaults, the GGUF build `26b-a5b-iq4_NL` in its file's sampling metadata (with top_k 50 and top_p 1) [\[29\]](#ref-29). They need only the `num_ctx` line.

**Qwen 3.5 coding picks** (`qwen3.5:4b-q4_K_M`, `qwen3.5:9b-q4_K_M`) ship `temperature 1` and `presence_penalty 1.5`. Qwen's card gives `temperature 0.6` and `presence_penalty 0` for precise coding in thinking mode [\[78\]](#ref-78), so add both to their Modelfiles when used for coding.

### 3. Mac GPU memory limit {#config-gpu-limit}

macOS caps how much unified memory the GPU can use. The default cap isn't published by Apple; it's commonly reported as about 2/3 of RAM on Macs up to 36 GB and about 3/4 above that (unsourced). A model that doesn't fit under the cap still runs, but part of it runs on the CPU (unsourced). `ollama ps` shows that split [\[73\]](#ref-73), and Ollama advises avoiding CPU offload for best performance [\[14\]](#ref-14).

**Check first.** Load the model, then run `ollama ps`. If PROCESSOR reads **100% GPU**, the model is entirely on the GPU, so leave the cap alone. A split such as `48%/52% CPU/GPU` means part of it spilled [\[73\]](#ref-73).

| Tier | When to raise the cap | Example value |
|:---|:---|:---|
| Macs up to 36 GB | When a coding pick's weights plus 64k of context exceed the default cap: the coding fit estimates, and the General context sizes in [section 2](#config-context), allow up to about 80% of RAM | `6500` on 8 GB · `13000` on 16 GB · `14700` on 18 GB · `19600` on 24 GB · `26000` on 32 GB · `29000` on 36 GB |
| Mac 128 GB | Check `ollama ps` with `qwen3.8-flash-next`, the \#1 pick (105 GB on disk, about 70.8 GiB held in GPU memory [\[38\]](#ref-38)), and with the coding build `nemotron-3.5-super:120b-a12b-q4_K_M` (90 GB, close to the default cap); the General build `120b-a12b-nvfp4` (80 GB) fits under it (estimate) | `114000` |
| Mac 48-96 GB | Not needed for the picks in this report | — |

The value is in MB. It must be larger than the model and smaller than total RAM [\[79\]](#ref-79). The example values leave about 1.6-17 GB for macOS (estimate). On 8 and 16 GB Macs that's tight: close other apps while a model is loaded, and watch for swapping.

**Until the next reboot:**

    sudo sysctl -w iogpu.wired_limit_mb=26000

**Permanent:** add the same setting to `/etc/sysctl.conf`, which macOS applies at boot (unsourced):

    echo "iogpu.wired_limit_mb=26000" | sudo tee -a /etc/sysctl.conf

- **Risk:** setting it too high starves macOS of memory, which causes swapping or freezes (unsourced). Raise it in small steps and re-check `ollama ps`.
- **To undo:** set it to `0`, which is commonly reported to restore the macOS default (unsourced), and remove the line from `/etc/sysctl.conf`.

### 4. Tag choice {#config-tags}

- **Ollama 0.40 runs supported models on MLX by default on Apple silicon**, starting with Qwen 3.8, Qwen 3.6, Qwen 3.5 and Gemma 4 [\[4\]](#ref-4). MLX is Apple's machine-learning framework [\[3\]](#ref-3). The Windows tiers here list GGUF builds only.
- **How the Mac tables pick a build:** of the builds that fit the tier and pass the speed filter, the one with the highest estimate. An MLX build within 10% of that is listed instead, unless it would lose 15 tok/s on a machine where the faster build has it. Among MLX builds, `-nvfp4` comes first: Ollama says NVFP4 keeps model accuracy while cutting memory use [\[3\]](#ref-3). `-int4` is listed only when it's more than 10% faster, as for `qwen3.5:27b-int4`.
- **Why near-ties go to MLX:** Ollama reports NVFP4 generating about 20% faster than `q4_K_M` [\[5\]](#ref-5), and MLX is Ollama's default on Macs [\[4\]](#ref-4). The speed estimates don't include that gain, because it isn't measured on these machines.
- **Many short tags hold two builds.** For example, `qwen3.8:27b`, `qwen3.6:27b`, `qwen3.6:35b-a3b`, `qwen3.5:9b`, `gemma4:12b`, `gemma4:26b` and `nemotron-3.5-super:120b-a12b` each list an MLX build and a GGUF build [\[29\]](#ref-29). On Apple silicon Ollama picks MLX first; elsewhere it picks GGUF first [\[80\]](#ref-80). The tables always give the full tag.
- **`flint-1.1` and `qwen4` hold an MLX and a GGUF build too:** `flint-1.1:40b-a2b-nvfp4` and `-q4_K_M`, `qwen4:35b-a3b-nvfp4` and `-q4_K_M` [\[29\]](#ref-29). The Flint 1.0 GGUF build `flint:40b-a2b-gguf-nvfp4`, a Windows pick here, is NVFP4, made for NVIDIA GPUs [\[53\]](#ref-53), which llama.cpp's Metal backend also runs [\[54\]](#ref-54).
- **Third-party builds.** Where the table's Install column names an ollama.com upload, pull it like any other tag, with the user's name in front, e.g. `ollama pull fabricaai/qwen4-gsq:iq3_s-bf16`. Otherwise download the file(s) from the quantizer's Hugging Face repo and create the model locally with the library model's renderer and parser, which Ollama uses in place of the file's own chat template [\[81\]](#ref-81):

      # Modelfile, e.g. Unsloth's Qwen4 UD-IQ4_XS (two files: weights and n-gram table)
      FROM ./Qwen4-35B-A3B-UD-IQ4_XS-*.gguf
      RENDERER qwen4
      PARSER qwen4
      PARAMETER num_ctx 65536

  - **Settings:** copy the library model's `PARAMETER` lines too (`ollama show qwen4:35b-a3b --modelfile`), e.g. Qwen4's sampling and its `draft_num_predict 4` for speculative decoding; uploads may ship different ones or none.
  - **Renderer and parser** for each: `qwen4` for Qwen4, `inkling2` for Inkling 2 Mini, `nemochonk` for Mistral 5 Nano [\[8\]](#ref-8), `gemma4` for Gemma 4, the same as the library models [\[29\]](#ref-29). An Ollama collaborator confirmed that Modelfiles take `RENDERER` and `PARSER` lines in a closed issue ([\#17636](https://github.com/ollama/ollama/issues/17636)).
  - **Split builds** (Qwen4's weights plus n-gram table or both shards of Nano `UD-Q4_K_XL`): keep the original file names in one folder and point `FROM` at a wildcard that matches every file, as above; Ollama refuses a split build given only one of its files [\[82\]](#ref-82)[\[83\]](#ref-83).
  - **Don't use `FROM hf.co/...` for these builds.** Hugging Face supplies its own template and stop settings, and Ollama can't pull split files from it ([\#17743](https://github.com/ollama/ollama/pull/17743)). An Inkling build pulled that way returned empty replies until it was recreated from the file alone (closed issue [\#20074](https://github.com/ollama/ollama/issues/20074)).
  - Name a Gemma 4 12B model with `12b` in it (e.g. `gemma4-12b-qat`). Ollama picks Gemma 4's large-model renderer from the name, or else from the parameter count, and the 12B's (11.9B) falls just under its 12B cutoff [\[84\]](#ref-84).
  - The same `num_ctx` line replaces the context some uploads ship with: `slimlim/Inkling-2-Mini-GSQ-RCO-Q2_K_XL` ships 28672 and `robit/inkling-2-mini` 8192 [\[29\]](#ref-29).
- **To check which engine loaded,** run `ollama ps`: its RUNNER column reads `mlx` for the MLX build [\[85\]](#ref-85).
- **If an MLX build misbehaves, switch to the GGUF build of the same model** (listed beside it in the [Model reference](#model-reference)). It has the same score; the estimates differ by 10% or less, except for `nemotron-3.5-super` (the MLX build is 12% smaller) and `qwen3.8-flash-next` (the GGUF build is about 10% slower). For `flint-1.1` on 32-36 GB Macs, the GGUF build doesn't fit with 64k of context (estimate). Open MLX reports, none confirmed by Ollama:
  - [\#18754](https://github.com/ollama/ollama/issues/18754): the GPU only 50-70% busy on an M4 Pro (0.40). If MLX isn't faster on your Mac, use GGUF.
  - [\#18131](https://github.com/ollama/ollama/issues/18131): MLX's prompt cache pushing a 32 GB Mac into heavy swap during agent sessions, reported against a fixed 8 GiB cache budget. Ollama's MLX runner sizes the cache by memory pressure ([PR 19678](https://github.com/ollama/ollama/pull/19678)); [\#19886](https://github.com/ollama/ollama/issues/19886) reports the cache growing past RAM on a 64 GB Mac once macOS starts swapping (0.40.17). On 32-36 GB Macs, setting `OLLAMA_KV_CACHE_POLICY=lean` may help (estimate; [section 1](#config-server)) [\[73\]](#ref-73).

### 5. OpenCode 2.x (`~/.config/opencode/opencode.jsonc`) {#config-opencode}

**Ollama is discovered automatically.** OpenCode 2 probes `http://127.0.0.1:11434`, lists every Ollama model that can chat, and reads context, vision and tool-use capabilities from Ollama, with no provider config needed [\[86\]](#ref-86). Select a model as `ollama/<tag>`.

**Still override the context limit.** Discovery reads each model's maximum context from Ollama, not your `num_ctx` [\[87\]](#ref-87), and requests go through Ollama's `/v1` endpoint, which has no way to set the context size [\[88\]](#ref-88)[\[16\]](#ref-16). So keep the Modelfile fix from section 2, and tell OpenCode the same limit. A `limit` set in config overrides the discovered value [\[89\]](#ref-89). Example for a Mac with 48-96 GB, matching the Modelfile above [\[88\]](#ref-88)[\[86\]](#ref-86):

    {
      "$schema": "https://opencode.ai/config.json",
      "model": "ollama/oc-qwen3.8-27b",
      "providers": {
        "ollama": {
          "models": {
            "oc-qwen3.8-27b": {
              "name": "Qwen3.8 27B (local, 128k)",
              "capabilities": { "tools": true, "input": ["text", "image"], "output": ["text"] },
              "limit": { "context": 131072, "output": 32768 },
            },
          },
        },
      },
      "compaction": { "auto": true },
    }

- **`limit.context` must equal the model's `num_ctx`.** It tells OpenCode when to compact; it doesn't change Ollama. Automatic compaction is on by default and keeps 15% of the limit free, at least 16k tokens [\[90\]](#ref-90)[\[91\]](#ref-91). Below a limit of about 107k the 16k minimum applies, so at 64k it keeps 16k free; at 128k about 19.7k is kept free. `compaction.buffer` takes a percentage, such as `"20%"`, as well as a token count [\[1\]](#ref-1).
- **`limit.output` caps every reply, reasoning included.** OpenCode sends it to Ollama as `max_completion_tokens`, using the smaller of `limit.output` and the room left in the context window, or 32,000 tokens when `limit.output` isn't set ([OpenCode source](https://github.com/anomalyco/opencode/blob/v2.6.4/packages/ai/src/protocols/openai-chat.ts), [output limit](https://github.com/anomalyco/opencode/blob/v2.6.4/packages/core/src/session/model-request.ts)). Ollama honors it and counts reasoning tokens against it ([PR 20513](https://github.com/ollama/ollama/pull/20513)) [\[16\]](#ref-16). A thinking model can spend much of a step reasoning, so the example allows 32,768 tokens; for Flint 1.0, Recursive suggests at least that much for hard problems [\[47\]](#ref-47).
- **Background compaction is optional.** OpenCode writes a summary ahead of time by default, while the session keeps going; an unused summary still costs tokens [\[90\]](#ref-90)[\[1\]](#ref-1). With `OLLAMA_NUM_PARALLEL=1` ([section 1](#config-server)) Ollama serves one request per model at a time [\[73\]](#ref-73), so summary generation could contend with the next step if both reach Ollama together (estimate). The example keeps OpenCode's default; if you observe contention or want to avoid unused summaries, set `"compaction": { "background": false }` to write the summary only when compaction is due [\[90\]](#ref-90). Preparing it during idle time can instead make compaction less disruptive.
- **OpenCode can only report calls it receives.** When OpenCode receives bad tool-call JSON, it sends the model a tool error so it can retry [\[92\]](#ref-92). Ollama can drop a malformed call before it reaches OpenCode (see [Gemma 4 in Watched issues](#watched-issues)).
- **Key names changed from 1.x:** 2.x uses `providers`, `package`, `settings` and `capabilities.tools` [\[88\]](#ref-88)[\[86\]](#ref-86), where 1.x used `provider`, `npm`, `options` and `tool_call` [\[93\]](#ref-93). `small_model` isn't in the 2.x docs; title and summary work is done by hidden built-in agents [\[94\]](#ref-94).
- **The config schema describes 2.x.** The schema at `opencode.ai/config.json` has the `providers` key and marks 1.x keys such as `provider` and `small_model` as deprecated [\[93\]](#ref-93).
- **Remote Ollama:** set `providers.ollama.settings.baseURL` to its `/v1` URL [\[86\]](#ref-86).
- **Keep MCP servers to a minimum.** MCP tools consume model context [\[95\]](#ref-95), on top of OpenCode's own system prompt and tools.
- **Prefer the config above to `ollama launch opencode`.** Ollama's OpenCode page shows only 1.x setup (the Windows install is the 1.x package `opencode-ai`; the manual config uses `provider` and `npm`) [\[15\]](#ref-15). Also, with `ollama launch opencode` an agent's own model setting in OpenCode 2 can override the model it picks [\[96\]](#ref-96).

------------------------------------------------------------------------

## Neutrino-2 (unranked) {#neutrino-2}

**For 16 GB Macs, Fermion Research’s Neutrino-2 is worth watching.** It compresses Inkling 2 Mini to 4.84 GB on Apple silicon and 4.80 GB on NVIDIA. Fermion distributes `.weights` files for its own runtime. Its local API supports OpenAI-compatible chat, but OpenCode tool calling is unverified. The builds fall outside the Ollama rankings [\[97\]](#ref-97).

| What Fermion measured | Vendor result [\[97\]](#ref-97) |
|:---|:---|
| Decode speed on a 16 GB M5 MacBook Air | 44.4 tok/s without speculative decoding; 102.1 tok/s with the 131 MB draft head |
| Memory on a 16 GB MacBook Air at 131,072 tokens | 6.3 GB with Fermion-KV Compact; 9.9 GB with the FP16 cache |
| Average accuracy across nine benchmarks | 86.97% versus 88.01% for Inkling 2 Mini, or 98.8% of the original average |

These results do not establish fit on an 8 GB Mac or predict speed on other chips. The nine benchmarks omit Terminal-Bench 2.1.

**Windows 10/11 and Linux (x86-64 or Arm64):** Fermion specifies a Turing or newer NVIDIA GPU. Its model card gives the following context limits [\[97\]](#ref-97):

| NVIDIA VRAM | Context | Conditions |
|:---|:---|:---|
| 6 GB | 16K | `fermion-research` 0.3.38 or later keeps some expert weights in system RAM |
| 8 GB | 32K | Fermion-KV 4-bit cache |
| 16 GB or more | 131K | Fermion-KV 4-bit cache |

For the [Windows 32 GB tier](#tier-win-32), the 6 GB and 8 GB configurations both fall short of the 64K context required for the coding tables [\[15\]](#ref-15).

**Check the license before internal business use.** The Fermion Community License 1.1 small-business terms require both prior fiscal year gross revenue and total funding to be below US$1 million each, including affiliates. Commercial use under those terms requires free registration. Organizations outside the license’s free-use categories need a commercial license [\[98\]](#ref-98).

------------------------------------------------------------------------

## Watched issues

A closed issue may still affect your installation until your Ollama release includes the fix.

| Issue | Affects | Effect when closed |
|:---|:---|:---|
| [\#18754](https://github.com/ollama/ollama/issues/18754) MLX runner underuses the GPU (0.40) | Mac MLX builds | Removes the "if MLX isn't faster" caution |
| [\#18131](https://github.com/ollama/ollama/issues/18131) MLX prompt cache causes heavy swap on 32 GB; [\#19886](https://github.com/ollama/ollama/issues/19886) MLX cache grows past RAM once macOS swaps | MLX builds on Mac 32-36 GB and up | Removes the swap caution |
| [\#17426](https://github.com/ollama/ollama/issues/17426), [\#15880](https://github.com/ollama/ollama/issues/15880) `qwen3.6:35b-a3b` hangs or loops on MLX | `qwen3.6:35b-a3b-nvfp4` | Removes the caution |
| [\#17362](https://github.com/ollama/ollama/issues/17362) `gemma4:12b` MLX slower than expected | `gemma4:12b-nvfp4` | Removes the caution |
| [\#17882](https://github.com/ollama/ollama/issues/17882), [\#19273](https://github.com/ollama/ollama/issues/19273), [\#19549](https://github.com/ollama/ollama/issues/19549), [\#20022](https://github.com/ollama/ollama/issues/20022): malformed Gemma 4 tool calls can fail or be dropped | Gemma 4. An Ollama maintainer proposes constraining call syntax during generation on both MLX and llama.cpp ([PR \#20239](https://github.com/ollama/ollama/pull/20239)). | Recheck the warning when the fix ships |
| [\#17778](https://github.com/ollama/ollama/issues/17778) `qwen3.8` HTTP 500 "no user query found" | `qwen3.8:27b`, `qwen3.8-flash-next` | Removes the Mac 128 GB warning |
| [\#19191](https://github.com/ollama/ollama/issues/19191) Flint re-sends integer tool arguments as strings | `flint`, `flint-1.1` (all builds use the `flint` renderer) | Removes the caution |
| [\#20232](https://github.com/ollama/ollama/issues/20232) GGUF load failures reported on older Homebrew packages | Macs where Ollama was installed with Homebrew | Removes the install caution |
| [\#20175](https://github.com/ollama/ollama/issues/20175), [\#20594](https://github.com/ollama/ollama/issues/20594) `qwen4` MLX build crashes | `qwen4:35b-a3b-nvfp4` | Removes the caution |
| [\#20402](https://github.com/ollama/ollama/issues/20402) `qwen4` MLX build garbles context with concurrent requests | `qwen4:35b-a3b-nvfp4` | Removes the caution |
| [\#20209](https://github.com/ollama/ollama/issues/20209) `inkling-2-mini` MLX prompt cache isn't reused | `inkling-2-mini:26b-a5b-nvfp4` | Removes the caution |
| [\#17656](https://github.com/ollama/ollama/issues/17656), [\#18269](https://github.com/ollama/ollama/issues/18269) Muse Glimmer `30b-mlx` tag | `muse-glimmer:30b-mlx`, which holds the `30b-nvfp4` weights | Removes the caution on `30b-nvfp4` |

------------------------------------------------------------------------

## Sources {#sources}

<ol class="refs">
<li id="ref-1">OpenCode 2.x release (npm <code>@opencode/cli</code> 2.6.7): <a href="https://registry.npmjs.org/@opencode/cli/latest">https://registry.npmjs.org/@opencode/cli/latest</a>; release notes: <a href="https://github.com/anomalyco/opencode/releases/tag/v2.6.7">v2.6.7</a> · <a href="https://github.com/anomalyco/opencode/releases/tag/v2.6.3">v2.6.3</a> · <a href="https://github.com/anomalyco/opencode/releases/tag/v2.6.1">v2.6.1</a> · <a href="https://github.com/anomalyco/opencode/releases/tag/v2.6.0">v2.6.0</a> · <a href="https://github.com/anomalyco/opencode/releases/tag/v2.5.1">v2.5.1</a> · <a href="https://github.com/anomalyco/opencode/releases/tag/v2.5.0">v2.5.0</a> · <a href="https://github.com/anomalyco/opencode/releases/tag/v2.4.5">v2.4.5</a> · <a href="https://github.com/anomalyco/opencode/releases/tag/v2.4.4">v2.4.4</a> · <a href="https://github.com/anomalyco/opencode/releases/tag/v2.4.3">v2.4.3</a> · <a href="https://github.com/anomalyco/opencode/releases/tag/v2.4.2">v2.4.2</a> · <a href="https://github.com/anomalyco/opencode/releases/tag/v2.4.1">v2.4.1</a> (config-only providers such as Ollama listed in <code>/models</code>) · <a href="https://github.com/anomalyco/opencode/releases/tag/v2.4.0">v2.4.0</a> (a provider <code>timeout</code> also covers compaction requests) · <a href="https://github.com/anomalyco/opencode/releases/tag/v2.3.2">v2.3.2</a> · <a href="https://github.com/anomalyco/opencode/releases/tag/v2.3.1">v2.3.1</a> (background compaction on by default) · <a href="https://github.com/anomalyco/opencode/releases/tag/v2.3.0">v2.3.0</a> · <a href="https://github.com/anomalyco/opencode/releases/tag/v2.2.7">v2.2.7</a> · <a href="https://github.com/anomalyco/opencode/releases/tag/v2.2.6">v2.2.6</a> · <a href="https://github.com/anomalyco/opencode/releases/tag/v2.2.5">v2.2.5</a> (<code>compaction.buffer</code> as a percentage)</li>
<li id="ref-2">Ollama release notes: <a href="https://github.com/ollama/ollama/releases/tag/v0.40.26">v0.40.26</a> (2026-12-24; Muse Glimmer tool calling, MLX prompt cache reuse in Claude Code, Chat Completions handling of empty tool arguments); <a href="https://github.com/ollama/ollama/releases/tag/v0.40.25">v0.40.25</a> (2026-12-19; Muse Glimmer 1.5, Mistral 5 on MLX, llama.cpp b13494); v0.40.24 (published 2026-12-17; MolmoWeb2, more reliable tool calling through the OpenAI-compatible API, Qwen4 draft-model crash fix on Apple silicon, better macOS memory tracking): <a href="https://github.com/ollama/ollama/releases/tag/v0.40.24">https://github.com/ollama/ollama/releases/tag/v0.40.24</a>; v0.40.23 (published 2026-12-14; Nemotron 3.5 Decision, Clef 2 and d3.1-nano decision models, faster Qwen4, Qwen3.8 Flash Next, Qwen 3.6 and 3.5 on Apple silicon, GGUF replies that are cut off report an error, better Nemotron Bolt tool calling): <a href="https://github.com/ollama/ollama/releases/tag/v0.40.23">https://github.com/ollama/ollama/releases/tag/v0.40.23</a>; v0.40.22 (Qwen4 reasoning levels, MLX stop sequences honored, MLX conversations paged to disk, llama.cpp and MLX updates): <a href="https://github.com/ollama/ollama/releases/tag/v0.40.22">https://github.com/ollama/ollama/releases/tag/v0.40.22</a>; v0.40.21 (published 2026-12-04; Qwen4-35B-A3B, llama.cpp b12973): <a href="https://github.com/ollama/ollama/releases/tag/v0.40.21">https://github.com/ollama/ollama/releases/tag/v0.40.21</a>; v0.40.20 (published 2026-11-28; MedGemma 2, Molmo 3, MLX restore points kept, Gemma 4 tool-call parsing fixes, OpenAI-compatible stream errors): <a href="https://github.com/ollama/ollama/releases/tag/v0.40.20">https://github.com/ollama/ollama/releases/tag/v0.40.20</a>; v0.40.19 (published 2026-11-26; Inkling 2 updates, llama-server bump): <a href="https://github.com/ollama/ollama/releases/tag/v0.40.19">https://github.com/ollama/ollama/releases/tag/v0.40.19</a>; v0.40.18 (published 2026-11-24; llama.cpp b12651, faster Inkling 2 on Metal): <a href="https://github.com/ollama/ollama/releases/tag/v0.40.18">https://github.com/ollama/ollama/releases/tag/v0.40.18</a>; v0.40.17 (published 2026-11-10; Inkling 2 Mini on Apple silicon, &ldquo;Ollama on Apple silicon now serves multiple requests at once&rdquo;, <code>ollama launch opencode</code> sets thinking options from model metadata): <a href="https://github.com/ollama/ollama/releases/tag/v0.40.17">https://github.com/ollama/ollama/releases/tag/v0.40.17</a>; v0.40.16 (published 2026-11-09; Ripple Preview, updated llama.cpp): <a href="https://github.com/ollama/ollama/releases/tag/v0.40.16">https://github.com/ollama/ollama/releases/tag/v0.40.16</a>; v0.40.15 (published 2026-11-03; MiMo V2.6, AutoTrust decision models): <a href="https://github.com/ollama/ollama/releases/tag/v0.40.15">https://github.com/ollama/ollama/releases/tag/v0.40.15</a>; v0.40.14 (published 2026-11-03; OpenAI-compatible endpoints keep a model&rsquo;s packaged sampler defaults): <a href="https://github.com/ollama/ollama/releases/tag/v0.40.14">https://github.com/ollama/ollama/releases/tag/v0.40.14</a>; v0.40.13 (published 2026-10-28; LFM3 on Linux and Windows): <a href="https://github.com/ollama/ollama/releases/tag/v0.40.13">https://github.com/ollama/ollama/releases/tag/v0.40.13</a>; v0.40.12 (published 2026-10-27; LFM3 on Apple silicon, DFlash2 speculative decoding on MLX, &ldquo;<code>ollama launch</code> now works with OpenCode v2&rdquo;): <a href="https://github.com/ollama/ollama/releases/tag/v0.40.12">https://github.com/ollama/ollama/releases/tag/v0.40.12</a>; v0.40.11 (published 2026-10-24; speech, d3 decision models): <a href="https://github.com/ollama/ollama/releases/tag/v0.40.11">https://github.com/ollama/ollama/releases/tag/v0.40.11</a>; v0.40.10 (published 2026-10-23; Nemotron 3.5 Bolt E4B): <a href="https://github.com/ollama/ollama/releases/tag/v0.40.10">https://github.com/ollama/ollama/releases/tag/v0.40.10</a>; v0.40.9 (published 2026-10-22; &ldquo;Flint on Linux and Windows&rdquo;): <a href="https://github.com/ollama/ollama/releases/tag/v0.40.9">https://github.com/ollama/ollama/releases/tag/v0.40.9</a>; v0.40.8 (published 2026-10-21; Flint, &ldquo;supported on MacOS&rdquo;, other GPUs in a later release): <a href="https://github.com/ollama/ollama/releases/tag/v0.40.8">https://github.com/ollama/ollama/releases/tag/v0.40.8</a>; v0.40.7 (published 2026-10-18; <code>ollama show</code> reports renderer and parser; llama.cpp and MLX update): <a href="https://github.com/ollama/ollama/releases/tag/v0.40.7">https://github.com/ollama/ollama/releases/tag/v0.40.7</a>; v0.40.5 (published 2026-10-14; Nemotron 3.5 support in llama.cpp, MLX update): <a href="https://github.com/ollama/ollama/releases/tag/v0.40.5">https://github.com/ollama/ollama/releases/tag/v0.40.5</a>; v0.40.4 (published 2026-10-12; MLX fixes in PRs 18955 and 18956): <a href="https://github.com/ollama/ollama/releases/tag/v0.40.4">https://github.com/ollama/ollama/releases/tag/v0.40.4</a></li>
<li id="ref-3">Ollama blog, MLX on Apple silicon: <a href="https://ollama.com/blog/mlx">https://ollama.com/blog/mlx</a></li>
<li id="ref-4">Ollama v0.40.0 release notes, &ldquo;Models run on MLX on Apple Silicon by default&rdquo;: <a href="https://github.com/ollama/ollama/releases/tag/v0.40.0">https://github.com/ollama/ollama/releases/tag/v0.40.0</a></li>
<li id="ref-5">Ollama blog, MLX performance: <a href="https://ollama.com/blog/mlx-performance">https://ollama.com/blog/mlx-performance</a></li>
<li id="ref-6">Ornith Team, Ornith-1.5 announcement and benchmark tables: <a href="https://ornith.ai/ornith_1_5.html">https://ornith.ai/ornith_1_5.html</a></li>
<li id="ref-7">Artificial Analysis leaderboard (per-eval scores and Terminal-Bench 2.1 and 4.1, read 2026-12-26): <a href="https://artificialanalysis.ai/leaderboards/models">leaderboard</a> · <a href="https://artificialanalysis.ai/models/muse-glimmer-1-5">Muse Glimmer 1.5</a>. Deprecated models&rsquo; scores come from their own AA pages, e.g. <a href="https://artificialanalysis.ai/models/qwen3-5-27b">Qwen3.5 27B</a>. GDP.pdf v1.0 scores come from the <a href="https://web.archive.org/web/20261218010324/https://artificialanalysis.ai/leaderboards/models">last archived leaderboard on Index v5.0.2</a> (2026-12-18 01:03 UTC) and archived pages for deprecated models.</li>
<li id="ref-8">Mistral 5 Nano model card, Ollama defaults and tag configs: <a href="https://huggingface.co/mistralai/NemoChonk-Nano-95B-A7B-Preview">https://huggingface.co/mistralai/NemoChonk-Nano-95B-A7B-Preview</a> · <a href="https://raw.githubusercontent.com/ollama/ollama/v0.40.25/model/renderers/nemochonk.go">https://raw.githubusercontent.com/ollama/ollama/v0.40.25/model/renderers/nemochonk.go</a> · <a href="https://registry.ollama.ai/v2/library/mistral-5-nano/blobs/sha256:c61fc9619927529036c9cc4b5c9979c11500184365713d177894029c5cb47c4e">https://registry.ollama.ai/v2/library/mistral-5-nano/blobs/sha256:c61fc9619927529036c9cc4b5c9979c11500184365713d177894029c5cb47c4e</a> · <a href="https://registry.ollama.ai/v2/library/mistral-5-nano/blobs/sha256:7e6f4139cc496aaff45769ba56f453038e52780b488ea87b24a414b8c5c29bca">https://registry.ollama.ai/v2/library/mistral-5-nano/blobs/sha256:7e6f4139cc496aaff45769ba56f453038e52780b488ea87b24a414b8c5c29bca</a></li>
<li id="ref-9">Mistral 5 Ecosystem Open-Weight License, sections 2 and 3: <a href="https://huggingface.co/mistralai/NemoChonk-Nano-95B-A7B-Preview/blob/main/LICENSE.md">https://huggingface.co/mistralai/NemoChonk-Nano-95B-A7B-Preview/blob/main/LICENSE.md</a></li>
<li id="ref-10">Thinking Machines, Inkling 2 Mini model card (26.4B total, 3.4B active, 5.4B effective active with three passes through the looped layers; known limitations; Terminal-Bench 2.1 run in pi; Apache 2.0): <a href="https://thinkingmachines.ai/model-card/inkling-2-mini/">https://thinkingmachines.ai/model-card/inkling-2-mini/</a></li>
<li id="ref-11">LMArena text leaderboard with style control, overall category, published 2026-12-24 (dataset config <code>text_style_control</code>, split <code>latest</code>; ratings with lower and upper bounds; for duplicate names use the row with the most votes): <a href="https://huggingface.co/datasets/lmarena-ai/leaderboard-dataset">https://huggingface.co/datasets/lmarena-ai/leaderboard-dataset</a>; leaderboard: <a href="https://lmarena.ai/leaderboard/text">https://lmarena.ai/leaderboard/text</a></li>
<li id="ref-12">Recursive, Flint 1.1 model card (39.8B total, ~2.5B active; Terminal-Bench 2.1 64.5 with Terminus 2, BF16, mean pass@1 over 5 attempts; NVFP4 simulated in BF16 costs 1.2 points of solve rate across six agents; temperature 1.0, top-p 0.95, top-k 20; Apache 2.0): <a href="https://huggingface.co/RecursiveSI/flint-v1.1">https://huggingface.co/RecursiveSI/flint-v1.1</a></li>
<li id="ref-13">IST Austria DASLab, Qwen4-35B-A3B GSQ-RCO GGUF model card (results table: full BF16 model and each build on AIME25, GPQA-Diamond, LiveCodeBench v6, Terminal-Bench 2.1 with Terminus-2 and DeepSWE 1.1, one seed for the agentic benchmarks, all at reasoning effort xhigh; n-gram table kept off the GPU in llama.cpp): <a href="https://huggingface.co/ISTA-DASLab/Qwen4-35B-A3B-GSQ-RCO-GGUF">https://huggingface.co/ISTA-DASLab/Qwen4-35B-A3B-GSQ-RCO-GGUF</a></li>
<li id="ref-14">Ollama docs, Context length: <a href="https://docs.ollama.com/context-length">https://docs.ollama.com/context-length</a></li>
<li id="ref-15">Ollama docs, OpenCode integration: <a href="https://docs.ollama.com/integrations/opencode">https://docs.ollama.com/integrations/opencode</a></li>
<li id="ref-16">Ollama docs, OpenAI compatibility: <a href="https://docs.ollama.com/api/openai-compatibility">https://docs.ollama.com/api/openai-compatibility</a></li>
<li id="ref-17">Artificial Analysis, Intelligence Index methodology (v5.1.1 evals and weights; GDP.pdf v1.1 &ldquo;Scores are not directly comparable with v1.0&rdquo;; legacy evaluations: HLE, AA-LCR and CritPt removed or replaced in v5.0; AA-Omniscience v1.1 &ldquo;not directly comparable with v1&rdquo;; version history): <a href="https://artificialanalysis.ai/methodology/intelligence-benchmarking">https://artificialanalysis.ai/methodology/intelligence-benchmarking</a></li>
<li id="ref-18">Liquid AI, LFM3-1.7B model card (benchmark table: Terminal-Bench 2.1 (OpenCode) 12.92; LFM Open License v1.0): <a href="https://huggingface.co/LiquidAI/LFM3-1.7B">https://huggingface.co/LiquidAI/LFM3-1.7B</a></li>
<li id="ref-19">Ollama v0.40.22 source, Qwen4 renderer (default reasoning effort &ldquo;high&rdquo;): <a href="https://github.com/ollama/ollama/blob/v0.40.22/model/renderers/qwen4.go">https://github.com/ollama/ollama/blob/v0.40.22/model/renderers/qwen4.go</a></li>
<li id="ref-20">Ollama v0.40.5 source, default thinking per model (local models default thinking on; Qwen 3.8 defaults to "medium"), applied to chat requests that don't set it: <a href="https://github.com/ollama/ollama/blob/v0.40.5/server/model_thinking.go">https://github.com/ollama/ollama/blob/v0.40.5/server/model_thinking.go</a> · <a href="https://github.com/ollama/ollama/blob/v0.40.5/model/renderers/thinking.go">https://github.com/ollama/ollama/blob/v0.40.5/model/renderers/thinking.go</a></li>
<li id="ref-21">IST Austria DASLab, Inkling 2 Mini GSQ-RCO GGUF model card (AIME25 over 10 runs, GPQA-Diamond and LiveCodeBench v6 over 3 runs each, at reasoning effort xhigh, against the released model): <a href="https://huggingface.co/ISTA-DASLab/Inkling-2-Mini-GSQ-RCO-GGUF">https://huggingface.co/ISTA-DASLab/Inkling-2-Mini-GSQ-RCO-GGUF</a></li>
<li id="ref-22">Unsloth, Qwen4 35B-A3B guide (per-build accuracy on GSM8K, MATH-500, CRUXEval-O and MMLU-Pro against the full BF16 model: 300 questions, four samples each, thinking enabled; n-gram table precision and size per build): <a href="https://unsloth.ai/docs/models/qwen4">https://unsloth.ai/docs/models/qwen4</a>; files: <a href="https://huggingface.co/unsloth/Qwen4-35B-A3B-GGUF">https://huggingface.co/unsloth/Qwen4-35B-A3B-GGUF</a></li>
<li id="ref-23">Unsloth, Inkling 2 Mini guide (mean KL divergence and same-top-token agreement per build against UD-Q8_K_XL, which keeps the released NVFP4 expert weights and BF16 elsewhere): <a href="https://unsloth.ai/docs/models/inkling-2-mini">https://unsloth.ai/docs/models/inkling-2-mini</a>; files: <a href="https://huggingface.co/unsloth/Inkling-2-Mini-GGUF">https://huggingface.co/unsloth/Inkling-2-Mini-GGUF</a></li>
<li id="ref-24">Unsloth, Gemma 4 QAT guide (KL divergence and top-1 agreement against the BF16 QAT checkpoint, for a naive Q4_0 conversion and for Unsloth's UD-Q4_K_XL conversion): <a href="https://unsloth.ai/docs/models/gemma-4/qat">https://unsloth.ai/docs/models/gemma-4/qat</a>; files: <a href="https://huggingface.co/unsloth/gemma-4-26B-A4B-it-qat-GGUF">26B-A4B</a> · <a href="https://huggingface.co/unsloth/gemma-4-12B-it-qat-GGUF">12B</a></li>
<li id="ref-25">Unsloth, Nano quantization results and GGUF files: <a href="https://unsloth.ai/docs/models/mistral-5-nemochonk#gguf-kld-benchmarks">https://unsloth.ai/docs/models/mistral-5-nemochonk#gguf-kld-benchmarks</a> · <a href="https://huggingface.co/unsloth/NemoChonk-Nano-95B-A7B-Preview-GGUF">https://huggingface.co/unsloth/NemoChonk-Nano-95B-A7B-Preview-GGUF</a></li>
<li id="ref-26">Unsloth, Qwen3.8 guide (&ldquo;GSQ-RCO results are misleading&rdquo;: estimated one trial and a 96K budget for IST Austria&rsquo;s Qwen3.8-27B AIME25 and LiveCodeBench results; 14 trials, 93-96% recovery): <a href="https://unsloth.ai/docs/models/qwen3.8">https://unsloth.ai/docs/models/qwen3.8</a>; Qwen3.8-Flash-Next guide: <a href="https://unsloth.ai/docs/models/qwen3.8-next">https://unsloth.ai/docs/models/qwen3.8-next</a></li>
<li id="ref-27">Ollama source, tool support read from the model's chat template (<code>chatTemplateHasToolSupport</code>, v0.40.1) or from its built-in tool-call parser (<code>parserCapabilities</code>, v0.40.5): <a href="https://github.com/ollama/ollama/blob/v0.40.1/server/images.go">https://github.com/ollama/ollama/blob/v0.40.1/server/images.go</a> · <a href="https://github.com/ollama/ollama/blob/v0.40.5/server/images.go">https://github.com/ollama/ollama/blob/v0.40.5/server/images.go</a></li>
<li id="ref-28">Ollama v0.40.5 source, llama.cpp's Jinja chat template used unless Ollama renders the chat itself (<code>DisableJinja: usesOllamaRenderedChat(m)</code>): <a href="https://github.com/ollama/ollama/blob/v0.40.5/server/routes.go">https://github.com/ollama/ollama/blob/v0.40.5/server/routes.go</a></li>
<li id="ref-29">Ollama registry manifests and config blobs (<code>runner</code>, <code>format</code> and <code>parser</code> fields; sampling defaults from the params layer, the config&rsquo;s <code>generation_defaults</code> and GGUF <code>general.sampling.*</code> metadata), e.g. <a href="https://registry.ollama.ai/v2/library/qwen3.5/manifests/9b">https://registry.ollama.ai/v2/library/qwen3.5/manifests/9b</a></li>
<li id="ref-30">llama.cpp b13085 (the build Ollama 0.40.22 pins), Qwen4 model: the per-layer n-gram embedding is read lazily from the memory-mapped file on the CPU: <a href="https://github.com/ggml-org/llama.cpp/blob/b13085/src/models/qwen4exp.cpp">qwen4exp.cpp</a></li>
<li id="ref-31">Ollama v0.40.22 source, MLX runner maps Qwen4's n-gram tables from disk and keeps them out of the GPU load (<code>openHostPLETables</code>, <code>SkippedTensorNames</code>): <a href="https://github.com/ollama/ollama/blob/v0.40.22/mlxrunner/model/qwen4_exp/ple_host.go">ple_host.go</a>; the load check leaves them out too (<code>modelGPUBytes</code>): <a href="https://github.com/ollama/ollama/blob/v0.40.22/mlxrunner/memory.go">memory.go</a></li>
<li id="ref-32">Apple MacBook Pro tech specs: <a href="https://support.apple.com/en-us/111893">111893</a> · <a href="https://support.apple.com/en-us/111902">111902</a> · <a href="https://support.apple.com/en-us/111901">111901</a> · <a href="https://support.apple.com/en-us/111869">111869</a> · <a href="https://support.apple.com/en-us/111340">111340</a> · <a href="https://support.apple.com/en-us/111838">111838</a> · <a href="https://support.apple.com/en-us/117735">117735</a> · <a href="https://support.apple.com/en-us/117736">117736</a> · <a href="https://support.apple.com/en-us/117737">117737</a> · <a href="https://support.apple.com/en-us/121552">121552</a> · <a href="https://support.apple.com/en-us/121553">121553</a> · <a href="https://support.apple.com/en-us/121554">121554</a> · <a href="https://support.apple.com/en-us/125405">125405</a> · <a href="https://support.apple.com/en-us/126318">126318</a> · <a href="https://support.apple.com/en-us/126319">126319</a> · <a href="https://support.apple.com/en-us/148301">148301</a> · <a href="https://support.apple.com/en-us/148302">148302</a> · <a href="https://support.apple.com/en-us/148300">148300</a></li>
<li id="ref-33">NVIDIA professional laptop GPU comparison: <a href="https://www.nvidia.com/en-us/products/workstations/professional-laptops/compare/">https://www.nvidia.com/en-us/products/workstations/professional-laptops/compare/</a></li>
<li id="ref-34">Dell specs: Latitude 7350 <a href="https://dl.dell.com/content/manual34075453-latitude-7350-owner-s-manual.pdf">owner's manual</a> · Pro 14 Premium PA14250 <a href="https://dl.dell.com/content/manual2592419-dell-pro-14-premium-pa14250-owner-s-manual.pdf">owner's manual</a> · PA14260 <a href="https://dl.dell.com/content/manual19413430-dell-pro-14-premium-pa14260-setup-and-specifications.pdf">setup and specifications</a> · Pro Max 16 <a href="https://www.delltechnologies.com/asset/en-us/products/workstations/technical-support/dell-pro-max-16-laptop-spec-sheet.pdf">spec sheet</a> · Pro Max 16 Plus <a href="https://www.delltechnologies.com/asset/en-us/products/workstations/technical-support/dell-pro-max-16-plus-laptop-spec-sheet.pdf">spec sheet</a></li>
<li id="ref-35">Ollama library, granite4.2: <a href="https://ollama.com/library/granite4.2">https://ollama.com/library/granite4.2</a></li>
<li id="ref-36">OpenBMB, MiniCPM-V 4.6 model card (built on SigLIP2-400M and Qwen3.5-0.8B; Apache 2.0): <a href="https://huggingface.co/openbmb/MiniCPM-V-4.6">https://huggingface.co/openbmb/MiniCPM-V-4.6</a></li>
<li id="ref-37">Ollama library tags pages, e.g. <a href="https://ollama.com/library/qwen3.5/tags">https://ollama.com/library/qwen3.5/tags</a></li>
<li id="ref-38">Ollama PR 18078, &ldquo;MLX: make Qwen3.8 Flash Next memory efficient&rdquo; (memory-maps the 26.8 GiB NVFP4 PLE table; &ldquo;reduces wired model memory from 97.6 to 70.8 GiB&rdquo;), merged 2026-11-06, in v0.40.16: <a href="https://github.com/ollama/ollama/pull/18078">https://github.com/ollama/ollama/pull/18078</a></li>
<li id="ref-39">Qwen4-35B-A3B model card (35B with 3B activated, plus 20B n-gram embedding and 2B MTP; sampling parameters; Apache 2.0): <a href="https://huggingface.co/Qwen/Qwen4-35B-A3B">https://huggingface.co/Qwen/Qwen4-35B-A3B</a></li>
<li id="ref-40">NVIDIA, Nemotron 3.5 Super VL 120B-A12B model card (API catalog copy; BF16 and NVFP4 benchmark table): <a href="https://build.nvidia.com/nvidia/nemotron-3.5-super-vl-120b-a12b.md">https://build.nvidia.com/nvidia/nemotron-3.5-super-vl-120b-a12b.md</a></li>
<li id="ref-41">NVIDIA NeMo Gym, Nemotron 3.5 Super Terminal-Bench 2.1 recipe (&ldquo;The Terminus-2 agent works in a tmux session inside each task&rsquo;s container&rdquo;): <a href="https://github.com/NVIDIA-NeMo/Gym/blob/main/nemotron_recipes/super-3.5/terminal-bench-2.1.yaml">https://github.com/NVIDIA-NeMo/Gym/blob/main/nemotron_recipes/super-3.5/terminal-bench-2.1.yaml</a></li>
<li id="ref-42">Ollama docs, Hardware support (GPU, Vulkan): <a href="https://docs.ollama.com/gpu">https://docs.ollama.com/gpu</a></li>
<li id="ref-43">OpenAI, gpt-oss-20b model card (21B parameters, 3.6B active; Apache 2.0): <a href="https://huggingface.co/openai/gpt-oss-20b">https://huggingface.co/openai/gpt-oss-20b</a></li>
<li id="ref-44">Dell, Dell Pro Precision 5 Series 16 (PW516261) brochure: <a href="https://www.delltechnologies.com/asset/en-us/products/workstations/briefs-summaries/dell-pro-precision-5-series-16-laptop-pw516261-brochure.pdf">https://www.delltechnologies.com/asset/en-us/products/workstations/briefs-summaries/dell-pro-precision-5-series-16-laptop-pw516261-brochure.pdf</a>; Dell support page: <a href="https://www.dell.com/support/product-details/en-us/product/dell-pro-precision-pw516261-laptop/overview">https://www.dell.com/support/product-details/en-us/product/dell-pro-precision-pw516261-laptop/overview</a></li>
<li id="ref-45">Ollama library, north-mini-code-1.0: <a href="https://ollama.com/library/north-mini-code-1.0">https://ollama.com/library/north-mini-code-1.0</a></li>
<li id="ref-46">Google, Gemma 4 QAT Q4_0 GGUF files (original 2026-06-05 revisions match the Ollama tags; later revisions differ): <a href="https://huggingface.co/google/gemma-4-26B-A4B-it-qat-q4_0-gguf">26B-A4B</a> · <a href="https://huggingface.co/google/gemma-4-12B-it-qat-q4_0-gguf">12B</a></li>
<li id="ref-47">Recursive, Flint model card (39.8B total, ~2.5B active; Terminal-Bench 2.1 54.9 BF16 and 53.7 NVFP4 in the evaluation chart; sampling settings; Apache 2.0): <a href="https://huggingface.co/RecursiveSI/flint">https://huggingface.co/RecursiveSI/flint</a></li>
<li id="ref-48">Hugging Face model cards: <a href="https://huggingface.co/Qwen">Qwen</a> · <a href="https://huggingface.co/google/gemma-4-12B-it">Gemma 4 12B</a></li>
<li id="ref-49">Qwen3.8-27B model card: <a href="https://huggingface.co/Qwen/Qwen3.8-27B">https://huggingface.co/Qwen/Qwen3.8-27B</a></li>
<li id="ref-50">Ollama library, gemma4 (26B A4B: total and active parameters): <a href="https://ollama.com/library/gemma4">https://ollama.com/library/gemma4</a></li>
<li id="ref-51">Ornith-1.0-9B model card: <a href="https://huggingface.co/ornith-ai/Ornith-1.0-9B-GGUF">https://huggingface.co/ornith-ai/Ornith-1.0-9B-GGUF</a></li>
<li id="ref-52">Ollama library, ornith-1.5: <a href="https://ollama.com/library/ornith-1.5">https://ollama.com/library/ornith-1.5</a></li>
<li id="ref-53">Recursive, Flint NVFP4 GGUF model card (&ldquo;primarily intended for NVIDIA GPUs using llama.cpp with CUDA&rdquo;): <a href="https://huggingface.co/RecursiveSI/flint-nvfp4-gguf">https://huggingface.co/RecursiveSI/flint-nvfp4-gguf</a></li>
<li id="ref-54">llama.cpp PR 32825, &ldquo;metal : add NVFP4 support&rdquo; (merged 2026-11-23): <a href="https://github.com/ggml-org/llama.cpp/pull/32825">https://github.com/ggml-org/llama.cpp/pull/32825</a>; included in b12734 (<a href="https://github.com/ggml-org/llama.cpp/blob/b12734/ggml/src/ggml-metal/ggml-metal-device.m">ggml-metal-device.m</a>), the version Ollama 0.40.19 pins: <a href="https://github.com/ollama/ollama/blob/v0.40.19/LLAMA_CPP_VERSION">LLAMA_CPP_VERSION</a></li>
<li id="ref-55">Ollama library, qwen3.8-flash-next (parameters and license): <a href="https://ollama.com/library/qwen3.8-flash-next">https://ollama.com/library/qwen3.8-flash-next</a></li>
<li id="ref-56">Ollama library, granite4 (sizes and license): <a href="https://ollama.com/library/granite4">https://ollama.com/library/granite4</a></li>
<li id="ref-57">Ollama library, nemotron-3.5-super: <a href="https://ollama.com/library/nemotron-3.5-super">https://ollama.com/library/nemotron-3.5-super</a></li>
<li id="ref-58">Meta and Ollama, Muse Glimmer 1.5: <a href="https://huggingface.co/meta-models/Muse-Glimmer-1.5-30B">https://huggingface.co/meta-models/Muse-Glimmer-1.5-30B</a> · <a href="https://ollama.com/library/muse-glimmer-1.5/tags">https://ollama.com/library/muse-glimmer-1.5/tags</a> · <a href="https://registry.ollama.ai/v2/library/muse-glimmer-1.5/manifests/30b-nvfp4">https://registry.ollama.ai/v2/library/muse-glimmer-1.5/manifests/30b-nvfp4</a></li>
<li id="ref-59">Ollama, Mistral 5 Flash: <a href="https://ollama.com/library/mistral-5-flash/tags">https://ollama.com/library/mistral-5-flash/tags</a> · <a href="https://registry.ollama.ai/v2/library/mistral-5-flash/manifests/422b-a24b-nvfp4">https://registry.ollama.ai/v2/library/mistral-5-flash/manifests/422b-a24b-nvfp4</a></li>
<li id="ref-60">Ollama library, lfm2.5-thinking: <a href="https://ollama.com/library/lfm2.5-thinking">https://ollama.com/library/lfm2.5-thinking</a></li>
<li id="ref-61">Ollama library, lfm3 (&ldquo;not recommended for agentic coding or complex multi-step reasoning due to its small size&rdquo;; 256K context): <a href="https://ollama.com/library/lfm3">https://ollama.com/library/lfm3</a></li>
<li id="ref-62">Unsloth, Qwen3.5 GGUF benchmarks (KL divergence and perplexity for the Qwen3.5-35B-A3B files before their March 5 update): <a href="https://unsloth.ai/docs/models/qwen3.5/gguf-benchmarks">https://unsloth.ai/docs/models/qwen3.5/gguf-benchmarks</a></li>
<li id="ref-63">NVIDIA, Nemotron 3.5 Bolt 74B-A9B 24GB GGUF model card (74B total, 9B active; Terminal-Bench 2.1 50.98 for the IQ2 build; OpenMDW 1.1): <a href="https://huggingface.co/nvidia/NVIDIA-Nemotron-3.5-Bolt-74B-A9B-24GB-GGUF">https://huggingface.co/nvidia/NVIDIA-Nemotron-3.5-Bolt-74B-A9B-24GB-GGUF</a></li>
<li id="ref-64">Ollama library, nemotron-3.5-bolt (IQ2_XXS expert weights by quantization-aware distillation; &ldquo;Apple Silicon / Metal is not currently supported for 74B-A9B&rdquo;): <a href="https://ollama.com/library/nemotron-3.5-bolt">https://ollama.com/library/nemotron-3.5-bolt</a></li>
<li id="ref-65">Xiaomi MiMo, MiMo-V2.6-Distill-Qwen-9B model card (SFT of Qwen3.5-9B; Terminal Bench 2.1 avg@1 37.1; MIT): <a href="https://huggingface.co/XiaomiMiMo/MiMo-V2.6-Distill-Qwen-9B">https://huggingface.co/XiaomiMiMo/MiMo-V2.6-Distill-Qwen-9B</a></li>
<li id="ref-66">Xiaomi MiMo, MiMo-V2.6 technical report (evaluation setup; no Terminal-Bench agent named): <a href="https://huggingface.co/XiaomiMiMo/MiMo-V2.6-Pro-RL/blob/main/MiMo_V2_6_technical_report.pdf">https://huggingface.co/XiaomiMiMo/MiMo-V2.6-Pro-RL/blob/main/MiMo_V2_6_technical_report.pdf</a></li>
<li id="ref-67">Ricursive Intelligence, Ripple-65B Preview model card (65B dense; &ldquo;Terminal-Bench 2.1 (Terminus 2)&rdquo; 80.5 at BF16; Apache 2.0): <a href="https://huggingface.co/ricursiveAI/Ripple-65B-Preview">https://huggingface.co/ricursiveAI/Ripple-65B-Preview</a></li>
<li id="ref-68">Ornith Team, Ornith-1.5-122B model card (Terminal-Bench 2.1 81.2; evaluation settings; sampling settings; MIT license; config): <a href="https://huggingface.co/ornith-ai/Ornith-1.5-122B">https://huggingface.co/ornith-ai/Ornith-1.5-122B</a></li>
<li id="ref-69">NVIDIA, Nemotron 3.5 Bolt E4B 4GB model card (benchmark table): <a href="https://huggingface.co/nvidia/NVIDIA-Nemotron-3.5-Bolt-E4B-4GB">https://huggingface.co/nvidia/NVIDIA-Nemotron-3.5-Bolt-E4B-4GB</a></li>
<li id="ref-70">NVIDIA, Nemotron 3.5 Bolt E2B 2GB model card (5B, 2B effective; post-trained from Gemma 4 E2B; benchmark table): <a href="https://huggingface.co/nvidia/NVIDIA-Nemotron-3.5-Bolt-E2B-2GB">https://huggingface.co/nvidia/NVIDIA-Nemotron-3.5-Bolt-E2B-2GB</a></li>
<li id="ref-71">Aleph Alpha, Kolibri-1 model card (78B total, 3.46B active; TerminalBench 2.1 27.7; Apache 2.0): <a href="https://huggingface.co/Aleph-Alpha/Kolibri-1">https://huggingface.co/Aleph-Alpha/Kolibri-1</a>; community upload: <a href="https://ollama.com/robit/kolibri-1/tags">https://ollama.com/robit/kolibri-1/tags</a></li>
<li id="ref-72">Ollama model library: <a href="https://ollama.com/library?sort=popular">https://ollama.com/library?sort=popular</a></li>
<li id="ref-73">Ollama docs, FAQ: <a href="https://docs.ollama.com/faq">https://docs.ollama.com/faq</a></li>
<li id="ref-74">Ollama docs, Windows: <a href="https://docs.ollama.com/windows">https://docs.ollama.com/windows</a></li>
<li id="ref-75">Ollama v0.40.5 source, <code>num_ctx</code> passed to the MLX runner (<code>mlxrunner.NewClient</code>) and reported as its context length: <a href="https://github.com/ollama/ollama/blob/v0.40.5/server/sched.go">https://github.com/ollama/ollama/blob/v0.40.5/server/sched.go</a> · <a href="https://github.com/ollama/ollama/blob/v0.40.5/mlxrunner/client.go">https://github.com/ollama/ollama/blob/v0.40.5/mlxrunner/client.go</a></li>
<li id="ref-76">Ollama v0.40.22 source: request options start from the model&rsquo;s own generation defaults, then its Modelfile parameters, then the request (<code>modelOptionsWithEmbeddingBatchDefault</code>); GGUF builds take them from <code>general.sampling.*</code> metadata, MLX builds from the config&rsquo;s <code>generation_defaults</code>: <a href="https://github.com/ollama/ollama/blob/v0.40.22/server/routes.go">server/routes.go</a> · <a href="https://github.com/ollama/ollama/blob/v0.40.22/server/images.go">server/images.go</a></li>
<li id="ref-77">NVIDIA, <a href="https://huggingface.co/nvidia/NVIDIA-Nemotron-3-Nano-4B-BF16">Nemotron 3 Nano 4B reasoning settings</a>; Ollama tag parameters: <a href="https://ollama.com/library/nemotron-3-nano:4b-q4_K_M">GGUF</a> · <a href="https://ollama.com/library/nemotron-3-nano:4b-nvfp4">MLX</a></li>
<li id="ref-78">Qwen3.5-9B model card: <a href="https://huggingface.co/Qwen/Qwen3.5-9B">https://huggingface.co/Qwen/Qwen3.5-9B</a></li>
<li id="ref-79">mlx-lm README (<code>iogpu.wired_limit_mb</code>): <a href="https://github.com/ml-explore/mlx-lm">https://github.com/ml-explore/mlx-lm</a></li>
<li id="ref-80">Ollama v0.40.1 source, runner preference for manifest lists (<code>runnerPreferences</code>): <a href="https://github.com/ollama/ollama/blob/v0.40.1/manifest/manifest.go">https://github.com/ollama/ollama/blob/v0.40.1/manifest/manifest.go</a></li>
<li id="ref-81">Ollama v0.40.22 source, a model&rsquo;s renderer is used instead of its template when one is set (<code>renderPrompt</code>): <a href="https://github.com/ollama/ollama/blob/v0.40.22/server/prompt.go">server/prompt.go</a></li>
<li id="ref-82">Ollama docs, Importing a model (split GGUF files): <a href="https://docs.ollama.com/import">https://docs.ollama.com/import</a></li>
<li id="ref-83">Ollama v0.40.22 source, split GGUF import (&ldquo;split GGUF %q has %d shards, expected %d&rdquo;): <a href="https://github.com/ollama/ollama/blob/v0.40.22/server/create_split_gguf.go">https://github.com/ollama/ollama/blob/v0.40.22/server/create_split_gguf.go</a></li>
<li id="ref-84">Ollama v0.40.22 source, Gemma 4 renderer chosen from the model name or parameter count: <a href="https://github.com/ollama/ollama/blob/v0.40.22/server/renderer_resolution.go">server/renderer_resolution.go</a></li>
<li id="ref-85">Ollama v0.40.1 source, <code>ollama ps</code> columns: <a href="https://github.com/ollama/ollama/blob/v0.40.1/cmd/cmd.go">https://github.com/ollama/ollama/blob/v0.40.1/cmd/cmd.go</a></li>
<li id="ref-86">OpenCode 2 docs, Models: <a href="https://opencode.ai/v2/docs/models">https://opencode.ai/v2/docs/models</a></li>
<li id="ref-87">OpenCode PR #53438, shared local provider discovery (in 2.0.24+): <a href="https://github.com/anomalyco/opencode/pull/53438">https://github.com/anomalyco/opencode/pull/53438</a></li>
<li id="ref-88">OpenCode 2 docs, Providers: <a href="https://opencode.ai/v2/docs/providers">https://opencode.ai/v2/docs/providers</a></li>
<li id="ref-89">OpenCode source, config model overrides applied after provider discovery (<code>packages/core/src/config/plugin/provider.ts</code>, production branch), and PR #55778 (in 2.0.31), configured limits seeded before model transforms: <a href="https://github.com/anomalyco/opencode/blob/production/packages/core/src/config/plugin/provider.ts">https://github.com/anomalyco/opencode/blob/production/packages/core/src/config/plugin/provider.ts</a> · <a href="https://github.com/anomalyco/opencode/pull/55778">https://github.com/anomalyco/opencode/pull/55778</a></li>
<li id="ref-90">OpenCode 2 docs, Compaction: <a href="https://opencode.ai/v2/docs/compaction">https://opencode.ai/v2/docs/compaction</a></li>
<li id="ref-91">OpenCode PR #57091, summarize the whole conversation during compaction (in 2.1.0; reserve 15%, at least 16k): <a href="https://github.com/anomalyco/opencode/pull/57091">https://github.com/anomalyco/opencode/pull/57091</a></li>
<li id="ref-92">OpenCode PR #53685, reject malformed tool arguments (in 2.0.25): <a href="https://github.com/anomalyco/opencode/pull/53685">https://github.com/anomalyco/opencode/pull/53685</a></li>
<li id="ref-93">OpenCode config schema: <a href="https://opencode.ai/config.json">https://opencode.ai/config.json</a></li>
<li id="ref-94">OpenCode 2 docs, Agents: <a href="https://opencode.ai/v2/docs/agents">https://opencode.ai/v2/docs/agents</a></li>
<li id="ref-95">OpenCode 2 docs, MCP servers: <a href="https://opencode.ai/v2/docs/mcp-servers">https://opencode.ai/v2/docs/mcp-servers</a></li>
<li id="ref-96">Ollama PR 19310, &ldquo;cmd/launch: fix OpenCode v2 launch and config parsing&rdquo; (&ldquo;OpenCode v2 rejects <code>--model</code> on the bare command&rdquo;), in v0.40.12: <a href="https://github.com/ollama/ollama/pull/19310">https://github.com/ollama/ollama/pull/19310</a></li>
<li id="ref-97">Fermion Research, <a href="https://huggingface.co/FermionResearch/Neutrino-2/tree/9de5612b098035e68e33bb67b841e083427581db">Neutrino-2 files</a> and <a href="https://huggingface.co/FermionResearch/Neutrino-2/blob/9de5612b098035e68e33bb67b841e083427581db/README.md">model card, benchmarks and runtime requirements</a></li>
<li id="ref-98">Fermion Research, <a href="https://huggingface.co/FermionResearch/Neutrino-2/blob/9de5612b098035e68e33bb67b841e083427581db/LICENSE.md">Fermion Community License 1.1, sections 1 and 2</a></li>
</ol>

<!-- STATE (read by the update process; not shown on the page)
refreshed: 2026-12-26
[source versions]
neutrino_2_revision: 9de5612b098035e68e33bb67b841e083427581db
library_checked: 2026-12-26 12:30 UTC
opencode_stable: v2.6.7
ollama_stable: v0.40.26
aa_index_version: 5.1.1
aa_coding_column: terminalBench21
aa_coding_note: terminalBench21 fixed; four candidates reach 20 on TB 4.1 (Mistral 5 Flash and Nano, Muse Glimmer 1.5, Qwen3.8 Flash Next); re-ask at five
aa_data: leaderboard initialModels (current models; scores nested in a scores object with kebab-case eval slugs since 2026-10-26, mapped in SCORE_SLUGS) plus, since 2026-11-19, each deprecated release's own model page (its initialModels rows whose release.slug matches; release list from artificialanalysis.ai/models/releases). Model pages' models array no longer carries scores. gdp-pdf and terminalbench-4-1 slugs mapped since 2026-11-27. Paid models released since 2026-11-10 (GPT-6.2 Astra/Sol, Gemini 4 Neon/Hydrogen) have no HLE, AA-LCR or TB 2.1, so they can be Equivalent paid models only in GS5 tables
aa_general_score: GS = hle 10, lcr 5 (both required; legacy columns after Index v5.0; AA runs neither on models released since 2026-11-10). GS5 = hleDiamond 10, gdpPdfAllPass 5 (AA v5.0.2 weights; both required; none when hleDiamond <= 6.0); a tier's General table uses GS5 when >= 5 eligible models have one, else GS; tolerance 1 point for GS5 (user decision 2026-11-27; docs/research/benchmark-selection-2026-11-27.md). Omniscience penalty dropped 2026-11-02 and rejected again 2026-11-27 (15 of 19 candidates below the refuse-all 33.3); CritPt dropped 2026-11-04 (27 of 50 candidates score 0); user decisions
vendor_tb_rule: vendor Terminal-Bench 2.1 counts only with the Terminus 2 harness (tb_harness in candidates.json; user decision 2026-11-04); ornith-1.5:122b (Claude Code) and nemotron-3.5-bolt:74b (harness unstated) dropped from coding
lmarena_column: General tables show LMArena text style-control rating (overall), not part of GS (user decision 2026-11-04); ratings from publish date in lmarena_publish_date
benchmarks_research: docs/research/benchmarks.md (2026-11-04)
lmarena_publish_date: 2026-12-24
macbook_pro_newest: MacBook Pro (14-inch PROLED XDR, M5 Pro or M5 Max)
macbook_pro_list: MacBook Pro (14-inch PROLED XDR, M5 Pro or M5 Max); MacBook Pro (14-inch, M5 Pro or M5 Max); MacBook Pro (14-inch, M6); MacBook Pro (16-inch PROLED XDR, M5 Pro or M5 Max); MacBook Pro (16-inch, M5 Pro or M5 Max); MacBook Pro (14-inch, M5); MacBook Pro (14-inch, M4 Pro or M4 Max, 2024); MacBook Pro (14-inch, M4, 2024); MacBook Pro (16-inch, 2024); MacBook Pro (14-inch, 2023); MacBook Pro (14-inch, M3 Pro or M3 Max, Nov 2023); MacBook Pro (14-inch, M3, Nov 2023); MacBook Pro (16-inch, 2023); MacBook Pro (16-inch, Nov 2023); MacBook Pro (13-inch, M2, 2022); MacBook Pro (14-inch, 2021); MacBook Pro (16-inch, 2021); MacBook Pro (13-inch, 2020, Four Thunderbolt 3 ports); MacBook Pro (13-inch, 2020, Two Thunderbolt 3 ports); MacBook Pro (13-inch, M1, 2020); MacBook Pro (13-inch, 2019, Four Thunderbolt 3 ports); MacBook Pro (13-inch, 2019, Two Thunderbolt 3 ports); MacBook Pro (15-inch, 2019); MacBook Pro (16-inch, 2019); MacBook Pro (13-inch, 2018, Four Thunderbolt 3 Ports); MacBook Pro (15-inch, 2018); MacBook Pro (13-inch, 2017, Four Thunderbolt 3 Ports); MacBook Pro (13-inch, 2017, Two Thunderbolt 3 ports); MacBook Pro (15-inch, 2017); MacBook Pro (13-inch, 2016, Four Thunderbolt 3 Ports); MacBook Pro (13-inch, 2016, Two Thunderbolt 3 ports); MacBook Pro (15-inch, 2016); MacBook Pro (Retina, 13-inch, Early 2015); MacBook Pro (Retina, 15-inch, Mid 2015); MacBook Pro (Retina, 13-inch, Mid 2014); MacBook Pro (Retina, 15-inch, Mid 2014); MacBook Pro (Retina, 13-inch, Early 2013); MacBook Pro (Retina, 13-inch, Late 2013); MacBook Pro (Retina, 15-inch, Early 2013); MacBook Pro (Retina, 15-inch, Late 2013); MacBook Pro (13-inch, Mid 2012); MacBook Pro (15-inch, Mid 2012); MacBook Pro (Mid 2012); MacBook Pro (Retina, 13-inch, Late 2012); MacBook Pro (Retina, Mid 2012); MacBook Pro (13-inch, Early 2011); MacBook Pro (13-inch, Late 2011); MacBook Pro (15-inch, Early 2011); MacBook Pro (15-inch, Late 2011); MacBook Pro (17-inch, Early 2011); MacBook Pro (17-inch, Late 2011); MacBook Pro (13-inch, Mid 2010); MacBook Pro (15-inch, Mid 2010); MacBook Pro (17-inch, Mid 2010); MacBook Pro (13-inch, Mid 2009); MacBook Pro (15-inch, 2.53GHz, Mid 2009); MacBook Pro (15-inch, Mid 2009); MacBook Pro (17-inch, Early 2009); MacBook Pro (17-inch, Mid 2009); MacBook Pro (15-inch Early 2008); MacBook Pro (15-inch, Late 2008); MacBook Pro (17-inch, Early 2008); MacBook Pro (17-inch, Late 2008); MacBook Pro (15-inch,  2.4 2.2GHz); MacBook Pro (15-inch, Late 2007); MacBook Pro (15-inch, Mid 2007); MacBook Pro (17-inch, 2.4GHZ); MacBook Pro (17-inch, Late 2007); MacBook Pro (17-inch, Mid 2007); MacBook Pro (15-inch Core 2 Duo); MacBook Pro (15-inch Glossy); MacBook Pro (17-inch Core 2 Duo); MacBook Pro (17-inch); MacBook Pro (original)
dell_next_gen_found: Dell Pro Precision 5 Series 16 PW516261 (added to Windows 32 GB tier 2026-10-15 at user request; link to MC16260 unconfirmed). 2026-11-02: probes pa14270, mc16260, mb16260, pw716261, pw516262 invalid; Dell Pro Precision 7 16 PW716260 exists but tops out at RTX PRO 3000 12 GB, so not an MB16250 successor (not added); Dell Pro Precision 5 16S PW516260 exists, integrated graphics only (not added). 2026-11-10: user says Dell specs don't change; Dell checks dropped (probes mc16260, mb16260, pw516262, pw716261, pa14270 still invalid)
flint_gguf: flint GGUF tags require Ollama 0.40.9; 40b-a2b-gguf-nvfp4 carries vendor TB 53.7; llama.cpp b12973 (Ollama 0.40.21) runs NVFP4 on Metal (PR 32825). flint-1.1 (2026-12-02): vendor TB 64.5 Terminus 2 BF16; tags 40b-a2b-nvfp4 (MLX) and 40b-a2b-q4_K_M
two_bit_rule: 2-bit tags rankable only as the vendor's own quantization-aware release with no 4/8-bit tag (nemotron-3.5-bolt:74b-a9b-iq2); user decision 2026-10-26
mac_tag_choice: best build per model per tier, GGUF or MLX (MLX within 10% wins); user decision 2026-10-15
new_models_2026-11-10: mimo-v2.6:9b (vendor TB 37.1, harness unstated; no AA) and ripple-preview:65b (vendor TB 80.5 Terminus 2; dense, fails speed) not ranked; kimi-k3.1-pro cloud-only; autotrust-jev, pplx-decider-flash decision models
new_models_2026-11-19: inkling-2-small cloud-only (AA GS 57.2, TB 81.3); K2 Horizon family on AA but not in the Ollama library
new_models_2026-12-04: qwen4:35b-a3b (AA GS5 12.6 at Xhigh only, Ollama default effort high; no TB 2.1 anywhere; 56.4B file incl. 20B n-gram table, 3B active); flint-1.1; medgemma2 health-specific (no AA, no TB); molmo3 no tools, 16k
new_models_2026-11-27: inkling-2-mini (AA GS5 15.7, no GS; vendor TB 2.1 71.6 in pi, not counted; looped layers counted 3x for KV and 5.4B effective active for speed); hy4 cloud-only
lfm3: lfm3 (vendor TB 12.9) and lfm3-vl/-audio/-omni have no GS (AA lists LFM3-1.7B and LFM3-VL-2B with Index only); lfm3 and lfm3-vl AA rows and local tags recorded in candidates.json, not ranked
open_watched_issues: 20898,19268,20177,20232,20319,20209,20230,20169,20175,20022,19886,19866,19829,19854,19947,19439,19273,19191,18754,16279,18131,17426,15880,17362,18840,17778,18649,18390,18354,16383,18053,18530,17882,17562,11991,12203,17197,16992,17957,13820,17602,17638,17656,18269,18275,15445,15315,18468,15670,17568,18861,15573,15719,16686,12751,18421,18658,18659,17765,19057,17347,19549,19529,19493,19694,19650,20357,20402,20440,20445,20462,20594,20608,20578,20580,20598,20531
homebrew_watch: Homebrew #329058 closed as likely fixed; Ollama #20232 remains open
third_party_rules: (user decisions 2026-12-10/11) third-party Terminus 2 TB 2.1 counts, flagged (third-party) (tb_source; qwen4 61.8 from ISTA-DASLab); experimental third-party builds table per tier (candidates.json variants, variants_note, SKILL.md); host-backed n-gram tables left out of fit and speed (MLX load check fixed in 0.40.22)
stack_0.40.22: released fixes for #20216 (PR 20261), #20173 and #19900 (PR 20280), #20177 load check (PR 19667), #19268 MLX stop (PR 20051); cautions removed, load_check_full dropped. #20177 and #19268 stay open on GitHub (PRs don't reference them; a 32 GB M6 'same problem' comment on #20177 came 13 h after the 0.40.22 tag, version not stated): re-check next Refresh
refresh_2026-12-14: forced Refresh (Change check NO CHANGES after fixing aa.py for the releases page's isDeprecated/modelCount fields). No new library models, stack, AA, LMArena or fleet changes. Added the 15 Unsloth Qwen4 builds the 2026-12-11 Refresh hadn't recorded (all 21 rows of the guide's table now in variants). New unconfirmed reports: #20402 (qwen4 MLX, concurrent requests garble context; caution shown), #20440 #20445 (thinking split, not shown), #20451 #20462 (tool-call, tracked in tool_call_note, not shown). #20177: fischer-jan (2026-12-14) agrees PR 19667 in 0.40.22 is the fix and will close once confirmed on stock 0.40.22
aa_gdp_pdf: GDP.pdf v1.0 pinned in aa_gdp_pdf_v1_0.json (Wayback capture 20261218010324 plus deprecated releases); v1.1 coverage is measured at each model's selected effort. Review migration with the user once a majority of GS5 rows are covered.
refresh_2026-12-18: Ollama 0.40.23 (PR 20513 max_completion_tokens honored incl. reasoning; OpenCode 2.6.x sends limit.output as max_completion_tokens, fallback 32000) and 0.40.24 (PR 20597 closes #14986; molmoweb2 tools/thinking stripped); OpenCode 2.6.0-2.6.4 no Ollama provider changes; config example limit.output 16384 -> 32768 (user decision 2026-12-18). New library: nemotron-3.5-bolt:e2b (no AA/HLE/TB), molmoweb2 (no tools), decision models clef-2 nemotron-3.5-decision d3.1-nano, embeddinggemma-biomed. ISTA Qwen4 K builds and IQ2_S/Q2_K_XL/IQ3_XXS left out (no ollama.com upload, n-gram file must be renamed; user decision 2026-12-18). New unconfirmed reports: #20594 (qwen4 MLX panic on long prefill, caution shown with #20175), #20608 #20578 #20580 #20598 #20531 (tool-call/renderer, tracked in tool_call_note, not shown)
watched_note: open_watched_issues includes unverified tool-call reports tracked for confirmation only (not shown in the report; see candidates.json tool_call_note)
fleet_sha256: 3204c373cf09e4896f6290db09d8ac30a3ac95797f3ed910db649f1a7d860088
candidates_sha256: 709e5ac2a7694f51f7d4343b7fab84ab65fd232b9e5a118f3e873c5fe512f107
gdp_v10_sha256: 78a9b6ec115b669db426631f06d1ea62f667786b9b188ff2347f9ca0e3810c3a
[picks]
Mac M1 8 GB | general | 1 | qwen3:4b-thinking-2507-q4_K_M | GS 16.6
Mac M1 8 GB | general | 2 | granite4.2:3b-q4_K_M | GS 12.5
Mac M1 8 GB | general | 3 | granite4:1b-h-q8_0 | GS 5.7
Mac M1 8 GB | general | 4 | minicpm-v4.6:q4_K_M | GS 5.7
Mac M1 8 GB | general | 5 | qwen3.5:2b-q4_K_M | GS 8.7
Mac 8 GB | general | 1 | qwen3.5:4b-q4_K_M | GS 27.6
Mac 8 GB | general | 2 | qwen3:4b-thinking-2507-q4_K_M | GS 16.6
Mac 8 GB | general | 3 | granite4.2:3b-q4_K_M | GS 12.5
Mac 8 GB | general | 4 | qwen3.5:2b-q4_K_M | GS 8.7
Mac 8 GB | general | 5 | nemotron-3-nano:4b-nvfp4 | GS 10.5
Mac 8 GB | coding | 1 | qwen3.5:4b-q4_K_M | TB 25.8
Mac M1 16 GB | general | 1 | qwen3:4b-thinking-2507-q4_K_M | GS 16.6
Mac M1 16 GB | general | 2 | granite4.2:3b-q4_K_M | GS 12.5
Mac M1 16 GB | general | 3 | granite4:1b-h-q8_0 | GS 5.7
Mac M1 16 GB | general | 4 | minicpm-v4.6:q4_K_M | GS 5.7
Mac M1 16 GB | general | 5 | qwen3.5:2b-q4_K_M | GS 8.7
Mac 16-24 GB | general | 1 | qwen3.5:9b-q4_K_M | GS 33.3
Mac 16-24 GB | general | 2 | gemma4:12b-nvfp4 | GS 31.7
Mac 16-24 GB | general | 3 | qwen3.5:4b-q4_K_M | GS 27.6
Mac 16-24 GB | general | 4 | granite4.2:8b-q4_K_M | GS 21.5
Mac 16-24 GB | general | 5 | qwen3:4b-thinking-2507-q4_K_M | GS 16.6
Mac 16-24 GB | coding | 1 | ornith-1.5:9b | TB 46.2 vendor
Mac 16-24 GB | coding | 2 | ornith:9b-q4_K_M | TB 43.1 vendor
Mac 16-24 GB | coding | 3 | qwen3.5:9b-q4_K_M | TB 29.2
Mac 16-24 GB | coding | 4 | qwen3.5:4b-q4_K_M | TB 25.8
Mac 16-24 GB | coding | 5 | gemma4:12b-nvfp4 | TB 27.3
Mac 32-36 GB | general | 1 | qwen3.5:27b-int4 | GS 41.8
Mac 32-36 GB | general | 2 | muse-glimmer:30b-nvfp4 | GS 42.4
Mac 32-36 GB | general | 3 | qwen3.6:27b-q4_K_M | GS 41.2
Mac 32-36 GB | general | 4 | gemma4:26b-nvfp4 | GS 34.8
Mac 32-36 GB | general | 5 | qwen3.5:9b-q4_K_M | GS 33.3
Mac 32-36 GB | coding | 1 | ornith-1.5:35b | TB 67.8 vendor
Mac 32-36 GB | coding | 2 | flint-1.1:40b-a2b-nvfp4 | TB 64.5 vendor
Mac 32-36 GB | coding | 3 | ornith:35b-q4_K_M | TB 64.2 vendor
Mac 32-36 GB | coding | 4 | qwen3.8:27b-nvfp4 | TB 65.2
Mac 32-36 GB | coding | 5 | qwen4:35b-a3b-q4_K_M | TB 61.8 third-party
Mac 48-96 GB | general | 1 | inkling-2-mini:26b-a5b-nvfp4 | GS5 15.7
Mac 48-96 GB | general | 2 | qwen4:35b-a3b-nvfp4 | GS5 11.0
Mac 48-96 GB | general | 3 | muse-glimmer:30b-nvfp4 | GS5 9.4
Mac 48-96 GB | general | 4 | qwen3.8:27b-nvfp4 | GS5 8.7
Mac 48-96 GB | general | 5 | qwen3.6:35b-a3b-nvfp4 | GS5 6.8
Mac 48-96 GB | coding | 1 | ornith-1.5:35b | TB 67.8 vendor
Mac 48-96 GB | coding | 2 | flint-1.1:40b-a2b-nvfp4 | TB 64.5 vendor
Mac 48-96 GB | coding | 3 | ornith:35b-q4_K_M | TB 64.2 vendor
Mac 48-96 GB | coding | 4 | qwen3.8:27b-nvfp4 | TB 65.2
Mac 48-96 GB | coding | 5 | qwen4:35b-a3b-nvfp4 | TB 61.8 third-party
Mac 128 GB | general | 1 | mistral-5-nano:95b-a7b-nvfp4 | GS5 24.3
Mac 128 GB | general | 2 | qwen3.8-flash-next:125b-a6b-nvfp4 | GS5 16.1
Mac 128 GB | general | 3 | inkling-2-mini:26b-a5b-nvfp4 | GS5 15.7
Mac 128 GB | general | 4 | qwen4:35b-a3b-nvfp4 | GS5 11.0
Mac 128 GB | general | 5 | nemotron-3.5-super:120b-a12b-nvfp4 | GS5 8.5
Mac 128 GB | coding | 1 | qwen3.8-flash-next:125b-a6b-nvfp4 | TB 86.1
Mac 128 GB | coding | 2 | ornith-1.5:35b | TB 67.8 vendor
Mac 128 GB | coding | 3 | flint-1.1:40b-a2b-nvfp4 | TB 64.5 vendor
Mac 128 GB | coding | 4 | ornith:35b-q4_K_M | TB 64.2 vendor
Mac 128 GB | coding | 5 | nemotron-3.5-super:120b-a12b-q4_K_M | TB 66.7 vendor
Latitude 7350 | general | 1 | qwen3.5:4b-q4_K_M | GS 27.6
Latitude 7350 | general | 2 | qwen3:4b-thinking-2507-q4_K_M | GS 16.6
Latitude 7350 | general | 3 | granite4.2:3b-q4_K_M | GS 12.5
Latitude 7350 | general | 4 | qwen3.5:2b-q4_K_M | GS 8.7
Latitude 7350 | general | 5 | nemotron-3-nano:4b-q4_K_M | GS 10.5
Latitude 7350 | coding | 1 | qwen3.5:4b-q4_K_M | TB 25.8
Windows 32 GB | general | 1 | gemma4:26b-a4b-it-qat | GS 34.8
Windows 32 GB | general | 2 | qwen3:30b-a3b-thinking-2507-q4_K_M | GS 27.3
Windows 32 GB | general | 3 | qwen3.5:4b-q4_K_M | GS 27.6
Windows 32 GB | general | 4 | north-mini-code-1.0:q4_K_M | GS 19.8
Windows 32 GB | general | 5 | gpt-oss:20b | GS 18.9
Windows 32 GB | coding | 1 | gemma4:26b-a4b-it-qat | TB 39.0
Windows 32 GB | coding | 2 | north-mini-code-1.0:q4_K_M | TB 35.6
Windows 32 GB | coding | 3 | qwen3.5:4b-q4_K_M | TB 25.8
Pro Max 16 Plus, 8-16 GB GPU | general | 1 | mistral-5-nano:95b-a7b-q4_K_M | GS5 24.3
Pro Max 16 Plus, 8-16 GB GPU | general | 2 | inkling-2-mini:26b-a5b-iq4_NL | GS5 15.7
Pro Max 16 Plus, 8-16 GB GPU | general | 3 | qwen4:35b-a3b-q4_K_M | GS5 11.0
Pro Max 16 Plus, 8-16 GB GPU | general | 4 | qwen3.6:35b-a3b-q4_K_M | GS5 6.8
Pro Max 16 Plus, 8-16 GB GPU | general | 5 | gemma4:26b-a4b-it-qat | GS5 5.0
Pro Max 16 Plus, 8-16 GB GPU | coding | 1 | ornith-1.5:35b | TB 67.8 vendor
Pro Max 16 Plus, 8-16 GB GPU | coding | 2 | flint-1.1:40b-a2b-q4_K_M | TB 64.5 vendor
Pro Max 16 Plus, 8-16 GB GPU | coding | 3 | ornith:35b-q4_K_M | TB 64.2 vendor
Pro Max 16 Plus, 8-16 GB GPU | coding | 4 | qwen4:35b-a3b-q4_K_M | TB 61.8 third-party
Pro Max 16 Plus, 8-16 GB GPU | coding | 5 | flint:40b-a2b-gguf-nvfp4 | TB 53.7 vendor
Pro Max 16 Plus, 24 GB GPU | general | 1 | mistral-5-nano:95b-a7b-q4_K_M | GS5 24.3
Pro Max 16 Plus, 24 GB GPU | general | 2 | inkling-2-mini:26b-a5b-iq4_NL | GS5 15.7
Pro Max 16 Plus, 24 GB GPU | general | 3 | qwen4:35b-a3b-q4_K_M | GS5 11.0
Pro Max 16 Plus, 24 GB GPU | general | 4 | qwen3.8:27b-q4_K_M | GS5 8.7
Pro Max 16 Plus, 24 GB GPU | general | 5 | muse-glimmer:30b-q4_K_M | GS5 9.4
Pro Max 16 Plus, 24 GB GPU | coding | 1 | ornith-1.5:35b | TB 67.8 vendor
Pro Max 16 Plus, 24 GB GPU | coding | 2 | flint-1.1:40b-a2b-q4_K_M | TB 64.5 vendor
Pro Max 16 Plus, 24 GB GPU | coding | 3 | ornith:35b-q4_K_M | TB 64.2 vendor
Pro Max 16 Plus, 24 GB GPU | coding | 4 | qwen3.8:27b-q4_K_M | TB 65.2
Pro Max 16 Plus, 24 GB GPU | coding | 5 | qwen4:35b-a3b-q4_K_M | TB 61.8 third-party
END STATE -->
