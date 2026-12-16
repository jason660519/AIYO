import csv
import hashlib
import io
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

SRC = Path(__file__).resolve().parents[1] / 'src' / 'aiyo_au_nsw_feasibility_report'

from aiyo_au_nsw_feasibility_report.reports.domain import (CSV_NAME, JSON_NAME, PDF_NAME, ReportError, assemble,
                                make_report_id, recommendation, validate)
from aiyo_all_countries_shared.pdf import LINES_PER_PAGE, render_pdf
from aiyo_au_nsw_feasibility_report.screening.__main__ import decide
from aiyo_au_nsw_feasibility_report.screening.synthetic import SOURCES


class ReportTests(unittest.TestCase):
    def result(self, query):
        return decide(query, 'Housing')

    def bundle(self, query, address='Test Site'):
        result = self.result(query)
        return assemble(result, address, SOURCES), result

    def test_three_deliverables_share_identity(self):
        bundle, result = self.bundle('5 Clean Lane')
        self.assertEqual(set(bundle.files), {PDF_NAME, JSON_NAME, CSV_NAME})
        self.assertEqual(bundle.report_id, make_report_id(result['jurisdiction'],
                                                          result['parcel_ids']))
        self.assertTrue(bundle.report_id.startswith('RPT-'))
        address_match = json.loads(bundle.files[JSON_NAME])
        self.assertEqual(address_match['report_id'], bundle.report_id)
        self.assertEqual(address_match['revision'], bundle.revision)
        self.assertEqual(address_match['parcels'], sorted(result['parcel_ids']))
        rows = list(csv.DictReader(io.StringIO(bundle.files[CSV_NAME].decode())))
        self.assertTrue(rows)
        self.assertTrue(all(row['report_id'] == bundle.report_id for row in rows))
        self.assertTrue(all(row['revision'] == bundle.revision for row in rows))

    def test_pdf_is_valid_and_deterministic(self):
        result = self.result('5 Clean Lane')
        first = assemble(result, 'Test Site', SOURCES)
        second = assemble(result, 'Test Site', SOURCES)
        self.assertEqual(first.files[PDF_NAME], second.files[PDF_NAME])
        pdf = first.files[PDF_NAME]
        self.assertTrue(pdf.startswith(b'%PDF-1.4'))
        self.assertTrue(pdf.rstrip().endswith(b'%%EOF'))
        self.assertIn(b'/Type /Catalog', pdf)
        self.assertIn(first.report_id.encode(), pdf)

    def test_long_report_paginates(self):
        pdf = render_pdf([f'line {i}' for i in range(LINES_PER_PAGE + 5)])
        self.assertIn(b'/Count 2', pdf)

    def test_validate_passes_and_catches_tampering(self):
        bundle, result = self.bundle('5 Clean Lane')
        validate(bundle, result)  # no raise

        def mutate(name, transform):
            files = dict(bundle.files)
            files[name] = transform(files[name])
            return type(bundle)(bundle.report_id, bundle.revision, files)

        with self.assertRaises(ReportError):
            validate(mutate(JSON_NAME, lambda b: b.replace(bundle.report_id.encode(), b'RPT-x')),
                     result)
        with self.assertRaises(ReportError):
            validate(mutate(CSV_NAME, lambda b: b.replace(bundle.revision.encode(), b'0' * 64)),
                     result)
        with self.assertRaises(ReportError):
            broken = result | {'summary': {**result['summary'], 'worth_investigating': 9}}
            validate(bundle, broken)

    def test_validate_rejects_empty_sources(self):
        bundle, result = self.bundle('5 Clean Lane')
        header = bundle.files[CSV_NAME].decode().splitlines()[0] + '\n'
        files = dict(bundle.files)
        files[CSV_NAME] = header.encode()
        empty = type(bundle)(bundle.report_id, bundle.revision, files)
        with self.assertRaises(ReportError):
            validate(empty, result)

    def test_headlines_match_outcome(self):
        held, result = self.bundle('1 Demo Lane')  # conflict + failing critical source
        self.assertIn('Conditional', recommendation(result))  # delivery blocked wins
        validate(held, result)
        zero, zero_result = self.bundle('6 Excluded Lane')
        self.assertIn('Stop', recommendation(zero_result))
        validate(zero, zero_result)
        clean, clean_result = self.bundle('5 Clean Lane')
        self.assertIn('Proceed', recommendation(clean_result))
        validate(clean, clean_result)

    def test_assemble_rejects_incomplete_screening(self):
        with self.assertRaises(ReportError):
            assemble({'status': 'unsupported_jurisdiction'}, 'Nowhere', SOURCES)

    def test_citations_are_covered_by_sources_csv(self):
        bundle, result = self.bundle('1 Demo Lane')
        rows = {r['source_id'] for r in csv.DictReader(
            io.StringIO(bundle.files[CSV_NAME].decode()))}
        cited = {s for c in result['controls'] for s in c['sources']}
        self.assertEqual(cited, rows)

    def cli(self, data, *args):
        return subprocess.run([sys.executable, '-B', '-m', 'aiyo_au_nsw_feasibility_report.reports', *args], cwd=SRC,
                              input=data, text=True, capture_output=True)

    def test_cli_round_trip(self):
        screened = json.dumps(self.result('5 Clean Lane'))
        with tempfile.TemporaryDirectory() as out:
            run = self.cli(screened, '--out', out, '--address', '5 Clean Lane')
            self.assertEqual(run.returncode, 0, run.stderr)
            manifest = json.loads(run.stdout)
            self.assertEqual({f['name'] for f in manifest['files']},
                             {PDF_NAME, JSON_NAME, CSV_NAME})
            for entry in manifest['files']:
                written = Path(out, entry['name']).read_bytes()
                self.assertEqual(len(written), entry['bytes'])
                self.assertEqual(hashlib.sha256(written).hexdigest(), entry['sha256'])
            self.assertTrue(Path(out, PDF_NAME).read_bytes().startswith(b'%PDF-1.4'))
        bad = self.cli(json.dumps({'status': 'address_required'}))
        self.assertEqual(bad.returncode, 2)
        self.assertEqual(bad.stdout, '')


if __name__ == '__main__':
    unittest.main()
