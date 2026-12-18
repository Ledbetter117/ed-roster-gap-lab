"""Recompute every number bound in simulation/paper/REPORT-NUMBER-BINDINGS.json from saved files.

Used by tools/report_binding_check.py. This code is separate from simulation/write_report.py, which
generates the manuscript; the checker therefore compares the generated text against an independent
computation. Reads analysis/final/RESULTS.json and the two observation files; no model call, no writes.
"""
import json
from pathlib import Path

RATERS = {'b': 'BoltBF16', 'f': 'FlintUD-Q3KXL'}


def _confusion(c):
    return c['tp'], c['fn'], c['fp'], c['tn']


def values(root):
    sim = Path(root) / 'simulation'
    result = json.loads((sim / 'analysis/final/RESULTS.json').read_text(encoding='utf-8'))
    raters = {r['rater']: r for r in result['raters']}
    v = {'planned_units': result['planned_units'], 'det_ref_exact': result['detector_reference_exact_units']}
    v['det_ref_all'] = v['det_ref_exact'] if v['det_ref_exact'] == v['planned_units'] else None
    units = raters['BoltBF16']['units']
    v['rosters'] = len({u['roster_id'] for u in units})
    v['gaps'] = sum(1 for u in units if u['reference_rules'])
    v['nogaps'] = sum(1 for u in units if not u['reference_rules'])
    for key, name in RATERS.items():
        r = raters[name]
        s = r['summary']
        tp, fn, fp, tn = _confusion(s['complete_case_confusion'])
        v.update({f'{key}.returned': r['returned_unique_planned_requests'], f'{key}.planned': r['planned_requests'],
                  f'{key}.definite': s['status_counts']['definite'], f'{key}.unsure': s['status_counts']['unsure'],
                  f'{key}.missing': s['status_counts']['missing'], f'{key}.invalid': s['status_counts']['invalid'],
                  f'{key}.agree': s['primary_agreement'], f'{key}.exact': s['exact_rule_set_match_planned'],
                  f'{key}.tp': tp, f'{key}.fn': fn, f'{key}.fp': fp, f'{key}.tn': tn,
                  f'{key}.sens': s['complete_case_sensitivity'], f'{key}.bal': s['complete_case_balanced_accuracy'],
                  f'{key}.kappa': s['complete_case_kappa'],
                  f'{key}.ppos': 2 * tp / (2 * tp + fn + fp), f'{key}.pneg': 2 * tn / (2 * tn + fn + fp),
                  f'{key}.target': 'met' if s['illustrative_target_lower_bound_0_80_met'] else 'did not meet'})
        v[f'{key}.ci_lo'], v[f'{key}.ci_hi'] = s['primary_agreement_roster_bootstrap_95ci']
        for i in range(1, 11):
            rule = s['per_rule'][f'H{i}']
            v[f'H{i}.ref'] = rule['reference_positive_units']
            v[f'H{i}.{key}.tp'], v[f'H{i}.{key}.emitted'] = rule['true_positive_units'], rule['emitted_units']
    base = result['descriptive_always_no_gap_baseline']
    m = base['metrics']
    tp, fn, fp, tn = _confusion(m['complete_case_confusion'])
    v.update({'c.agree': m['primary_agreement'], 'c.exact': m['exact_rule_set_match_planned'], 'c.tp': tp, 'c.fn': fn, 'c.fp': fp, 'c.tn': tn,
              'c.sens': m['complete_case_sensitivity'], 'c.bal': m['complete_case_balanced_accuracy'], 'c.kappa': m['complete_case_kappa'],
              'c.ppos': 2 * tp / (2 * tp + fn + fp), 'c.pneg': 2 * tn / (2 * tn + fn + fp)})
    v['c.ci_lo'], v['c.ci_hi'] = base['primary_agreement_roster_bootstrap_95ci']
    flint = raters['FlintUD-Q3KXL']
    v['f.invalid_pos'] = sum(1 for u in flint['units'] if u['status'] == 'invalid' and u['reference_rules'])
    v['f.sens_planned'] = v['f.tp'] / v['gaps']
    whole = [q for q in flint['request_results'] if set(q['unit_status_counts']) == {'invalid'}]
    v['f.malformed_requests'] = len(whole)
    v['f.malformed_units'] = sum(q['unit_status_counts']['invalid'] for q in whole)
    v['f.labelrule'] = sum(1 for u in flint['units'] if u['status'] == 'invalid' and u.get('reason') == 'Invalid label/rule combination')
    if v['f.malformed_units'] + v['f.labelrule'] != v['f.invalid']:
        v['f.malformed_units'] = None
    v['b.equals_baseline'] = 1 if v['b.agree'] == v['c.agree'] else None
    v['b.no_rule_tp'] = 1 if all(v[f'H{i}.b.tp'] == 0 for i in range(1, 11)) else None
    loads = set()
    for key, name in RATERS.items():
        rows = [json.loads(line) for line in (sim / f'observations/{name}.jsonl').read_text(encoding='utf-8').splitlines() if line.strip()]
        meta = [r['metadata'] for r in rows]
        model = meta[0]['model']
        if any(m['model'] != model for m in meta):
            model = {'studio_id': None, 'snapshot': None, 'sha256': None, 'bytes': None}
        loaded = [m['effective_settings'] for m in meta if 'reasoning_budget' in m['effective_settings']]
        first = loaded[0]
        v.update({f'{key}.studio': model['studio_id'], f'{key}.snapshot': model['snapshot'], f'{key}.sha': model['sha256'],
                  f'{key}.bytes': model['bytes'], f'{key}.gguf': first['gguf_variant'], f'{key}.ctx': first['context_length'],
                  f'{key}.kv': first['cache_type_kv'], f'{key}.slots': first['parallel_slots'],
                  f'{key}.n': len(rows), f'{key}.elapsed': sum(m['elapsed_seconds'] for m in meta),
                  f'{key}.completion': sum(m['usage']['completion_tokens'] for m in meta),
                  f'{key}.reasoning': sum(m['usage']['completion_tokens_details']['reasoning_tokens'] for m in meta)})
        drafters = {m['drafter']['spec_drafter_kind'] for m in meta if m.get('drafter')}
        v[f'{key}.drafter'] = drafters.pop() if len(drafters) == 1 else None
        finishes = {}
        for m in meta:
            finishes[m['finish_reason']] = finishes.get(m['finish_reason'], 0) + 1
        v[f'{key}.finish'] = ', '.join(f'{k} {n}' for k, n in sorted(finishes.items()))
        budgets = {s['reasoning_budget'] for s in loaded}
        v[f'{key}.budget'] = budgets.pop() if len(budgets) == 1 else None
        loads.add(len(loaded))
    v['load_records'] = loads.pop() if len(loads) == 1 else None
    return v
