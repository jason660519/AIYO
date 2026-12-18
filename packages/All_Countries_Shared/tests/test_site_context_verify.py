"""Offline unit tests for aiyo_all_countries_shared.site_context.verify.

Verification answers the questions the JSON Schema cannot: artifact path
safety, provenance completeness, honest vertical accuracy, artifact kinds that
match the declared surface, and a tier that may serve the requested stage.
"""

from copy import deepcopy
from pathlib import Path
import subprocess
import sys
import unittest

from aiyo_all_countries_shared.site_context.contract import make_request
from aiyo_all_countries_shared.site_context.domain import CentreWgs84, ElevationRequest
from aiyo_all_countries_shared.site_context.doubles import SuccessDouble
from aiyo_all_countries_shared.site_context.verify import (VerificationError, is_safe_relative_path,
                                                           verify_result)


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


class VerifyTests(unittest.TestCase):
    def setUp(self):
        self.request = make_request(synthetic_request())
        self.result = SuccessDouble('tier_2_gov_lidar').fetch_elevation(self.request)

    def test_verify_accepts_a_compatible_result(self):
        self.assertIs(verify_result(self.result, self.request), self.result)

    def test_verify_rejects_an_absolute_artifact_path(self):
        self.result['artifacts'][0]['path'] = '/tmp/elevation.tif'
        with self.assertRaises(VerificationError):
            verify_result(self.result, self.request)

    def test_verify_rejects_a_parent_traversal_artifact_path(self):
        self.result['artifacts'][0]['path'] = 'mock/../../etc/elevation.tif'
        with self.assertRaises(VerificationError):
            verify_result(self.result, self.request)

    def test_verify_rejects_a_backslash_artifact_path(self):
        self.result['artifacts'][0]['path'] = 'mock\\elevation.tif'
        with self.assertRaises(VerificationError):
            verify_result(self.result, self.request)

    def test_safe_relative_path_accepts_a_nested_relative_path(self):
        self.assertTrue(is_safe_relative_path('mock/tier_2_gov_lidar/elevation_dtm.tif'))

    def test_safe_relative_path_rejects_an_empty_path(self):
        self.assertFalse(is_safe_relative_path(''))

    def test_verify_rejects_a_missing_provenance_block(self):
        self.result['provenance'] = None
        with self.assertRaises(VerificationError):
            verify_result(self.result, self.request)

    def test_verify_rejects_an_incomplete_provenance_block(self):
        del self.result['provenance']['license']
        with self.assertRaises(VerificationError):
            verify_result(self.result, self.request)

    def test_verify_rejects_an_unexpected_provenance_field(self):
        self.result['provenance']['source_tags'] = ['building']
        with self.assertRaises(VerificationError):
            verify_result(self.result, self.request)

    def test_verify_rejects_a_zero_vertical_accuracy(self):
        self.result['provenance']['vertical_accuracy_m'] = 0
        with self.assertRaises(VerificationError):
            verify_result(self.result, self.request)

    def test_verify_accepts_a_null_vertical_accuracy(self):
        self.result['provenance']['vertical_accuracy_m'] = None
        verify_result(self.result, self.request)

    def test_verify_rejects_a_dsm_artifact_on_a_dtm_surface(self):
        self.result['artifacts'][0]['kind'] = 'dsm_geotiff'
        with self.assertRaises(VerificationError):
            verify_result(self.result, self.request)

    def test_verify_rejects_mixed_dtm_and_dsm_artifacts(self):
        self.result['artifacts'].append({'kind': 'building_footprints_geojson',
                                         'path': 'mock/buildings.geojson'})
        with self.assertRaises(VerificationError):
            verify_result(self.result, self.request)

    def test_verify_rejects_a_tier_not_permitted_for_the_stage(self):
        self.result['elevation_tier'] = 'tier_5_global_dem'
        with self.assertRaises(VerificationError):
            verify_result(self.result, self.request)

    def test_verify_rejects_an_unknown_tier(self):
        self.result['elevation_tier'] = 'tier_9_private'
        with self.assertRaises(VerificationError):
            verify_result(self.result, self.request)

    def test_verify_rejects_a_result_that_is_not_successful(self):
        result = deepcopy(self.result)
        result['status'] = 'missing'
        with self.assertRaises(VerificationError):
            verify_result(result, self.request)


class ModuleBoundaryTests(unittest.TestCase):
    def test_verify_module_imports_the_standard_library_only(self):
        src = str(Path(__file__).resolve().parents[1] / 'src')
        script = ('import sys; sys.path.insert(0, sys.argv[1]); '
                  'from aiyo_all_countries_shared.site_context.verify import verify_result, '
                  'is_safe_relative_path; '
                  'assert is_safe_relative_path("mock/elevation_dtm.tif"); '
                  'assert not is_safe_relative_path("/tmp/elevation.tif")')
        subprocess.run([sys.executable, '-I', '-S', '-B', '-c', script, src], check=True)


if __name__ == '__main__':
    unittest.main()
