"""Offline unit and opt-in real-engine tests for the Sculta CLI adapter."""

import hashlib
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch


from aiyo_all_countries_shared.massing_3d.contract import make_request, validate_result
from aiyo_all_countries_shared.massing_3d.sculta_cli import ScultaCliAdapter, build_scene, expected_glb_bounds
from aiyo_all_countries_shared.massing_3d.verify import (
    fixture_compass_markers,
    fixture_synthetic_g9,
    verify_glb,
    verify_png,
)


COMPASS_COLORS = {
    'west_tall': (0.95, 0.08, 0.08),
    'east_low': (0.08, 0.12, 0.95),
    'north_marker': (0.08, 0.90, 0.10),
    'south_street': (0.95, 0.90, 0.05),
}


def completed(args, returncode=0, stdout='', stderr=''):
    return subprocess.CompletedProcess(args, returncode, stdout, stderr)


class SceneTests(unittest.TestCase):
    def test_scene_normalizes_winding_and_uses_safe_generated_identifiers(self):
        model = fixture_synthetic_g9()
        floor = model.floors[0]
        reversed_floor = type(floor)(
            'north-wing', tuple(reversed(floor.outline_m)), floor.elevation_m,
            floor.height_m, floor.gfa_deduction_m2,
        )
        request = make_request(type(model)((reversed_floor,), 1000), 'job-scene', 'synthetic')
        scene = build_scene(request)
        self.assertIn('floor_0 = extrude2d', scene)
        self.assertNotIn('north-wing =', scene)
        self.assertIn('[(0, 0), (20, 0), (20, 10), (0, 10)]', scene)
        self.assertEqual(expected_glb_bounds(request), ([0, 0, -10], [20, 4, 0]))

    def test_invalid_colors_and_constructor_limits_are_rejected(self):
        request = make_request(fixture_synthetic_g9(), 'job-colors', 'synthetic')
        with self.assertRaises(ValueError):
            build_scene(request, {'G': (2, 0, 0)})
        with tempfile.TemporaryDirectory() as out:
            with self.assertRaises(ValueError):
                ScultaCliAdapter([], out)
            with self.assertRaises(ValueError):
                ScultaCliAdapter('sculta', out, timeout_s=0)
            with self.assertRaises(ValueError):
                ScultaCliAdapter('sculta', out, size=0)


class AdapterFailureTests(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory(prefix='aiyo-sculta-unit-')
        self.addCleanup(temporary.cleanup)
        self.out = Path(temporary.name)
        self.request = make_request(fixture_synthetic_g9(), 'job-failure', 'synthetic-g9')
        self.adapter = ScultaCliAdapter('unused-sculta', self.out, size=32)

    def test_missing_tool_and_legacy_contract_fail_closed(self):
        missing = ScultaCliAdapter(self.out / 'does-not-exist', self.out).render(self.request)
        self.assertEqual(missing['error']['category'], 'missing_tool')
        self.assertFalse(missing['error']['retryable'])
        self.assertNotIn(str(self.out), missing['error']['message'])
        legacy = make_request(fixture_synthetic_g9(), 'job-legacy', 'synthetic-g9',
                              contract_version='1.0.0')
        result = self.adapter.render(legacy)
        self.assertEqual(result['error']['category'], 'incompatible_version')

    def test_version_mismatch_and_timeout_are_classified(self):
        with patch.object(self.adapter, '_run', return_value=completed(['--version'], stdout='sculta 0.4.5\n')) as run:
            result = self.adapter.render(self.request)
        self.assertEqual(result['error']['category'], 'incompatible_version')
        self.assertEqual(result['engine']['version'], '0.4.5')
        self.assertEqual(run.call_count, 1)
        with patch.object(self.adapter, '_run', side_effect=subprocess.TimeoutExpired('sculta', 1)):
            result = self.adapter.render(self.request)
        self.assertEqual(result['error']['category'], 'timeout')
        self.assertTrue(result['error']['retryable'])

    def test_nonzero_export_does_not_leak_process_output(self):
        def run(args, cwd):
            if args == ['--version']:
                return completed(args, stdout='sculta 0.4.6\n')
            return completed(args, 1, stderr='private path and engine details')

        with patch.object(self.adapter, '_run', side_effect=run):
            result = self.adapter.render(self.request)
        self.assertEqual(result['error']['category'], 'adapter_error')
        self.assertNotIn('private', str(result))

    def test_missing_empty_and_corrupt_outputs_are_rejected(self):
        def missing_glb(args, cwd):
            return completed(args, stdout='sculta 0.4.6\n' if args == ['--version'] else '')

        with patch.object(self.adapter, '_run', side_effect=missing_glb):
            result = self.adapter.render(self.request)
        self.assertEqual(result['error']['category'], 'empty_output')

        def corrupt_glb(args, cwd):
            if args != ['--version']:
                (Path(cwd) / 'model.glb').write_bytes(b'not-a-glb')
            return completed(args, stdout='sculta 0.4.6\n' if args == ['--version'] else '')

        with patch.object(self.adapter, '_run', side_effect=corrupt_glb):
            result = self.adapter.render(self.request)
        self.assertEqual(result['error']['category'], 'invalid_result')

        png_request = dict(self.request, formats=['png'])

        def corrupt_png(args, cwd):
            if args != ['--version']:
                (Path(cwd) / 'north-up.png').write_bytes(b'not-a-png')
            return completed(args, stdout='sculta 0.4.6\n' if args == ['--version'] else '')

        with patch.object(self.adapter, '_run', side_effect=corrupt_png):
            result = self.adapter.render(png_request)
        self.assertEqual(result['error']['category'], 'invalid_result')


SCULTA_CLI = os.environ.get('AIYO_SCULTA_CLI')
NODE = os.environ.get('AIYO_NODE') or shutil.which('node')


@unittest.skipUnless(SCULTA_CLI and NODE, 'set AIYO_SCULTA_CLI to the pinned sculta.mjs path')
class RealScultaIntegrationTests(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory(prefix='aiyo-sculta-integration-')
        self.addCleanup(temporary.cleanup)
        self.out = Path(temporary.name)
        self.adapter = ScultaCliAdapter(
            [NODE, SCULTA_CLI], self.out, size=128, floor_colors=COMPASS_COLORS,
        )

    def payload(self, artifact):
        data = (self.out / artifact['path']).read_bytes()
        self.assertEqual(len(data), artifact['size_bytes'])
        self.assertEqual(hashlib.sha256(data).hexdigest(), artifact['sha256'])
        return data

    def test_compass_shared_model_and_cardinal_png_orientation(self):
        request = make_request(fixture_compass_markers(), 'job-compass', 'compass-markers')
        result = self.adapter.render(request)
        validate_result(result, request)
        self.assertEqual(result['status'], 'succeeded')
        self.assertEqual(len(result['artifacts']), 4)
        self.assertEqual(result['metadata']['glb_bounds_m'], {
            'min': [-16.0, 0.0, -18.0], 'max': [16.0, 24.0, 16.0],
        })
        images = {}
        for artifact in result['artifacts']:
            data = self.payload(artifact)
            if artifact['format'] == 'glb':
                self.assertIsNone(artifact['view'])
                model = verify_glb(data)
                self.assertEqual(model['extents'], [32.0, 24.0, 34.0])
                self.assertEqual(model['height_y'], 24.0)
            else:
                images[artifact['view']] = verify_png(data)
                self.assertEqual(result['metadata']['png_dimensions'][artifact['view']],
                                 {'width': 128, 'height': 128})
        self.assertEqual(set(images), {'north-up', 'street-south', 'iso'})
        for view in ('north-up', 'street-south'):
            quadrants = images[view]['quadrant_markers']
            left = set(quadrants['top_left']) | set(quadrants['bottom_left'])
            right = set(quadrants['top_right']) | set(quadrants['bottom_right'])
            top = set(quadrants['top_left']) | set(quadrants['top_right'])
            bottom = set(quadrants['bottom_left']) | set(quadrants['bottom_right'])
            self.assertIn('red', left)
            self.assertNotIn('red', right)
            self.assertIn('blue', right)
            self.assertNotIn('blue', left)
            self.assertIn('yellow', bottom)
            if view == 'north-up':
                self.assertIn('green', top)
                self.assertNotIn('green', bottom)
                self.assertNotIn('yellow', top)
        self.assertTrue(all(images['iso']['marker_colors'].values()))

    def test_synthetic_g9_is_31m_and_repeatable(self):
        request = make_request(fixture_synthetic_g9(), 'job-g9', 'synthetic-g9')
        first = self.adapter.render(request)
        second = self.adapter.render(request)
        validate_result(first, request)
        self.assertEqual(first, second)
        self.assertEqual(first['status'], 'succeeded')
        model_artifact = next(a for a in first['artifacts'] if a['format'] == 'glb')
        model = verify_glb(self.payload(model_artifact))
        self.assertEqual(model['node_count'], 10)
        self.assertEqual(model['bounds_min'], [0.0, 0.0, -10.0])
        self.assertEqual(model['bounds_max'], [20.0, 31.0, 0.0])
        self.assertEqual(model['height_y'], 31.0)
        self.assertEqual(model['height_z'], 10.0)

    def test_real_format_subsets_emit_only_requested_artifacts_and_checks(self):
        base = make_request(fixture_synthetic_g9(), 'job-subsets', 'synthetic-g9')
        glb_result = self.adapter.render(dict(base, job_id='job-glb-only', formats=['glb']))
        self.assertEqual(glb_result['status'], 'succeeded')
        self.assertEqual([(a['view'], a['format']) for a in glb_result['artifacts']], [(None, 'glb')])
        self.assertEqual(glb_result['metadata']['validation_checks'],
                         {'glb_decode': True, 'glb_bounds': True})
        png_result = self.adapter.render(dict(base, job_id='job-png-only', formats=['png']))
        self.assertEqual(png_result['status'], 'succeeded')
        self.assertEqual(len(png_result['artifacts']), 3)
        self.assertNotIn('glb_bounds_m', png_result['metadata'])
        self.assertEqual(png_result['metadata']['validation_checks'],
                         {'png_decode': True, 'png_non_monochrome': True})


if __name__ == '__main__':
    unittest.main()
