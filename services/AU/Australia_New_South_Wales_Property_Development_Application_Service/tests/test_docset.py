import ast
import json
from pathlib import Path
import sys
import unittest

SRC = Path(__file__).resolve().parents[1] / 'src' / 'aiyo_au_nsw_development_application'

from aiyo_au_nsw_shared.functions.synthetic_casepack import SYNTHETIC_CASEPACK_V2
from aiyo_au_nsw_development_application.baseline import baseline_from_dict
from aiyo_au_nsw_development_application.docset import (
    VERSION,
    ComplianceAssessment,
    DocCategory,
    DocSetError,
    DocStatus,
    GateStatus,
    derive_docset,
    determine_pathway,
)
from aiyo_au_nsw_shared.functions.casepack import Proposal, casepack_from_dict

# 100% synthetic test fixtures (ADR-002 N7: no private drawings or real cases).

SYNTHETIC_BASELINE = {
    'version': 'da-baseline.v1',
    'jurisdiction': 'TEST-NSW-WEST',
    'pathway_scope': ['local_da', 'rsd', 'ssd'],
    'as_of': '2026-12-15',
    'instruments': [
        {
            'id': 'INST-LEP',
            'kind': 'LEP',
            'name': 'Sampletown LEP 2025',
            'version_label': '2025-07-01',
            'source_ref': 'SRC-LEP',
        },
        {
            'id': 'INST-DCP',
            'kind': 'DCP',
            'name': 'Sampletown DCP 2025',
            'version_label': '2025-07-01',
            'source_ref': 'SRC-DCP',
        },
        {
            'id': 'INST-SEARS',
            'kind': 'SEARS',
            'name': 'Synthetic SEARs 2026',
            'version_label': '2026-01-01',
            'source_ref': 'SRC-SEARS',
        },
    ],
    'requirements': [
        {
            'id': 'REQ-LEP-HOB',
            'instrument_id': 'INST-LEP',
            'clause': 'Cl 4.3',
            'text': 'Maximum building height compliance.',
            'applicability': {'pathways': ['local_da', 'rsd', 'ssd']},
            'required_level': 'M',
            'evidence_expected': ['LEP Compliance Table'],
            'doc_category': 'compliance',
            'doc_title_zh': 'LEP 合規對照表',
            'doc_title_en': 'LEP Compliance Table',
        },
        {
            'id': 'REQ-LEP-FSR',
            'instrument_id': 'INST-LEP',
            'clause': 'Cl 4.4',
            'text': 'Maximum floor space ratio compliance.',
            'applicability': {'pathways': ['local_da', 'rsd', 'ssd']},
            'required_level': 'M',
            'evidence_expected': ['LEP Compliance Table'],
            'doc_category': 'compliance',
            'doc_title_zh': 'LEP 合規對照表',
            'doc_title_en': 'LEP Compliance Table',
        },
        {
            'id': 'REQ-ARCH-PLANS',
            'instrument_id': 'INST-DCP',
            'clause': 'Part A2',
            'text': 'Architectural drawing set at 1:100 / 1:200.',
            'applicability': {'pathways': ['local_da', 'rsd', 'ssd']},
            'required_level': 'M',
            'evidence_expected': ['Architectural Plans'],
            'doc_category': 'drawing',
            'doc_title_zh': '建築圖則集',
            'doc_title_en': 'Architectural Plans',
        },
        {
            'id': 'REQ-FLOOD-RPT',
            'instrument_id': 'INST-DCP',
            'clause': 'Part C3',
            'text': 'Flood impact assessment for flood-prone sites.',
            'applicability': {'pathways': ['local_da', 'rsd', 'ssd'], 'trigger': 'flood'},
            'required_level': 'C',
            'evidence_expected': ['Flood Impact Assessment'],
            'doc_category': 'report',
            'doc_title_zh': '洪水影響評估報告',
            'doc_title_en': 'Flood Impact Assessment',
        },
        {
            'id': 'REQ-WAIVED-HERITAGE',
            'instrument_id': 'INST-DCP',
            'clause': 'Part C7',
            'text': 'Heritage archival recording (waived).',
            'applicability': {'pathways': ['local_da', 'rsd']},
            'required_level': 'W',
            'evidence_expected': ['Heritage Report'],
            'doc_category': 'report',
            'doc_title_zh': '文化遺產報告',
            'doc_title_en': 'Heritage Report',
        },
        {
            'id': 'REQ-SEARS-COMPLIANCE',
            'instrument_id': 'INST-SEARS',
            'clause': 'SEARs 1.1',
            'text': 'SEARs compliance cross-reference table.',
            'applicability': {'pathways': ['ssd']},
            'required_level': 'M',
            'evidence_expected': ['SEARs Compliance Table'],
            'doc_category': 'compliance',
            'doc_title_zh': 'SEARs 合規表',
            'doc_title_en': 'SEARs Compliance Table',
        },
    ],
}


def _clone(obj: dict) -> dict:
    return json.loads(json.dumps(obj))


def legacy_proposal(**values):
    if 'residential_civ_aud' in values:
        values['residential_civ_qs_ref'] = 'synthetic-split'
    return Proposal(submitted_on='2024-02-01', civ_qs_ref='synthetic-qs', **values)


class PathwayDecisionTreeTests(unittest.TestCase):
    def test_ministerial_ssd_overrides_even_without_civ(self):
        proposal = legacy_proposal(ministerial_ssd=True, civ_aud=None)
        decision = determine_pathway(proposal)
        self.assertEqual(decision.pathway, 'ssd')
        self.assertEqual(decision.determiner, 'Minister / IPC')
        self.assertEqual(decision.gate_status, GateStatus.PASS)
        self.assertIn('s4.36(3)', decision.basis)

    def test_ssd_infill_affordable_thresholds(self):
        # Greater Sydney > $75M & >= 15% affordable -> SSD
        gs_hit = legacy_proposal(
            civ_aud=75_000_001,
            residential_civ_aud=75_000_001,
            infill_applicable=True, permissible=True,
            affordable_ratio=0.15,
            region='greater_sydney',
            category='residential_infill_affordable',
        )
        self.assertEqual(determine_pathway(gs_hit).pathway, 'ssd')

        # Greater Sydney == $75M (not strictly >) -> falls through to RSD (> $30M)
        gs_edge = legacy_proposal(
            civ_aud=75_000_000,
            residential_civ_aud=75_000_000,
            infill_applicable=True, permissible=True,
            affordable_ratio=0.20,
            region='greater_sydney',
            category='residential_infill_affordable',
        )
        self.assertEqual(determine_pathway(gs_edge).pathway, 'rsd')

        # Greater Sydney > $75M but infill test explicitly out of scope -> falls through to RSD
        low_aff = legacy_proposal(
            civ_aud=85_000_000,
            residential_civ_aud=85_000_000,
            infill_applicable=False, permissible=True,
            affordable_ratio=0.14,
            region='greater_sydney',
            category='residential_infill_affordable',
        )
        self.assertEqual(determine_pathway(low_aff).pathway, 'rsd')

        # Regional > $30M & >= 15% affordable -> SSD
        reg_hit = legacy_proposal(
            civ_aud=35_000_000,
            residential_civ_aud=35_000_000,
            infill_applicable=True, permissible=True,
            affordable_ratio=0.15,
            region='regional',
            category='residential_infill_affordable',
        )
        self.assertEqual(determine_pathway(reg_hit).pathway, 'ssd')

    def test_ssd_build_to_rent_thresholds(self):
        self.assertEqual(
            determine_pathway(
                legacy_proposal(civ_aud=50_000_001, region='greater_sydney', category='build_to_rent')
            ).pathway,
            'ssd',
        )
        self.assertEqual(
            determine_pathway(
                legacy_proposal(civ_aud=50_000_000, region='greater_sydney', category='build_to_rent')
            ).pathway,
            'rsd',
        )
        self.assertEqual(
            determine_pathway(
                legacy_proposal(civ_aud=30_000_001, region='regional', category='build_to_rent')
            ).pathway,
            'ssd',
        )

    def test_ssd_seniors_or_public_housing_civ_and_dwellings(self):
        # Dwelling threshold > 75 resolves SSD even when CIV is missing
        by_dwellings = legacy_proposal(dwellings=76, civ_aud=None, category='seniors_or_public_housing')
        dec = determine_pathway(by_dwellings)
        self.assertEqual(dec.pathway, 'ssd')
        self.assertEqual(dec.gate_status, GateStatus.PASS)

        # CIV > $30M resolves SSD
        by_civ = legacy_proposal(dwellings=30, civ_aud=31_000_000, category='seniors_or_public_housing')
        self.assertEqual(determine_pathway(by_civ).pathway, 'ssd')

        # Boundary dwellings == 75 and CIV <= $30M -> Local DA
        below = legacy_proposal(dwellings=75, civ_aud=25_000_000, category='seniors_or_public_housing')
        self.assertEqual(determine_pathway(below).pathway, 'local_da')

    def test_ssd_hotel_or_commercial_tourist(self):
        self.assertEqual(
            determine_pathway(
                legacy_proposal(civ_aud=100_000_001, category='hotel_or_commercial_tourist')
            ).pathway,
            'ssd',
        )
        self.assertEqual(
            determine_pathway(
                legacy_proposal(civ_aud=100_000_000, category='hotel_or_commercial_tourist')
            ).pathway,
            'rsd',
        )

    def test_missing_civ_blocks_g1_without_fabrication(self):
        decision = determine_pathway(legacy_proposal(civ_aud=None, category='general'))
        self.assertEqual(decision.pathway, 'tbc')
        self.assertEqual(decision.determiner, 'TBC')
        self.assertEqual(decision.gate_status, GateStatus.BLOCKED)
        self.assertIn('CIV', decision.basis)

    def test_rsd_dual_track_and_specified_category(self):
        general_rsd = legacy_proposal(civ_aud=35_000_000, region='greater_sydney', category='general')
        dec_2026 = determine_pathway(
            general_rsd,
            jurisdiction_code='NSW-SAMPLETOWN',
            as_of_year=2026,
            lodgement_year=2022,
        )
        self.assertEqual(dec_2026.pathway, 'rsd')
        self.assertIn('LPP', dec_2026.determiner)
        self.assertIn('2026-01-16', dec_2026.determiner)
        self.assertIn('2022', dec_2026.dual_track_note)
        self.assertIn('SWCPP', dec_2026.dual_track_note)

        dec_2022 = determine_pathway(general_rsd, as_of_year=2022)
        self.assertEqual(dec_2022.pathway, 'rsd')
        self.assertIn('SWCPP', dec_2022.determiner)

        spec_hit = legacy_proposal(civ_aud=6_000_000, category='specified_rsd')
        self.assertEqual(determine_pathway(spec_hit).pathway, 'rsd')
        spec_edge = legacy_proposal(civ_aud=5_000_000, category='specified_rsd')
        self.assertEqual(determine_pathway(spec_edge).pathway, 'local_da')

    def test_city_of_sydney_excluded_from_rsd(self):
        big_general = legacy_proposal(civ_aud=45_000_000, category='general')
        by_code = determine_pathway(big_general, jurisdiction_code='NSW-CITY-OF-SYDNEY')
        self.assertEqual(by_code.pathway, 'local_da')
        self.assertEqual(by_code.determiner, 'Council / LPP')

        by_region = determine_pathway(
            legacy_proposal(civ_aud=45_000_000, region='city_of_sydney', category='general')
        )
        self.assertEqual(by_region.pathway, 'local_da')

    def test_g1_consistency_check_flags_contradictions(self):
        rsd_prop = legacy_proposal(civ_aud=45_000_000, category='general')
        # Classic PPSSWC misclassification: declared SSD when legally RSD
        dec = determine_pathway(rsd_prop, declared_pathway='ssd')
        self.assertEqual(dec.pathway, 'rsd')
        self.assertEqual(dec.gate_status, GateStatus.FAIL)
        self.assertEqual(len(dec.contradictions), 1)
        self.assertIn('ssd', dec.contradictions[0])
        self.assertIn('rsd', dec.contradictions[0])

        # Declared 'tbc' does not fail G1 when computed pathway resolves cleanly
        dec_tbc = determine_pathway(rsd_prop, declared_pathway='tbc')
        self.assertEqual(dec_tbc.pathway, 'rsd')
        self.assertEqual(dec_tbc.gate_status, GateStatus.PASS)
        self.assertEqual(dec_tbc.contradictions, ())


class DocSetDerivationTests(unittest.TestCase):
    def test_rejects_v1_casepack_and_missing_proposal(self):
        baseline = baseline_from_dict(SYNTHETIC_BASELINE)
        v1_data = _clone(SYNTHETIC_CASEPACK_V2)
        v1_data['version'] = 'nsw-casepack.v1'
        v1_data.pop('proposal')
        v1_data.pop('pathway')
        v1_pack = casepack_from_dict(v1_data)
        with self.assertRaises(DocSetError):
            derive_docset(v1_pack, baseline)

    def test_local_da_docset_derivation_compliance_and_determinism(self):
        pack = casepack_from_dict(SYNTHETIC_CASEPACK_V2)
        baseline = baseline_from_dict(SYNTHETIC_BASELINE)

        docset = derive_docset(pack, baseline, triggers=frozenset({'flood'}))
        self.assertEqual(docset.version, VERSION)
        self.assertEqual(docset.pathway, 'local_da')
        self.assertEqual(docset.g1_gate, GateStatus.PASS)
        self.assertEqual(docset.determiner, 'Council / LPP')

        # Main doc is SEE (no EIS/Scoping/SEARs)
        entry_ids = [e.id for e in docset.entries]
        self.assertEqual(entry_ids[0], 'DOC-SEE')
        self.assertNotIn('DOC-EIS', entry_ids)
        self.assertNotIn('DOC-SCOPING', entry_ids)
        self.assertNotIn('DOC-SEARS', entry_ids)

        # Appendix naming uses numeric Appendix {n}
        appendices = docset.entries[1:]
        self.assertTrue(appendices[0].naming.resolved.startswith('Appendix 1 - '))
        self.assertEqual(appendices[0].naming.pattern, 'Appendix {n} - {DocType}.pdf')
        # REQ-LEP-HOB and REQ-LEP-FSR grouped under one LEP Compliance Table entry
        self.assertEqual(appendices[0].requirement_refs, ('REQ-LEP-HOB', 'REQ-LEP-FSR'))
        self.assertEqual(appendices[0].category, DocCategory.COMPLIANCE)
        self.assertEqual(appendices[0].status, DocStatus.DRAFT)

        # Drawing/report entries awaiting external inputs are TBC; waived is WAIVED
        by_title = {e.title_en: e for e in docset.entries}
        self.assertEqual(by_title['Architectural Plans'].status, DocStatus.TBC)
        self.assertEqual(by_title['Flood Impact Assessment'].status, DocStatus.TBC)
        self.assertEqual(by_title['Heritage Report'].status, DocStatus.WAIVED)

        # Compliance rows evaluated against confirmed controls
        rows_by_ref = {r.ref: r for r in docset.compliance_rows}
        self.assertEqual(rows_by_ref['REQ-LEP-HOB'].assessment, ComplianceAssessment.COMPLIES)
        self.assertEqual(rows_by_ref['REQ-LEP-FSR'].assessment, ComplianceAssessment.COMPLIES)
        self.assertEqual(
            rows_by_ref['REQ-WAIVED-HERITAGE'].assessment,
            ComplianceAssessment.NOT_APPLICABLE,
        )
        self.assertEqual(rows_by_ref['REQ-ARCH-PLANS'].assessment, ComplianceAssessment.TBC)

        # Provenance present on every entry and JSON serializable
        for entry in docset.entries:
            self.assertEqual(len(entry.provenance.hash), 64)
            self.assertTrue(entry.provenance.baseline_version.startswith('da-baseline.v1@'))
            self.assertEqual(entry.provenance.renderer_version, 'core-only')
            self.assertEqual(entry.provenance.generated_at, 'TBC')
        self.assertTrue(json.dumps(docset.as_dict()))

        # Deterministic revision across repeated invocations
        docset_again = derive_docset(pack, baseline, triggers=frozenset({'flood'}))
        self.assertEqual(docset.revision, docset_again.revision)
        self.assertEqual(docset.as_dict(), docset_again.as_dict())

        # Injected generated_at updates revision deterministically
        stamped_1 = derive_docset(
            pack, baseline, triggers=frozenset({'flood'}), generated_at='2026-12-15T12:00:00+11:00'
        )
        stamped_2 = derive_docset(
            pack, baseline, triggers=frozenset({'flood'}), generated_at='2026-12-15T12:00:00+11:00'
        )
        self.assertEqual(stamped_1.revision, stamped_2.revision)
        self.assertNotEqual(stamped_1.revision, docset.revision)

    def test_exceeding_control_creates_clause_4_6_gap(self):
        data = _clone(SYNTHETIC_CASEPACK_V2)
        data['proposal']['height_m'] = 28.5  # Exceeds confirmed 24.0 m HOB
        data['proposal']['fsr'] = 3.0  # Exceeds confirmed 2.5:1 FSR
        pack = casepack_from_dict(data)
        baseline = baseline_from_dict(SYNTHETIC_BASELINE)

        docset = derive_docset(pack, baseline)
        hob_row = next(r for r in docset.compliance_rows if r.ref == 'REQ-LEP-HOB')
        fsr_row = next(r for r in docset.compliance_rows if r.ref == 'REQ-LEP-FSR')
        self.assertEqual(hob_row.assessment, ComplianceAssessment.DOES_NOT_COMPLY)
        self.assertTrue(hob_row.needs_clause_4_6)
        self.assertEqual(fsr_row.assessment, ComplianceAssessment.DOES_NOT_COMPLY)
        self.assertTrue(fsr_row.needs_clause_4_6)
        self.assertTrue(any(g.category == 'clause_4_6' and g.ref == 'REQ-LEP-HOB' for g in docset.gaps))
        self.assertTrue(any(g.category == 'clause_4_6' and g.ref == 'REQ-LEP-FSR' for g in docset.gaps))

    def test_missing_proposal_or_unknown_control_stays_tbc(self):
        data = _clone(SYNTHETIC_CASEPACK_V2)
        data['proposal']['height_m'] = None
        data['controls'][2]['findings'] = [{'source_id': 'SYN-FSR', 'status': 'unknown'}]
        pack = casepack_from_dict(data)
        baseline = baseline_from_dict(SYNTHETIC_BASELINE)

        docset = derive_docset(pack, baseline)
        rows = {r.ref: r for r in docset.compliance_rows}
        self.assertEqual(rows['REQ-LEP-HOB'].proposed, 'TBC')
        self.assertEqual(rows['REQ-LEP-HOB'].assessment, ComplianceAssessment.TBC)
        self.assertEqual(rows['REQ-LEP-FSR'].proposed, '2.2:1')
        self.assertEqual(rows['REQ-LEP-FSR'].assessment, ComplianceAssessment.TBC)
        self.assertTrue(any(g.ref == 'proposal.height_m' for g in docset.gaps))

    def test_invalid_doc_category_raises_docset_error(self):
        pack = casepack_from_dict(SYNTHETIC_CASEPACK_V2)
        bl_data = _clone(SYNTHETIC_BASELINE)
        bl_data['requirements'][0]['doc_category'] = 'not_a_category'
        baseline = baseline_from_dict(bl_data)
        with self.assertRaises(DocSetError):
            derive_docset(pack, baseline)

    def test_rsd_uses_see_and_tracks_dual_track_currency(self):
        pack_data = _clone(SYNTHETIC_CASEPACK_V2)
        pack_data['pathway'] = 'rsd'
        pack_data['proposal']['civ_aud'] = 42_000_000
        pack = casepack_from_dict(pack_data)

        bl_data = _clone(SYNTHETIC_BASELINE)
        bl_data['lodgement_year'] = 2022
        baseline = baseline_from_dict(bl_data)

        docset = derive_docset(pack, baseline, as_of_year=2026)
        self.assertEqual(docset.pathway, 'rsd')
        self.assertEqual(docset.g1_gate, GateStatus.PASS)
        self.assertEqual(docset.entries[0].id, 'DOC-SEE')
        self.assertTrue(docset.dual_track)
        self.assertIn('2022', docset.dual_track_note)
        self.assertIn('2026', docset.dual_track_note)

    def test_ssd_uses_scoping_sears_eis_and_double_letter_appendices(self):
        pack_data = _clone(SYNTHETIC_CASEPACK_V2)
        pack_data['pathway'] = 'ssd'
        pack_data['proposal']['ministerial_ssd'] = True
        pack = casepack_from_dict(pack_data)

        # Build 27 distinct SSD requirements to exercise A..Z -> AA double-letter rollover
        bl_data = _clone(SYNTHETIC_BASELINE)
        bl_data['requirements'] = [
            {
                'id': f'REQ-SSD-{i:02d}',
                'instrument_id': 'INST-SEARS',
                'clause': f'SEARs {i}',
                'text': f'Synthetic SSD requirement {i}.',
                'applicability': {'pathways': ['ssd']},
                'required_level': 'M',
                'evidence_expected': [f'Study {i}'],
                'doc_category': 'report',
                'doc_title_zh': f'技術報告 {i}',
                'doc_title_en': f'Technical Study {i}',
            }
            for i in range(1, 28)
        ]
        baseline = baseline_from_dict(bl_data)

        docset = derive_docset(pack, baseline)
        self.assertEqual(docset.pathway, 'ssd')
        self.assertEqual(docset.g1_gate, GateStatus.PASS)
        self.assertEqual(
            [e.id for e in docset.entries[:3]],
            ['DOC-SCOPING', 'DOC-SEARS', 'DOC-EIS'],
        )
        self.assertNotIn('DOC-SEE', [e.id for e in docset.entries])

        appendices = docset.entries[3:]
        self.assertEqual(len(appendices), 27)
        self.assertEqual(appendices[0].naming.pattern, 'Appendix {AA} - {DocType}.pdf')
        self.assertEqual(appendices[0].naming.resolved, 'Appendix A - Technical Study 1.pdf')
        self.assertEqual(appendices[25].naming.resolved, 'Appendix Z - Technical Study 26.pdf')
        self.assertEqual(appendices[26].naming.resolved, 'Appendix AA - Technical Study 27.pdf')

    def test_g1_blocked_and_fail_return_traceable_docset_without_fabrication(self):
        baseline = baseline_from_dict(SYNTHETIC_BASELINE)

        # Missing CIV -> BLOCKED
        blocked_data = _clone(SYNTHETIC_CASEPACK_V2)
        blocked_data['pathway'] = 'tbc'
        blocked_data['proposal']['civ_aud'] = None
        blocked_data['proposal']['height_m'] = None
        blocked_docset = derive_docset(casepack_from_dict(blocked_data), baseline)
        self.assertEqual(blocked_docset.g1_gate, GateStatus.BLOCKED)
        self.assertEqual(blocked_docset.pathway, 'tbc')
        self.assertEqual(blocked_docset.determiner, 'TBC')
        self.assertEqual(blocked_docset.entries, ())
        self.assertEqual(blocked_docset.compliance_rows, ())
        self.assertEqual(len(blocked_docset.revision), 64)
        self.assertTrue(any(g.id == 'GAP-G1-BLOCKED' for g in blocked_docset.gaps))
        self.assertTrue(any(g.ref == 'proposal.height_m' for g in blocked_docset.gaps))

        # Declared pathway contradicts computed pathway -> FAIL
        fail_data = _clone(SYNTHETIC_CASEPACK_V2)
        fail_data['pathway'] = 'ssd'  # Contradicts $18M general Local DA
        fail_docset = derive_docset(casepack_from_dict(fail_data), baseline)
        self.assertEqual(fail_docset.g1_gate, GateStatus.FAIL)
        self.assertEqual(fail_docset.pathway, 'local_da')
        self.assertEqual(fail_docset.entries, ())
        self.assertTrue(any(g.category == 'gate_g1' and g.status == 'contradiction' for g in fail_docset.gaps))
        self.assertEqual(len(fail_docset.revision), 64)

    def test_architecture_boundary_domain_cores_have_no_io_or_cli_imports(self):
        forbidden = {
            'os',
            'pathlib',
            'subprocess',
            'argparse',
            'datetime',
            'time',
            'shutil',
            'jsonschema',
        }
        core_files = (
            SRC / 'baseline' / 'domain.py',
            SRC / 'docset' / 'pathway.py',
            SRC / 'docset' / 'domain.py',
        )
        for file_path in core_files:
            tree = ast.parse(file_path.read_text(encoding='utf-8'))
            imported: set[str] = set()
            for node in ast.walk(tree):
                if isinstance(node, ast.Import):
                    for alias in node.names:
                        imported.add(alias.name.split('.')[0])
                elif isinstance(node, ast.ImportFrom) and node.module:
                    imported.add(node.module.split('.')[0])
            self.assertEqual(
                imported & forbidden,
                set(),
                f'{file_path.name} imported forbidden modules: {imported & forbidden}',
            )


if __name__ == '__main__':
    unittest.main()
