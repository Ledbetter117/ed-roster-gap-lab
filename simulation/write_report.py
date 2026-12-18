"""Generate the simulation manuscript from saved, completed observations and analysis.

Edition simulation-1.1. The manuscript text lives in paper/MANUSCRIPT.template.md. Every value written as a
{{name}} field in that template is computed here from analysis/final/RESULTS.json and the two saved observation
files, not typed by hand. Unknown or unused template fields stop the run. Numbers written directly in the
template, such as the design and validation counts in section 3, are not generated here; the separate
checker tools/report_binding_check.py lists exactly which printed numbers are bound to saved fields.

    python -B simulation/write_report.py simulation/analysis/final/RESULTS.json --out NEW_DIRECTORY
    python -B simulation/write_report.py simulation/analysis/final/RESULTS.json --check simulation/paper/MANUSCRIPT.md

--out writes MANUSCRIPT.md and REPORT-SOURCE.json into a new directory (an existing directory is refused).
--check regenerates the text in memory, writes nothing, and exits 1 if the named file differs.
Standard library only. No model or network call.
"""
from pathlib import Path
import argparse, hashlib, json, re, sys

HERE = Path(__file__).resolve().parent
RATERS = ('BoltBF16', 'FlintUD-Q3KXL')
WORDS = {0: 'zero', 1: 'one', 2: 'two', 3: 'three', 4: 'four', 5: 'five', 6: 'six', 7: 'seven', 8: 'eight', 9: 'nine', 10: 'ten'}


def pct(value):
    return 'NA' if value is None else f'{100 * value:.2f}%'


def pct_short(value):
    """Whole percentages without decimals (prose); otherwise the table format."""
    if value is None:
        return 'NA'
    scaled = round(100 * value, 6)
    return f'{scaled:.0f}%' if scaled == int(scaled) else pct(value)


def number(value):
    return 'NA' if value is None else f'{value:.3f}'


def interval(values):
    return '–'.join(pct(x) for x in values)


def word(n):
    return WORDS[n] if n in WORDS else f'{n:,}'


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def observation_fields(path):
    rows = [json.loads(line) for line in Path(path).read_text(encoding='utf8').splitlines() if line.strip()]
    meta = [r['metadata'] for r in rows]
    models = {json.dumps(m['model'], sort_keys=True) for m in meta}
    if len(models) != 1:
        raise ValueError(f'{path}: more than one model identity')
    model = json.loads(models.pop())
    loaded = [m['effective_settings'] for m in meta if 'reasoning_budget' in m['effective_settings']]
    first = loaded[0] if loaded else {}
    finish = {}
    for m in meta:
        finish[m['finish_reason']] = finish.get(m['finish_reason'], 0) + 1
    budgets = {s['reasoning_budget'] for s in loaded}
    if len(budgets) != 1:
        raise ValueError(f'{path}: recorded reasoning budgets differ: {sorted(budgets)}')
    return {
        'n': len(rows), 'model': model, 'first_load': first, 'load_records': len(loaded), 'budget': budgets.pop(),
        'drafter': {m['drafter']['spec_drafter_kind'] for m in meta if m.get('drafter')},
        'finish': finish,
        'elapsed': sum(m['elapsed_seconds'] for m in meta),
        'completion': sum(m['usage']['completion_tokens'] for m in meta),
        'reasoning': sum(m['usage']['completion_tokens_details']['reasoning_tokens'] for m in meta),
    }


def fields(result, observations):
    if not result['model_study_operationally_complete']:
        raise ValueError('Both planned model batches need a returned answer or failure record')
    raters = {r['rater']: r for r in result['raters']}
    if tuple(raters) != RATERS:
        raise ValueError('unexpected rater set')
    b, f = (raters[name] for name in RATERS)
    units = b['units']
    gaps = sum(bool(u['reference_rules']) for u in units)
    M = {
        'planned_units': result['planned_units'], 'det_ref_exact': result['detector_reference_exact_units'],
        'n_rosters': len({u['roster_id'] for u in units}), 'ref_gaps': gaps, 'ref_nogaps': len(units) - gaps,
    }
    baseline = result['descriptive_always_no_gap_baseline']
    for key, s, ci in (('b', b['summary'], b['summary']['primary_agreement_roster_bootstrap_95ci']),
                       ('f', f['summary'], f['summary']['primary_agreement_roster_bootstrap_95ci']),
                       ('base', baseline['metrics'], baseline['primary_agreement_roster_bootstrap_95ci'])):
        c = s['complete_case_confusion']
        M[f'{key}_agree'] = pct(s['primary_agreement'])
        M[f'{key}_exact'] = pct(s['exact_rule_set_match_planned'])
        M[f'{key}_ci'] = interval(ci)
        M[f'{key}_conf'] = f"{c['tp']}/{c['fn']}/{c['fp']}/{c['tn']}"
        M[f'{key}_sens'] = pct(s['complete_case_sensitivity'])
        M[f'{key}_bal'] = pct(s['complete_case_balanced_accuracy'])
        M[f'{key}_kappa'] = number(s['complete_case_kappa'])
        positive, negative = 2 * c['tp'] + c['fn'] + c['fp'], 2 * c['tn'] + c['fn'] + c['fp']
        M[f'{key}_ppos'] = pct(2 * c['tp'] / positive) if positive else 'NA'
        M[f'{key}_pneg'] = pct(2 * c['tn'] / negative) if negative else 'NA'
    for key, rater in (('b', b), ('f', f)):
        s = rater['summary']; c = s['complete_case_confusion']; status = s['status_counts']
        M[f'{key}_requests'] = f"{rater['returned_unique_planned_requests']}/{rater['planned_requests']}"
        M[f'{key}_definite'] = status['definite']
        M[f'{key}_usm'] = f"{status['unsure']}/{status['missing']}/{status['invalid']}"
        M[f'{key}_tp'] = c['tp']
    M['b_fn'] = b['summary']['complete_case_confusion']['fn']
    M['f_fp'] = f['summary']['complete_case_confusion']['fp']
    M['b_fp_phrase'] = f"{b['summary']['complete_case_confusion']['fp']} false positive" + ('' if b['summary']['complete_case_confusion']['fp'] == 1 else 's')
    M['f_invalid'] = f['summary']['status_counts']['invalid']
    M['f_sens_short'] = pct_short(f['summary']['complete_case_sensitivity'])
    M['f_invalid_pos'] = sum(u['status'] == 'invalid' and bool(u['reference_rules']) for u in f['units'])
    M['f_sens_planned'] = pct(f['summary']['complete_case_confusion']['tp'] / gaps)
    malformed = [r for r in f['request_results'] if r['unit_status_counts'] == {'invalid': 14}]
    labelrule = sum(u['status'] == 'invalid' and u.get('reason') == 'Invalid label/rule combination' for u in f['units'])
    if sum(sum(r['unit_status_counts'].values()) for r in malformed) + labelrule != M['f_invalid']:
        raise ValueError('invalid-unit accounting does not reconcile')
    M['f_malformed_requests_word'] = word(len(malformed))
    M['f_malformed_requests_word_cap'] = word(len(malformed)).capitalize()
    M['f_malformed_units'] = sum(sum(r['unit_status_counts'].values()) for r in malformed)
    M['f_labelrule_word'] = word(labelrule)
    M['n_requests'] = b['planned_requests']
    for i in range(1, 11):
        rb, rf = b['summary']['per_rule'][f'H{i}'], f['summary']['per_rule'][f'H{i}']
        M[f'h{i}_ref'] = rb['reference_positive_units']
        M[f'h{i}_b'] = f"{rb['true_positive_units']}/{rb['emitted_units']}"
        M[f'h{i}_f'] = f"{rf['true_positive_units']}/{rf['emitted_units']}"
    M['target_phrase'] = ', '.join(r['rater'] + (' met' if r['summary']['illustrative_target_lower_bound_0_80_met'] else ' did not meet')
                                   + ' the illustrative threshold' for r in (b, f))
    loads = set()
    for key, name in (('b', RATERS[0]), ('f', RATERS[1])):
        o = observation_fields(Path(observations) / f'{name}.jsonl')
        s = o['first_load']
        M[f'{key}_studio'] = o['model']['studio_id']
        M[f'{key}_snapshot'] = o['model']['snapshot']
        M[f'{key}_sha'] = o['model']['sha256']
        M[f'{key}_bytes'] = f"{o['model']['bytes']:,}"
        M[f'{key}_gguf'] = s['gguf_variant']
        M[f'{key}_load'] = f"{s['context_length']:,}; {s['cache_type_kv']}; {s['parallel_slots']}"
        M[f'{key}_drafter'] = ', '.join(sorted(o['drafter']))
        M[f'{key}_finish'] = f"{o['n']}; " + ', '.join(f'{k} {v}' for k, v in sorted(o['finish'].items()))
        M[f'{key}_elapsed'] = f"{o['elapsed']:.1f}"
        M[f'{key}_completion'] = f"{o['completion']:,}"
        M[f'{key}_reasoning'] = o['reasoning']
        M[f'{key}_budget'] = f"{o['budget']:,}"
        loads.add(o['load_records'])
        if o['n'] != M['n_requests']:
            raise ValueError(f'{name}: observation count differs from planned requests')
    if len(loads) != 1:
        raise ValueError('load-metadata record counts differ between models')
    M['load_records'] = loads.pop()
    return {k: str(v) for k, v in M.items()}


def render(template_text, values):
    used = set(re.findall(r'\{\{([a-z0-9_]+)\}\}', template_text))
    unknown, unused = used - set(values), set(values) - used
    if unknown or unused:
        raise ValueError(f'template fields unknown={sorted(unknown)} unused={sorted(unused)}')
    text = re.sub(r'\{\{([a-z0-9_]+)\}\}', lambda m: values[m[1]], template_text)
    if '{{' in text or '}}' in text:
        raise ValueError('unreplaced template marker')
    return text


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('results', type=Path)
    ap.add_argument('--out', type=Path)
    ap.add_argument('--check', type=Path, help='compare with an existing manuscript; write nothing')
    ap.add_argument('--observations', type=Path, default=HERE / 'observations')
    ap.add_argument('--template', type=Path, default=HERE / 'paper' / 'MANUSCRIPT.template.md')
    args = ap.parse_args()
    if bool(args.out) == bool(args.check):
        ap.error('give exactly one of --out or --check')
    result = json.loads(args.results.read_text(encoding='utf8'))
    text = render(args.template.read_text(encoding='utf8'), fields(result, args.observations))
    if args.check:
        same = args.check.read_text(encoding='utf8') == text
        print(('PASS: ' if same else 'FAIL: ') + f'{args.check} {"matches" if same else "differs from"} the regenerated manuscript')
        return 0 if same else 1
    args.out.mkdir(parents=True, exist_ok=False)
    (args.out / 'MANUSCRIPT.md').write_text(text, encoding='utf8', newline='\n')
    source = {
        'edition': 'simulation-1.1',
        'results_sha256': sha(args.results),
        'observations_sha256': {name: sha(args.observations / f'{name}.jsonl') for name in RATERS},
        'template_sha256': sha(args.template),
        'generator_sha256': sha(__file__),
        'manuscript_sha256': sha(args.out / 'MANUSCRIPT.md'),
    }
    (args.out / 'REPORT-SOURCE.json').write_text(json.dumps(source, indent=2) + '\n', encoding='utf8', newline='\n')
    print(str(args.out / 'MANUSCRIPT.md'))
    return 0


if __name__ == '__main__':
    sys.exit(main())
