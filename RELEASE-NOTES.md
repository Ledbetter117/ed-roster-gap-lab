# Simulation manuscript edition simulation-1.1 - 21 November 2026 (package finalized 8 December 2026)

Release tag for this edition: `simulation-2026-11-21`. *Date provenance:* the simulation-1.1 manuscript edition is dated 21 November 2026; on 8 December 2026, a single causal clause in Section 5 (`MANUSCRIPT.template.md`) was corrected and `MANUSCRIPT.md` / `MANUSCRIPT.pdf` were regenerated alongside repository metadata, Node-24 workflow hardening, and release checks under the paper's pre-bound tag `simulation-2026-11-21` so printed PDF links resolve intact. This edition revises the ten-rule simulation manuscript and its supporting files. It adds no model inference. The frozen rosters, prompts, model observations, analysis and results are byte-identical to release `simulation-2026-11-03`.

## Changed

- Manuscript (`simulation/paper/MANUSCRIPT.md` and its PDF): new title and abstract; purpose, audience, research questions and contribution; focused related work with each source's reading limit; a post hoc table of positive and negative agreement, presented as an additional description of the existing confusion counts, not new outcome evidence; an explicit distinction between Bolt's gap sensitivity (1 of 46, 2.17%) and its positive agreement (`2TP/(2TP+FN+FP) = 2/48 = 4.17%`); a model and runtime identification appendix; repository and edition links; review arrangement and AI disclosure.
- Report generation: `simulation/write_report.py` now fills `simulation/paper/MANUSCRIPT.template.md` from `analysis/final/RESULTS.json` and the two observation files, and `--check` confirms that the committed manuscript is the generated one.
- Number binding: `simulation/paper/REPORT-NUMBER-BINDINGS.json`, `simulation/report_number_sources.py` and `tools/report_binding_check.py` bind 107 printed claims to saved source fields, computed separately from the generator, and check them in both the Markdown and the PDF. `tools/test_report_binding_check.py` runs 11 binding tests (1 clean-manuscript pass check + 10 deliberate-failure controls).
- Review wording & README (`2026-12-08` finalization refinements): `"independent review"` became `"separate same-family agent review"`; fixed broken `docs/PROTOCOL.md` link; added author/independence block, paired cross-link to `ed-availability-intake-eval`, headline metrics (with explicit 265-unit complete-case denominator for Flint's kappa), copy-paste binding commands (including `-r simulation/requirements-report.txt`), and removed the unposted `simulation/LINKEDIN-DRAFT.md` link from `Start here` (the draft file remains preserved in `simulation/`).
- `simulation/COMPLETION-MATRIX.md` records the published and installed release; root `LINKEDIN-DRAFT.md` is marked superseded.
- Release hygiene & finalization hardening: added CI `dependency-audit` and `report-numbers` jobs; upgraded `checks.yml` and `simulation.yml` action pins to Node-24 v7.0.1/v7.0.0 SHAs matching `public-release-guard.yml`; added `--only-binary=:all: -c requirements-release-env.lock.txt` to `public-release-guard.yml`; updated `CITATION.cff` title, message, `repository-code`, and release `url`; pruned `ed-i`-only allowlist entries from `tools/gitleaks.toml` (note: `tools/gitleaks.toml` expires `2027-02-01`); removed hardcoded `.cache\codex-runtimes` path from `*.cmd` launchers; expanded `.gitignore`; regenerated `MANIFEST.json` (`223` files).
- Producer render check of the new PDF is in `simulation/paper/PDF-RENDER-REVIEW-simulation-1.1.json`; `simulation/paper/PDF-RENDER-REVIEW.json` stays unchanged for `simulation-1.0`.

## Post-freeze forensic & finalization notes (8 December 2026 raw-log audit; study data unchanged)

- **Section 5 causal clause correction (8 December 2026):** `MANUSCRIPT.template.md` Section 5 was updated and `MANUSCRIPT.md` / `MANUSCRIPT.pdf` regenerated to replace an inverted explanation of Bolt's positive agreement (`p_pos = 2TP/(2TP+FN+FP) = 2/48 = 4.17%`, identical to F1) vs. gap sensitivity (`1/46 = 2.17%`): the measures use different denominators, and the 1 false positive lowers `p_pos` (from `2/47 = 4.26%` to `4.17%`). All underlying counts and bound numbers are unchanged.
- **Token-accounting discrepancy and possible runtime confound on `FlintUD-Q3KXL`:** Saved metadata records `reasoning_budget: 1024` on `2/24` requests; all `24/24` report `reasoning_tokens: 0`. All `18` JSON-parseable all-gap responses satisfy `completion_tokens = 1301 + 3*N`, where `N` is the total number of emitted rule IDs across the response. On M02, both models returned identical 885-character JSON, while reported completion counts were 1,316 for Flint and 400 for Bolt. These observations support a possible hidden-generation or token-accounting difference, but do not establish that Flint actually used exactly 1,024 hidden reasoning tokens on every request. Model-matched tokenization or runtime accounting evidence would be needed to resolve Appendix A's caveat. Descriptive scores are unchanged.
- **71st invalid Flint unit detail:** `M06/D12/NIGHT` (`MANUSCRIPT.md` line 92 `"invalid label/rule combination"`) was specifically rejected by `analyze_responses.py` for emitting a duplicate rule ID (`"H2"` repeated).

## Unchanged

Frozen inputs, validation editions, model observations, analysis, results, the detector, the reference, historical workbench material and all earlier tags.

## Limits

No human, clinical, staffing-safety or peer-review result is claimed. The study edition was built and reviewed by OpenAI Codex model contexts of one family. Anthropic Claude drafted this revision, and an OpenAI GPT/Codex reviewer reviewed its first candidate. These are model reviews, not human or clinical review.

---

# Simulation edition simulation-1.0 - 3 November 2026

Release tag: `simulation-2026-11-03` (release commit `d0540a0967a91dfd8c59ea4941249a1490e4bd12`). Published the ten-rule simulation engine (`H1`–`H10`), 24 frozen 28-day rosters (`336` scored units, `46` reference gap units), separate reference implementation (`336/336` parity, 45 controls, 10/10 mutants), 48 actual local-model observations (`BoltBF16` 1/46 gaps + 1 FP; `FlintUD-Q3KXL` 32/46 gaps + 219 FP + 71 invalid), `simulation/analysis/final/RESULTS.json`, and the initial 5-page `simulation/paper/MANUSCRIPT.pdf`. Study inputs, observations, and results remain byte-identical in `simulation-1.1`.

---

# v0.1.0 - ED Roster Gap Lab

This is a public software and protocol release. The original human-agreement study remains pending; no human, clinical, staffing-safety or deployment outcome is claimed.

## Delivered

- Portable Python rule checker, constructed fixtures, a synthetic demonstration, and a frozen-record/label-locking workflow.
- Reproducible methods, limitations, generated result tables, manuscript source and a readable PDF.
- Windows launchers and a Linux/Windows CI definition. CI results must be observed before claiming remote validation.
- 98 passing regression checks and 42 of 42 active planted defects caught on the producer's Windows Python 3.12 run. A separate same-family review agent reproduced those counts on Python 3.13 and passed 26 additional edge cases plus seven runner-enforcement checks.

## Corrected

- Installation drift now prevents execution, including changes during a command.
- Failed, missing, void or uncaught mutation results cannot produce a passing check run.
- Set generation refuses to overwrite an existing study directory.
- A skipped active rule no longer creates a false no-gap result.
- Charge eligibility requires an RN role as well as the charge qualification.

The tests establish behavior on the exercised cases, not freedom from all defects. Both demonstration branches use hypothetical settings and a SIMULATED rater. Their output is not an estimate of human agreement.

## Original study work still open

Genuine staffing-rule choices, prospectively frozen measurement choices, and blinded human labels are still required. See `docs/PROTOCOL.md` and `docs/FOUNDER-INPUTS.md`. A software release does not replace those inputs.
