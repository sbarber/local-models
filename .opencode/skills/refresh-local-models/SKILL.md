---
name: refresh-local-models
description: Runbook for a Refresh of local-models-report.html, the Top local models per Hardware tier for OpenCode + Ollama. Use when the user asks to refresh/update/rerun the local models report, run the Change check, or add machines to the fleet.
---

# Refresh local models

Vocabulary: read `GLOSSARY.md` first (Machine, Hardware tier, Use case, Top model, General score, GS5, Equivalent paid model, Stack, Report, Refresh, Diff, Change check, Estimated speed). Files: `machines.yaml` (fleet), `candidates.json` (dated scoring and tag-size snapshot), `report.md` (editable Report), `local-models-report.html` (published Report), `scripts/report-style.html` (CSS), `scripts/`.

Facts come from primary sources with a URL; anything else is marked "unsourced" or "estimate". Never run or pull models: there are no smoke tests.

## Steps

1. **Change check.** Run `GITHUB_TOKEN=$(gh auth token) scripts/check-changes.sh` (the token avoids GitHub's anonymous rate limit; the scripts also need `pandoc` and `gh`). If it prints `NO CHANGES` and the user did not ask to force a Refresh, tell the user and stop. If it prints `CHECK INCOMPLETE`, investigate the failed check instead of declaring the sources unchanged. Otherwise carry its list of reasons into the Diff.
   Done when: you have the list of reasons, or have stopped.

2. **Capture the previous state.** Read the hidden `<!-- STATE ... END STATE -->` block at the end of the current Report (refreshed date, source versions, picks) and keep it verbatim in context before rebuilding it in step 10.
   Done when: the STATE block is in context.

3. **Stack.** Never count betas or release candidates.
   - OpenCode: the **2.x** line (`@opencode/cli`), declared stable by the user on 2026-10-05 even though GitHub still marks 1.x as "latest release". Version = `https://registry.npmjs.org/@opencode%2fcli/latest`. Config docs: `https://opencode.ai/v2/docs` (providers, models, config, compaction, agents, mcp-servers). 2.x now also appears on GitHub releases (2.2.5, 2026-10-30) while GitHub's "latest" is still 1.x; always use the latest stable 2.x release (the user's call, 2026-11-02). If OpenCode ships 3.x, ask the user which line counts before switching.
   - Ollama: GitHub "latest release", `https://api.github.com/repos/ollama/ollama/releases/latest`.
   Read the release notes since the previous versions for: context-length defaults, env vars, MLX/Vulkan changes, OpenCode provider/config changes. On a major-version change, rewrite the OpenCode config section from that version's docs.
   Done when: both versions recorded and every relevant release-note change listed.

4. **Fleet.** Apply each rule in `machines.yaml`:
   - Apple: open `https://support.apple.com/en-us/docs/mac`; for every MacBook Pro entry newer than those in `machines`, open its Tech Specs page and read Chip (GPU cores, memory bandwidth) and Memory (options). Add rows (`auto_add_new: true`).
   - Dell: skip. The Dell tiers' specs don't change, so a Refresh doesn't re-check Dell product pages or probe for new generations (the user's call, 2026-11-10). Only update tiers for new Mac models. Touch Dell rows only when the user asks.
   - NVIDIA laptop GPU bandwidth: `https://www.nvidia.com/en-us/products/workstations/professional-laptops/compare/`.
   - Place every new row in a tier per `tier_rules` in `machines.yaml`: Macs by memory, Windows by GPU/RAM class. A Machine whose bandwidth is far below the rest of its tier (like the base M1, ~67 GB/s vs 100+) gets its own tier, so it doesn't drag the tier's "one fast pick" down.
   Done when: every rule checked and every row in `machines` has a tier and a `source` URL.

5. **Candidates.** `scripts/ollama_library.py --tools` lists models with the `tools` badge. Keep: every model in the previous Picks, plus every model updated in the last 12 months. Drop cloud-only models (`scripts/ollama_library.py tags <model>` shows no local sizes). Record both formats: GGUF tags (`q4_K_M`, `-it-qat`, or 8-bit where no 4-bit exists; a 2-bit tag only when no 4-bit or 8-bit tag exists and it is the vendor's own quantization-aware release, e.g. NVIDIA's IQ2_XXS `nemotron-3.5-bolt:74b-a9b-iq2`; the user's call, 2026-10-26: record it with `"bits": 2` and its card URL in `vendor_qad`, and say in the report which build each score was measured on) and MLX tags (`-nvfp4`, `-mlx`, `-int4`, or `-mxfp8`/`-int8` where no 4-bit exists; Apple silicon only). MLX tag size = sum of the manifest's layer sizes. Windows tiers use GGUF only; Mac tiers pick per model per **Mac tag choice**. Also check every model updated in the last 12 months that lacks the badge: Ollama still reports tool support when the registry config blob has no `renderer` and the GGUF `tokenizer.chat_template` handles tools (Ollama v0.40.1 `server/images.go`, `chatTemplateHasToolSupport`). Read the template with a ranged GET of the model blob's GGUF header. Such models are candidates; decision models (`decision` capability) never are. Note the rest under "Considered and left out". Record each candidate's tags, sizes, total/active params, license, origin (Ollama page, vendor model card on Hugging Face).
   Update `candidates.json` with every kept model's AA row (`aa_name`), score, flag, format, active/total parameters and tag-specific vendor scores. Run `python3 scripts/measurements.py .cache/proposed.json` with a fresh output path. Review the resulting tag `weight_bytes` and model `kv_bytes` profiles and adopt the reviewed snapshot. Update the small `tests/fixtures/aa_models.json` fixture from the AA rows represented in the snapshot, so the offline score-change tests continue to check the new baseline. Do not pull or run models.
   Done when: every kept candidate has sizes, params, an AA row or vendor score, and a dated record in `candidates.json`.

6. **Scores.** `scripts/aa.py fetch`, then `scripts/aa.py show "<name>"`. Since October 2026 the AA leaderboard embeds only current models (`initialModels`); `fetch` adds deprecated models from each deprecated release's own model page (releases listed on `https://artificialanalysis.ai/models/releases`; since November 2026 only a model's own page carries its scores), so deprecated candidates and paid models keep their scores. New paid models can appear with only the v5.0 evals and no HLE, AA-LCR or Terminal-Bench 2.1; they can't be Equivalent paid models until AA adds those.
   - General: two scores, chosen per tier (the user's call, 2026-11-27; evidence in `docs/research/benchmark-selection-2026-11-27.md`). Record both in `candidates.json` (`gs`, `gs5`) from `scripts/aa.py show` (`GS=`, `GS5=`).
     - General score (GS, `general_score`): weighted mean of HLE 10 and AA-LCR 5 (`GS_WEIGHTS`), legacy columns after Index v5.0. AA doesn't run them on models released since 2026-11-10, so new models have no GS.
     - GS5 (`general_score5`): weighted mean of HLE-Diamond 10 and GDP.pdf all-pass 5 (`GS5_WEIGHTS`, AA's v5.0.2 weights). None when HLE-Diamond is at or below 6.0 (`GS5_HLE_D_FLOOR`): small models sit at the eval's floor.
     - GDP.pdf stays on v1.0 for now (the user's call, 2026-12-18): Index v5.1 replaced it with GDP.pdf v1.1 ("not directly comparable") and AA re-ran v1.1 on only a few candidates. `aa_gdp_pdf_v1_0.json` pins the v1.0 scores from the last Wayback capture of the leaderboard on v5.0.2 (`GDP_V10_CUTOFF`), plus Wayback captures of deprecated candidates' and paid creators' release pages (`scripts/aa.py freeze-gdp-v10` regenerates it). A model AA first scores after v5.1 has no v1.0 score, so no GS5. The Change check reports when GDP.pdf v1.1 covers more than half of the candidates with a GS5; then ask the user whether GS5 moves to v1.1 (drop the pinned file and use `gdpPdfAllPass`).
     - `scripts/ranking.py` ranks a tier's General table on GS5 when at least 5 models that pass its filter have a GS5 (`GS5_SWITCH`), else on GS; never both in one table. The swap and paid-equivalent tolerance is 1 point for GS5, 3 for GS (`TOLERANCE`). Label each table's scores `GS` or `GS5`, and say in the Diff which tiers use which and whether any flipped.
     - A model missing the tier's score isn't ranked there; there is no vendor fallback for either. Left out by the user's call: AA-Omniscience (2026-11-02; rejected again 2026-11-27: at local scale most candidates score below a refuse-all model on the penalty score; never use AA's accuracy + non-hallucination split) and CritPt (2026-11-04; most candidates score 0).
     - Note the Index version (`scripts/aa.py fingerprint`); if AA changes the Index's eval list or weights, re-check `GS5_WEIGHTS` against https://artificialanalysis.ai/methodology/intelligence-benchmarking and say so in the Diff.
   - LMArena (General tables only, not part of GS; the user's call, 2026-11-04): record each candidate's rating from the LMArena text leaderboard with style control (`lmarena-ai/leaderboard-dataset`, config `text_style_control`, split `latest`, category `overall`) in `candidates.json` as `arena` (`name`, `rating`, `ci` = half the interval), mapping only an exact model match (same size and variant). `scripts/ranking.py` puts it in the table's LMArena column; `scripts/verify_facts.py` checks it.
   - Coding: AA Terminal-Bench 2.1 (`terminalBench21`, Terminus 2), fixed (the user's call, 2026-11-27). Not TB 4.1 or FrontierCode-AA 2.0: almost every candidate scores 0 on them. AA doesn't run TB 2.1 on models released since 2026-11-10, so new models are ranked for coding only on a vendor's or third party's Terminus 2 score. Re-ask the user when at least 5 candidates score 20 or more on AA TB 4.1 or FrontierCode-AA 2.0.
   - Effort row: use the row matching Ollama's default thinking for local chat requests, read from `server/model_thinking.go` (`Model.Thinking`), not the renderer's own default: thinking is on by default for local renderers that support it, and Qwen 3.8 runs at `medium`. So: `Medium` if AA has one, else `Reasoning`/`High`, else the single row.
   - Third-party Terminal-Bench 2.1 (the user's call, 2026-12-10): a credible tester other than the vendor or AA (e.g. a quantizer's card that re-measures the full model) counts on the same Terminus 2 condition, flagged `(third-party)`: set `tb_source: "third-party"`, `tb_harness`, `tb_ref` (URL) in `candidates.json`. Prefer AA, then vendor, then third-party. Note run count and reasoning effort in the report.
   - No AA score: use the vendor's model card score on the same benchmark, flagged `(vendor)`. A vendor Terminal-Bench 2.1 score counts only if the vendor states it ran Terminus 2, AA's agent (the user's call, 2026-11-04); record the harness as `tb_harness` in `candidates.json` (`terminus-2`, `claude-code`, `opencode`, `unstated`). `scripts/ranking.py` ignores vendor scores with any other harness. Check the card's footnotes or the vendor's eval recipe for the harness.
   Done when: every candidate has a score or is marked "no score".

7. **Bugs.** For each candidate, search open issues by model name and by its parser name (Ranking rule 3): `https://api.github.com/search/issues?q=repo:ollama/ollama+<name>+in:title+state:open`. Also re-check every issue in the Report's Watched issues table (`https://api.github.com/repos/ollama/ollama/issues/<n>`).
   Done when: every candidate and watched issue checked.

8. **Fit, speed, rank.** Run `python3 scripts/ranking.py` against the checked-in snapshot and fleet. It applies **Fit rules**, **Mac tag choice**, **Speed estimate** and **Ranking rules** on every Machine. Update the snapshot before ranking; never retype ranks or speed ranges by hand. Add a test in `tests/` when changing a rule.
   Done when: the command prints 1-5 picks per tier × use case (or none), with speed ranges, and the snapshot reflects the research from steps 3-7.

9. **Paid equivalents and config.** `scripts/aa.py nearest "<AA name>"` per pick. Re-verify each config claim against the pages in **Config sources**.
   Done when: every pick has an equivalent and every config row has a source.

10. **Write the Report.** Edit `report.md`, keeping its section structure. Build the page with `python3 scripts/report.py --build` (uses pandoc and generates the hidden STATE picks and content hashes). Then run `python3 -m unittest discover -s tests -v` and `python3 scripts/report.py --check`.
     - Copy tags, scores and speeds from the ranking output. Generate each tier heading's machine list from `machines.yaml` with code; never retype them from memory.
     - Give each tier a Confidence line distinguishing AA scores, vendor scores, and unmeasured speed estimates.
    - Tiers have no codes: a tier heading is its descriptive name plus its machines on one line (Mac tiers list chip names only, e.g. `Mac 48-96 GB: M1 Max / M4 Pro`, since the name already gives the memory). Put a `---` rule between tiers.
    - Give every section and tier heading an explicit id (`### Mac 8 GB: M2 / M3 {#tier-mac-8}`) and keep the `<nav class="toc">` block at the top linking to each of them.
    - Citations are numbered links, `[\[3\]](#ref-3)`, numbered by first appearance; the Sources section is an `<ol class="refs">` whose `<li id="ref-N">` items hold the linked URLs. Ollama issue numbers link to their GitHub issue.
    - Each tier has a General use table and an Agentic coding table. Table separator rows use explicit left alignment (`|:---|`).
    - Prose bullets state no number that isn't in a table or a cited source.
    - Reader-facing content never mentions this project's files, scripts or process (no `machines.yaml`, `scripts/`, runbook, "Refresh", "update process"); cite public source URLs instead. No Diff in the file: the Report describes the current state only. Never say what's new or changed, what a model replaced, or where a pick moved from (no "New:", "now", "replacing", "drops out", "no longer", "previous version"); that belongs in the Diff told in chat (the user's call, 2026-11-04). Ranks beyond the top 5 ("\#6") are fine. Likewise don't state version requirements the Stack line already meets ("needs Ollama 0.40.9", "since OpenCode 2.1", "0.40.4 fixed …"): the Report assumes the Stack versions at its top. Versions inside issue descriptions (the version a bug was reported on) are fine. Tier notes and the Summary discuss only the picks shown; don't explain why a particular model isn't ranked or what ranks below the top 5 (the user's call, 2026-11-04); the "Considered and left out" table in the Model reference covers that.
    - Plumbing goes only in the hidden STATE comment at the very end, in exactly this format (no `--` inside it):
      ```
      <!-- STATE (read by the update process; not shown on the page)
      refreshed: YYYY-MM-DD
      [source versions]
      library_checked: YYYY-MM-DD HH:MM UTC   (when step 5 read the library; the Change check flags later updates, same day included)
      opencode_stable: vX.Y.Z
      ...
      [picks]
      <tier name> | general|coding | <rank> | <tag> | <score>
      END STATE -->
      ```
     Done when: the page is built, tests pass, `scripts/report.py --check` passes (ranks, table rows, citations, STATE and HTML), and `scripts/check-changes.sh` parses it. A live upstream change may already warrant another Refresh; do not mask it by updating the saved state without doing the research.

11. **Verify.** Scripts first, then one audit of what changed, then a re-check of the fixes only.
    1. Run `scripts/verify_facts.py` (about 2 minutes: tag sizes, 64k KV cache, AA scores, Equivalent paid models, issue states) and `python3 scripts/report.py --check` (ranks, speeds, table rows, citations, STATE). Fix every FAIL before the audit; the audit doesn't redo these.
    2. Save the scope: `git diff origin/main -- report.md candidates.json machines.yaml > <temp>/audit-diff.txt` (origin/main is the published report).
    3. Dispatch **one** fresh subagent (it must not see your reasoning, only the files) with the **Audit brief** below and the path to the diff.
    4. Fix every error it reports. Then re-check only the fixed claims yourself against their sources, rerun step 1, and stop. Don't dispatch a second full audit; if the fixes were large (a new tier, a rule change), dispatch the brief again with a diff of just the fixes.
    Done when: both scripts pass, and every audit finding is fixed and re-checked.

12. **Publish.** Every Refresh ends published (the user's call, 2026-10-23); don't ask first. Commit everything the Refresh changed (`Refresh YYYY-MM-DD: <headline changes>`) and push to `main`. The "Verify and publish report" workflow tests, builds and deploys to GitHub Pages: follow it with `gh run watch` and confirm the live `local-models-report.html` shows the new **Updated:** date. If the workflow fails, fix the cause and push again; never leave a Refresh unpublished.
    Done when: the workflow run succeeded and the live page shows the new date.

13. **Tell the user the Diff** in chat, plus the number of errors the audit caught and fixed and the live URL: Stack versions, machines added, picks added/dropped/moved per tier and use case, score changes over 3 points, config changes, watched issues closed. Compare every old STATE pick with the new ones.
    Done when: every old and new STATE pick is accounted for.

## Audit brief

Paste this to the audit subagent, verbatim, with the diff path filled in:

> Audit the changes in `local-models-report.html` in this directory. Research only, edit nothing. The changes are in `<diff path>`: a diff of `report.md` (the report's source), `candidates.json` (model data the ranks are computed from) and `machines.yaml` (the fleet) against the published report.
> Scripts already verified these, so don't redo them: tag existence and sizes, 64k KV-cache sizes, AA scores, Equivalent paid models, issue open/closed states (`scripts/verify_facts.py`), and ranks, speeds, STATE and citation numbering (`scripts/report.py --check`).
> Check every changed or added claim against its source, treating each as unverified:
> 1. Changed `candidates.json` fields the scripts don't cover: active/total parameters, tool support (the `tools` badge, a tool-handling chat template, or the registry config's `parser`), tool-call bug confirmations (Ranking rule 3 in `.opencode/skills/refresh-local-models/SKILL.md`; the report must mention only confirmed tool-call bugs), vendor scores and AA row choice (the effort row rule there).
> 2. Changed `machines.yaml` rows and tier headings: each chip × memory pairing and hardware fact against its source URL.
> 3. Every changed or added sentence in `report.md`: config claims against the page cited for them, issue descriptions against the issue, numbers against the tables or a cited source.
> 4. Rule changes in the diff: do the report's explanations still match the rules in the SKILL.md?
> 5. No reader-visible text mentions this project's files, scripts or process; all such content is inside the STATE comment.
> Unchanged text was audited before; report a problem in it only if you happen to see a clear error.
> Write any throwaway files only inside a new subdirectory of the temp directory.
> Return a list: location in the report, the claim, what the source says, the source. Return "0 errors" only if every changed claim was checked.

## Fit rules (estimates)

Sizes: use exact byte counts for fit, speed and rank. Sum registry layer sizes for GGUF and MLX (including projectors) or all GGUF shards for direct downloads. Fleet budgets use decimal GB. Round for display only. Compute KV separately at each supported context (4096 through 131072) from the base GGUF architecture. Use the row with the most votes for duplicate LMArena overall names, and review ambiguity.

Agentic coding counts 64k context everywhere (OpenCode's minimum); General use is fit on weights on Macs up to 36 GB and on Dells, and must still leave room for Ollama's default 4k context. For each General pick that can't fit 64k, the report gives the largest standard `num_ctx` that fits (`max_context` in `scripts/ranking.py`). The context budget assumes the Mac GPU limit is raised (the user's call, 2026-10-16), so the macOS default cap is not a fit constraint.

- Mac up to 36 GB: General: weights <= 60% of unified memory. Coding: weights + KV cache at 64k <= 80% of unified memory (the raised GPU limit; the report's examples are 26000 MB on 32 GB and 29000 MB on 36 GB).
- Mac 48 GB and up: weights + KV cache at 64k context <= RAM - 16 GB (macOS and apps); above macOS's default GPU cap (~2/3 of RAM up to 36 GB, ~3/4 above; unsourced) this needs `iogpu.wired_limit_mb` raised (Report config section 3). KV cache = f16 K+V for the attention layers only, computed from the GGUF header (`block_count`, `attention.head_count_kv` (array → per layer, 0 = no attention), `key_length`/`value_length`, `full_attention_interval`, `sliding_window` + pattern: sliding layers hold only the window; looped layers (`loop.start`/`loop.end`/`loop.count`) count once per pass, as Ollama keeps a cache per layer visit). An MLX tag uses the KV cache of the same model's GGUF header (same architecture). Both engines also keep a prompt cache of up to 8 GiB (llama-server's default `--cache-ram 8192`, which Ollama leaves set for non-decision models in `llm/llama_server.go`; MLX's `maxPagedOutBytes` in `mlxrunner/prefix_cache.go`); the Fit rules count it for neither, so it never favours one format. Check the advised `num_ctx` (Report config section 2) the same way.
- Windows discrete GPU, model in VRAM: weights <= VRAM - 3 GB and weights + selected context KV <= VRAM. A model too big for that runs split with system RAM (next rule).
- Windows, MoE split GPU/system RAM or integrated GPU: weights <= RAM - 10 GB (coding: weights + 64k KV <= RAM - 10 GB).
- Agentic coding needs 64k context (Ollama's OpenCode minimum: https://docs.ollama.com/integrations/opencode).

## Third-party quantized builds (experimental)

Each Refresh, review [Fermion Research's Neutrino-2](https://huggingface.co/FermionResearch/Neutrino-2) and its license even when it is absent from Ollama. Check for compatible builds, OpenCode tool support, independent benchmarks, AA coverage and Terminal-Bench 2.1 with Terminus 2. Keep its vendor measurements in a separate unranked section until a build meets the existing eligibility rules. Save the reviewed Hugging Face commit SHA in `neutrino_2_revision` in STATE so the Change check can flag new revisions.

The user's calls, 2026-12-10 and 2026-12-11. Each tier gets a **Third-party quantized builds (experimental)** table after its two main tables, with up to 5 builds and at most 2 per base model, generated by `ranking.variant_rows` / `formatted_variant` and checked by `scripts/report.py --check`. Builds are recorded in `candidates.json` `variants` (not ranked against the picks). Sources: the quantizer's own repos, today IST Austria DASLab and Unsloth (unsloth.ai/docs/models/<model> guides and the `unsloth/<model>-GGUF` repos). A build qualifies when:
1. Its base model is a pick in some tier (General or coding).
2. It's a plain quantization of the base model (no fine-tunes, abliterated/uncensored, distilled, merged or pruned "Coder" builds) with the same GGUF architecture as the library model (header check), so the library model's RENDERER/PARSER apply.
3. The quantizer publishes, in a table (not a chart image), either (`stat_kind: task`) task results measured on that build against a re-measured full model with run or sample counts (record `recovery` = build ÷ full × 100 and the effort when stated), or (`stat_kind: similarity`) mean KL divergence and top-1 agreement against a full-precision reference it names in the table or the surrounding text (record `kld`, `top1`; say in the row if the name is only in the text). Tables measured on files the quantizer has since replaced don't count unless only the MTP/draft layer changed (note it in `provenance`).
4. Install: an exact ollama.com re-upload (layer sha256 = the quantizer's LFS sha256), or a merged single-file upload whose tensor table and sampled bytes match (say so), goes in `install` as a shortcut; otherwise "download + Modelfile": `FROM` the downloaded file, or for split GGUFs a wildcard matching every file in their original names (Ollama refuses a single shard: server/create_split_gguf.go), `RENDERER`/`PARSER` and `PARAMETER` lines from the library model, `num_ctx`. Not `FROM hf.co/...`: Hugging Face injects its template and stop settings, and split GGUFs can't be pulled (#17743, #20074). Gemma 4 12B: the model name must contain `12b` (server/renderer_resolution.go).
Order per tier: adjusted score first (base model's TB × build ÷ full model, where the quantizer measured TB 2.1 with Terminus 2 on both: `tb_build`/`tb_full`), then task builds, then similarity builds; within each, the base model's best rank in the tier, then recovery or top-1, then speed. List a build where it fits for General or for coding at 64k (Fit rules) and reaches 15 tok/s on a Machine.
Each Refresh: re-read the quantizers' guides for every picked base model (new tables, re-uploaded files), and search ollama.com for exact re-uploads.

## Mac tag choice

On Mac tiers each model is ranked once, as its best tag in either format (the user's call, 2026-10-15: "the best model for the tier, no matter if it's MLX or GGUF"). Scores belong to the model, so the tag only changes fit and speed.

1. Drop tags that fail the Fit rules on any Machine in the tier or the speed filter (Ranking rule 1), or that a confirmed open bug hits (Ranking rule 3, or any confirmed MLX-only bug for that model) while the other format is clear.
2. Of the rest, take the tag with the highest Est. tok/s on the tier's slowest Machine (Speed estimate; same formula for both formats, no MLX bonus).
3. If an MLX tag is within 10% of that speed, take the MLX tag instead, unless it would drop below 15 tok/s on a Machine where the faster tag reaches 15. Reason: MLX is Ollama's default on Apple silicon and Ollama reports NVFP4 ~20% faster than q4_K_M (cite the Ollama blog; unverified on the fleet). Among qualifying MLX tags prefer `-nvfp4` (Ollama: NVFP4 keeps accuracy), then the fastest of `-mlx`/`-int4`. `-mlx` tags often hold the `-nvfp4` weights; compare manifest tensor digests.
4. Ranking rule 4 compares each model at its **fastest** tag's speed, so the MLX preference never moves a pick down; the table shows the chosen tag and its own speed. Ranking rule 5 uses the shown tag's speed.
5. A vendor score published for one specific quantized tag (e.g. NVIDIA's NVFP4 Terminal-Bench) applies to that tag only. If tags of one model then differ in score, take the tag that ranks higher (more than 3 points apart: the higher score; otherwise steps 2-3).
6. Tables have no MLX swap column; the Tag column shows the chosen tag, in either format. The Model reference lists both formats per model with sizes.
7. MLX tags must still report tool support: safetensors models get it from their `parser` (`parserCapabilities` in `server/images.go`), not from the GGUF chat template. Check each MLX tag's default params blob too; some ship none or a different `num_ctx`.

Always list explicit tags, never short tags: since Ollama 0.40 a short tag (e.g. `qwen3.5:9b`) can be a manifest list with an MLX and a GGUF child, and Apple silicon picks MLX (check the manifest's `runner` with `Accept: application/vnd.ollama.manifest.list.v2+json`). Open MLX-runner issues that aren't confirmed bugs (e.g. ollama/ollama#18754, low GPU use on an M4 Pro) go in the Model reference and Watched issues, with "if MLX isn't faster on your Mac, use the GGUF tag" and that tag named.

## Speed estimate

Est. tok/s = 0.6 × bandwidth (GB/s) ÷ GB read per token. Host-backed n-gram tables (Qwen4, Qwen3.8-Flash-Next; `host_table_gb`, `table_params`) are left out: GB read = (tag size − table) × active ÷ (total − table params), and fit counts tag size − table + KV, except MLX tags marked `load_check_full` while Ollama's MLX load check still counts the table (#20177; fixed in source by PR 19667; drop the flag once a stable release ships it). Sources: llama.cpp `src/models/qwen4exp.cpp` (lazy CPU table), Ollama `mlxrunner/model/qwen4_exp/ple_host.go`. GB read per token = tag size for dense models, tag size × active/total params for MoE. For looped models (layers run several times per token, e.g. `inkling-2-mini`), use the vendor's effective active count, which counts each pass. Bandwidth = Mac unified memory; Windows VRAM if the model fits in VRAM, else system RAM. Display the range from the lowest to the highest bandwidth figure across the tier's machines; ranking (rule 4) uses the lowest. Label it an estimate.

## Ranking rules

1. Filter: Ollama reports tool support (the `tools` badge, or a tool-handling GGUF chat template with no `renderer`, per step 5); fits **every** Machine in the tier (Fit rules); est. >= 15 tok/s on at least one Machine in the tier. Coding also needs a Terminal-Bench score >= 20.
2. Score: General = GS or GS5, per tier (step 6); Coding = AA Terminal-Bench 2.1 (step 6). The Equivalent paid model is matched on the same score (`scripts/aa.py nearest`).
3. Tool-call bugs: only **confirmed** reports count, and only confirmed reports appear in the Report (the user's call, 2026-11-04); leave unverified tool-call bug reports out of every reader-visible section, including the Model reference and Watched issues. Confirmed = an Ollama member or collaborator (GitHub `author_association` MEMBER/OWNER/COLLABORATOR) reproduces or acknowledges it, or a maintainer's fix PR is linked; check `https://api.github.com/repos/ollama/ollama/issues/<n>/comments` and `/timeline`. Fix PRs from outside contributors don't count. A confirmed bug in the model's Ollama tool-call **parser** that breaks or drops tool calls in normal use through the chat API (`/v1/chat/completions`, `/v1/messages` or `/api/chat`) excludes every model using that parser from coding (set `flag: true`; ranking drops it). A model's parser is the `parser` field of its registry config blob: `https://registry.ollama.ai/v2/library/<model>/manifests/<tag>` → `config.digest` → `https://registry.ollama.ai/v2/library/<model>/blobs/<digest>`; with no `parser` field, only the named model is affected. A confirmed bug elsewhere (e.g. a renderer) is a caution in the tier notes, Model reference and Watched issues. Keep unverified open tool-call reports in `candidates.json` `tool_call_note` and in the STATE `open_watched_issues`, and re-check them each Refresh for confirmation.
4. Sort by score. Then repeatedly swap neighbours within 3 points (1 point on GS5) so the one with the higher est. tok/s on the tier's slowest Machine ranks first: pass from the top down, swapping each qualifying pair, and repeat passes until nothing changes. A Machine's speed uses the lowest bandwidth figure listed for it.
5. If none of the top 5 reaches 15 tok/s on every Machine in the tier, replace #5 with the best-ranked model that does; if none exists, say so in the tier notes.
6. Fewer than 5 picks is fine; never fill with models that fail the filter. If coding has no pick, or only picks that are slow on some Machines, write "use a cloud model" for those Machines.

Sampling: check each pick's Ollama default params (`ollama show <tag> --modelfile` or the registry) against its vendor card; list any mismatch as a Modelfile override in the config section. A tag with no params layer can still ship sampling defaults: Ollama applies the MLX config blob's `generation_defaults` and a GGUF file's `general.sampling.*` metadata before the params layer (v0.40.22 `server/routes.go` `modelOptionsWithEmbeddingBatchDefault`, `server/images.go`); read both (`scripts/gguf_kv.py`'s `header(tag)` gives the GGUF metadata).

Equivalent paid model: `scripts/aa.py nearest` (OpenAI, Anthropic, Google, xAI) on the table's score (GS, GS5 or TB). Within the tolerance (3 points; 1 for GS5) it prefers current over deprecated, then closest. Append ", deprecated" when AA marks the paid model deprecated, then ", low confidence" when the local model's score is vendor-reported or third-party (`(vendor)` or `(third-party)` in the table).

## Config sources

| Topic | Page |
|---|---|
| Context length defaults and setting it | https://docs.ollama.com/context-length |
| `/v1` ignores `num_ctx` | https://docs.ollama.com/api/openai-compatibility |
| Env vars (flash attention, KV cache, keep-alive, parallel) | https://docs.ollama.com/faq · https://raw.githubusercontent.com/ollama/ollama/main/envconfig/config.go |
| GPU / Vulkan / Windows drivers | https://docs.ollama.com/gpu · https://docs.ollama.com/windows |
| OpenCode integration | https://docs.ollama.com/integrations/opencode |
| OpenCode provider config (2.x) | https://opencode.ai/v2/docs/providers · https://opencode.ai/v2/docs/models · https://opencode.ai/v2/docs/config · https://opencode.ai/v2/docs/compaction |
| MLX / NVFP4 | https://ollama.com/blog (MLX posts) |
| Mac GPU memory limit | https://github.com/ml-explore/mlx-lm (README) |
