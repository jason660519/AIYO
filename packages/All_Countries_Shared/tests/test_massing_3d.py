from copy import deepcopy
from dataclasses import asdict, replace
import json
from pathlib import Path
import subprocess
import sys
import unittest


from jsonschema import Draft202012Validator
from aiyo_all_countries_shared.massing_3d.contract import (ContractError, SCHEMAS, UnsupportedVersion,
                                   make_request, validate_request, validate_result)
from aiyo_all_countries_shared.massing_3d.domain import Floor, Model, calculate, polygon_area
from aiyo_all_countries_shared.massing_3d.doubles import FailureDouble, SuccessDouble
from aiyo_all_countries_shared.massing_3d.use_case import generate_preview


def synthetic_model():
    # Explicit synthetic deduction, not a jurisdiction's GFA classification rule.
    outline = ((0, 0), (20, 0), (20, 10), (0, 10))
    floors = [Floor('G', outline, 0, 4, 20)]
    floors += [Floor(f'L{i}', outline, 4+(i-1)*3, 3, 20) for i in range(1, 10)]
    return Model(tuple(floors), 1000)


class ModifiedDouble:
    def __init__(self, modify):
        self.modify = modify

    def render(self, request):
        result = SuccessDouble().render(request)
        self.modify(result)
        return result


class PreviewTests(unittest.TestCase):
    def setUp(self):
        self.model = synthetic_model()
        self.request = make_request(self.model, 'job-1', 'synthetic-g9')

    def run_preview(self, renderer, previous=None):
        return generate_preview(self.model, 'job-1', 'synthetic-g9', renderer, previous)

    def test_schemas_are_valid(self):
        for path in SCHEMAS.glob('*.json'):
            Draft202012Validator.check_schema(json.loads(path.read_text()))

    def test_fixed_calculations_and_success_failure_invariance(self):
        before = asdict(self.model)
        success = self.run_preview(SuccessDouble())
        c = success.calculations
        self.assertEqual((c.levels, c.height_m, c.envelope_area_m2,
                          c.assumed_gfa_m2, c.assumed_fsr), (10, 31, 2000, 1800, 1.8))
        self.assertTrue(success.required_preview_complete)
        for category in ('missing_tool', 'timeout', 'incompatible_version', 'empty_output'):
            with self.subTest(category=category):
                failure = self.run_preview(FailureDouble(category), success)
                self.assertEqual(c, failure.calculations)
                self.assertEqual(success.retained_artifacts, failure.retained_artifacts)
                self.assertFalse(failure.required_preview_complete)
                self.assertEqual(failure.attempt['error']['category'], category)
                self.assertEqual(failure.attempt['error']['retryable'], category == 'timeout')
        self.assertEqual(before, asdict(self.model))

    def test_core_import_and_calculation_without_site_packages(self):
        src = str(Path(__file__).resolve().parents[1] / 'src')
        script = ('import sys; sys.path.insert(0, sys.argv[1]); '
                  'from aiyo_all_countries_shared.massing_3d.domain import Floor, Model, calculate; '
                  'c=calculate(Model((Floor("G", ((0,0),(2,0),(2,3),(0,3)),0,4,1),),10)); '
                  'assert c.assumed_gfa_m2 == 5 and c.assumed_fsr == 0.5')
        subprocess.run([sys.executable, '-I', '-S', '-B', '-c', script, src], check=True)

    def test_retries_deterministic_and_new_input_invalidates_hash(self):
        first = self.run_preview(SuccessDouble())
        second = self.run_preview(SuccessDouble())
        self.assertEqual(first, second)
        changed = replace(self.model, site_area_m2=2000)
        self.assertNotEqual(first.calculations.input_hash, calculate(changed).input_hash)
        self.assertEqual(calculate(changed).assumed_fsr, 0.9)

    def test_no_regulatory_or_vendor_fields_cross_port(self):
        self.assertNotIn('site_area_m2', self.request)
        self.assertNotIn('gfa_deduction_m2', self.request['floors'][0])
        for field in ('command', 'shell', 'sculta', 'client_path'):
            bad = deepcopy(self.request)
            bad[field] = '/tmp/private'
            with self.subTest(field=field), self.assertRaises(ContractError):
                validate_request(bad)

    def test_unknown_versions_rejected_explicitly(self):
        for version in ('2.0.0', '0.9.0', 'latest', None):
            request = deepcopy(self.request)
            request['contract_version'] = version
            with self.subTest(version=version), self.assertRaises(UnsupportedVersion):
                SuccessDouble().render(request)
        request = deepcopy(self.request)
        request['contract_version'] = '1.1.0'
        validate_result(SuccessDouble().render(request), request)

    def test_v11_shared_model_and_v10_cartesian_compatibility(self):
        self.assertEqual(self.request['contract_version'], '1.1.0')
        result = SuccessDouble().render(self.request)
        validate_result(result, self.request)
        self.assertEqual({(a['view'], a['format']) for a in result['artifacts']}, {
            ('north-up', 'png'), ('street-south', 'png'), ('iso', 'png'), (None, 'glb'),
        })
        result['metadata'] = {
            'axes_convention': 'gltf:right-handed,y-up',
            'glb_bounds_m': {'min': [0, 0, -10], 'max': [20, 31, 0]},
            'png_dimensions': {'north-up': {'width': 512, 'height': 512}},
            'validation_checks': {'glb_bounds': True, 'png_decode': True},
        }
        validate_result(result, self.request)
        for mutate in (
                lambda r: r['metadata'].update(unknown=True),
                lambda r: r['artifacts'][0].update(view=None),
                lambda r: r['artifacts'][-1].update(view='iso')):
            bad = deepcopy(result)
            mutate(bad)
            with self.subTest(mutate=mutate), self.assertRaises(ContractError):
                validate_result(bad, self.request)

        legacy = make_request(self.model, 'job-legacy', 'synthetic-g9', contract_version='1.0.0')
        legacy_result = SuccessDouble().render(legacy)
        validate_result(legacy_result, legacy)
        self.assertEqual(len(legacy_result['artifacts']), 6)
        self.assertTrue(all(a['view'] in legacy['camera_views'] for a in legacy_result['artifacts']))
        legacy_result['metadata'] = {'validation_checks': {'png_decode': True}}
        with self.assertRaises(ContractError):
            validate_result(legacy_result, legacy)

    def test_v11_format_subsets_do_not_invent_view_models(self):
        for formats, expected in (
                (['png'], {('north-up', 'png'), ('street-south', 'png'), ('iso', 'png')}),
                (['glb'], {(None, 'glb')})):
            request = deepcopy(self.request)
            request['formats'] = formats
            result = SuccessDouble().render(request)
            validate_result(result, request)
            self.assertEqual({(a['view'], a['format']) for a in result['artifacts']}, expected)

    def test_invalid_request_geometry_and_frame(self):
        for field, value in [('units', 'ft'), ('axes', 'vendor-y-up'), ('origin', [1, 0, 0]),
                             ('camera_views', []), ('formats', ['svg'])]:
            request = deepcopy(self.request)
            request[field] = value
            with self.subTest(field=field), self.assertRaises(ContractError):
                validate_request(request)
        request = deepcopy(self.request)
        request['floors'][0]['outline_m'][0][0] = float('nan')
        with self.assertRaises(ContractError):
            validate_request(request)

    def test_invalid_domain_inputs(self):
        for area in (0, -1, float('inf'), True):
            with self.subTest(area=area), self.assertRaises(ValueError):
                calculate(replace(self.model, site_area_m2=area))
        for floor in (replace(self.model.floors[0], height_m=0),
                      replace(self.model.floors[0], gfa_deduction_m2=201)):
            with self.assertRaises(ValueError):
                calculate(replace(self.model, floors=(floor,)))
        with self.assertRaises(ValueError):
            calculate(replace(self.model, floors=(self.model.floors[0],)*2))
        with self.assertRaises(ValueError):
            polygon_area(((0,0), (2,2), (0,2), (2,0)))
        with self.assertRaises(ValueError):
            polygon_area(((0,0), (1e200,0), (1e200,1e200), (0,1e200)))
        self.assertEqual(polygon_area(((0,0), (0,2), (2,2), (2,0))), 4)

    def test_invalid_manifests_never_replace_previous_outputs(self):
        previous = self.run_preview(SuccessDouble())
        mutations = [lambda r: r.update(contract_version='2.0.0'),
                     lambda r: r.update(job_id='other'),
                     lambda r: r.update(scenario_id='other'),
                     lambda r: r.update(input_hash='0'*64),
                     lambda r: r.update(artifacts=[]),
                     lambda r: r.update(error={'category':'timeout', 'retryable':True, 'message':'bad'}),
                     lambda r: r['artifacts'][0].update(size_bytes=0),
                     lambda r: r['artifacts'][0].update(sha256='not-a-hash'),
                     lambda r: r['artifacts'].append(deepcopy(r['artifacts'][0]))]
        mutations += [lambda r, p=p: r['artifacts'][0].update(path=p)
                      for p in ('/tmp/x.png', '../x.png', 'a/../x.png', 'C:/x.png',
                                'a\\x.png', 'a//x.png', 'a/./x.png', 'x.glb')]
        for modify in mutations:
            with self.subTest(modify=modify):
                outcome = self.run_preview(ModifiedDouble(modify), previous)
                self.assertEqual(outcome.retained_artifacts, previous.retained_artifacts)
                self.assertFalse(outcome.required_preview_complete)
                self.assertEqual(outcome.attempt['error']['category'], 'invalid_result')

    def test_changed_inputs_and_repeated_failure_preserve_original_provenance(self):
        success = self.run_preview(SuccessDouble())
        changed = replace(self.model, site_area_m2=2000)
        failed = generate_preview(changed, 'job-2', 'synthetic-g9', FailureDouble(), success)
        again = generate_preview(changed, 'job-3', 'synthetic-g9', FailureDouble(), failed)
        self.assertEqual(again.retained_preview, success.attempt)
        self.assertNotEqual(again.attempt['input_hash'], again.retained_preview['input_hash'])
        self.assertFalse(again.required_preview_complete)
        self.assertEqual(again.calculations.assumed_fsr, 0.9)

    def test_unexpected_exception_and_mutating_adapter_are_contained(self):
        class Broken:
            def render(self, request):
                request['input_hash'] = '0'*64
                raise RuntimeError('sensitive process output')
        outcome = self.run_preview(Broken())
        self.assertEqual(outcome.calculations, calculate(self.model))
        self.assertEqual(outcome.attempt['error']['category'], 'adapter_error')
        self.assertNotIn('sensitive', str(outcome))
        class Missing:
            def render(self, request):
                raise FileNotFoundError()
        class TimedOut:
            def render(self, request):
                raise TimeoutError()
        self.assertEqual(self.run_preview(Missing()).attempt['error']['category'], 'missing_tool')
        self.assertEqual(self.run_preview(TimedOut()).attempt['error']['category'], 'timeout')


if __name__ == '__main__':
    unittest.main()
