# Ten hypothetical roster rules: constructive validation of a rule detector and a two-model agreement study on structured facts

Simulation study and software report. No human participants or clinical validation.

**Edition simulation-1.1, 21 November 2026.** This is an editorial revision of the manuscript released with simulation-2026-11-03. The frozen rosters, prompts, model observations, scores and prespecified results are unchanged. The changes are listed in the repository's RELEASE-NOTES.md.

Author: Galen Coulter-Ledbetter, RN, Paramedic (study scope and publication authorization; review and provenance disclosure in section 8).

## Abstract

**Purpose.** To test whether ten explicit hypothetical staffing rules can be implemented consistently in software, and whether two local language models apply the same rules to supplied structured facts.

**Design.** A rule detector was compared with a separately implemented reference on {{n_rosters}} constructed 28-day schedules. One seven-day window per schedule and both shifts gave {{planned_units}} scored units. The schedules, prompts, design and metrics were frozen before reference scoring or model calls. Two local model candidates, BoltBF16 and FlintUD-Q3KXL, judged the same structured facts in separate requests without detector answers or generator intent. Invalid, missing and unsure answers count as nonagreement over all {{planned_units}} planned units.

**Results.** The detector matched the reference rule sets on all {{det_ref_exact}} units. This is agreement between two separately implemented software rule engines on constructed cases, not model performance or human truth. The reference found {{ref_gaps}} gap units. Model agreement was {{b_agree}} for Bolt and {{f_agree}} for Flint, compared with {{base_agree}} for a constant no-gap response. Bolt detected {{b_tp}} of {{ref_gaps}} reference gap units with {{b_fp_phrase}} (kappa {{b_kappa}}). Flint detected {{f_tp}} of {{ref_gaps}}, with {{f_fp}} false positives and {{f_invalid}} invalid units (kappa {{f_kappa}}). A further {{f_invalid_pos}} reference gap units received invalid Flint answers, so Flint's complete-case sensitivity of {{f_sens_short}} does not mean it found every gap.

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

Agreement statistics need care when one class is rare. Feinstein and Cicchetti described how a high observed proportion of agreement can coexist with a low kappa [4], and proposed reporting separate proportions of positive and negative agreement, analogous to sensitivity and specificity [5]. In this study {{ref_gaps}} of {{planned_units}} units are reference gaps, so a constant no-gap answer reaches {{base_agree}} agreement. Section 5 therefore reports confusion counts, kappa [1], balanced accuracy and, post hoc, positive and negative agreement.

Structured output can itself reduce model performance: a study of format restrictions found lower reasoning performance under formats such as JSON, with larger declines for stricter constraints [6]. Both models here answered under one strict JSON contract, and {{f_malformed_requests_word}} malformed Flint responses invalidated {{f_malformed_units}} units. The design has no free-form arm, so it cannot separate rule application from format compliance. Roster-level resampling follows the cluster bootstrap [2].

## 3. Prospective design and implementation

The locally frozen prospective design used seed 2026110302 and {{n_rosters}} schedules. Four were valid controls; two schedules targeted each of H1–H10. Target types were shuffled before generation. Each schedule contained 20 synthetic staff in alternating two-day crews and spanned a fictional 28-day month. A seeded week was selected for scoring. Perturbations could produce more than one violation, so the target name was not used as a reference label.

The detector normalizes each assigned person's prior-shift rest, consecutive worked dates, cumulative period hours, competencies, exceptions, preceptor, places, and traveler terms. A second implementation computes rule sets directly from raw assignments and histories using a different organization of the calculations. It imports neither the detector nor the generator intent. Both implementations were developed within the same project workspace (section 8), providing separation of calculation paths rather than independent human ground truth.

Manual controls cover each rule, equality boundaries, the period reset, duplicate rows, preceptor eligibility, and exceptions. Ten rule-removal mutations each disable one rule and must be caught by its corresponding control. The final constructed validation has 45 passing controls, 10 of 10 mutations caught, and no detector/reference disagreements across {{planned_units}} units. The analysis suite has 30 passing checks; the command-line suite has 6. A separate verification pass added constructed checks and identified evidence-binding and generation-finish handling gaps; those were repaired with regression tests before final model scoring (section 8).

Protocol, input, and source hashes preserve the prospective state. Post-freeze changes added strict malformed-input validation, a runnable command, exclusive output creation, label/source binding, and refusal of incomplete generation finishes. They did not alter any frozen roster, prompt, or valid-data rule verdict. Original source files and earlier validation records remain available. The amendment states that reference outcomes were visible but model answers had not yet been read by the implementation agent.

## 4. Model observations and analysis

BoltBF16 and FlintUD-Q3KXL were prespecified local model candidates. Their names identify operationally available models, not clinical or expert qualifications. Appendix A identifies the model files and runtime settings as recorded. Each model received {{n_requests}} separate requests, with 14 unit judgments per request. The system prompt, exact user prompts, model setting contract, model file identifiers and hashes, finish reasons, token counts, and elapsed generation times are retained. The requested settings were temperature 0, a 32,768-token context, 4,096 maximum output tokens, thinking off, and a 600-second request timeout. Requested settings and runtime-reported settings are distinguished in the public metadata. No answer-driven repair or feedback was supplied.

The task provided structured facts rather than raw roster images. In particular, models received already calculated rest, consecutive-day, and cumulative-hour context. They did not receive detector or reference judgments, generator intent, or perturbation names. This tests assisted application of rules, not unassisted interpretation of schedules. Both models used the same frozen prompt; model and quantization differences remain part of the comparison.

The accepted answer is a JSON object with the exact request identity and unit IDs. Unknown or duplicate units, wrong request IDs, and extra schema fields invalidate the request. Missing requested units remain missing. Bad label/rule combinations invalidate that unit. A complete JSON code fence is accepted; arbitrary prose is not repaired. Missing, invalid, unsure, and execution-failed answers count as nonagreement over all {{planned_units}} planned units. Complete-case statistics are named separately.

Primary outcomes are detector/reference agreement and each model's gap/no-gap agreement with the reference and detector. Secondary outcomes include coverage, exact rule-set match, per-rule precision and recall, sensitivity, specificity, balanced accuracy, and Cohen's kappa [1]. The code reports undefined denominators as null, not zero. We estimated descriptive 95% intervals using 2,000 percentile resamples of whole rosters with seed 2026110303. Resampling clusters preserves their internal dependence [2], but {{n_rosters}} deliberately constructed schedules do not establish population coverage.

## 5. Results

The reference found {{ref_gaps}} gap units and {{ref_nogaps}} no-gap units. Detector binary and exact rule-set agreement were {{det_ref_exact}}/{{planned_units}}; precision and recall for each rule were 1.0 on the constructed design. This is observed performance on these controls, not a guarantee for arbitrary schedules.

Table 1. Returned requests and unit-level answer status. The last column reports unsure/missing/invalid units.

| Candidate | Requests | Definite units | Unsure/missing/invalid |
|---|---:|---:|---:|
| BoltBF16 | {{b_requests}} | {{b_definite}} | {{b_usm}} |
| FlintUD-Q3KXL | {{f_requests}} | {{f_definite}} | {{f_usm}} |

Table 2. Agreement over all {{planned_units}} planned units. Detector and reference comparisons are identical because their labels match.

| Candidate | Agreement | Roster 95% interval | Exact rule set |
|---|---:|---|---:|
| BoltBF16 | {{b_agree}} | {{b_ci}} | {{b_exact}} |
| FlintUD-Q3KXL | {{f_agree}} | {{f_ci}} | {{f_exact}} |
| Constant no-gap | {{base_agree}} | {{base_ci}} | {{base_exact}} |

Table 3. Complete-case classification. Counts are true positives/false negatives/false positives/true negatives. Definite units are included here; invalid, missing, and unsure units remain in Table 2.

| Candidate | TP/FN/FP/TN | Gap sensitivity | Balanced accuracy | Kappa |
|---|---|---:|---:|---:|
| BoltBF16 | {{b_conf}} | {{b_sens}} | {{b_bal}} | {{b_kappa}} |
| FlintUD-Q3KXL | {{f_conf}} | {{f_sens}} | {{f_bal}} | {{f_kappa}} |
| Constant no-gap | {{base_conf}} | {{base_sens}} | {{base_bal}} | {{base_kappa}} |

Flint's complete-case sensitivity excludes {{f_invalid_pos}} reference-positive units with invalid answers. Across all {{ref_gaps}} planned positive units, it detected {{f_tp}} ({{f_sens_planned}}). Its complete-case {{f_sens_short}} sensitivity therefore does not mean it found every gap. {{f_malformed_requests_word_cap}} malformed JSON responses invalidated {{f_malformed_units}} units; {{f_labelrule_word}} further unit had an invalid label/rule combination. Those {{f_invalid}} units remain in the primary denominator. Bolt's agreement equalled the constant no-gap response and was accompanied by {{b_fn}} missed gaps and no correctly identified individual rule. Neither candidate showed useful balanced classification on this fixed design.

Table 4. Rule-specific outputs. Each model cell is correct rule emissions/all rule emissions. Recall is correct emissions divided by reference-positive units. Zero emitted rules gives undefined precision, not perfect precision.

| Rule | Reference positives | Bolt correct/emitted | Flint correct/emitted |
|---|---:|---:|---:|
| H1 | {{h1_ref}} | {{h1_b}} | {{h1_f}} |
| H2 | {{h2_ref}} | {{h2_b}} | {{h2_f}} |
| H3 | {{h3_ref}} | {{h3_b}} | {{h3_f}} |
| H4 | {{h4_ref}} | {{h4_b}} | {{h4_f}} |
| H5 | {{h5_ref}} | {{h5_b}} | {{h5_f}} |
| H6 | {{h6_ref}} | {{h6_b}} | {{h6_f}} |
| H7 | {{h7_ref}} | {{h7_b}} | {{h7_f}} |
| H8 | {{h8_ref}} | {{h8_b}} | {{h8_f}} |
| H9 | {{h9_ref}} | {{h9_b}} | {{h9_f}} |
| H10 | {{h10_ref}} | {{h10_b}} | {{h10_f}} |

The constant no-gap comparator was added descriptively after the reference prevalence was observed. It was not substituted for a prospectively declared primary endpoint. The frozen illustrative target required a lower agreement interval bound of at least 0.80: {{target_phrase}}. A constant no-gap response also has high agreement on this design. The threshold therefore cannot establish useful gap detection; the confusion counts and positive-class performance are necessary to interpret it. We retained the threshold and reported its weakness rather than selecting a new threshold after seeing outcomes.

**Post hoc: positive and negative agreement.** Following [5], Table 5 separates agreement on gap and no-gap units. It was computed after the outcomes were observed, from the Table 3 counts, as 2TP/(2TP+FN+FP) and 2TN/(2TN+FN+FP). It is an additional description of those confusion counts, not new outcome evidence. It uses definite units, so Flint's {{f_invalid}} invalid units are excluded here, as in Table 3.

Table 5. Positive and negative agreement on definite units (post hoc).

| Candidate | Positive agreement | Negative agreement |
|---|---:|---:|
| BoltBF16 | {{b_ppos}} | {{b_pneg}} |
| FlintUD-Q3KXL | {{f_ppos}} | {{f_pneg}} |
| Constant no-gap | {{base_ppos}} | {{base_pneg}} |

Positive agreement is not gap sensitivity. For Bolt, gap sensitivity is {{b_tp}} of {{ref_gaps}} ({{b_sens}}), while positive agreement is {{b_ppos}}; the measures use different denominators, and a false positive lowers positive agreement. Bolt's overall agreement comes from no-gap units; its positive agreement is close to that of the constant response. Flint's positive agreement is higher, but its negative agreement is low because it reported gaps on most no-gap units.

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
| Studio model identifier | `{{b_studio}}` | `{{f_studio}}` |
| Snapshot | `{{b_snapshot}}` | `{{f_snapshot}}` |
| Model file SHA256 | `{{b_sha}}` | `{{f_sha}}` |
| Model file bytes | {{b_bytes}} | {{f_bytes}} |
| GGUF variant | {{b_gguf}} | {{f_gguf}} |
| Context; KV cache; parallel slots | {{b_load}} | {{f_load}} |
| Speculative drafter | {{b_drafter}} | {{f_drafter}} |
| Requests; finish reasons | {{b_finish}} | {{f_finish}} |
| Summed elapsed generation seconds | {{b_elapsed}} | {{f_elapsed}} |
| Completion tokens, total | {{b_completion}} | {{f_completion}} |
| Reported reasoning tokens | {{b_reasoning}} | {{f_reasoning}} |

The contract requested thinking off. Where load metadata was recorded ({{load_records}} of {{n_requests}} records per model), it lists a reasoning budget of {{b_budget}} for Bolt and {{f_budget}} for Flint. What these runtime fields mean for generation was not verified. The hardware model and engine build are not recorded in the public metadata.

## References

1. Cohen J. A coefficient of agreement for nominal scales. Educational and Psychological Measurement. 1960;20(1):37–46. https://doi.org/10.1177/001316446002000104. Crossref record read 21 November 2026; full text not read.
2. Field CA, Welsh AH. Bootstrapping clustered data. Journal of the Royal Statistical Society: Series B. 2007;69(3):369–390. https://doi.org/10.1111/j.1467-9868.2007.00593.x. Publisher abstract read 21 November 2026; no study-specific coverage guarantee is inferred.
3. Burke EK, De Causmaecker P, Vanden Berghe G, Van Landeghem H. The state of the art of nurse rostering. Journal of Scheduling. 2004;7(6):441–499. https://doi.org/10.1023/B:JOSH.0000046076.75950.0b. Crossref record (publisher-deposited metadata) and the abstract in the University of Stirling repository record read 21 November 2026.
4. Feinstein AR, Cicchetti DV. High agreement but low kappa: I. The problems of two paradoxes. Journal of Clinical Epidemiology. 1990;43(6):543–549. https://doi.org/10.1016/0895-4356(90)90158-l. PubMed record and abstract excerpt read 21 November 2026 (PMID 2348207).
5. Cicchetti DV, Feinstein AR. High agreement but low kappa: II. Resolving the paradoxes. Journal of Clinical Epidemiology. 1990;43(6):551–558. https://doi.org/10.1016/0895-4356(90)90159-m. PubMed record and abstract excerpt read 21 November 2026 (PMID 2189948).
6. Tam ZR, Wu C-K, Tsai Y-L, Lin C-Y, Lee H-y, Chen Y-N. Let Me Speak Freely? A Study On The Impact Of Format Restrictions On Large Language Model Performance. In: Proceedings of the 2024 Conference on Empirical Methods in Natural Language Processing: Industry Track. Miami, Florida, US: Association for Computational Linguistics; 2024:1218–1236. https://doi.org/10.18653/v1/2024.emnlp-industry.91. ACL Anthology record and abstract read 21 November 2026; full text not read.
