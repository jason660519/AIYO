"""Offline unit tests for aiyo_all_countries_shared.site_context.

Covers the elevation domain rules, the versioned Port contract and the
waterfall that never fabricates an elevation value.
"""

from copy import deepcopy
import json
from pathlib import Path
import subprocess
import sys
import unittest

from jsonschema import Draft202012Validator
from aiyo_all_countries_shared.site_context.contract import (ContractError, SCHEMAS, UnsupportedVersion,
                                                           VERSION, failed_result, make_request,
                                                           missing_result, validate_request, validate_result)
from aiyo_all_countries_shared.site_context.domain import (Artifact, CentreWgs84, ElevationRequest,
                                                           ElevationResult, ElevationStats, ERROR_CATEGORIES,
                                                           ELEVATION_TIERS, ErrorInfo, Provenance, ProviderError,
                                                           TIER_ALLOWED_STAGES, TierCandidate,
                                                           select_tier, tier_permits_stage)
from aiyo_all_countries_shared.site_context.doubles import FailureDouble, SuccessDouble
from aiyo_all_countries_shared.site_context.use_case import resolve_elevation


def synthetic_request(stage='G2'):
    """Build the synthetic elevation request used across this suite."""
    return ElevationRequest(
        request_id='req-64-union-road-001',
        centre_wgs84=CentreWgs84(lat=-33.7524, lon=150.6901),
        radius_m=150,
        target_crs='EPSG:28356',
        local_origin_mode='parcel_sw_corner',
        contour_interval_m=0.25,
        required_stage=stage,
    )


class BrokenDouble:
    """A double that breaks the contract in a caller supplied way."""

    def __init__(self, mutate, tier='tier_4_regional_dem'):
        self.mutate = mutate
        self.tier = tier
        self.allowed_stages = TIER_ALLOWED_STAGES[tier]

    def fetch_elevation(self, request):
        result = SuccessDouble(self.tier).fetch_elevation(request)
        self.mutate(result)
        return result


class RaisingDouble:
    """A double that raises an unmapped adapter exception."""

    def __init__(self, tier='tier_4_regional_dem'):
        self.tier = tier
        self.allowed_stages = TIER_ALLOWED_STAGES[tier]

    def fetch_elevation(self, request):
        raise RuntimeError('secret vendor trace 0xdeadbeef')


class RetierDouble:
    """A double that declares one tier but answers with another."""

    def __init__(self, declared_tier='tier_4_regional_dem', result_tier='tier_5_global_dem'):
        self.tier = declared_tier
        self.allowed_stages = TIER_ALLOWED_STAGES[declared_tier]
        self.result_tier = result_tier

    def fetch_elevation(self, request):
        return SuccessDouble(self.result_tier).fetch_elevation(request)


class FailedResultDouble:
    """A double that answers with a structured failure instead of raising."""

    def __init__(self, category='no_coverage', tier='tier_4_regional_dem'):
        self.category = category
        self.tier = tier
        self.allowed_stages = TIER_ALLOWED_STAGES[tier]

    def fetch_elevation(self, request):
        return failed_result(request, self.category, False, 'Source has no coverage')


class RequestDomainTests(unittest.TestCase):
    def test_request_rejects_non_finite_coordinates(self):
        with self.assertRaises(ValueError):
            CentreWgs84(lat=float('nan'), lon=150.6901)

    def test_request_rejects_out_of_range_coordinates(self):
        with self.assertRaises(ValueError):
            CentreWgs84(lat=91.0, lon=150.6901)

    def test_request_rejects_non_positive_radius(self):
        with self.assertRaises(ValueError):
            ElevationRequest('req-1', CentreWgs84(-33.7524, 150.6901), 0, 'EPSG:28356',
                             'parcel_sw_corner', 0.25, 'G2')

    def test_request_rejects_unknown_design_stage(self):
        with self.assertRaises(ValueError):
            synthetic_request(stage='G9')

    def test_request_rejects_unknown_local_origin_mode(self):
        request = synthetic_request()
        with self.assertRaises(ValueError):
            ElevationRequest(request.request_id, request.centre_wgs84, request.radius_m,
                             request.target_crs, 'vendor_origin', request.contour_interval_m,
                             request.required_stage)

    def test_request_input_hash_ignores_the_request_identifier(self):
        first = synthetic_request()
        second = ElevationRequest('req-other', first.centre_wgs84, first.radius_m, first.target_crs,
                                  first.local_origin_mode, first.contour_interval_m,
                                  first.required_stage)
        self.assertEqual(first.input_hash, second.input_hash)

    def test_request_input_hash_changes_with_the_centre(self):
        moved = ElevationRequest('req-64-union-road-001', CentreWgs84(-33.7530, 150.6901), 150,
                                 'EPSG:28356', 'parcel_sw_corner', 0.25, 'G2')
        self.assertNotEqual(synthetic_request().input_hash, moved.input_hash)


class TierPolicyTests(unittest.TestCase):
    def test_tier_order_prefers_registered_survey_over_global_dem(self):
        self.assertLess(ELEVATION_TIERS.index('tier_1_registered_survey'),
                        ELEVATION_TIERS.index('tier_5_global_dem'))

    def test_tier_permits_stage_allows_lidar_at_g4(self):
        self.assertTrue(tier_permits_stage('tier_2_gov_lidar', 'G4'))

    def test_tier_permits_stage_blocks_lidar_at_g5(self):
        self.assertFalse(tier_permits_stage('tier_2_gov_lidar', 'G5'))

    def test_tier_permits_stage_allows_registered_survey_at_g5(self):
        self.assertTrue(tier_permits_stage('tier_1_registered_survey', 'G5'))

    def test_tier_permits_stage_rejects_unknown_stage(self):
        with self.assertRaises(ValueError):
            tier_permits_stage('tier_2_gov_lidar', 'G9')

    def test_select_tier_prefers_the_most_precise_permitted_tier(self):
        candidates = [TierCandidate('tier_5_global_dem', ('G0', 'G1')),
                      TierCandidate('tier_2_gov_lidar', ('G0', 'G1', 'G2'))]
        self.assertEqual(select_tier(candidates, 'G2'), 'tier_2_gov_lidar')

    def test_select_tier_ignores_candidate_without_stage_permission(self):
        candidates = [TierCandidate('tier_5_global_dem', ('G0', 'G1')),
                      TierCandidate('tier_4_regional_dem', ('G0', 'G1', 'G2'))]
        self.assertEqual(select_tier(candidates, 'G2'), 'tier_4_regional_dem')

    def test_select_tier_returns_none_when_no_candidate_permits_the_stage(self):
        candidates = [TierCandidate('tier_5_global_dem', ('G0', 'G1'))]
        self.assertIsNone(select_tier(candidates, 'G2'))

    def test_select_tier_rejects_unknown_stage(self):
        with self.assertRaises(ValueError):
            select_tier([TierCandidate('tier_2_gov_lidar', ('G0', 'G1', 'G2'))], 'G9')


class ResultDomainTests(unittest.TestCase):
    def provenance(self, vertical_accuracy_m):
        return Provenance(source_id='au-dea-stac-dem-2m', retrieved_at='2026-12-17T06:00:00Z',
                          datum='AHD', vertical_accuracy_m=vertical_accuracy_m,
                          license='CC BY 4.0', allowed_stages=('G0', 'G1', 'G2'))

    def domain_result(self, **overrides):
        fields = dict(contract_version=VERSION, request_id='req-64-union-road-001',
                      input_hash='0' * 64, status='ok', surface_type='DTM',
                      elevation_tier='tier_4_regional_dem', units='m', datum='AHD',
                      grid_resolution_m=2.0,
                      stats=ElevationStats(min_elevation_m=27.42, max_elevation_m=29.18,
                                           mean_slope_pct=1.4),
                      artifacts=(Artifact(kind='dem_geotiff', path='mock/elevation_dtm.tif'),),
                      provenance=self.provenance(0.25), error=None)
        fields.update(overrides)
        return ElevationResult(**fields)

    def test_provenance_rejects_zero_vertical_accuracy(self):
        with self.assertRaises(ValueError):
            self.provenance(0)

    def test_provenance_accepts_null_vertical_accuracy(self):
        self.assertIsNone(self.provenance(None).vertical_accuracy_m)

    def test_result_rejects_dsm_artifact_on_a_dtm_surface(self):
        with self.assertRaises(ValueError):
            self.domain_result(artifacts=(Artifact(kind='dem_geotiff', path='mock/elevation_dtm.tif'),
                                          Artifact(kind='dsm_geotiff', path='mock/elevation_dsm.tif')))

    def test_result_rejects_datum_disagreeing_with_provenance(self):
        with self.assertRaises(ValueError):
            self.domain_result(datum='GDA2020')

    def test_result_rejects_a_successful_result_without_provenance(self):
        with self.assertRaises(ValueError):
            self.domain_result(provenance=None)

    def test_result_rejects_elevation_values_on_a_missing_outcome(self):
        with self.assertRaises(ValueError):
            self.domain_result(status='missing', error=ErrorInfo('no_coverage', False, 'No data'))


class ContractTests(unittest.TestCase):
    def setUp(self):
        self.request = make_request(synthetic_request())

    def test_schemas_cover_the_request_and_result_payloads(self):
        self.assertEqual(sorted(path.name for path in SCHEMAS.glob('*.json')),
                         ['request-v1.json', 'result-v1.json'])

    def test_schemas_are_valid_json_schema(self):
        for path in SCHEMAS.glob('*.json'):
            Draft202012Validator.check_schema(json.loads(path.read_text()))

    def test_make_request_matches_the_specified_payload_fields(self):
        self.assertEqual(set(self.request), {
            'contract_version', 'request_id', 'input_hash', 'center_wgs84', 'radius_m',
            'target_crs', 'local_origin_mode', 'contour_interval_m', 'required_stage',
        })
        self.assertEqual(self.request['center_wgs84'], {'lat': -33.7524, 'lon': 150.6901})
        self.assertEqual(self.request['target_crs'], 'EPSG:28356')
        self.assertEqual(self.request['local_origin_mode'], 'parcel_sw_corner')
        self.assertEqual(self.request['required_stage'], 'G2')

    def test_make_request_rejects_an_unsupported_contract_version(self):
        with self.assertRaises(UnsupportedVersion):
            make_request(synthetic_request(), contract_version='2.0.0')

    def test_validate_request_rejects_a_tampered_input_hash(self):
        tampered = deepcopy(self.request)
        tampered['radius_m'] = 200
        with self.assertRaises(ContractError):
            validate_request(tampered)

    def test_validate_request_rejects_an_out_of_range_latitude(self):
        broken = deepcopy(self.request)
        broken['center_wgs84']['lat'] = 120.0
        with self.assertRaises(ContractError):
            validate_request(broken)

    def test_validate_request_rejects_vendor_specific_fields(self):
        for field in ('wkid', 'esriGeometryPoint', 'source_tags', 'layer_name', 'vendor_code'):
            broken = deepcopy(self.request)
            broken[field] = 'vendor-specific'
            with self.subTest(field=field), self.assertRaises(ContractError):
                validate_request(broken)

    def test_validate_result_rejects_vendor_specific_fields(self):
        result = SuccessDouble('tier_4_regional_dem').fetch_elevation(self.request)
        result['source_tags'] = ['building']
        with self.assertRaises(ContractError):
            validate_result(result, self.request)

    def test_contract_version_rejects_non_semantic_versions(self):
        for version in ('1.0', 'v1.0.0', 'latest', '1.0.0.0', None):
            broken = deepcopy(self.request)
            broken['contract_version'] = version
            with self.subTest(version=version), self.assertRaises(UnsupportedVersion):
                validate_request(broken)

    def test_contract_version_rejects_another_major_version(self):
        broken = deepcopy(self.request)
        broken['contract_version'] = '2.0.0'
        with self.assertRaises(UnsupportedVersion):
            validate_request(broken)

    def test_validate_result_rejects_a_zero_vertical_accuracy(self):
        result = SuccessDouble('tier_4_regional_dem').fetch_elevation(self.request)
        result['provenance']['vertical_accuracy_m'] = 0
        with self.assertRaises(ContractError):
            validate_result(result, self.request)

    def test_validate_result_rejects_a_mismatched_request_id(self):
        result = SuccessDouble('tier_4_regional_dem').fetch_elevation(self.request)
        result['request_id'] = 'req-other'
        with self.assertRaises(ContractError):
            validate_result(result, self.request)

    def test_failed_result_carries_a_structured_error(self):
        failure = failed_result(self.request, 'rate_limited', True, 'Slow down')
        self.assertEqual(failure['status'], 'failed')
        self.assertEqual(failure['error'], {'category': 'rate_limited', 'retryable': True,
                                             'message': 'Slow down'})

    def test_failed_result_carries_no_elevation_value(self):
        failure = failed_result(self.request, 'unavailable', True, 'Source offline')
        self.assertIsNone(failure['stats'])
        self.assertIsNone(failure['elevation_tier'])
        self.assertIsNone(failure['provenance'])
        self.assertEqual(failure['artifacts'], [])

    def test_failed_result_rejects_an_unknown_error_category(self):
        with self.assertRaises(ValueError):
            failed_result(self.request, 'vendor_timeout', False, 'Unknown category')

    def test_missing_result_declares_an_explicit_missing_status(self):
        missing = missing_result(self.request, 'no_coverage', False, 'Nothing to serve')
        self.assertEqual(missing['status'], 'missing')
        self.assertIsNone(missing['stats'])
        self.assertEqual(missing['error']['category'], 'no_coverage')


class WaterfallTests(unittest.TestCase):
    def setUp(self):
        self.request = synthetic_request()

    def resolve(self, providers, request=None):
        return resolve_elevation(request or self.request, providers)

    def test_waterfall_returns_the_first_acceptable_source(self):
        outcome = self.resolve([SuccessDouble('tier_2_gov_lidar'), SuccessDouble('tier_4_regional_dem')])
        self.assertEqual(outcome.result['status'], 'ok')
        self.assertTrue(outcome.resolved)

    def test_waterfall_falls_back_on_unavailable(self):
        outcome = self.resolve([FailureDouble('unavailable', tier='tier_4_regional_dem'),
                                SuccessDouble('tier_2_gov_lidar')])
        self.assertEqual(outcome.result['status'], 'ok')
        self.assertEqual(outcome.attempts[0].category, 'unavailable')

    def test_waterfall_falls_back_on_rate_limited(self):
        outcome = self.resolve([FailureDouble('rate_limited', tier='tier_4_regional_dem'),
                                SuccessDouble('tier_2_gov_lidar')])
        self.assertEqual(outcome.result['status'], 'ok')
        self.assertEqual(outcome.attempts[0].category, 'rate_limited')

    def test_waterfall_falls_back_on_auth_error(self):
        outcome = self.resolve([FailureDouble('auth_error', tier='tier_4_regional_dem'),
                                SuccessDouble('tier_2_gov_lidar')])
        self.assertEqual(outcome.result['status'], 'ok')
        self.assertEqual(outcome.attempts[0].category, 'auth_error')

    def test_waterfall_falls_back_on_no_coverage(self):
        outcome = self.resolve([FailureDouble('no_coverage', tier='tier_4_regional_dem'),
                                SuccessDouble('tier_2_gov_lidar')])
        self.assertEqual(outcome.result['status'], 'ok')
        self.assertEqual(outcome.attempts[0].category, 'no_coverage')

    def test_waterfall_falls_back_on_adapter_error(self):
        outcome = self.resolve([FailureDouble('adapter_error', tier='tier_4_regional_dem'),
                                SuccessDouble('tier_2_gov_lidar')])
        self.assertEqual(outcome.result['status'], 'ok')
        self.assertEqual(outcome.attempts[0].category, 'adapter_error')

    def test_waterfall_falls_back_on_a_failed_result_payload(self):
        outcome = self.resolve([FailedResultDouble('no_coverage'), SuccessDouble('tier_2_gov_lidar')])
        self.assertEqual(outcome.result['status'], 'ok')
        self.assertEqual(outcome.attempts[0].category, 'no_coverage')

    def test_waterfall_reports_missing_when_every_source_fails(self):
        outcome = self.resolve([FailureDouble('unavailable', tier='tier_4_regional_dem'),
                                FailureDouble('rate_limited', tier='tier_4_regional_dem')])
        self.assertEqual(outcome.result['status'], 'missing')
        self.assertTrue(outcome.missing)
        self.assertFalse(outcome.resolved)

    def test_waterfall_missing_outcome_carries_no_zero_elevation(self):
        outcome = self.resolve([FailureDouble('unavailable', tier='tier_4_regional_dem')])
        self.assertIsNone(outcome.result['stats'])
        self.assertIsNone(outcome.result['elevation_tier'])
        self.assertEqual(outcome.result['artifacts'], [])

    def test_waterfall_missing_outcome_satisfies_the_result_contract(self):
        outcome = self.resolve([FailureDouble('unavailable', tier='tier_4_regional_dem')])
        validate_result(outcome.result, outcome.request)

    def test_waterfall_missing_outcome_records_the_last_error_category(self):
        outcome = self.resolve([FailureDouble('unavailable', tier='tier_4_regional_dem'),
                                FailureDouble('rate_limited', tier='tier_4_regional_dem')])
        self.assertEqual(outcome.result['error']['category'], 'rate_limited')
        self.assertTrue(outcome.result['error']['retryable'])

    def test_waterfall_records_the_tier_that_supplied_the_answer(self):
        outcome = self.resolve([SuccessDouble('tier_2_gov_lidar'), SuccessDouble('tier_4_regional_dem')])
        self.assertEqual(outcome.selected_tier, 'tier_2_gov_lidar')
        self.assertEqual(outcome.result['elevation_tier'], 'tier_2_gov_lidar')

    def test_waterfall_reports_the_most_precise_permitted_tier(self):
        outcome = self.resolve([SuccessDouble('tier_4_regional_dem'), SuccessDouble('tier_2_gov_lidar')])
        self.assertEqual(outcome.preferred_tier, 'tier_2_gov_lidar')

    def test_waterfall_skips_a_source_not_permitted_for_the_stage(self):
        outcome = self.resolve([SuccessDouble('tier_5_global_dem')])
        self.assertEqual(outcome.attempts[0].status, 'skipped')
        self.assertEqual(outcome.result['status'], 'missing')

    def test_waterfall_contains_an_unexpected_adapter_exception(self):
        outcome = self.resolve([RaisingDouble(), SuccessDouble('tier_2_gov_lidar')])
        self.assertEqual(outcome.attempts[0].category, 'adapter_error')
        self.assertNotIn('secret', str(outcome))

    def test_waterfall_rejects_a_result_breaking_the_contract(self):
        outcome = self.resolve([BrokenDouble(lambda r: r.update(wkid=4326)),
                                SuccessDouble('tier_2_gov_lidar')])
        self.assertEqual(outcome.attempts[0].category, 'adapter_error')
        self.assertEqual(outcome.result['status'], 'ok')

    def test_waterfall_rejects_a_result_failing_verification(self):
        def mix(result):
            result['artifacts'].append({'kind': 'dsm_geotiff', 'path': 'mock/elevation_dsm.tif'})

        outcome = self.resolve([BrokenDouble(mix), SuccessDouble('tier_2_gov_lidar')])
        self.assertEqual(outcome.attempts[0].category, 'adapter_error')
        self.assertEqual(outcome.result['status'], 'ok')

    def test_waterfall_rejects_a_tier_not_permitted_for_the_stage(self):
        outcome = self.resolve([RetierDouble()])
        self.assertEqual(outcome.attempts[0].category, 'no_coverage')
        self.assertEqual(outcome.result['status'], 'missing')


class DoublesTests(unittest.TestCase):
    def test_success_double_serves_every_tier(self):
        wire = make_request(synthetic_request())
        for tier in ELEVATION_TIERS:
            with self.subTest(tier=tier):
                result = SuccessDouble(tier).fetch_elevation(wire)
                validate_result(result, wire)
                self.assertEqual(result['elevation_tier'], tier)
                self.assertEqual(result['status'], 'ok')

    def test_failure_double_raises_each_error_category(self):
        wire = make_request(synthetic_request())
        for category in ERROR_CATEGORIES:
            with self.subTest(category=category):
                with self.assertRaises(ProviderError) as caught:
                    FailureDouble(category).fetch_elevation(wire)
                self.assertEqual(caught.exception.category, category)


class ModuleBoundaryTests(unittest.TestCase):
    def test_domain_module_imports_the_standard_library_only(self):
        src = str(Path(__file__).resolve().parents[1] / 'src')
        script = ('import sys; sys.path.insert(0, sys.argv[1]); '
                  'from aiyo_all_countries_shared.site_context.domain import (CentreWgs84, '
                  'ElevationRequest, select_tier, TierCandidate); '
                  'r = ElevationRequest("req-1", CentreWgs84(-33.7524, 150.6901), 150, "EPSG:28356", '
                  '"parcel_sw_corner", 0.25, "G2"); '
                  'assert len(r.input_hash) == 64; '
                  'assert select_tier([TierCandidate("tier_2_gov_lidar", ("G0", "G1", "G2"))], "G2") '
                  '== "tier_2_gov_lidar"')
        subprocess.run([sys.executable, '-I', '-S', '-B', '-c', script, src], check=True)


if __name__ == '__main__':
    unittest.main()
