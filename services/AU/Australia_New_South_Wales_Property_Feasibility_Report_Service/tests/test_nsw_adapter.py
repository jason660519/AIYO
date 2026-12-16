import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

SRC = Path(__file__).resolve().parents[1] / 'src' / 'aiyo_au_nsw_feasibility_report'

from aiyo_au_nsw_feasibility_report.workflows.casepack_screen import screen_pack
from aiyo_au_nsw_shared.functions.adapter import NswAtlas
from aiyo_au_nsw_shared.functions.casepack import (
    CasePackError,
    VERSION,
    VERSION_V2,
    casepack_from_dict,
    load_casepack,
)
from aiyo_au_nsw_feasibility_report.screening.__main__ import validator
from aiyo_all_countries_shared.evidence.domain import OptionStatus

# A fully synthetic fixture pack. It reproduces no real council document and no
# private case, in line with the service instructions.
PACK = {
    'version': 'nsw-casepack.v1',
    'jurisdiction': {'code': 'TEST-NSW-A', 'supported': True, 'reason': 'Fixture council'},
    'as_of': '2026-12-15',
    'address': {'canonical': '1 Example Street, Sampletown NSW 2000',
                'source': 'fixture-v1', 'parcels': ['1//DP700001']},
    'provenance': {'data_source': 'Synthetic fixture pack', 'verification': 'not_verified',
                   'release_ready': False, 'note': 'Fixture only; not a real parcel.'},
    'sources': [
        {'source_id': 'PRE-ZONE', 'title': 'Fixture zoning map', 'clause': 'Cl 2.2',
         'effective_date': '2025-01-01', 'retrieved_at': '2026-12-15',
         'url': 'https://example.test/zone'},
        {'source_id': 'PRE-HOB', 'title': 'Fixture height layer', 'clause': 'Cl 4.3',
         'effective_date': '2025-01-01', 'retrieved_at': '2026-12-15',
         'url': 'https://example.test/hob'},
        {'source_id': 'PRE-FLOOD', 'title': 'Fixture flood layer', 'clause': 'FP',
         'effective_date': '2024-01-01', 'retrieved_at': '2026-12-15',
         'url': 'https://example.test/flood'},
        {'source_id': 'PRE-SEPP', 'title': 'Fixture SEPP chapter', 'clause': 'Ch 3',
         'effective_date': '2025-06-01', 'retrieved_at': '2026-12-15',
         'url': 'https://example.test/sepp'},
    ],
    'controls': [
        {'name': 'zoning', 'critical': True, 'findings': [
            {'source_id': 'PRE-ZONE', 'status': 'confirmed', 'value': 'R2 Low Density Residential'}]},
        {'name': 'height', 'critical': True, 'findings': [
            {'source_id': 'PRE-HOB', 'status': 'confirmed', 'value': '9.0 m'}]},
        {'name': 'flood', 'critical': True, 'findings': [
            {'source_id': 'PRE-FLOOD', 'status': 'confirmed_absent'}]},
        {'name': 'secondary_standard', 'critical': False, 'findings': [
            {'source_id': 'PRE-SEPP', 'status': 'unknown', 'detail': 'Clause not yet extracted'}]},
    ],
    'options': [
        {'name': 'Secondary dwelling (granny flat)',
         'requires': ['zoning', 'height', 'secondary_standard'], 'basis': 'Fixture basis'},
        {'name': 'Dual occupancy', 'requires': ['zoning', 'height'], 'basis': 'Fixture basis'},
    ],
}


class NswCasePackTests(unittest.TestCase):
    def option(self, result, name):
        return next(o for o in result['options'] if o['name'] == name)

    def test_loader_and_ports(self):
        pack = casepack_from_dict(PACK)
        atlas = NswAtlas([pack])
        self.assertEqual(atlas.resolve('1 Example Street, Sampletown NSW 2000').canonical,
                         '1 Example Street, Sampletown NSW 2000')
        self.assertEqual(atlas.resolve('1//DP700001').parcels[0].parcel_id, '1//DP700001')
        self.assertIsNone(atlas.resolve('Nothing Here'))
        self.assertTrue(atlas.known('TEST-NSW-A'))
        self.assertFalse(atlas.known('NOWHERE'))
        self.assertTrue(atlas.controls('TEST-NSW-A'))
        self.assertTrue(atlas.options('TEST-NSW-A', 'Launch proposal'))
        self.assertEqual(atlas.as_of('TEST-NSW-A'), '2026-12-15')
        self.assertEqual(atlas.provenance('TEST-NSW-A')['verification'], 'not_verified')

    def test_duplicate_jurisdiction_is_rejected(self):
        pack = casepack_from_dict(PACK)
        with self.assertRaises(CasePackError):
            NswAtlas([pack, pack])

    def test_pipeline_marks_real_data_and_keeps_unavailable_as_unknown(self):
        pack = casepack_from_dict(PACK)
        result = screen_pack(NswAtlas([pack]), pack, 'Launch proposal')
        self.assertFalse(result['synthetic'])
        self.assertEqual(result['status'], 'screened')
        self.assertFalse(result['delivery_blocked'])
        self.assertEqual(result['provenance']['release_ready'], False)
        self.assertEqual(self.option(result, 'Secondary dwelling (granny flat)')['status'],
                         OptionStatus.CONDITIONAL_ON_UNKNOWN)
        self.assertEqual(self.option(result, 'Secondary dwelling (granny flat)')['missing'],
                         ['secondary_standard'])
        self.assertEqual(self.option(result, 'Dual occupancy')['status'],
                         OptionStatus.WORTH_INVESTIGATING)
        self.assertTrue(validator('result').is_valid(result))

    def test_casepack_validation_errors(self):
        with self.assertRaises(CasePackError):
            casepack_from_dict(PACK | {'version': 'nsw-casepack.v2'})
        bad_source = json.loads(json.dumps(PACK))
        bad_source['controls'][0]['findings'][0]['source_id'] = 'MISSING'
        with self.assertRaises(CasePackError):
            casepack_from_dict(bad_source)
        bad_option = json.loads(json.dumps(PACK))
        bad_option['options'][0]['requires'] = ['zoning', 'ghost']
        with self.assertRaises(CasePackError):
            casepack_from_dict(bad_option)
        no_findings = json.loads(json.dumps(PACK))
        no_findings['controls'][0]['findings'] = []
        with self.assertRaises(CasePackError):
            casepack_from_dict(no_findings)
        with self.assertRaises(CasePackError):
            load_casepack('/no/such/pack.json')

    def cli(self, *args):
        return subprocess.run([sys.executable, '-B', '-m', 'aiyo_au_nsw_feasibility_report.workflows.casepack_screen', *args], cwd=SRC,
                              text=True, capture_output=True)

    def test_pilot_cli_writes_a_real_data_bundle(self):
        with tempfile.TemporaryDirectory() as tmp:
            pack_path = Path(tmp, 'pack.json')
            pack_path.write_text(json.dumps(PACK))
            out = Path(tmp, 'out')
            run = self.cli('--casepack', str(pack_path), '--out', str(out))
            self.assertEqual(run.returncode, 0, run.stderr)
            manifest = json.loads(run.stdout)
            self.assertFalse(manifest['synthetic'])
            names = {f['name'] for f in manifest['files']}
            self.assertEqual(names, {'14_Feasibility_Report_Stage1.pdf',
                                     '01_Address_Match.json', 'Sources.csv'})
            for entry in manifest['files']:
                self.assertTrue(Path(out, entry['name']).is_file())
            pdf = Path(out, '14_Feasibility_Report_Stage1.pdf').read_bytes()
            self.assertTrue(pdf.startswith(b'%PDF-1.4'))
            self.assertNotIn(b'Synthetic data', pdf)
            match = json.loads(Path(out, '01_Address_Match.json').read_text())
            self.assertFalse(match['synthetic'])
            self.assertEqual(match['provenance']['verification'], 'not_verified')

    def test_pilot_cli_rejects_a_bad_pack(self):
        run = self.cli('--casepack', '/no/such/pack.json', '--out', '.')
        self.assertEqual(run.returncode, 2)
        self.assertEqual(run.stdout, '')

    def test_v2_casepack_loads_proposal_and_runs_screening_unchanged(self):
        pack_v2_data = json.loads(json.dumps(PACK)) | {
            'version': VERSION_V2,
            'pathway': 'local_da',
            'proposal': {
                'height_m': 24.5,
                'storeys': 8,
                'fsr': 2.4,
                'dwellings': 42,
                'parking': 48,
                'civ_aud': 18500000,
                'edc_aud': 19200000,
                'building_type': 'residential_flat_building',
                'affordable_ratio': 0.15,
                'region': 'greater_sydney',
                'category': 'residential_infill_affordable',
                'ministerial_ssd': False,
            },
        }
        pack = casepack_from_dict(pack_v2_data)
        self.assertEqual(pack.version, VERSION_V2)
        self.assertEqual(pack.pathway, 'local_da')
        self.assertIsNotNone(pack.proposal)
        self.assertEqual(pack.proposal.storeys, 8)
        self.assertEqual(pack.proposal.height_m, 24.5)
        self.assertEqual(pack.proposal.affordable_ratio, 0.15)
        # v1-pinned consumers explicitly reject v2
        with self.assertRaises(CasePackError):
            casepack_from_dict(pack_v2_data, allowed_versions=(VERSION,))
        # Screening pipeline runs unchanged on v2 packs
        result = screen_pack(NswAtlas([pack]), pack, 'Synthetic apartment screening')
        self.assertEqual(result['status'], 'screened')
        self.assertFalse(result['synthetic'])

    def test_v2_casepack_preserves_missing_fields_and_rejects_invalid_values(self):
        sparse_v2 = json.loads(json.dumps(PACK)) | {
            'version': VERSION_V2,
            'pathway': 'tbc',
            'proposal': {'building_type': 'residential_flat_building'},
        }
        pack = casepack_from_dict(sparse_v2)
        self.assertIsNone(pack.proposal.height_m)
        self.assertIsNone(pack.proposal.civ_aud)
        self.assertEqual(pack.pathway, 'tbc')

        with self.assertRaises(CasePackError):
            casepack_from_dict(sparse_v2 | {'version': 'nsw-casepack.v99'})
        with self.assertRaises(CasePackError):
            casepack_from_dict(sparse_v2 | {'pathway': 'unknown_pathway'})
        with self.assertRaises(CasePackError):
            casepack_from_dict(sparse_v2 | {'proposal': {'height_m': -5}})
        with self.assertRaises(CasePackError):
            casepack_from_dict(sparse_v2 | {'proposal': {'storeys': True}})
        with self.assertRaises(CasePackError):
            casepack_from_dict(sparse_v2 | {'proposal': {'affordable_ratio': 1.5}})


if __name__ == '__main__':
    unittest.main()
