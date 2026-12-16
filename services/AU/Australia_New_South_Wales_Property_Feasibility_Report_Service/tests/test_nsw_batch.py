"""Offline synthetic tests for NSW batch screening and blind cross-check scoring."""
from __future__ import annotations

import csv
import json
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest
from urllib.parse import parse_qs, urlparse

SRC = Path(__file__).resolve().parents[1] / 'src' / 'aiyo_au_nsw_feasibility_report'

from aiyo_au_nsw_feasibility_report.workflows.batch_screen import (
    _summarize_controls,
    AI_CROSSCHECK_BLOCKER,
    CROSSCHECK_CSV_COLUMNS,
    run_batch,
    score_crosscheck,
)
from aiyo_au_nsw_shared.functions.public_data import PublicData
from aiyo_au_nsw_feasibility_report.reports.domain import PDF_NAME


def _rect(x0: float, y0: float, x1: float, y1: float) -> list:
    pts = [[x0, y0], [x1, y0], [x1, y1], [x0, y1], [x0, y0]]
    return [list(reversed(pts))]


def _json_bytes(payload: dict) -> bytes:
    return json.dumps(payload).encode('utf-8')


def _build_10_case_fixture():
    """Return (entries, transport) for 10 unique synthetic NSW addresses."""
    specs = [
        # (case_id, query, canonical, parcel_id, plan, hasstratum, tags, flags)
        ('NSW-01', '10 ALPHA STREET SAMPLETOWN', '10 ALPHA STREET SAMPLETOWN', '1//DP910001', 'DP910001', 1,
         ['single_dwelling', 'clean'], {}),
        ('NSW-02', '12 BETA ROAD SAMPLETOWN', '12 BETA ROAD SAMPLETOWN', '2//DP910002', 'DP910002', 1,
         ['secondary_dwelling', 'flood'], {'flood': True}),
        ('NSW-03', '14 GAMMA AVENUE SAMPLETOWN', '14 GAMMA AVENUE SAMPLETOWN', '3//DP910003', 'DP910003', 1,
         ['dual_occupancy', 'heritage'], {'heritage': True}),
        ('NSW-04', '16 DELTA PARADE SAMPLETOWN', '16 DELTA PARADE SAMPLETOWN', '4//SP910004', 'SP910004', 0,
         ['townhouse', 'strata'], {}),
        ('NSW-05', '18 EPSILON STREET SAMPLETOWN', '18 EPSILON STREET SAMPLETOWN', '5//SP910005', 'SP910005', 0,
         ['apartment', 'strata', 'flood'], {'flood': True}),
        ('NSW-06', '20 ZETA LANE SAMPLETOWN', '20 ZETA LANE SAMPLETOWN', '6//DP910006', 'DP910006', 1,
         ['shop_top_housing', 'heritage'], {'heritage': True}),
        ('NSW-07', '22 ETA CIRCUIT SAMPLETOWN', '22 ETA CIRCUIT SAMPLETOWN', '7//DP910007', 'DP910007', 2,
         ['apartment', 'strata', 'split_height'], {'split_height': True}),
        ('NSW-08', '24 THETA CLOSE SAMPLETOWN', '24 THETA CLOSE SAMPLETOWN', '8//DP910008', 'DP910008', 1,
         ['townhouse', 'clean'], {}),
        ('NSW-09', '26 IOTA CRESCENT SAMPLETOWN', '26 IOTA CRESCENT SAMPLETOWN', '9//DP910009', 'DP910009', 1,
         ['single_dwelling', 'flood', 'heritage'], {'flood': True, 'heritage': True}),
        ('NSW-10', '28 KAPPA STREET SAMPLETOWN', '28 KAPPA STREET SAMPLETOWN', '10//SP910010', 'SP910010', 0,
         ['dual_occupancy', 'strata'], {}),
    ]

    entries: list[dict] = []
    by_query: dict[str, dict] = {}
    by_lon: dict[str, dict] = {}

    for idx, (cid, query, canonical, parcel_id, plan, hasstratum, tags, flags) in enumerate(specs, start=1):
        lon = round(150.7000 + idx * 0.01, 4)
        lat = -33.7500
        parcel_rings = _rect(lon - 0.0005, lat - 0.0005, lon + 0.0005, lat + 0.0005)
        full_cover = _rect(lon - 0.0010, lat - 0.0010, lon + 0.0010, lat + 0.0010)
        info = {
            'case_id': cid,
            'query': query,
            'canonical': canonical,
            'parcel_id': parcel_id,
            'plan': plan,
            'hasstratum': hasstratum,
            'lon': lon,
            'lat': lat,
            'parcel_rings': parcel_rings,
            'full_cover': full_cover,
            'flags': flags,
        }
        entries.append({
            'case_id': cid,
            'query': query,
            'scenario_tags': tags,
        })
        by_query[query] = info
        by_lon[f'{lon:.4f}'] = info

    def _find_by_geometry(qs: dict) -> dict:
        geom = json.loads(qs['geometry'][0])
        if 'x' in geom:
            key = f"{float(geom['x']):.4f}"
            return by_lon[key]
        ring = geom['rings'][0]
        cx = sum(pt[0] for pt in ring[:-1]) / (len(ring) - 1)
        key = f'{cx:.4f}'
        return by_lon[key]

    def transport(req):
        url = req.full_url
        qs = parse_qs(urlparse(url).query)

        if '/NSW_Geocoded_Addressing_Theme/MapServer/1/query' in url:
            where = qs['where'][0]
            # where format: address LIKE '<QUERY>%'
            q = where.split("'", 2)[1].rstrip('%')
            info = by_query[q]
            return _json_bytes({
                'features': [{
                    'attributes': {
                        'address': info['canonical'],
                        'housenumber': info['canonical'].split()[0],
                        'gurasid': 800000 + int(info['case_id'].split('-')[1]),
                        'lastupdate': 1704067200000,
                    },
                    'geometry': {'x': info['lon'], 'y': info['lat']},
                }],
            })

        info = _find_by_geometry(qs)

        if '/NSW_Land_Parcel_Property_Theme/MapServer/8/query' in url:
            return _json_bytes({
                'features': [{
                    'attributes': {
                        'lotidstring': info['parcel_id'],
                        'planlabel': info['plan'],
                        'planlotarea': 750.0,
                        'hasstratum': info['hasstratum'],
                        'classsubtype': 1,
                        'lastupdate': 1704067200000,
                    },
                    'geometry': {'rings': info['parcel_rings']},
                }],
            })

        if '/Planning_Portal_Principal_Planning/MapServer/19/query' in url:
            return _json_bytes({
                'features': [{
                    'attributes': {
                        'EPI_NAME': 'Sample LEP 2010',
                        'LGA_NAME': 'SAMPLETOWN',
                        'CURRENCY_DATE': 1735689600000,
                        'COMMENCED_DATE': 1704067200000,
                        'LABEL': 'R4',
                        'PURPOSE': 'High Density Residential',
                    },
                    'geometry': {'rings': info['full_cover']},
                }],
            })

        if '/Planning_Portal_Principal_Planning/MapServer/14/query' in url:
            if info['flags'].get('split_height'):
                lon = info['lon']
                lat = info['lat']
                return _json_bytes({
                    'features': [
                        {
                            'attributes': {
                                'EPI_NAME': 'Sample LEP 2010',
                                'LGA_NAME': 'SAMPLETOWN',
                                'CURRENCY_DATE': 1735689600000,
                                'COMMENCED_DATE': 1704067200000,
                                'MAX_B_H': '18 m',
                                'UNITS': 'm',
                                'MAX_B_H_M': 18,
                                'MAX_B_H_RL': None,
                            },
                            'geometry': {'rings': _rect(lon - 0.0010, lat - 0.0010, lon, lat + 0.0010)},
                        },
                        {
                            'attributes': {
                                'EPI_NAME': 'Sample LEP 2010',
                                'LGA_NAME': 'SAMPLETOWN',
                                'CURRENCY_DATE': 1735689600000,
                                'COMMENCED_DATE': 1704067200000,
                                'MAX_B_H': '24 m',
                                'UNITS': 'm',
                                'MAX_B_H_M': 24,
                                'MAX_B_H_RL': None,
                            },
                            'geometry': {'rings': _rect(lon, lat - 0.0010, lon + 0.0010, lat + 0.0010)},
                        },
                    ],
                })
            return _json_bytes({
                'features': [{
                    'attributes': {
                        'EPI_NAME': 'Sample LEP 2010',
                        'LGA_NAME': 'SAMPLETOWN',
                        'CURRENCY_DATE': 1735689600000,
                        'COMMENCED_DATE': 1704067200000,
                        'MAX_B_H': '18 m',
                        'UNITS': 'm',
                        'MAX_B_H_M': 18,
                        'MAX_B_H_RL': None,
                    },
                    'geometry': {'rings': info['full_cover']},
                }],
            })

        if '/Planning_Portal_Principal_Planning/MapServer/11/query' in url:
            return _json_bytes({
                'features': [{
                    'attributes': {
                        'EPI_NAME': 'Sample LEP 2010',
                        'LGA_NAME': 'SAMPLETOWN',
                        'CURRENCY_DATE': 1735689600000,
                        'COMMENCED_DATE': 1704067200000,
                        'FSR': 1.5,
                        'LABEL': '1.5:1',
                    },
                    'geometry': {'rings': info['full_cover']},
                }],
            })

        if '/Planning_Portal_Principal_Planning/MapServer/16/query' in url:
            if info['flags'].get('heritage'):
                return _json_bytes({
                    'features': [{
                        'attributes': {
                            'EPI_NAME': 'Sample LEP 2010',
                            'LGA_NAME': 'SAMPLETOWN',
                            'CURRENCY_DATE': 1735689600000,
                            'COMMENCED_DATE': 1704067200000,
                            'LAY_CLASS': 'Heritage Conservation Area',
                            'H_ID': 'C1',
                            'H_NAME': 'Old Town Precinct',
                            'SIG': 'Local',
                            'LEGIS_REF_CLAUSE': 'Clause 5.10',
                        },
                        'geometry': {'rings': info['full_cover']},
                    }],
                })
            return _json_bytes({'features': []})

        if any(f'/Planning_Portal_Principal_Planning/MapServer/{n}/query' in url for n in (13, 221)):
            return _json_bytes({'features': []})

        if 'distance' in qs:
            return _json_bytes({'features': [{'attributes': {'EPI_NAME': 'Sample LEP 2010'}}]})

        if '/Planning_Portal_Hazard/MapServer/230/query' in url:
            if info['flags'].get('flood'):
                return _json_bytes({
                    'features': [{
                        'attributes': {
                            'EPI_NAME': 'Sample LEP 2010',
                            'LGA_NAME': 'SAMPLETOWN',
                            'CURRENCY_DATE': 1735689600000,
                            'COMMENCED_DATE': 1704067200000,
                            'LAY_CLASS': 'Flood Planning Area',
                            'COMMENT': '1% AEP flood planning area',
                        },
                        'geometry': {'rings': info['full_cover']},
                    }],
                })
            return _json_bytes({'features': []})

        raise AssertionError(f'Unexpected URL: {url}')

    return entries, transport


def _perfect_judgements_from_summary(batch_summary: dict, template: dict, *, governance: dict | None = None) -> dict:
    """Build a completed judgements payload matching batch_summary verdicts."""
    by_id = {c['case_id']: c for c in batch_summary['cases']}
    cases: list[dict] = []
    for row in template['cases']:
        actual = by_id[row['case_id']]
        ctrl_status = {c['name']: c['status'] for c in actual['controls']}
        primary_opt = actual['options'][0]['status']
        cases.append({
            **row,
            'expected_zoning_status': ctrl_status['zoning'],
            'expected_height_status': ctrl_status['height'],
            'expected_fsr_status': ctrl_status['fsr'],
            'expected_heritage_status': ctrl_status['heritage'],
            'expected_flood_status': ctrl_status['flood'],
            'expected_primary_option': primary_opt,
            'expected_delivery_blocked': actual['delivery_blocked'],
            'reviewer_notes': 'blind verification complete',
        })
    return {
        'version': template['version'],
        'as_of': template['as_of'],
        'governance': governance or {},
        'cases': cases,
    }


class NswBatchScreenTests(unittest.TestCase):
    def setUp(self):
        self.temp = TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.cache = self.root / 'cache'
        self.out = self.root / 'batch_out'
        self.as_of = '2026-12-15'
        self.entries, self.transport = _build_10_case_fixture()

    def test_run_batch_10_addresses_emits_summary_and_blind_templates_and_uses_cache(self):
        client = PublicData(self.cache, self.transport)
        summary = run_batch(
            client,
            self.entries,
            as_of=self.as_of,
            out_dir=self.out,
            generate_reports=True,
        )

        self.assertEqual(summary['case_count'], 10)
        self.assertEqual(summary['status_counts'], {'screened': 10})
        self.assertFalse(summary['commercial_release_ready'])
        self.assertEqual(summary['metrics']['network'], 97)  # 10 * (addr + lot + 5 layers + extra height + state register) + 7 flood misses
        self.assertEqual(summary['metrics']['cache_hits'], 0)
        self.assertGreater(summary['metrics']['bytes'], 0)

        # Verify strata, flood, heritage and split-height conflict detection.
        by_id = {c['case_id']: c for c in summary['cases']}
        self.assertTrue(by_id['NSW-04']['strata'])
        self.assertTrue(by_id['NSW-05']['strata'])
        self.assertTrue(by_id['NSW-07']['strata'])  # hasstratum == 2
        self.assertFalse(by_id['NSW-01']['strata'])

        flood_ctrl = next(c for c in by_id['NSW-02']['controls'] if c['name'] == 'flood')
        self.assertIn('Flood Planning Area', flood_ctrl['value'])
        heritage_ctrl = next(c for c in by_id['NSW-03']['controls'] if c['name'] == 'heritage')
        self.assertIn('Heritage Conservation Area', heritage_ctrl['value'])
        height_conflict = next(c for c in by_id['NSW-07']['controls'] if c['name'] == 'height')
        self.assertEqual(height_conflict['status'], 'conflict')
        self.assertEqual(by_id['NSW-07']['options'][0]['status'], 'conditional_on_conflict')

        # Reports generated when generate_reports=True.
        self.assertTrue((self.out / 'cases' / 'NSW-01' / PDF_NAME).is_file())
        self.assertTrue((self.out / 'batch_summary.json').is_file())
        self.assertTrue((self.out / 'crosscheck_template.json').is_file())
        self.assertTrue((self.out / 'crosscheck_sheet.csv').is_file())

        # Verify blind template contains NO AIYO verdicts and has BLANK reviewer fields.
        template = json.loads((self.out / 'crosscheck_template.json').read_text(encoding='utf-8'))
        self.assertEqual(len(template['cases']), 10)
        blank_fields = (
            'expected_zoning_status',
            'expected_height_status',
            'expected_fsr_status',
            'expected_heritage_status',
            'expected_flood_status',
            'expected_primary_option',
            'expected_delivery_blocked',
            'reviewer_notes',
        )
        forbidden_verdict_keys = {'controls', 'options', 'delivery_blocked', 'layer_statuses', 'strata', 'status'}
        for row in template['cases']:
            self.assertTrue(row['parcel_ids'])
            self.assertTrue(row['scenario_tags'])
            self.assertFalse(forbidden_verdict_keys & set(row.keys()))
            for col in blank_fields:
                self.assertEqual(row[col], '')

        with (self.out / 'crosscheck_sheet.csv').open(encoding='utf-8') as handle:
            reader = csv.DictReader(handle)
            self.assertEqual(tuple(reader.fieldnames or ()), CROSSCHECK_CSV_COLUMNS)
            csv_rows = list(reader)
        self.assertEqual(len(csv_rows), 10)
        for row in csv_rows:
            self.assertTrue(row['parcel_ids'])
            self.assertTrue(row['scenario_tags'])
            for col in blank_fields:
                self.assertEqual(row[col], '')

        # Warm second run hits disk cache with zero network requests.
        warm_out = self.root / 'batch_warm'
        warm_summary = run_batch(
            PublicData(self.cache, self.transport),
            self.entries,
            as_of=self.as_of,
            out_dir=warm_out,
            generate_reports=False,
        )
        self.assertEqual(warm_summary['metrics']['network'], 0)
        self.assertEqual(warm_summary['metrics']['cache_hits'], 97)

    def test_summary_value_lists_a_shared_finding_value_once(self):
        result = {
            'controls': [{'name': 'heritage', 'status': 'consistent', 'critical': True, 'detail': ''}],
            'casepack': {'controls': [{'name': 'heritage', 'findings': [
                {'value': 'Item A'}, {'value': 'Item A'}, {'value': 'Item B'}]}]},
        }
        self.assertEqual(_summarize_controls(result)[0]['value'], 'Item A | Item B')

    def test_score_crosscheck_ai_crosscheck_catches_discrepancies_and_blocks_release(self):
        client = PublicData(self.cache, self.transport)
        summary = run_batch(client, self.entries, as_of=self.as_of, out_dir=self.out)
        template = json.loads((self.out / 'crosscheck_template.json').read_text(encoding='utf-8'))

        # Introduce 2 deliberate discrepancies in judgements (1 critical control miss + 1 primary option miss).
        judgements = _perfect_judgements_from_summary(
            summary,
            template,
            governance={
                'independent_planner_id': 'AI-REVIEWER-1',
                'review_date': '2026-12-16',
                'commercial_licence_ref': 'TEST-LIC',
                'release_approver': 'test-approver',
            },
        )
        judgements['cases'][0]['expected_zoning_status'] = 'conflict'  # actual is 'consistent'
        judgements['cases'][1]['expected_primary_option'] = 'likely_excluded'  # actual is 'worth_investigating'

        scored = score_crosscheck(summary, judgements, reviewer_kind='ai_crosscheck')

        # 10 cases * (5 controls + 1 option + 1 delivery_blocked) = 70 total items; 2 mismatches -> 68/70.
        self.assertEqual(scored['sample_size'], 10)
        self.assertEqual(scored['benchmark']['total_items'], 70)
        self.assertEqual(scored['benchmark']['matched_items'], 68)
        self.assertAlmostEqual(scored['agreement_rate'], 68 / 70, places=6)
        self.assertEqual(scored['critical_limit_misses'], 1)
        self.assertEqual(scored['parcel_mismatches'], 0)
        self.assertEqual(scored['cross_account_leaks'], 0)
        self.assertFalse(scored['commercial_release_ready'])
        self.assertIn(AI_CROSSCHECK_BLOCKER, scored['governance_blockers'])

        case_evals = {c['case_id']: c for c in scored['cases']}
        self.assertTrue(any("control 'zoning'" in d for d in case_evals['NSW-01']['discrepancies']))
        self.assertTrue(any("option 'primary_option'" in d for d in case_evals['NSW-02']['discrepancies']))

        # Even with 100% agreement and full governance metadata, ai_crosscheck MUST stay commercial_release_ready=False.
        perfect_judgements = _perfect_judgements_from_summary(
            summary,
            template,
            governance={
                'independent_planner_id': 'AI-DUAL-CHECK',
                'review_date': '2026-12-16',
                'commercial_licence_ref': 'LIC-2026-01',
                'release_approver': 'owner-jason',
            },
        )
        perfect_ai = score_crosscheck(summary, perfect_judgements, reviewer_kind='ai_crosscheck')
        self.assertEqual(perfect_ai['agreement_rate'], 1.0)
        self.assertEqual(perfect_ai['critical_limit_misses'], 0)
        self.assertFalse(perfect_ai['commercial_release_ready'])
        self.assertTrue(perfect_ai['governance']['synthetic'])
        self.assertIn(AI_CROSSCHECK_BLOCKER, perfect_ai['governance_blockers'])

    def test_score_crosscheck_independent_planner_unlocks_commercial_release_when_passing(self):
        client = PublicData(self.cache, self.transport)
        summary = run_batch(client, self.entries, as_of=self.as_of, out_dir=self.out)
        template = json.loads((self.out / 'crosscheck_template.json').read_text(encoding='utf-8'))

        judgements = _perfect_judgements_from_summary(
            summary,
            template,
            governance={
                'independent_planner_id': 'PIA-NSW-2026-042',
                'review_date': '2026-12-16',
                'commercial_licence_ref': 'NSW-DFSI-COMM-2026',
                'release_approver': 'owner-jason',
            },
        )
        scored = score_crosscheck(summary, judgements, reviewer_kind='independent_planner')

        self.assertTrue(scored['commercial_release_ready'])
        self.assertEqual(scored['governance_blockers'], [])
        self.assertEqual(scored['agreement_rate'], 1.0)
        self.assertEqual(scored['critical_limit_misses'], 0)
        self.assertEqual(scored['parcel_mismatches'], 0)
        self.assertEqual(scored['cross_account_leaks'], 0)
        self.assertFalse(scored['governance']['synthetic'])
        self.assertGreaterEqual(len(scored['covered_dwelling_scenarios']), 5)

        # Missing commercial licence blocks commercial release even for independent_planner.
        judgements_no_lic = _perfect_judgements_from_summary(
            summary,
            template,
            governance={
                'independent_planner_id': 'PIA-NSW-2026-042',
                'review_date': '2026-12-16',
                'commercial_licence_ref': '',
                'release_approver': 'owner-jason',
            },
        )
        blocked = score_crosscheck(summary, judgements_no_lic, reviewer_kind='independent_planner')
        self.assertFalse(blocked['commercial_release_ready'])
        self.assertTrue(any('commercial data licence' in b for b in blocked['governance_blockers']))

    def test_cli_run_and_score_end_to_end_offline(self):
        # Pre-warm disk cache using mock transport so subprocess CLI runs 100% offline.
        warm_client = PublicData(self.cache, self.transport)
        run_batch(warm_client, self.entries, as_of=self.as_of, out_dir=self.root / 'seed_out')

        manifest_path = self.root / 'manifest.json'
        manifest_path.write_text(
            json.dumps({'as_of': self.as_of, 'entries': self.entries}, indent=2) + '\n',
            encoding='utf-8',
        )
        cli_out = self.root / 'cli_out'

        run_proc = subprocess.run(
            [
                sys.executable, '-B', '-m', 'aiyo_au_nsw_feasibility_report.workflows.batch_screen',
                'run', str(manifest_path),
                '--out', str(cli_out),
                '--cache', str(self.cache),
                '--as-of', self.as_of,
                '--reports',
            ],
            cwd=SRC,
            text=True,
            capture_output=True,
        )
        self.assertEqual(run_proc.returncode, 0, msg=run_proc.stderr)
        run_stdout = json.loads(run_proc.stdout)
        self.assertEqual(run_stdout['case_count'], 10)
        self.assertEqual(run_stdout['metrics']['network'], 0)
        self.assertEqual(run_stdout['metrics']['cache_hits'], 97)
        self.assertFalse(run_stdout['commercial_release_ready'])
        self.assertTrue((cli_out / 'batch_summary.json').is_file())
        self.assertTrue((cli_out / 'crosscheck_template.json').is_file())
        self.assertTrue((cli_out / 'crosscheck_sheet.csv').is_file())
        self.assertTrue((cli_out / 'cases' / 'NSW-01' / PDF_NAME).is_file())

        summary = json.loads((cli_out / 'batch_summary.json').read_text(encoding='utf-8'))
        template = json.loads((cli_out / 'crosscheck_template.json').read_text(encoding='utf-8'))
        judgements = _perfect_judgements_from_summary(
            summary,
            template,
            governance={
                'independent_planner_id': 'PIA-CLI-001',
                'review_date': '2026-12-16',
                'commercial_licence_ref': 'LIC-CLI-001',
                'release_approver': 'owner-jason',
            },
        )
        judgements_path = self.root / 'judgements.json'
        judgements_path.write_text(json.dumps(judgements, indent=2) + '\n', encoding='utf-8')

        # Score via CLI as ai_crosscheck -> commercial_release_ready must be False.
        score_ai_proc = subprocess.run(
            [
                sys.executable, '-B', '-m', 'aiyo_au_nsw_feasibility_report.workflows.batch_screen',
                'score', str(cli_out / 'batch_summary.json'), str(judgements_path),
                '--reviewer-kind', 'ai_crosscheck',
            ],
            cwd=SRC,
            text=True,
            capture_output=True,
        )
        self.assertEqual(score_ai_proc.returncode, 0, msg=score_ai_proc.stderr)
        score_ai = json.loads(score_ai_proc.stdout)
        self.assertEqual(score_ai['agreement_rate'], 1.0)
        self.assertFalse(score_ai['commercial_release_ready'])
        self.assertIn(AI_CROSSCHECK_BLOCKER, score_ai['governance_blockers'])

        # Score via CLI as independent_planner -> commercial_release_ready must be True.
        score_out = self.root / 'score_planner.json'
        score_planner_proc = subprocess.run(
            [
                sys.executable, '-B', '-m', 'aiyo_au_nsw_feasibility_report.workflows.batch_screen',
                'score', str(cli_out / 'batch_summary.json'), str(judgements_path),
                '--reviewer-kind', 'independent_planner',
                '--out', str(score_out),
            ],
            cwd=SRC,
            text=True,
            capture_output=True,
        )
        self.assertEqual(score_planner_proc.returncode, 0, msg=score_planner_proc.stderr)
        score_planner = json.loads(score_planner_proc.stdout)
        self.assertTrue(score_planner['commercial_release_ready'])
        self.assertEqual(score_planner['governance_blockers'], [])
        self.assertTrue(score_out.is_file())


if __name__ == '__main__':
    unittest.main()
