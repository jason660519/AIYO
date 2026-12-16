"""Synthetic offline tests for the NSW G0-G1 live screening pipeline."""
from __future__ import annotations

import csv
import json
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest
from http.client import IncompleteRead
from urllib.parse import parse_qs, urlparse

SRC = Path(__file__).resolve().parents[1] / 'src' / 'aiyo_au_nsw_feasibility_report'

from aiyo_au_nsw_shared.functions.casepack import casepack_from_dict
from aiyo_au_nsw_shared.functions.public_data import LAYERS, SCREENING_LAYERS, PublicData, validate_address_query
from aiyo_au_nsw_feasibility_report.workflows.screen import screen_address
from aiyo_au_nsw_feasibility_report.reports.domain import CSV_NAME, JSON_NAME, PDF_NAME
from aiyo_au_nsw_feasibility_report.screening.__main__ import validator
from aiyo_all_countries_shared.evidence.domain import ControlStatus, OptionStatus


def rect(x0: float, y0: float, x1: float, y1: float, *, ccw: bool = False) -> list:
    pts = [[x0, y0], [x1, y0], [x1, y1], [x0, y1], [x0, y0]]
    return [pts if ccw else list(reversed(pts))]


def _json_bytes(payload: dict) -> bytes:
    return json.dumps(payload).encode('utf-8')


class NswScreenTestBase(unittest.TestCase):
    def setUp(self):
        self.temp = TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.cache = Path(self.temp.name) / 'cache'
        self.out = Path(self.temp.name) / 'out'
        # Synthetic ~100 m x 100 m parcel near Penrith latitude (-33.75).
        self.parcel_rings = rect(150.6900, -33.7500, 150.6910, -33.7490)
        self.full_cover = rect(150.6895, -33.7505, 150.6915, -33.7485)
        self.as_of = '2026-12-15'

    def _control(self, result: dict, name: str) -> dict:
        return next(c for c in result['controls'] if c['name'] == name)

    def _make_transport(
        self,
        *,
        addresses: list[dict] | None = None,
        lots: list[dict] | None = None,
        zone: list[dict] | Exception | None = None,
        height: list[dict] | Exception | None = None,
        fsr: list[dict] | Exception | None = None,
        heritage: list[dict] | Exception | None = None,
        flood: list[dict] | Exception | None = None,
        height_additional: list[dict] | Exception | None = None,
        flood_nearby: list[str] | Exception | None = None,
        state_heritage: list[dict] | Exception | None = None,
    ):
        default_addr = [{
            'attributes': {
                'address': '10 EXAMPLE STREET, SAMPLETOWN NSW 2750',
                'housenumber': '10',
                'gurasid': 900001,
                'lastupdate': 1704067200000,
            },
            'geometry': {'x': 150.6905, 'y': -33.7495},
        }]
        default_lots = [{
            'attributes': {
                'lotidstring': '10//DP900001',
                'planlabel': 'DP900001',
                'planlotarea': 980.0,
                'hasstratum': 0,
                'classsubtype': 1,
                'lastupdate': 1704067200000,
            },
            'geometry': {'rings': self.parcel_rings},
        }]
        default_zone = [{
            'attributes': {
                'EPI_NAME': 'Sample Local Environmental Plan 2010',
                'LGA_NAME': 'SAMPLETOWN',
                'CURRENCY_DATE': 1735689600000,
                'COMMENCED_DATE': 1704067200000,
                'LABEL': 'MU1',
                'PURPOSE': 'Mixed Use',
            },
            'geometry': {'rings': self.full_cover},
        }]
        default_height = [
            {
                'attributes': {
                    'EPI_NAME': 'Sample Local Environmental Plan 2010',
                    'LGA_NAME': 'SAMPLETOWN',
                    'CURRENCY_DATE': 1735689600000,
                    'COMMENCED_DATE': 1704067200000,
                    'MAX_B_H': '20 m',
                    'UNITS': 'm',
                    'MAX_B_H_M': 20,
                    'MAX_B_H_RL': None,
                },
                'geometry': {'rings': rect(150.6895, -33.7505, 150.6910, -33.7485)},
            },
            {
                'attributes': {
                    'EPI_NAME': 'Sample Local Environmental Plan 2010',
                    'LGA_NAME': 'SAMPLETOWN',
                    'CURRENCY_DATE': 1735689600000,
                    'COMMENCED_DATE': 1704067200000,
                    'MAX_B_H': '24 m',
                    'UNITS': 'm',
                    'MAX_B_H_M': 24,
                    'MAX_B_H_RL': None,
                },
                'geometry': {'rings': rect(150.6910, -33.7505, 150.6920, -33.7485)},
            },
        ]
        default_fsr = [{
            'attributes': {
                'EPI_NAME': 'Sample Local Environmental Plan 2010',
                'LGA_NAME': 'SAMPLETOWN',
                'CURRENCY_DATE': 1735689600000,
                'COMMENCED_DATE': 1704067200000,
                'FSR': 2.5,
                'LABEL': '2.5:1',
            },
            'geometry': {'rings': self.full_cover},
        }]

        layer_map = {
            '/NSW_Geocoded_Addressing_Theme/MapServer/1/query': default_addr if addresses is None else addresses,
            '/NSW_Land_Parcel_Property_Theme/MapServer/8/query': default_lots if lots is None else lots,
            '/Planning_Portal_Principal_Planning/MapServer/19/query': default_zone if zone is None else zone,
            '/Planning_Portal_Principal_Planning/MapServer/14/query': default_height if height is None else height,
            '/Planning_Portal_Principal_Planning/MapServer/11/query': default_fsr if fsr is None else fsr,
            '/Planning_Portal_Principal_Planning/MapServer/16/query': [] if heritage is None else heritage,
            '/Planning_Portal_Hazard/MapServer/230/query': [] if flood is None else flood,
        }

        if flood_nearby is None:
            flood_nearby = ['Sample Local Environmental Plan 2010']
        layer_map['/Planning_Portal_Principal_Planning/MapServer/13/query'] = height_additional or []
        layer_map['/Planning_Portal_Principal_Planning/MapServer/221/query'] = state_heritage or []

        def transport(req):
            url = req.full_url
            if 'distance=' in url:
                self.assertNotIn('returnDistinctValues', url)
                if isinstance(flood_nearby, Exception):
                    raise flood_nearby
                return _json_bytes({'features': [{'attributes': {'EPI_NAME': n}} for n in flood_nearby]})
            for needle, value in layer_map.items():
                if needle in url:
                    if '/221/' in needle:
                        self.assertNotIn('EPI_NAME', url)
                    if isinstance(value, Exception):
                        raise value
                    return _json_bytes({'features': value})
            raise AssertionError(f'Unexpected request URL: {url}')

        return transport

class NswScreenTests(NswScreenTestBase):
    def test_public_data_keeps_layers_backward_compatible_and_adds_screening_layers(self):
        self.assertEqual(LAYERS, ('zone', 'height', 'fsr'))
        self.assertEqual(SCREENING_LAYERS, ('zone', 'height', 'fsr', 'heritage', 'flood'))

    def test_single_address_full_5_layer_pipeline_with_boundary_touch_and_stage1_report(self):
        seen_urls: list[str] = []
        base_transport = self._make_transport()

        def spy_transport(req):
            seen_urls.append(req.full_url)
            return base_transport(req)

        client = PublicData(self.cache, spy_transport)
        result = screen_address(
            client,
            '10 Example Street, Sampletown',
            as_of=self.as_of,
            purpose='Housing',
            out_dir=self.out,
        )

        self.assertEqual(result['status'], 'screened')
        self.assertFalse(result['synthetic'])
        self.assertFalse(result['delivery_blocked'])
        self.assertEqual(result['provenance']['verification'], 'not_verified')
        self.assertFalse(result['provenance']['release_ready'])
        self.assertEqual(result['jurisdiction'], 'NSW-SAMPLETOWN')
        self.assertEqual(result['parcel_ids'], ['10//DP900001'])
        self.assertFalse(result['strata'])

        # Schema-valid G1 screening result and round-trippable CasePack.
        self.assertTrue(validator('result').is_valid(result['screening']))
        pack = casepack_from_dict(result['casepack'])
        self.assertEqual(pack.jurisdiction.code, 'NSW-SAMPLETOWN')

        # Boundary touch on height resolved to material 20 m while preserving 24 m touch note.
        self.assertEqual(result['layers']['height']['status'], 'candidate_with_boundary_touch')
        height_ctrl = self._control(result, 'height')
        self.assertEqual(height_ctrl['status'], ControlStatus.CONSISTENT)
        self.assertIn('20 m', height_ctrl['detail'])
        self.assertIn('boundary_touch', height_ctrl['detail'])
        self.assertIn('24 m', height_ctrl['detail'])

        # Heritage and flood confirmed_absent with s10.7 disclaimer.
        for name in ('heritage', 'flood'):
            ctrl = self._control(result, name)
            self.assertEqual(ctrl['status'], ControlStatus.CONSISTENT)
            self.assertIn('Confirmed not mapped', ctrl['detail'])
            self.assertIn('s10.7', ctrl['detail'])

        self.assertEqual(result['options'][0]['status'], OptionStatus.WORTH_INVESTIGATING)

        # Stage 1 report bundle + JSON audit outputs written cleanly.
        self.assertIsNotNone(result['report'])
        expected_files = {
            'screening.json', 'casepack.json', 'observations.json',
            PDF_NAME, JSON_NAME, CSV_NAME,
        }
        self.assertTrue(expected_files <= set(result['files']))
        for name in expected_files:
            self.assertTrue((self.out / name).is_file(), f'Missing {name}')

        pdf = (self.out / PDF_NAME).read_bytes()
        self.assertTrue(pdf.startswith(b'%PDF-1.4'))
        self.assertIn(result['report']['report_id'].encode(), pdf)
        self.assertNotIn(b'Synthetic data', pdf)

        addr_match = json.loads((self.out / JSON_NAME).read_text())
        self.assertFalse(addr_match['synthetic'])
        self.assertEqual(addr_match['report_id'], result['report']['report_id'])
        self.assertEqual(addr_match['revision'], result['revision'])
        self.assertEqual(addr_match['parcels'], ['10//DP900001'])

        with (self.out / CSV_NAME).open() as handle:
            rows = list(csv.DictReader(handle))
        self.assertEqual({r['source_id'] for r in rows}, {'NSW-ZONE', 'NSW-HOB', 'NSW-FSR', 'NSW-HERITAGE', 'NSW-SHR', 'NSW-FLOOD'})

        # Verify cadastre point query passed expected fields & WGS84 point geometry.
        lot_url = next(u for u in seen_urls if '/MapServer/8/query' in u)
        qs = parse_qs(urlparse(lot_url).query)
        self.assertEqual(qs['geometryType'], ['esriGeometryPoint'])
        self.assertEqual(qs['outSR'], ['4326'])
        self.assertIn('hasstratum', qs['outFields'][0])

    def test_strata_detection_via_planlabel_and_hasstratum(self):
        # Case 1: planlabel starts with SP and lotidstring contains /SP.
        sp_lots = [{
            'attributes': {
                'lotidstring': '1//SP12345',
                'planlabel': 'SP12345',
                'planlotarea': 450.0,
                'hasstratum': 0,
                'classsubtype': 1,
                'lastupdate': 1704067200000,
            },
            'geometry': {'rings': self.parcel_rings},
        }]
        client_sp = PublicData(self.cache / 'sp', self._make_transport(lots=sp_lots))
        res_sp = screen_address(client_sp, '10 Example Street, Sampletown', as_of=self.as_of)
        self.assertEqual(res_sp['status'], 'screened')
        self.assertTrue(res_sp['strata'])
        self.assertEqual(res_sp['strata_parcels'], ['1//SP12345'])
        self.assertIn('Strata', res_sp['provenance']['note'])

        # Case 2: DP plan with hasstratum == 1 (WS1_DmC_Boolean: False) is NOT strata.
        torrens_lots = [{
            'attributes': {
                'lotidstring': '5//DP888888',
                'planlabel': 'DP888888',
                'planlotarea': 600.0,
                'hasstratum': 1,
                'classsubtype': 1,
                'lastupdate': 1704067200000,
            },
            'geometry': {'rings': self.parcel_rings},
        }]
        client_t = PublicData(self.cache / 'torrens', self._make_transport(lots=torrens_lots))
        res_t = screen_address(client_t, '10 Example Street, Sampletown', as_of=self.as_of)
        self.assertEqual(res_t['status'], 'screened')
        self.assertFalse(res_t['strata'])

        # Case 3: DP plan with hasstratum == 2 (WS1_DmC_Boolean: True) IS stratum.
        stratum_lots = [{
            'attributes': {
                'lotidstring': '5//DP888888',
                'planlabel': 'DP888888',
                'planlotarea': 600.0,
                'hasstratum': 2,
                'classsubtype': 1,
                'lastupdate': 1704067200000,
            },
            'geometry': {'rings': self.parcel_rings},
        }]
        client_st = PublicData(self.cache / 'st', self._make_transport(lots=stratum_lots))
        res_st = screen_address(client_st, '10 Example Street, Sampletown', as_of=self.as_of)
        self.assertEqual(res_st['status'], 'screened')
        self.assertTrue(res_st['strata'])
        self.assertEqual(res_st['strata_parcels'], ['5//DP888888'])

    def test_ambiguous_address_returns_confirmation_required_without_guessing(self):
        ambiguous = [
            {
                'attributes': {'address': '10 EXAMPLE STREET, SAMPLETOWN NSW 2750', 'housenumber': '10', 'gurasid': 1, 'lastupdate': 0},
                'geometry': {'x': 150.6905, 'y': -33.7495},
            },
            {
                'attributes': {'address': '10 EXAMPLE STREET, OTHERTOWN NSW 2150', 'housenumber': '10', 'gurasid': 2, 'lastupdate': 0},
                'geometry': {'x': 151.0010, 'y': -33.8150},
            },
        ]
        client = PublicData(self.cache, self._make_transport(addresses=ambiguous))
        result = screen_address(client, '10 Example Street', as_of=self.as_of, out_dir=self.out)
        self.assertEqual(result['status'], 'confirmation_required')
        self.assertTrue(result['delivery_blocked'])
        self.assertEqual(len(result['candidates']), 2)
        self.assertIsNone(result['report'])
        # Only geocoder was called; never guessed and never queried cadastre or EPI layers.
        self.assertEqual(len(client.events), 1)
        self.assertFalse((self.out / PDF_NAME).exists())

    def test_unknown_address_returns_not_found(self):
        client = PublicData(self.cache, self._make_transport(addresses=[]))
        result = screen_address(client, '999 Nonexistent Road, Nowhere', as_of=self.as_of)
        self.assertEqual(result['status'], 'not_found')
        self.assertTrue(result['delivery_blocked'])
        self.assertEqual(result['candidates'], [])

    def test_flood_and_heritage_api_timeout_sets_unknown_and_blocks_delivery(self):
        for failing_layer, control_name in (('flood', 'flood'), ('heritage', 'heritage')):
            with self.subTest(failing_layer=failing_layer):
                kwargs = {failing_layer: TimeoutError('simulated timeout')}
                out_sub = self.out / failing_layer
                client = PublicData(self.cache / failing_layer, self._make_transport(**kwargs))
                result = screen_address(
                    client,
                    '10 Example Street, Sampletown',
                    as_of=self.as_of,
                    out_dir=out_sub,
                )
                self.assertEqual(result['status'], 'screened')
                self.assertTrue(result['delivery_blocked'])
                self.assertIn(f'Critical check unavailable: {control_name}', result['block_reasons'])

                ctrl = self._control(result, control_name)
                self.assertEqual(ctrl['status'], ControlStatus.UNKNOWN)
                self.assertIn('source_error', ctrl['detail'])
                self.assertNotIn('Confirmed not mapped', ctrl['detail'])

                self.assertEqual(result['options'][0]['status'], OptionStatus.CONDITIONAL_ON_UNKNOWN)
                self.assertEqual(result['options'][0]['missing'], [control_name])
                self.assertTrue(validator('result').is_valid(result['screening']))

                # Audit files written, but Stage 1 PDF bundle NOT emitted when delivery is blocked.
                self.assertTrue((out_sub / 'screening.json').is_file())
                self.assertTrue((out_sub / 'observations.json').is_file())
                self.assertIsNone(result['report'])
                self.assertFalse((out_sub / PDF_NAME).exists())

    def test_genuine_split_height_control_surfaces_conflict_honestly(self):
        split_height = [
            {
                'attributes': {
                    'EPI_NAME': 'Sample Local Environmental Plan 2010',
                    'LGA_NAME': 'SAMPLETOWN',
                    'CURRENCY_DATE': 1735689600000,
                    'COMMENCED_DATE': 1704067200000,
                    'MAX_B_H': '20 m',
                    'UNITS': 'm',
                    'MAX_B_H_M': 20,
                    'MAX_B_H_RL': None,
                },
                'geometry': {'rings': rect(150.6895, -33.7505, 150.6906, -33.7485)},
            },
            {
                'attributes': {
                    'EPI_NAME': 'Sample Local Environmental Plan 2010',
                    'LGA_NAME': 'SAMPLETOWN',
                    'CURRENCY_DATE': 1735689600000,
                    'COMMENCED_DATE': 1704067200000,
                    'MAX_B_H': '24 m',
                    'UNITS': 'm',
                    'MAX_B_H_M': 24,
                    'MAX_B_H_RL': None,
                },
                'geometry': {'rings': rect(150.6906, -33.7505, 150.6920, -33.7485)},
            },
        ]
        client = PublicData(self.cache, self._make_transport(height=split_height))
        result = screen_address(
            client,
            '10 Example Street, Sampletown',
            as_of=self.as_of,
            out_dir=self.out,
        )
        self.assertEqual(result['status'], 'screened')
        self.assertFalse(result['delivery_blocked'])
        self.assertEqual(result['layers']['height']['status'], 'split_control')

        height_ctrl = self._control(result, 'height')
        self.assertEqual(height_ctrl['status'], ControlStatus.CONFLICT)
        self.assertEqual(height_ctrl['sources'], ['NSW-HOB-1', 'NSW-HOB-2'])
        self.assertIn('20 m', height_ctrl['detail'])
        self.assertIn('24 m', height_ctrl['detail'])
        self.assertIn('60.0%', height_ctrl['detail'])
        self.assertIn('40.0%', height_ctrl['detail'])

        opt = result['options'][0]
        self.assertEqual(opt['status'], OptionStatus.CONDITIONAL_ON_CONFLICT)
        self.assertEqual(opt['holding'], ['height'])
        self.assertTrue(validator('result').is_valid(result['screening']))

        # Stage 1 report carries Hold recommendation and cites both split sources.
        pdf = (self.out / PDF_NAME).read_bytes()
        self.assertIn(b'Hold: sources conflict on a required control', pdf)

    def test_sql_injection_attempts_rejected_with_value_error(self):
        client = PublicData(self.cache, self._make_transport())
        malicious_queries = [
            "10 EXAMPLE ST' OR '1'='1",
            "10 EXAMPLE ST; DROP TABLE lots",
            "10 EXAMPLE ST -- comment",
            "10 EXAMPLE%",
            "10 EXAMPLE_ST",
            "",
            "   ",
        ]
        for bad in malicious_queries:
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    validate_address_query(bad)
                with self.assertRaises(ValueError):
                    client.address_candidates(bad)
                with self.assertRaises(ValueError):
                    screen_address(client, bad, as_of=self.as_of)
        # Zero network requests were issued.
        self.assertEqual(client.events, [])

    def test_cli_rejects_sql_injection_with_exit_2(self):
        proc = subprocess.run(
            [
                sys.executable, '-B', '-m', 'aiyo_au_nsw_feasibility_report.workflows.screen',
                "10 EXAMPLE ST' OR 1=1",
                '--out', str(self.out),
                '--as-of', self.as_of,
            ],
            cwd=SRC,
            text=True,
            capture_output=True,
        )
        self.assertEqual(proc.returncode, 2)
        self.assertEqual(proc.stdout, '')
        self.assertIn('Invalid screening request', proc.stderr)

    def test_fsr_numeric_priority_and_cumulative_heritage_overlays(self):
        fsr_with_code = [{
            'attributes': {
                'EPI_NAME': 'Sample LEP 2012', 'LGA_NAME': 'SAMPLETOWN',
                'CURRENCY_DATE': 1704067200000, 'COMMENCED_DATE': 1672531200000,
                'FSR': 6.0, 'LABEL': 'AA1',
            },
            'geometry': {'rings': self.full_cover},
        }]
        cumulative_heritage = [
            {
                'attributes': {
                    'EPI_NAME': 'Sample LEP 2012', 'LGA_NAME': 'SAMPLETOWN',
                    'CURRENCY_DATE': 1704067200000, 'COMMENCED_DATE': 1672531200000,
                    'LAY_CLASS': 'Conservation Area - General', 'H_ID': 'C1',
                    'H_NAME': 'Town Centre HCA', 'SIG': 'Local', 'LEGIS_REF_CLAUSE': '5.10',
                },
                'geometry': {'rings': self.full_cover},
            },
            {
                'attributes': {
                    'EPI_NAME': 'Sample LEP 2012', 'LGA_NAME': 'SAMPLETOWN',
                    'CURRENCY_DATE': 1704067200000, 'COMMENCED_DATE': 1672531200000,
                    'LAY_CLASS': 'Item - General', 'H_ID': 'I12',
                    'H_NAME': 'Historic Hall', 'SIG': 'State', 'LEGIS_REF_CLAUSE': '5.10',
                },
                'geometry': {'rings': self.full_cover},
            },
        ]
        client = PublicData(self.cache / 'cum', self._make_transport(fsr=fsr_with_code, heritage=cumulative_heritage))
        result = screen_address(client, '10 Example Street, Sampletown', as_of=self.as_of)
        fsr_ctrl = self._control(result, 'fsr')
        self.assertEqual(fsr_ctrl['status'], ControlStatus.CONSISTENT)
        self.assertIn('6.0:1 (map code AA1)', fsr_ctrl['detail'])
        her_ctrl = self._control(result, 'heritage')
        self.assertEqual(her_ctrl['status'], ControlStatus.CONSISTENT)
        self.assertIn('Town Centre HCA', her_ctrl['detail'])
        self.assertIn('Historic Hall', her_ctrl['detail'])
        self.assertEqual(result['options'][0]['status'], OptionStatus.WORTH_INVESTIGATING)


    def _screen(self, name, **kwargs):
        client = PublicData(self.cache / name, self._make_transport(**kwargs))
        return screen_address(client, '10 Example Street, Sampletown', as_of=self.as_of,
                              out_dir=self.out / name)

    def _area(self, rings, **attrs):
        return [{'attributes': {'EPI_NAME': 'Sample Local Environmental Plan 2010',
                                'LABEL': 'Area 2', 'LEGIS_REF_CLAUSE': 'Clause 4.3', **attrs},
                 'geometry': {'rings': rings}}]

    def test_flood_map_gap_is_delivered_with_a_notice_and_never_reads_as_clear(self):
        for name, nearby in (('none', []), ('other', ['Another LEP 2012'])):
            with self.subTest(name):
                result = self._screen(name, flood_nearby=nearby)
                ctrl = self._control(result, 'flood')
                self.assertEqual(ctrl['status'], ControlStatus.UNKNOWN)
                self.assertNotIn('Confirmed not mapped', ctrl['detail'])
                self.assertFalse(result['delivery_blocked'])
                self.assertEqual(result['options'][0]['status'], OptionStatus.CONDITIONAL_ON_UNKNOWN)
                pdf = (self.out / name / PDF_NAME).read_bytes()
                self.assertIn(b'*** FLOOD NOT CHECKED ***', pdf)
                self.assertTrue(validator('result').is_valid(result['screening']))

    def test_failed_flood_coverage_query_still_blocks(self):
        result = self._screen('drop', flood_nearby=IncompleteRead(b''))
        self.assertEqual(result['block_reasons'], ['Critical check unavailable: flood'])
        self.assertIsNone(result['report'])

    def test_penrith_flood_gap_links_the_references(self):
        zone = [{
            'attributes': {'LABEL': 'R2', 'LGA_NAME': 'PENRITH'},
            'geometry': {'rings': self.full_cover},
        }]
        result = self._screen('penrith', zone=zone, flood_nearby=[])
        self.assertIn('PENRITH-S10-7', self._control(result, 'flood')['sources'])
        pdf = (self.out / 'penrith' / PDF_NAME).read_bytes()
        self.assertIn(b'penrith-cbd-detailed-overland-flow-flood-study-report-pdf', pdf)
        self.assertIn(b'planning-certificates', pdf)

    def test_additional_height_area_blocks_and_cites_clause(self):
        area = self._area(self.full_cover)
        for name, height, base in (('empty', [], 'none'), ('base', None, '20 m'),
                                   ('drop', TimeoutError('slow'), 'not retrieved')):
            with self.subTest(name):
                result = self._screen(name, height=height, height_additional=area)
                ctrl = self._control(result, 'height')
                self.assertEqual(ctrl['status'], ControlStatus.UNKNOWN)
                self.assertIn('Area 2, Clause 4.3', ctrl['detail'])
                self.assertIn(f'base map height: {base}', ctrl['detail'])
                self.assertTrue(result['delivery_blocked'])
                source = next(s for s in result['casepack']['sources'] if s['source_id'] == 'NSW-HOB-ADD')
                self.assertEqual(source['clause'], 'Clause 4.3')
                self.assertTrue(source['url'].endswith('/13/query'))
                self.assertTrue(validator('result').is_valid(result['screening']))

    def test_additional_height_failure_blocks_and_boundary_touch_does_not(self):
        result = self._screen('failed', height_additional=TimeoutError('slow'))
        self.assertEqual(self._control(result, 'height')['status'], ControlStatus.UNKNOWN)
        touch = self._area(rect(150.6910, -33.7505, 150.6920, -33.7485))
        result = self._screen('touch', height_additional=touch)
        self.assertEqual(self._control(result, 'height')['status'], ControlStatus.CONSISTENT)
        self.assertFalse(result['delivery_blocked'])

    def test_additional_height_keeps_existing_conflict(self):
        split = [{'attributes': {'MAX_B_H': f'{m} m', 'UNITS': 'm'}, 'geometry': {'rings': r}}
                 for m, r in ((20, rect(150.6895, -33.7505, 150.6906, -33.7485)),
                              (24, rect(150.6906, -33.7505, 150.6920, -33.7485)))]
        ctrl = self._control(self._screen('split', height=split,
                                          height_additional=self._area(self.full_cover)), 'height')
        self.assertEqual(ctrl['status'], ControlStatus.CONFLICT)
        for text in ('20 m', '24 m', 'Area 2'):
            self.assertIn(text, ctrl['detail'])

    def _heritage(self, lay_class, h_id, name, sig='Local', rings=None):
        return {'attributes': {'EPI_NAME': 'Sample Local Environmental Plan 2010',
                               'LAY_CLASS': lay_class, 'H_ID': h_id, 'H_NAME': name, 'SIG': sig},
                'geometry': {'rings': rings or self.full_cover}}

    def _register(self, rings=None):
        return [{'attributes': {'ITEMNAME': 'Grand Hotel', 'LISTING': 'SHR', 'LISTINGNO': '00999'},
                 'geometry': {'rings': rings or self.full_cover}}]

    def test_heritage_items_lead_conservation_areas_and_none_are_dropped(self):
        touch = rect(150.6910, -33.7505, 150.6920, -33.7485)
        result = self._screen('items', heritage=[
            self._heritage('Conservation Area - General', 'C1', 'Town Centre'),
            self._heritage('Item - General', 'I1', 'Old Theatre'),
            self._heritage('Item - General', 'I2', 'Old Hall'),
            self._heritage('Item - General', 'I3', 'Corridor', rings=touch)])
        detail = self._control(result, 'heritage')['detail']
        self.assertLess(detail.index('I2'), detail.index('C1'))
        self.assertLess(detail.index('I1'), detail.index('C1'))
        self.assertIn('I3: Corridor', detail)
        self.assertIn('CRITICAL LIMIT: listed heritage item on the lot', detail)
        self.assertNotIn('State Heritage Register', detail)

    def test_conservation_area_or_touching_item_alone_is_not_flagged_as_an_item(self):
        touch = rect(150.6910, -33.7505, 150.6920, -33.7485)
        result = self._screen('area', state_heritage=self._register(touch), heritage=[
            self._heritage('Conservation Area - General', 'C1', 'Town Centre'),
            self._heritage('Item - General', 'I3', 'Corridor', rings=touch)])
        ctrl = self._control(result, 'heritage')
        self.assertEqual(ctrl['status'], ControlStatus.CONSISTENT)
        self.assertNotIn('CRITICAL LIMIT', ctrl['detail'])
        self.assertIn('00999: Grand Hotel', ctrl['detail'])

    def test_state_heritage_register_leads_and_is_cited(self):
        area = [self._heritage('Conservation Area - General', 'C1', 'Town Centre')]
        for name, epi in (('with_epi', area), ('register_only', [])):
            with self.subTest(name):
                result = self._screen(name, heritage=epi, state_heritage=self._register())
                ctrl = self._control(result, 'heritage')
                self.assertEqual(ctrl['status'], ControlStatus.CONSISTENT)
                self.assertTrue(ctrl['detail'].startswith('Confirmed: State Heritage Register 00999: Grand Hotel'))
                self.assertIn('CRITICAL LIMIT: State Heritage Register', ctrl['detail'])
                self.assertIn('NSW-SHR', ctrl['sources'])
                self.assertTrue(validator('result').is_valid(result['screening']))

    def test_either_heritage_source_failing_blocks_delivery(self):
        item = [self._heritage('Item - General', 'I1', 'Old Theatre')]
        for name, kwargs, kept in (
                ('register', dict(heritage=item, state_heritage=TimeoutError()), 'Old Theatre'),
                ('epi', dict(heritage=TimeoutError(), state_heritage=self._register()), 'Grand Hotel')):
            with self.subTest(name):
                result = self._screen(name, **kwargs)
                ctrl = self._control(result, 'heritage')
                self.assertEqual(ctrl['status'], ControlStatus.UNKNOWN)
                self.assertIn(kept, ctrl['detail'])
                self.assertIn('Critical check unavailable: heritage', result['block_reasons'])

    def test_dropped_connection_is_a_source_failure_not_a_crash(self):
        result = self._screen('layer', heritage=IncompleteRead(b'part'))
        self.assertEqual(self._control(result, 'heritage')['status'], ControlStatus.UNKNOWN)
        self.assertTrue(result['delivery_blocked'])

        def dropped(_request):
            raise IncompleteRead(b'')
        result = screen_address(PublicData(self.cache / 'geo', dropped),
                                '10 Example Street, Sampletown', as_of=self.as_of)
        self.assertEqual(result['status'], 'source_unavailable')


if __name__ == '__main__':
    unittest.main()
