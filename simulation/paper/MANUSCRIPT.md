# Ten hypothetical roster rules: constructive validation of a rule detector and a two-model agreement study on structured facts

Simulation study and software report. No human participants or clinical validation.

**Edition simulation-1.1, 21 November 2026.** This is an editorial revision of the manuscript released with simulation-2026-11-03. The frozen rosters, prompts, model observations, scores and prespecified results are unchanged. The changes are listed in the repository's RELEASE-NOTES.md.

Author: Galen Coulter-Ledbetter, RN, Paramedic (study scope and publication authorization; review and provenance disclosure in section 8).

## Abstract

**Purpose.** To test whether ten explicit hypothetical staffing rules can be implemented consistently in software, and whether two local language models apply the same rules to supplied structured facts.

**Design.** A rule detector was compared with a separately implemented reference on 24 constructed 28-day schedules. One seven-day window per schedule and both shifts gave 336 scored units. The schedules, prompts, design and metrics were frozen before reference scoring or model calls. Two local model candidates, BoltBF16 and FlintUD-Q3KXL, judged the same structured facts in separate requests without detector answers or generator intent. Invalid, missing and unsure answers count as nonagreement over all 336 planned units.

**Results.** The detector matched the reference rule sets on all 336 units. This is agreement between two separately implemented software rule engines on constructed cases, not model performance or human truth. The reference found 46 gap units. Model agreement was 86.31% for Bolt and 13.69% for Flint, compared with 86.31% for a constant no-gap response. Bolt detected 1 of 46 reference gap units with 1 false positive (kappa 0.031). Flint detected 32 of 46, with 219 false positives and 71 invalid units (kappa 0.015). A further 14 reference gap units received invalid Flint answers, so Flint's complete-case sensitivity of 100% does not mean it found every gap.

**Interpretation.** High overall agreement on this design is reachable without detecting gaps. These results describe the fixed synthetic task; they do not establish clinical competence or safe staffing. The source, raw model responses to synthetic inputs, failures, prospective records and scoring commands support independent reproduction.

## 1. Purpose, audience and research questions

This study asks whether explicit hypothetical scheduling rules can be implemented consistently and whether local models apply those same rules to supplied facts. It separates software correctness on constructed cases from agreement with model judgments. Neither outcome substitutes for clinical validation. It is written for readers who build or evaluate rule checkers and model-based reviewers for staffing schedules, and for readers interested in how agreement statistics behave when positives are rare.

### Research questions

1. Does the detector produce the same rule set as a separately implemented reference on every constructed unit?
2. How often does each model's gap/no-gap judgment agree with the reference over all planned units, and how does that compare with a constant no-gap response?
3. On definite answers, how many reference gaps does each model detect, how many false gaps does it report, and which rules does it name?

**Contribution.** The study provides (a) an open ten-rule detector, a separate reference, constructed controls and mutation checks for hypothetical emergency-department staffing constraints; (b) one fully reported two-model agreement experiment, including invalid answers in the primary denominator; and (c) a worked example in which a model's raw agreement equals a trivial baseline while its gap detection is close to zero. We do not claim that the design is new. We did not run a systematic literature search (section 2).

The project began with a proposed detector-versus-founder-judgment study. That protocol and its earlier numerical demonstration are preserved. A later explicit authorization permitted a separate simulation edition using fictitious operational choices and actual model observations. This report completes that simulation study. It does not relabel models as humans or claim that the original human-label endpoint was measured.

The successor implements all ten named interfaces. H1 checks the assigned non-orientee RN minimum by census band; H2 checks charge qualification; H3 checks TRIAGE and RESUS competencies; H4 checks unavailability with explicit exceptions; H5 checks 12-hour rest; H6 flags every block on a fourth or later consecutive worked day; H7 checks a fictional 14-day upper hours cap; H8 checks a named, co-assigned RN preceptor with capacity one; H9 checks multiple distinct places in a block; H10 checks fictional traveler dates and allowed shifts. Exact thresholds and edge cases are in PROTOCOL.json. These are study assumptions, not clinical policy. H7 does not enforce minimum hours, and H10 does not interpret legal contracts. H6 intentionally differs from the historical engine's first-crossing reporting.

## 2. Related work

This section places the design. It is not a systematic review. Each source was read at abstract or bibliographic-record level on 21 November 2026; full texts were not read.

Nurse rostering is a long-studied scheduling problem. A 2004 review described it as a complex problem that affects hospital personnel daily, and reviewed solution approaches from operations research to artificial intelligence [3]. This study does not generate rosters. It checks fixed constructed rosters against ten stated rules, and then asks models to apply the same rules.

Agreement statistics need care when one class is rare. Feinstein and Cicchetti described how a high observed proportion of agreement can coexist with a low kappa [4], and proposed reporting separate proportions of positive and negative agreement, analogous to sensitivity and specificity [5]. In this study 46 of 336 units are reference gaps, so a constant no-gap answer reaches 86.31% agreement. Section 5 therefore reports confusion counts, kappa [1], balanced accuracy and, post hoc, positive and negative agreement.

Structured output can itself reduce model performance: a study of format restrictions found lower reasoning performance under formats such as JSON, with larger declines for stricter constraints [6]. Both models here answered under one strict JSON contract, and five malformed Flint responses invalidated 70 units. The design has no free-form arm, so it cannot separate rule application from format compliance. Roster-level resampling follows the cluster bootstrap [2].

## 3. Prospective design and implementation

The locally frozen prospective design used seed 2026110302 and 24 schedules. Four were valid controls; two schedules targeted each of H1–H10. Target types were shuffled before generation. Each schedule contained 20 synthetic staff in alternating two-day crews and spanned a fictional 28-day month. A seeded week was selected for scoring. Perturbations could produce more than one violation, so the target name was not used as a reference label.

The detector normalizes each assigned person's prior-shift rest, consecutive worked dates, cumulative period hours, competencies, exceptions, preceptor, places, and traveler terms. A second implementation computes rule sets directly from raw assignments and histories using a different organization of the calculations. It imports neither the detector nor the generator intent. Both implementations were developed within the same project workspace (section 8), providing separation of calculation paths rather than independent human ground truth.

Manual controls cover each rule, equality boundaries, the period reset, duplicate rows, preceptor eligibility, and exceptions. Ten rule-removal mutations each disable one rule and must be caught by its corresponding control. The final constructed validation has 45 passing controls, 10 of 10 mutations caught, and no detector/reference disagreements across 336 units. The analysis suite has 30 passing checks; the command-line suite has 6. A separate verification pass added constructed checks and identified evidence-binding and generation-finish handling gaps; those were repaired with regression tests before final model scoring (section 8).

Protocol, input, and source hashes preserve the prospective state. Post-freeze changes added strict malformed-input validation, a runnable command, exclusive output creation, label/source binding, and refusal of incomplete generation finishes. They did not alter any frozen roster, prompt, or valid-data rule verdict. Original source files and earlier validation records remain available. The amendment states that reference outcomes were visible but model answers had not yet been read by the implementation agent.

## 4. Model observations and analysis

BoltBF16 and FlintUD-Q3KXL were prespecified local model candidates. Their names identify operationally available models, not clinical or expert qualifications. Appendix A identifies the model files and runtime settings as recorded. Each model received 24 separate requests, with 14 unit judgments per request. The system prompt, exact user prompts, model setting contract, model file identifiers and hashes, finish reasons, token counts, and elapsed generation times are retained. The requested settings were temperature 0, a 32,768-token context, 4,096 maximum output tokens, thinking off, and a 600-second request timeout. Requested settings and runtime-reported settings are distinguished in the public metadata. No answer-driven repair or feedback was supplied.

The task provided structured facts rather than raw roster images. In particular, models received already calculated rest, consecutive-day, and cumulative-hour context. They did not receive detector or reference judgments, generator intent, or perturbation names. This tests assisted application of rules, not unassisted interpretation of schedules. Both models used the same frozen prompt; model and quantization differences remain part of the comparison.

The accepted answer is a JSON object with the exact request identity and unit IDs. Unknown or duplicate units, wrong request IDs, and extra schema fields invalidate the request. Missing requested units remain missing. Bad label/rule combinations invalidate that unit. A complete JSON code fence is accepted; arbitrary prose is not repaired. Missing, invalid, unsure, and execution-failed answers count as nonagreement over all 336 planned units. Complete-case statistics are named separately.

Primary outcomes are detector/reference agreement and each model's gap/no-gap agreement with the reference and detector. Secondary outcomes include coverage, exact rule-set match, per-rule precision and recall, sensitivity, specificity, balanced accuracy, and Cohen's kappa [1]. The code reports undefined denominators as null, not zero. We estimated descriptive 95% intervals using 2,000 percentile resamples of whole rosters with seed 2026110303. Resampling clusters preserves their internal dependence [2], but 24 deliberately constructed schedules do not establish population coverage.

## 5. Results

The reference found 46 gap units and 290 no-gap units. Detector binary and exact rule-set agreement were 336/336; precision and recall for each rule were 1.0 on the constructed design. This is observed performance on these controls, not a guarantee for arbitrary schedules.

Table 1. Returned requests and unit-level answer status. The last column reports unsure/missing/invalid units.

| Candidate | Requests | Definite units | Unsure/missing/invalid |
|---|---:|---:|---:|
| BoltBF16 | 24/24 | 336 | 0/0/0 |
| FlintUD-Q3KXL | 24/24 | 265 | 0/0/71 |

Table 2. Agreement over all 336 planned units. Detector and reference comparisons are identical because their labels match.

| Candidate | Agreement | Roster 95% interval | Exact rule set |
|---|---:|---|---:|
| BoltBF16 | 86.31% | 81.55%–90.77% | 86.01% |
| FlintUD-Q3KXL | 13.69% | 6.85%–22.92% | 4.46% |
| Constant no-gap | 86.31% | 81.55%–90.77% | 86.31% |

Table 3. Complete-case classification. Counts are true positives/false negatives/false positives/true negatives. Definite units are included here; invalid, missing, and unsure units remain in Table 2.

| Candidate | TP/FN/FP/TN | Gap sensitivity | Balanced accuracy | Kappa |
|---|---|---:|---:|---:|
| BoltBF16 | 1/45/1/289 | 2.17% | 50.91% | 0.031 |
| FlintUD-Q3KXL | 32/0/219/14 | 100.00% | 53.00% | 0.015 |
| Constant no-gap | 0/46/0/290 | 0.00% | 50.00% | 0.000 |

Flint's complete-case sensitivity excludes 14 reference-positive units with invalid answers. Across all 46 planned positive units, it detected 32 (69.57%). Its complete-case 100% sensitivity therefore does not mean it found every gap. Five malformed JSON responses invalidated 70 units; one further unit had an invalid label/rule combination. Those 71 units remain in the primary denominator. Bolt's agreement equalled the constant no-gap response and was accompanied by 45 missed gaps and no correctly identified individual rule. Neither candidate showed useful balanced classification on this fixed design.

Table 4. Rule-specific outputs. Each model cell is correct rule emissions/all rule emissions. Recall is correct emissions divided by reference-positive units. Zero emitted rules gives undefined precision, not perfect precision.

| Rule | Reference positives | Bolt correct/emitted | Flint correct/emitted |
|---|---:|---:|---:|
| H1 | 2 | 0/1 | 2/251 |
| H2 | 6 | 0/0 | 3/209 |
| H3 | 6 | 0/0 | 6/209 |
| H4 | 2 | 0/0 | 0/15 |
| H5 | 2 | 0/0 | 0/181 |
| H6 | 12 | 0/0 | 6/181 |
| H7 | 12 | 0/0 | 3/167 |
| H8 | 2 | 0/1 | 1/195 |
| H9 | 2 | 0/0 | 1/181 |
| H10 | 6 | 0/0 | 6/167 |

The constant no-gap comparator was added descriptively after the reference prevalence was observed. It was not substituted for a prospectively declared primary endpoint. The frozen illustrative target required a lower agreement interval bound of at least 0.80: BoltBF16 met the illustrative threshold, FlintUD-Q3KXL did not meet the illustrative threshold. A constant no-gap response also has high agreement on this design. The threshold therefore cannot establish useful gap detection; the confusion counts and positive-class performance are necessary to interpret it. We retained the threshold and reported its weakness rather than selecting a new threshold after seeing outcomes.

**Post hoc: positive and negative agreement.** Following [5], Table 5 separates agreement on gap and no-gap units. It was computed after the outcomes were observed, from the Table 3 counts, as 2TP/(2TP+FN+FP) and 2TN/(2TN+FN+FP). It is an additional description of those confusion counts, not new outcome evidence. It uses definite units, so Flint's 71 invalid units are excluded here, as in Table 3.

Table 5. Positive and negative agreement on definite units (post hoc).

| Candidate | Positive agreement | Negative agreement |
|---|---:|---:|
| BoltBF16 | 4.17% | 92.63% |
| FlintUD-Q3KXL | 22.61% | 11.34% |
| Constant no-gap | 0.00% | 92.65% |

Positive agreement is not gap sensitivity. For Bolt, gap sensitivity is 1 of 46 (2.17%), while positive agreement is 4.17%; the measures use different denominators, and a false positive lowers positive agreement. Bolt's overall agreement comes from no-gap units; its positive agreement is close to that of the constant response. Flint's positive agreement is higher, but its negative agreement is low because it reported gaps on most no-gap units.

## 6. Interpretation and limitations

The constructive checks support the stated ten-rule implementation on the supplied cases. They do not establish that the hypothetical rules are clinically appropriate. Model results show why high overall agreement must be read alongside missed gaps, false positives, and rule-specific findings [4, 5]. A protocol can be fully executed and yield unfavorable model performance.

The sample is finite and deliberately constructed, with one seed and few positive units for several rules. Perturbations can overlap, and the design does not isolate causal effects of individual changes. Both the detector and the reference engine were written within the same project workspace (section 8); separate verification passes and mutation checks reduce implementation risk without creating an external clinical standard. Structured context makes the task easier in some respects and may cue rule application. Results depend on the selected models, quantizations, prompt, and runtime settings. No alternate prompts, free-form answer arm or repeated stochastic generations were tested [6]. The post hoc agreement indices in Table 5 were chosen after the outcomes were seen.

There are no human labels, clinical ratification, real staffing schedules, patient outcomes, deployment outcomes, or measured labor savings. The separate reference and its review do not ratify any clinical policy. The original human study remains a distinct future empirical project. Its absence does not leave this explicitly authorized simulation study unexecuted.

## 7. Reproduction and availability

Repository: https://github.com/Ledbetter117/ed-roster-gap-lab. This manuscript belongs to edition simulation-1.1, release tag simulation-2026-11-21 (https://github.com/Ledbetter117/ed-roster-gap-lab/releases/tag/simulation-2026-11-21). Its frozen rosters, prompts, model observations, analysis and results are byte-identical to release simulation-2026-11-03 (https://github.com/Ledbetter117/ed-roster-gap-lab/releases/tag/simulation-2026-11-03, commit d0540a0967a91dfd8c59ea4941249a1490e4bd12).

The public `simulation` directory contains the ten-rule detector, separate reference, fixed inputs, exact prompts, raw model responses to synthetic inputs, sanitized runtime metadata, validation editions, analysis, and tests. Assistant text and errors are preserved exactly; host paths and transport details are omitted through an explicit metadata allowlist. Saved observations can be rescored without loading a model. The simulation README gives commands for detection, validation, analysis and rescoring; existing output editions are not overwritten.

This manuscript is generated from simulation/analysis/final/RESULTS.json, the two observation files and the template simulation/paper/MANUSCRIPT.template.md by `python -B simulation/write_report.py simulation/analysis/final/RESULTS.json --out NEW_DIRECTORY`. The same command with `--check simulation/paper/MANUSCRIPT.md` in place of `--out NEW_DIRECTORY` regenerates the text and confirms that the committed manuscript is identical. Printed numbers are also bound to saved fields by a separate checker, `python -B tools/report_binding_check.py simulation/paper/REPORT-NUMBER-BINDINGS.json`, which compares the printed table cells and sentences with the saved results in both the Markdown source of this manuscript and its PDF. Its coverage is listed claim by claim in simulation/paper/REPORT-NUMBER-BINDINGS.json: every cell of Tables 1–5 and A1 and the listed numerical statements in the abstract, sections 2 to 5 and Appendix A. Retained design numbers stated as text, such as the validation control counts in section 3, are not bound by the checker.

## 8. Review arrangement and AI disclosure

The simulation-1.0 edition was built and reviewed by OpenAI Codex model contexts. A lead context performed the integrated review; separate producer contexts built the edition, and another context tested the repairs. They share one model family, so their checks are not independent. This was not human, clinical or external peer review. The study observations came from the two local models in Appendix A; no Anthropic Claude inference produced study observations.

This simulation-1.1 revision was drafted by Anthropic Claude. An OpenAI GPT/Codex reviewer reviewed the first revision candidate and found its core numbers and post hoc tables correct; the corrections it requested are incorporated. The reviewers are model contexts, not human or clinical reviewers, and a cross-family label does not establish statistical independence.

AI assistance contributed to design, code, review, analysis, and drafting. Actual model responses are marked as observations, and deterministic reference outputs as constructed reference data. No AI output is attributed to a human participant. The parent repository preserves the earlier workbench and its original manuscript as historical evidence.

## Appendix A. Model and runtime identification

Table A1. Values as recorded in observations/BoltBF16.jsonl and observations/FlintUD-Q3KXL.jsonl.

| Item | BoltBF16 | FlintUD-Q3KXL |
|---|---|---|
| Studio model identifier | `unsloth/NVIDIA-Nemotron-3.5-Bolt-E4B-GGUF` | `unsloth/flint-GGUF` |
| Snapshot | `b738967d6da3441a7d1c71fcec15e49e32e16ecd` | `20468edfc38ab43d6914cc88b08cbecb05d0fc62` |
| Model file SHA256 | `800116a575a514f9e45213e48d3037b0a42b2530d9e545be8699b9967df9da10` | `91b8d85ab6ff7fb095d9a972f9afa6f3fa2b9acb642867a079f3e013ea3c350c` |
| Model file bytes | 15,053,099,936 | 18,494,977,472 |
| GGUF variant | BF16 | UD-Q3_K_XL |
| Context; KV cache; parallel slots | 32,768; q8_0; 1 | 32,768; q8_0; 1 |
| Speculative drafter | dflash | mtp |
| Requests; finish reasons | 24; stop 24 | 24; stop 24 |
| Summed elapsed generation seconds | 105.8 | 316.8 |
| Completion tokens, total | 9,598 | 38,699 |
| Reported reasoning tokens | 0 | 0 |

The contract requested thinking off. Where load metadata was recorded (2 of 24 records per model), it lists a reasoning budget of -1 for Bolt and 1,024 for Flint. What these runtime fields mean for generation was not verified. The hardware model and engine build are not recorded in the public metadata.

## References

1. Cohen J. A coefficient of agreement for nominal scales. Educational and Psychological Measurement. 1960;20(1):37–46. https://doi.org/10.1177/001316446002000104. Crossref record read 21 November 2026; full text not read.
2. Field CA, Welsh AH. Bootstrapping clustered data. Journal of the Royal Statistical Society: Series B. 2007;69(3):369–390. https://doi.org/10.1111/j.1467-9868.2007.00593.x. Publisher abstract read 21 November 2026; no study-specific coverage guarantee is inferred.
3. Burke EK, De Causmaecker P, Vanden Berghe G, Van Landeghem H. The state of the art of nurse rostering. Journal of Scheduling. 2004;7(6):441–499. https://doi.org/10.1023/B:JOSH.0000046076.75950.0b. Crossref record (publisher-deposited metadata) and the abstract in the University of Stirling repository record read 21 November 2026.
4. Feinstein AR, Cicchetti DV. High agreement but low kappa: I. The problems of two paradoxes. Journal of Clinical Epidemiology. 1990;43(6):543–549. https://doi.org/10.1016/0895-4356(90)90158-l. PubMed record and abstract excerpt read 21 November 2026 (PMID 2348207).
5. Cicchetti DV, Feinstein AR. High agreement but low kappa: II. Resolving the paradoxes. Journal of Clinical Epidemiology. 1990;43(6):551–558. https://doi.org/10.1016/0895-4356(90)90159-m. PubMed record and abstract excerpt read 21 November 2026 (PMID 2189948).
6. Tam ZR, Wu C-K, Tsai Y-L, Lin C-Y, Lee H-y, Chen Y-N. Let Me Speak Freely? A Study On The Impact Of Format Restrictions On Large Language Model Performance. In: Proceedings of the 2024 Conference on Empirical Methods in Natural Language Processing: Industry Track. Miami, Florida, US: Association for Computational Linguistics; 2024:1218–1236. https://doi.org/10.18653/v1/2024.emnlp-industry.91. ACL Anthology record and abstract read 21 November 2026; full text not read.
