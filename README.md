# Roster Gap Lab

A reproducible simulation study of ten hypothetical staffing rules and actual local model judgments across 24 fictional 28-day rosters (`336` scored shift units, `46` reference gap units). The completed simulation engine, study inputs, saved responses, and 8-page paper are in [`simulation/`](simulation/README.md). Edition simulation-1.1 (release `simulation-2026-11-21`) revises the paper and binds 107 printed numbers to the saved results; the study data are unchanged.

**Author:** Galen Coulter-Ledbetter, RN, Paramedic · working ED nurse · Paramedic licensure held in Florida · military medical education and readiness leadership. Built with AI-assisted coding on personal time and personal equipment; no employer data, systems, or resources were used.

**Paired portfolio repository:** [ED Availability Intake Eval (`ed-availability-intake-eval`)](https://github.com/Ledbetter117/ed-availability-intake-eval) — upstream vision-LLM calendar extraction pilot & strict output-contract benchmark.

## Headline simulation results (byte-identical across `simulation-1.0` and `simulation-1.1`)

- **Deterministic detector (`simulation/detector.py`):** matched the separately implemented software reference on `336/336` units (`46/46` gaps, `0` false positives).
- **Constant always-no-gap baseline:** `290/336` (`86.31%`) raw binary agreement while detecting `0/46` gaps.
- **`BoltBF16` (24 rosters):** `1/46` gaps detected (`2.17%` gap sensitivity; `4.17%` positive agreement `2TP/(2TP+FN+FP) = 2/48` with `1` false positive; `86.31%` raw binary agreement over `336` units; kappa `0.031`).
- **`FlintUD-Q3KXL` (24 rosters):** `32/46` gaps detected with `219` false positives and `71` invalid unit answers (`13.69%` raw binary agreement over all `336` planned units; complete-case kappa `0.015` on `265` definite units).

## Start here

```sh
# 1. Run deterministic 10-rule detector (Python 3.10+ stdlib only, no model call)
python -B simulation/detector.py simulation/frozen-inputs/rosters/M01.json

# 2. Verify whole-repo MANIFEST.json integrity and generated manuscript parity (stdlib only)
python -B run_ed_ii.py verify
python -B simulation/write_report.py simulation/analysis/final/RESULTS.json --check simulation/paper/MANUSCRIPT.md

# 3. Verify all 107 bound numbers (Markdown + PDF) and 11 binding tests (1 clean pass + 10 failure controls; Python 3.11+)
python -m pip install -r requirements-guard.txt -r simulation/requirements-report.txt -c requirements-release-env.lock.txt
python -B tools/report_binding_check.py simulation/paper/REPORT-NUMBER-BINDINGS.json
python -B -m unittest discover -v -s tools -p test_report_binding_check.py
```

The detector checks 14 day/shift units and reports the violated rules. Python's standard library is sufficient for detection, validation, and rescoring. No model service, download, or paid call is needed.

- [Simulation study and commands](simulation/README.md)
- [Written paper (8-page PDF)](simulation/paper/MANUSCRIPT.pdf) · [Markdown source](simulation/paper/MANUSCRIPT.md)
- [Both-model results](simulation/analysis/final/RESULTS.json)
- [Frozen design](simulation/PROTOCOL.json) and [software correction record](simulation/SOFTWARE-AMENDMENT-01.json)
- [Report number bindings (107 claims)](simulation/paper/REPORT-NUMBER-BINDINGS.json) · [Release notes](RELEASE-NOTES.md)

## What this project demonstrates

The simulation engine implements all ten declared constraints: RN headcount, charge coverage, skill coverage, unavailability, rest, consecutive days, period hours, preceptor pairing, multiple-place assignments, and fictional traveler terms. A separately implemented reference matches its exact rule sets on all 336 constructed units. Manual controls, targeted mutations, malformed-input checks, a separate same-family agent review, and saved model observations make the methods inspectable.

This is a study of explicit hypothetical rules. It is not a clinical scheduling product. A high model agreement percentage can conceal missed gaps, so the paper reports sensitivity, balanced accuracy, confusion counts, and a constant no-gap baseline alongside agreement.

## Historical workbench

The earlier workbench demo commands (`run_ed_ii.py demo` / `checks`) and [original protocol](docs/PROTOCOL.md) remain available for reproducing historical demonstrations (`run_ed_ii.py verify` checks the whole-repo `MANIFEST.json` including `simulation/`). Their unimplemented interfaces and earlier numbers belong to that edition. Use `simulation/detector.py` above for the new ten-rule instrument.

The proposed founder-versus-detector human study remains a separate future empirical project. The authorized simulation study uses actual model observations and constructed reference labels; neither is presented as human judgment. AI assistance contributed to implementation, review, analysis, and writing. No clinical validity, safe staffing, human agreement, or measured time savings is claimed.

See [security reporting](SECURITY.md) and the MIT [license](LICENSE).
