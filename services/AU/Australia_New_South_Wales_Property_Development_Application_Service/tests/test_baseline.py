import ast
from pathlib import Path
import sys
import unittest

SRC = Path(__file__).resolve().parents[1] / 'src' / 'aiyo_au_nsw_development_application'

from aiyo_au_nsw_development_application.baseline import (
    VERSION,
    Applicability,
    Baseline,
    BaselineError,
    BaselineSource,
    Instrument,
    InstrumentKind,
    RequiredLevel,
    Requirement,
    baseline_from_dict,
    is_dual_track,
    select_requirements,
)

# 100% synthetic baseline fixture (ADR-002 N7: no private drawings or real cases).
SYNTHETIC_BASELINE = {
    'version': 'da-baseline.v1',
    'jurisdiction': 'TEST-NSW-COUNCIL',
    'pathway_scope': ['local_da', 'rsd', 'ssd'],
    'as_of': '2026-12-15',
    'lodgement_year': 2022,
    'instruments': [
        {
            'id': 'INST-LEP',
            'kind': 'LEP',
            'name': 'Sampletown Local Environmental Plan 2025',
            'version_label': '2025-07-01',
            'source_ref': 'SRC-LEP-2025',
        },
        {
            'id': 'INST-DCP',
            'kind': 'DCP',
            'name': 'Sampletown Development Control Plan 2025',
            'version_label': '2025-07-01',
            'source_ref': 'SRC-DCP-2025',
        },
        {
            'id': 'INST-SEPP',
            'kind': 'SEPP',
            'name': 'Synthetic State Policy (Housing) 2021',
            'version_label': '2026-01-01',
            'source_ref': 'SRC-SEPP-2021',
        },
        {
            'id': 'INST-ADG',
            'kind': 'ADG',
            'name': 'Synthetic Apartment Design Guide',
            'version_label': '2015-07',
            'source_ref': 'SRC-ADG',
        },
        {
            'id': 'INST-SEARS',
            'kind': 'SEARS',
            'name': 'Synthetic Industry-Specific SEARs',
            'version_label': '2026-02',
            'source_ref': 'SRC-SEARS',
        },
        {
            'id': 'INST-REG',
            'kind': 'REG',
            'name': 'Synthetic Environmental Planning Regulation 2021',
            'version_label': '2026-01-16',
            'source_ref': 'SRC-REG-2021',
        },
    ],
    'requirements': [
        {
            'id': 'REQ-LEP-HOB',
            'instrument_id': 'INST-LEP',
            'clause': 'Cl 4.3',
            'text': 'Building height must not exceed maximum height shown on HOB map.',
            'applicability': {'pathways': ['local_da', 'rsd']},
            'required_level': 'M',
            'evidence_expected': ['Architectural Elevations', 'LEP Compliance Table'],
            'doc_category': 'compliance',
            'doc_title_zh': 'LEP 合規對照表',
            'doc_title_en': 'LEP Compliance Table',
        },
        {
            'id': 'REQ-DCP-FLOOD',
            'instrument_id': 'INST-DCP',
            'clause': 'Part C3.5',
            'text': 'Flood impact assessment required on flood-prone land.',
            'applicability': {'pathways': ['local_da', 'rsd', 'ssd'], 'trigger': 'flood'},
            'required_level': 'C',
            'evidence_expected': ['Flood Impact Assessment'],
            'doc_category': 'report',
            'doc_title_zh': '洪水影響評估報告',
            'doc_title_en': 'Flood Impact Assessment',
        },
        {
            'id': 'REQ-SEPP-UNCOND',
            'instrument_id': 'INST-SEPP',
            'clause': 'Ch 4',
            'text': 'Design verification statement where residential flat building applies.',
            'applicability': {'pathways': ['local_da', 'rsd', 'ssd']},
            'required_level': 'C',
            'evidence_expected': ['Design Verification Statement'],
            'doc_category': 'form',
            'doc_title_zh': '設計驗證聲明 (DVS)',
            'doc_title_en': 'Design Verification Statement',
        },
        {
            'id': 'REQ-ADG-OPT',
            'instrument_id': 'INST-ADG',
            'clause': 'Part 4A',
            'text': 'Optional supplementary daylight visualisation.',
            'applicability': {'pathways': ['local_da', 'rsd']},
            'required_level': 'O',
            'evidence_expected': ['Solar Visualisation'],
            'doc_category': 'drawing',
            'doc_title_zh': '日照視覺化圖說',
            'doc_title_en': 'Solar Visualisation',
        },
        {
            'id': 'REQ-REG-WAIVED',
            'instrument_id': 'INST-REG',
            'clause': 'Reg 25',
            'text': 'Waived pre-DA heritage archival requirement.',
            'applicability': {'pathways': ['local_da', 'rsd']},
            'required_level': 'W',
            'evidence_expected': ['Heritage Archival Recording'],
            'doc_category': 'report',
            'doc_title_zh': '文化遺產存檔紀錄',
            'doc_title_en': 'Heritage Archival Recording',
        },
        {
            'id': 'REQ-SEARS-TABLE',
            'instrument_id': 'INST-SEARS',
            'clause': 'SEARs Item 1',
            'text': 'SEARs compliance table cross-referencing EIS sections.',
            'applicability': {'pathways': ['ssd']},
            'required_level': 'M',
            'evidence_expected': ['SEARs Compliance Table'],
            'doc_category': 'compliance',
            'doc_title_zh': 'SEARs 合規對照表',
            'doc_title_en': 'SEARs Compliance Table',
        },
    ],
}


def _clone(obj: dict) -> dict:
    import json
    return json.loads(json.dumps(obj))


class BaselineDomainTests(unittest.TestCase):
    def test_valid_baseline_round_trip_and_revision(self):
        baseline = baseline_from_dict(SYNTHETIC_BASELINE)
        self.assertEqual(baseline.version, VERSION)
        self.assertEqual(baseline.jurisdiction, 'TEST-NSW-COUNCIL')
        self.assertEqual(baseline.pathway_scope, ('local_da', 'rsd', 'ssd'))
        self.assertEqual(baseline.lodgement_year, 2022)
        self.assertEqual(len(baseline.instruments), 6)
        self.assertEqual(len(baseline.requirements), 6)

        lep = baseline.instrument_by_id('INST-LEP')
        self.assertIsNotNone(lep)
        self.assertEqual(lep.kind, InstrumentKind.LEP)
        self.assertIsNone(baseline.instrument_by_id('MISSING'))

        # Round-trip determinism
        reloaded = baseline_from_dict(baseline.as_dict())
        self.assertEqual(reloaded, baseline)
        self.assertEqual(len(baseline.revision), 64)
        self.assertEqual(reloaded.revision, baseline.revision)

    def test_validation_rejects_bad_version_and_structure(self):
        with self.assertRaises(BaselineError):
            baseline_from_dict('not-a-dict')  # type: ignore[arg-type]

        for bad_version in ('da-baseline.v2', 'nsw-casepack.v2', '', None):
            bad = _clone(SYNTHETIC_BASELINE)
            bad['version'] = bad_version
            with self.assertRaises(BaselineError):
                baseline_from_dict(bad)

        bad_jur = _clone(SYNTHETIC_BASELINE)
        bad_jur['jurisdiction'] = '   '
        with self.assertRaises(BaselineError):
            baseline_from_dict(bad_jur)

        bad_scope = _clone(SYNTHETIC_BASELINE)
        bad_scope['pathway_scope'] = ['local_da', 'unknown']
        with self.assertRaises(BaselineError):
            baseline_from_dict(bad_scope)

        dup_scope = _clone(SYNTHETIC_BASELINE)
        dup_scope['pathway_scope'] = ['local_da', 'local_da']
        with self.assertRaises(BaselineError):
            baseline_from_dict(dup_scope)

        for bad_year in (True, '2022', 0, -2020):
            bad = _clone(SYNTHETIC_BASELINE)
            bad['lodgement_year'] = bad_year
            with self.assertRaises(BaselineError):
                baseline_from_dict(bad)

    def test_validation_rejects_bad_instruments_and_requirements(self):
        dup_inst = _clone(SYNTHETIC_BASELINE)
        dup_inst['instruments'].append(dup_inst['instruments'][0])
        with self.assertRaises(BaselineError):
            baseline_from_dict(dup_inst)

        bad_kind = _clone(SYNTHETIC_BASELINE)
        bad_kind['instruments'][0]['kind'] = 'UNKNOWN_KIND'
        with self.assertRaises(BaselineError):
            baseline_from_dict(bad_kind)

        unknown_ref = _clone(SYNTHETIC_BASELINE)
        unknown_ref['requirements'][0]['instrument_id'] = 'INST-DOES-NOT-EXIST'
        with self.assertRaises(BaselineError):
            baseline_from_dict(unknown_ref)

        dup_req = _clone(SYNTHETIC_BASELINE)
        dup_req['requirements'].append(dup_req['requirements'][0])
        with self.assertRaises(BaselineError):
            baseline_from_dict(dup_req)

        bad_level = _clone(SYNTHETIC_BASELINE)
        bad_level['requirements'][0]['required_level'] = 'X'
        with self.assertRaises(BaselineError):
            baseline_from_dict(bad_level)

        bad_pathway = _clone(SYNTHETIC_BASELINE)
        bad_pathway['requirements'][0]['applicability']['pathways'] = ['tbc']
        with self.assertRaises(BaselineError):
            baseline_from_dict(bad_pathway)

        blank_trigger = _clone(SYNTHETIC_BASELINE)
        blank_trigger['requirements'][1]['applicability']['trigger'] = '   '
        with self.assertRaises(BaselineError):
            baseline_from_dict(blank_trigger)

        blank_clause = _clone(SYNTHETIC_BASELINE)
        blank_clause['requirements'][0]['clause'] = ''
        with self.assertRaises(BaselineError):
            baseline_from_dict(blank_clause)

    def test_select_requirements_filters_pathway_triggers_and_levels(self):
        baseline = baseline_from_dict(SYNTHETIC_BASELINE)

        # Local DA without triggers: M + C(trigger=None) + W; skips triggered C, O, and SSD-only M
        local_plain = select_requirements(baseline, 'local_da')
        self.assertEqual(
            [r.id for r in local_plain],
            ['REQ-LEP-HOB', 'REQ-SEPP-UNCOND', 'REQ-REG-WAIVED'],
        )
        self.assertEqual(local_plain[-1].required_level, RequiredLevel.WAIVED)

        # Local DA with 'flood' trigger activated
        local_flood = select_requirements(baseline, 'local_da', frozenset({'flood'}))
        self.assertEqual(
            [r.id for r in local_flood],
            ['REQ-LEP-HOB', 'REQ-DCP-FLOOD', 'REQ-SEPP-UNCOND', 'REQ-REG-WAIVED'],
        )

        # SSD pathway: only SSD-applicable items
        ssd_plain = select_requirements(baseline, 'ssd')
        self.assertEqual(
            [r.id for r in ssd_plain],
            ['REQ-SEPP-UNCOND', 'REQ-SEARS-TABLE'],
        )

        # Invalid pathway raises BaselineError
        with self.assertRaises(BaselineError):
            select_requirements(baseline, 'tbc')

    def test_is_dual_track(self):
        baseline_2022 = baseline_from_dict(SYNTHETIC_BASELINE)
        self.assertTrue(is_dual_track(baseline_2022, 2026))
        self.assertFalse(is_dual_track(baseline_2022, 2022))

        no_year_data = _clone(SYNTHETIC_BASELINE)
        no_year_data.pop('lodgement_year')
        baseline_no_year = baseline_from_dict(no_year_data)
        self.assertFalse(is_dual_track(baseline_no_year, 2026))

    def test_baseline_source_protocol_conformance(self):
        class InMemoryBaselineSource:
            def __init__(self, baseline: Baseline):
                self._baseline = baseline

            def load(self, jurisdiction: str, as_of: str) -> Baseline:
                if jurisdiction != self._baseline.jurisdiction:
                    raise BaselineError(f'Unknown jurisdiction {jurisdiction}')
                return self._baseline

        baseline = baseline_from_dict(SYNTHETIC_BASELINE)
        source: BaselineSource = InMemoryBaselineSource(baseline)
        loaded = source.load('TEST-NSW-COUNCIL', '2026-12-15')
        self.assertEqual(loaded, baseline)

    def test_architecture_boundary_baseline_domain_is_pure(self):
        forbidden = {'os', 'pathlib', 'subprocess', 'argparse', 'datetime', 'time', 'shutil', 'jsonschema'}
        domain_path = SRC / 'baseline' / 'domain.py'
        tree = ast.parse(domain_path.read_text(encoding='utf-8'))
        imported: set[str] = set()
        for node in ast.walk(tree):
            if isinstance(node, ast.Import):
                for alias in node.names:
                    imported.add(alias.name.split('.')[0])
            elif isinstance(node, ast.ImportFrom) and node.module:
                imported.add(node.module.split('.')[0])
        self.assertEqual(imported & forbidden, set())


if __name__ == '__main__':
    unittest.main()
