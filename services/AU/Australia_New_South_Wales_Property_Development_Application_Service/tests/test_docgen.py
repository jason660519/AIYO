from copy import deepcopy
from dataclasses import replace
import json
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest

from aiyo_au_nsw_shared.functions.synthetic_casepack import SYNTHETIC_CASEPACK_V2
from test_docset import SYNTHETIC_BASELINE
from aiyo_au_nsw_development_application.baseline.domain import baseline_from_dict
from aiyo_au_nsw_development_application.cli.__main__ import Schedule, read_asset
from aiyo_au_nsw_development_application.docgen import build
from aiyo_au_nsw_development_application.docset.pathway import GateStatus, cost_regime, determine_pathway
from aiyo_au_nsw_development_application.docset.review import prepare
from aiyo_au_nsw_shared.functions.casepack import CasePackError, Proposal, casepack_from_dict


class Costs(unittest.TestCase):
    def setUp(self):
        self.p = Proposal(category='general', submitted_on='2024-03-04',
                          civ_aud=10_000_000, edc_aud=45_000_000,
                          civ_qs_ref='old-report', edc_qs_ref='new-report', edc_excludes_gst=True)

    def test_boundary_and_no_fallback(self):
        self.assertEqual(determine_pathway(self.p).pathway, 'rsd')
        old = replace(self.p, submitted_on='2024-03-03')
        self.assertEqual(determine_pathway(old).pathway, 'local_da')
        for p in (replace(old, civ_aud=None), replace(self.p, edc_aud=None),
                  replace(self.p, edc_excludes_gst=False), replace(self.p, edc_qs_ref=None)):
            self.assertEqual(determine_pathway(p).gate_status, GateStatus.BLOCKED)

    def test_savings_modification(self):
        mod = replace(self.p, is_modification=True, original_submitted_on='2023-12-20')
        self.assertEqual(cost_regime(mod), 'CIV')
        self.assertEqual(determine_pathway(mod).pathway, 'local_da')
        self.assertIsNone(cost_regime(replace(mod, original_submitted_on=None)))
        with self.assertRaises(CasePackError):
            replace(mod, original_submitted_on='2024-03-05')

    def test_year_only(self):
        for y, expected in ((2023, 'CIV'), (2024, None), (2025, 'EDC'), (None, None)):
            p = replace(self.p, submission_year=y, submitted_on=None)
            self.assertEqual(cost_regime(p), expected)

    def test_mixed_use(self):
        p = replace(self.p, category='residential_infill_affordable',
                    region='greater_sydney', edc_aud=210_000_000, permissible=True,
                    infill_applicable=True, non_residential_edc_aud=100_000_000)
        self.assertEqual(determine_pathway(p).pathway, 'tbc')
        self.assertEqual(determine_pathway(replace(p, residential_edc_aud=75_000_001)).pathway, 'tbc')
        p = replace(p, residential_edc_qs_ref='synthetic-split')
        self.assertEqual(determine_pathway(replace(p, residential_edc_aud=75_000_000)).pathway, 'rsd')
        above = replace(p, residential_edc_aud=75_000_001)
        self.assertEqual(determine_pathway(above).pathway, 'ssd')
        self.assertEqual(determine_pathway(replace(above, permissible=None)).pathway, 'tbc')
        self.assertEqual(determine_pathway(replace(above, infill_applicable=None)).pathway, 'tbc')
        with self.assertRaises(CasePackError):
            replace(p, residential_edc_aud=110_000_001)

    def test_invalid_inputs(self):
        for changes in [dict(submitted_on='2024-02-30'), dict(edc_aud=float('nan')),
                        dict(residential_civ_aud=-1), dict(non_residential_edc_aud=True),
                        dict(edc_excludes_gst='yes'), dict(submission_year=2025)]:
            with self.assertRaises(CasePackError):
                replace(self.p, **changes)

    def test_round_trip(self):
        data = deepcopy(SYNTHETIC_CASEPACK_V2)
        data['proposal'] = self.p.as_dict()
        self.assertEqual(casepack_from_dict(data).proposal, self.p)


class Delivery(unittest.TestCase):
    def setUp(self):
        data = deepcopy(SYNTHETIC_BASELINE)
        for name in ('Consent', 'Verification'):
            data['requirements'].append(dict(data['requirements'][2], id=name, doc_category='form',
                                             doc_title_en=name))
        self.pack = casepack_from_dict(SYNTHETIC_CASEPACK_V2)
        self.base = baseline_from_dict(data)
        self.doc, _ = prepare(self.pack, self.base, triggers=['flood'], as_of_year=2026)
        self.assets = []
        self.forms = dict(applicant='Sample', proposal='Test')
        self.sheets = {}
        self.tmp = TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        root = Path(self.tmp.name)
        for e in self.doc.entries:
            if e.status.value == 'WAIVED':
                continue
            name = e.id + '.pdf'
            (root / name).write_bytes(b'%PDF-1.4\nsynthetic test double')
            a = read_asset(root, dict(file=name, kind=e.category.value, id=e.id))
            self.assets.append(replace(a, reviewed_hash=a.sha256))
            if a.kind == 'drawing':
                self.sheets[e.id] = [dict(number='A01', discipline='landscape', frame='A1',
                                          scale_denominator=200, true_north=True, scale_bar=True)]
            if a.kind == 'form':
                key = 'owner_consent_ref' if e.title_en == 'Consent' else 'design_verification_ref'
                self.forms[key] = a.id

    def render(self, signoff=None):
        return build(self.pack, self.base, self.assets, Schedule(self.sheets), self.forms,
                     triggers=['flood'], signoff=signoff)

    def test_review_bound_to_register(self):
        package = self.render()
        self.assertEqual(package['gates']['G9'], 'blocked')
        signoff = dict(revision=package['package_revision'], review_ref='test-guidelines-review',
                       resolved=[g.id for g in self.doc.gaps] + [r.ref for r in self.doc.compliance_rows])
        self.assertTrue(self.render(signoff)['exportable'])
        self.forms['applicant'] = 'Different'
        self.assertFalse(self.render(signoff)['exportable'])

    def test_unreviewed_or_missing(self):
        self.assets[0] = replace(self.assets[0], sha256='')
        self.assertEqual(self.render()['gates']['G8'], 'blocked')
        self.forms['owner_consent_ref'] = ' '
        self.assertEqual(self.render()['gates']['G7'], 'blocked')

    def test_drawing_limits(self):
        sheet = next(iter(self.sheets.values()))[0]
        for discipline, scale, ok in [('landscape', 250, False), ('landscape', 100, True),
                                      ('escp', 501, False), ('escp', 500, True)]:
            sheet.update(discipline=discipline, scale_denominator=scale)
            self.assertEqual(self.render()['gates']['G5'] == 'pass', ok)
        sheet.update(true_north=None)
        self.assertEqual(self.render()['gates']['G6'], 'not_run')

    def test_duplicate(self):
        self.assets.append(self.assets[0])
        self.assertEqual(self.render()['gates']['G6'], 'blocked')

    def test_path_escape(self):
        with self.assertRaises(ValueError):
            read_asset(Path(self.tmp.name), dict(file='../private.pdf'))

    def test_cli_stops_on_missing_evidence(self):
        root = Path(self.tmp.name)
        for name, data in [('case', SYNTHETIC_CASEPACK_V2), ('baseline', self.base.as_dict()),
                           ('spec', dict(baseline_revision=self.base.revision, assets=[]))]:
            (root / name).write_text(json.dumps(data))
        for action in ('gap', 'build', 'export'):
            process = subprocess.run([sys.executable, '-B', '-m', 'aiyo_au_nsw_development_application.cli', action,
                                      *[root / n for n in ('case', 'baseline', 'spec', '.', action)]],
                                     cwd=Path(__file__).resolve().parents[1] / 'src', capture_output=True)
            self.assertEqual(process.returncode, 2 if action == 'export' else 0, process.stderr)
            self.assertEqual((root / action / 'cover.html').exists(), action != 'export')
            if action == 'build':
                for filename in ('cover.html', 'drawings.csv', 'register.csv', 'reports.csv'):
                    text = (root / action / filename).read_text(encoding='utf-8')
                    self.assertFalse(any('\u4e00' <= ch <= '\u9fff' for ch in text), filename)
                self.assertIn('INTERNAL REVIEW ONLY', (root / action / 'cover.html').read_text(encoding='utf-8'))
