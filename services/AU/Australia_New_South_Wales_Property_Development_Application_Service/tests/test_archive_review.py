from copy import deepcopy
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from aiyo_au_nsw_shared.functions.synthetic_casepack import SYNTHETIC_CASEPACK_V2
from test_docset import SYNTHETIC_BASELINE
from aiyo_au_nsw_development_application.baseline.archive import LockedBaseline, inventory
from aiyo_au_nsw_development_application.baseline.domain import BaselineError, baseline_from_dict
from aiyo_au_nsw_development_application.docset.review import DocSetError, archive_comparison, review
from aiyo_au_nsw_shared.functions.casepack import casepack_from_dict


class ArchiveTests(unittest.TestCase):
    def test_read_only_and_bilingual(self):
        with TemporaryDirectory() as tmp:
            root = Path(tmp)
            folder = root / 'sample' / '_DA_Audit'
            folder.mkdir(parents=True)
            audit = folder / 'sample.md'
            text = """### 4.1 Present
- Main document
#### 4.2 Missing
| Subject | Reason |
| --- | --- |
| A | Missing |
| A | Other |
### 4.3 Needs Revision
1. Review
## Part 2
### 4.1 Present
- Duplicate
"""
            audit.write_text(text)
            (folder.parent / 'test.PDF').touch()
            case, = inventory(root)
            self.assertEqual(case['files'], ['test.PDF'])
            self.assertEqual([r['line'] for r in case['requirements']], [2, 6, 7, 9])
            self.assertEqual(audit.read_text(), text)
            audit.write_text('### 4.1 Present\n- Partial')
            with self.assertRaises(BaselineError):
                inventory(root)

    def test_locked_source(self):
        with TemporaryDirectory() as tmp:
            file = Path(tmp) / 'test.json'
            b = baseline_from_dict(SYNTHETIC_BASELINE)
            file.write_text(json.dumps(b.as_dict()))
            source = LockedBaseline(file, b.revision)
            self.assertEqual(source.load(b.jurisdiction, b.as_of), b)
            with self.assertRaises(BaselineError):
                source.load('OTHER', b.as_of)
            file.write_text(json.dumps(dict(b.as_dict(), lodgement_year=2019)))
            with self.assertRaises(BaselineError):
                source.load(b.jurisdiction, b.as_of)


class ReviewTests(unittest.TestCase):
    def setUp(self):
        self.data = deepcopy(SYNTHETIC_CASEPACK_V2)
        self.baseline = baseline_from_dict(SYNTHETIC_BASELINE)

    def run_review(self, **kwargs):
        return review(casepack_from_dict(self.data), self.baseline, as_of_year=2026, **kwargs)

    def test_see_with_trigger_and_gap(self):
        result = self.run_review(triggers=['flood'])
        self.assertEqual(len(result['sections']), 7)
        self.assertIn('REQ-FLOOD-RPT', result['unresolved'])
        self.assertNotIn('REQ-FLOOD-RPT', self.run_review()['unresolved'])
        self.assertEqual(result['coverage']['INST-LEP'], dict(expected=2, populated=2, unresolved=0))

    def test_eis(self):
        self.data.update(pathway='ssd')
        self.data['proposal']['ministerial_ssd'] = True
        result = self.run_review()
        self.assertEqual(result['sections'][0]['title'], 'Signed declaration')
        self.assertEqual(result['coverage']['INST-SEARS']['populated'], 1)

    def test_no_release_for_archived_route_or_total_edc(self):
        self.data.update(pathway='ssd')
        self.data['proposal'].update(submitted_on="2026-01-01", civ_aud=None, edc_aud=120000000,
                                     category='residential_infill_affordable', affordable_ratio=0.2)
        result = self.run_review()
        self.assertEqual(result['docset']['g1_gate'], 'blocked')
        self.assertIn('residential-component', result['docset']['pathway_decision']['basis'])
        self.assertFalse(result['sections'])
        replay = archive_comparison(self.baseline, 'ssd', 'synthetic filing')
        self.assertNotIn('docset', replay)
        self.assertFalse(replay['release_ready'])
        self.assertTrue(all(r['assessment'] == 'TBC' for r in replay['rows']))
        with self.assertRaises(DocSetError):
            archive_comparison(self.baseline, 'ssd', ' ')

    def test_wrong_date(self):
        self.data.update(as_of='2024-01-01')
        with self.assertRaises(DocSetError):
            self.run_review()

    def test_same_clause_two_different_requirements(self):
        data = deepcopy(SYNTHETIC_BASELINE)
        original = data['requirements'][2]
        data['requirements'].append(dict(original, id='SECOND', text='Separate review'))
        self.baseline = baseline_from_dict(data)
        result = self.run_review()
        rows = [r for r in result['docset']['compliance_rows'] if r['clause'] == original['clause']]
        self.assertEqual([r['ref'] for r in rows], [original['id'], 'SECOND'])
        self.assertEqual(result['coverage']['INST-DCP']['unresolved'], 2)

    def test_contradictory_filing_has_no_sections(self):
        self.data['pathway'] = 'ssd'
        result = self.run_review()
        self.assertEqual(result['docset']['g1_gate'], 'fail')
        self.assertEqual(result['sections'], [])
        self.assertIsNone(result['coverage'])

    def test_current_and_historical_panel_are_separate(self):
        self.data['proposal']['civ_aud'] = 40000000
        self.data['pathway'] = 'rsd'
        self.baseline = baseline_from_dict(dict(SYNTHETIC_BASELINE, lodgement_year=2022))
        current = self.run_review()['docset']
        self.assertTrue(current['dual_track'])
        self.assertIn('LPP', current['determiner'])
        self.data['as_of'] = '2022-01-01'
        self.baseline = baseline_from_dict(dict(SYNTHETIC_BASELINE, as_of=self.data['as_of']))
        old = review(casepack_from_dict(self.data), self.baseline, as_of_year=2022)
        self.assertIn('SWCPP', old['docset']['determiner'])
