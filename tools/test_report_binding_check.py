"""Deliberate-failure controls for tools/report_binding_check.py on the ED(ii) simulation manuscript.

Each control changes one thing and must fail for exactly the intended reason (claim ID plus reason code).
    python -B -m unittest discover -s tools -p test_report_binding_check.py
Needs pypdf. The rendered-PDF control also needs reportlab and Pillow (simulation/requirements-report.txt);
without them that one control is reported as skipped, never as passed.
"""
import contextlib
import importlib.util
import io
import json
import shutil
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
_spec = importlib.util.spec_from_file_location('report_binding_check', ROOT / 'tools/report_binding_check.py')
rbc = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(rbc)
BINDINGS = ROOT / 'simulation/paper/REPORT-NUMBER-BINDINGS.json'
MD = ROOT / 'simulation/paper/MANUSCRIPT.md'
T5_BOLT = '| BoltBF16 | 4.17% | 92.63% |'
T5_FLINT = '| FlintUD-Q3KXL | 22.61% | 11.34% |'


def reasons(result):
    return {(f['claim'], f['reason']) for f in result['failures']}


def mutate(old, new):
    text = MD.read_text(encoding='utf-8')
    if text.count(old) != 1:
        raise AssertionError(f'control target not unique: {old!r}')
    return text.replace(old, new)


class BindingControls(unittest.TestCase):
    def test_clean_manuscript_passes(self):
        result = rbc.run(BINDINGS)
        self.assertTrue(result['pass'], result['failures'])
        self.assertEqual(result['claims'], 107)

    def test_new_table5_cell_corruption(self):
        md = mutate(T5_BOLT, '| BoltBF16 | 99.99% | 92.63% |')
        self.assertEqual(reasons(rbc.run(BINDINGS, md_text=md)), {('T5.b.ppos', 'MD_CELL_MISMATCH:x')})

    def test_table5_row_label_swap(self):
        md = mutate(T5_BOLT + '\n' + T5_FLINT, '| FlintUD-Q3KXL | 4.17% | 92.63% |\n| BoltBF16 | 22.61% | 11.34% |')
        want = {(f'T5.{k}.{m}', 'MD_CELL_MISMATCH:x') for k in 'bf' for m in ('ppos', 'pneg')}
        self.assertEqual(reasons(rbc.run(BINDINGS, md_text=md)), want)

    def test_table5_header_swap(self):
        md = mutate('| Candidate | Positive agreement | Negative agreement |', '| Candidate | Negative agreement | Positive agreement |')
        self.assertEqual(reasons(rbc.run(BINDINGS, md_text=md)), {('T5.header1', 'MD_HEADER_MISMATCH'), ('T5.header2', 'MD_HEADER_MISMATCH')})

    def test_denominator_swap(self):
        md = mutate('| H6 | 12 | 0/0 | 6/181 |', '| H6 | 12 | 0/0 | 6/167 |')
        self.assertEqual(reasons(rbc.run(BINDINGS, md_text=md)), {('T4.H6.f', 'MD_CELL_MISMATCH:e')})

    def test_positive_agreement_mislabelled_as_sensitivity(self):
        md = mutate('while positive agreement is 4.17%', 'while positive agreement is 2.17%')
        self.assertEqual(reasons(rbc.run(BINDINGS, md_text=md)), {('Q21', 'MD_PROSE_MISMATCH:bp')})

    def test_prose_label_swap(self):
        md = mutate('86.31% for Bolt and 13.69% for Flint', '86.31% for Flint and 13.69% for Bolt')
        self.assertEqual(reasons(rbc.run(BINDINGS, md_text=md)), {('Q04', 'MD_PROSE_MISSING')})

    def test_pdf_only_discrepancy_in_extracted_text(self):
        def hook(frags):
            hit = [f for f in frags if f['text'].strip() == '4.17%']
            self.assertEqual(len(hit), 1)
            hit[0]['text'] = '4.71%'
            return frags
        self.assertEqual(reasons(rbc.run(BINDINGS, fragment_hook=hook)), {('T5.b.ppos', 'PDF_CELL_MISMATCH:x')})

    def test_pdf_only_discrepancy_in_rendered_pdf(self):
        try:
            import reportlab  # noqa: F401
        except ImportError:
            self.skipTest('reportlab not installed: rendered-PDF control not run (not a pass)')
        _r = importlib.util.spec_from_file_location('render_pdf', ROOT / 'simulation/tools/render_pdf.py')
        render = importlib.util.module_from_spec(_r)
        _r.loader.exec_module(render)
        with tempfile.TemporaryDirectory() as tmp:
            bad = Path(tmp) / 'paper' / 'bad.md'
            bad.parent.mkdir()
            bad.write_text(mutate(T5_BOLT, '| BoltBF16 | 4.71% | 92.63% |'), encoding='utf-8')
            render.build(bad, bad.with_suffix('.pdf'))
            result = rbc.run(BINDINGS, pdf_override=bad.with_suffix('.pdf'))
        self.assertEqual(reasons(result), {('T5.b.ppos', 'PDF_CELL_MISMATCH:x')})

    def test_source_drift(self):
        with tempfile.TemporaryDirectory() as tmp:
            tmp = Path(tmp)
            for rel in ('simulation/paper/MANUSCRIPT.md', 'simulation/paper/MANUSCRIPT.pdf', 'simulation/paper/REPORT-NUMBER-BINDINGS.json',
                        'simulation/report_number_sources.py', 'simulation/observations/BoltBF16.jsonl',
                        'simulation/observations/FlintUD-Q3KXL.jsonl', 'simulation/analysis/final/RESULTS.json'):
                (tmp / rel).parent.mkdir(parents=True, exist_ok=True)
                shutil.copy2(ROOT / rel, tmp / rel)
            path = tmp / 'simulation/analysis/final/RESULTS.json'
            result = json.loads(path.read_text(encoding='utf-8'))
            flint = next(r for r in result['raters'] if r['rater'] == 'FlintUD-Q3KXL')
            flint['summary']['per_rule']['H6']['emitted_units'] += 1
            path.write_text(json.dumps(result), encoding='utf-8')
            drift = rbc.run(tmp / 'simulation/paper/REPORT-NUMBER-BINDINGS.json')
        self.assertEqual(reasons(drift), {('T4.H6.f', 'MD_CELL_MISMATCH:e'), ('T4.H6.f', 'PDF_CELL_MISMATCH:e')})

    def test_missing_pdf_fails_closed(self):
        with contextlib.redirect_stdout(io.StringIO()):
            code = rbc.main([str(BINDINGS), '--pdf', str(ROOT / 'simulation/paper/does-not-exist.pdf')])
        self.assertEqual(code, 2)


if __name__ == '__main__':
    unittest.main()
