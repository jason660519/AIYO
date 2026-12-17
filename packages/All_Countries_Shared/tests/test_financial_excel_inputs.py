"""Excel Inputs sheet to design parameters."""

import importlib.util
import json
import tempfile
import unittest
from pathlib import Path

from aiyo_all_countries_shared.financial import (
    KNOWN_KEYS,
    ExcelInputsError,
    design_parameters,
    input_hash,
    read_csv_input_rows,
    read_input_rows,
    read_inputs,
    read_parameters,
    sidecar_path,
    write_design_parameters,
)

HAS_OPENPYXL = importlib.util.find_spec('openpyxl') is not None
requires_openpyxl = unittest.skipUnless(
    HAS_OPENPYXL, 'openpyxl is not installed; install it with: uv pip install openpyxl'
)

ROWS = [
    ('site_area_sqm', 1000, 'm2', 'Total site area'),
    ('fsr', 2.5, 'ratio', 'Floor space ratio'),
    ('site_coverage_pct', 60, 'percent', 'Site coverage'),
    ('storeys', 8, 'count', 'Levels above ground'),
    ('floor_height_m', 3.0, 'm', 'Floor to floor height'),
    ('basement_levels', 1, 'count', 'Basement levels'),
    ('parking_spaces', 60, 'count', 'Parking spaces'),
    ('dwellings', 48, 'count', 'Dwellings'),
    ('design_fee_pct', 8, 'percent', 'Design fee'),
]


def build_workbook(path, rows=ROWS, header=('parameter_key', 'value', 'unit', 'description')):
    import openpyxl
    workbook = openpyxl.Workbook()
    sheet = workbook.active
    sheet.title = 'Inputs'
    sheet.append(list(header))
    for row in rows:
        sheet.append(list(row))
    workbook.save(path)
    return path


@requires_openpyxl
class ReadInputRowsTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.dir = Path(self.tmp.name)

    def tearDown(self):
        self.tmp.cleanup()

    def test_rows_are_read_in_sheet_order(self):
        path = build_workbook(self.dir / 'model.xlsx')
        rows = read_input_rows(path)
        self.assertEqual([row.key for row in rows], [r[0] for r in ROWS])

    def test_values_units_and_descriptions_are_kept(self):
        path = build_workbook(self.dir / 'model.xlsx')
        first = read_input_rows(path)[0]
        self.assertEqual(first.value, 1000)
        self.assertEqual(first.unit, 'm2')
        self.assertEqual(first.description, 'Total site area')

    def test_unknown_key_is_rejected(self):
        path = build_workbook(self.dir / 'model.xlsx', rows=[('mystery', 1, 'x', '')])
        with self.assertRaises(ExcelInputsError) as ctx:
            read_input_rows(path)
        self.assertIn('mystery', str(ctx.exception))

    def test_wrong_header_is_rejected(self):
        path = build_workbook(self.dir / 'model.xlsx', header=('key', 'value', 'unit', 'note'))
        with self.assertRaises(ExcelInputsError) as ctx:
            read_input_rows(path)
        self.assertIn('parameter_key', str(ctx.exception))

    def test_workbook_without_the_sheet_is_rejected(self):
        import openpyxl
        workbook = openpyxl.Workbook()
        workbook.save(self.dir / 'other.xlsx')
        with self.assertRaises(ExcelInputsError) as ctx:
            read_input_rows(self.dir / 'other.xlsx')
        self.assertIn('Inputs', str(ctx.exception))

    def test_missing_workbook_is_rejected(self):
        with self.assertRaises(ExcelInputsError):
            read_input_rows(self.dir / 'absent.xlsx')

    def test_empty_sheet_is_rejected(self):
        path = build_workbook(self.dir / 'model.xlsx', rows=[])
        with self.assertRaises(ExcelInputsError):
            read_input_rows(path)


class SidecarTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.dir = Path(self.tmp.name)

    def tearDown(self):
        self.tmp.cleanup()

    def write_sidecar(self, name='model.inputs.csv', rows=ROWS):
        path = self.dir / name
        path.write_text(
            'parameter_key,value,unit,description\n'
            + ''.join(f'{a},{b},{c},{d}\n' for a, b, c, d in rows),
            encoding='utf-8',
        )
        return path

    def test_sidecar_rows_are_read(self):
        path = self.write_sidecar()
        rows = read_csv_input_rows(path)
        self.assertEqual(len(rows), len(ROWS))
        self.assertEqual(rows[1].value, 2.5)

    def test_sidecar_with_an_unknown_key_is_rejected(self):
        path = self.write_sidecar(rows=[('mystery', 1, 'x', '')])
        with self.assertRaises(ExcelInputsError):
            read_csv_input_rows(path)

    def test_sidecar_path_sits_next_to_the_workbook(self):
        self.assertEqual(sidecar_path(self.dir / 'model.xlsx'), self.dir / 'model.inputs.csv')

    @requires_openpyxl
    def test_workbook_sheet_is_preferred_over_the_sidecar(self):
        workbook = build_workbook(self.dir / 'model.xlsx')
        self.write_sidecar()
        rows, source = read_parameters(workbook)
        self.assertEqual(source, 'workbook')
        self.assertEqual(len(rows), len(ROWS))

    @requires_openpyxl
    def test_sidecar_is_used_when_the_workbook_has_no_sheet(self):
        import openpyxl
        workbook = openpyxl.Workbook()
        workbook.save(self.dir / 'model.xlsx')
        self.write_sidecar()
        rows, source = read_parameters(self.dir / 'model.xlsx')
        self.assertEqual(source, 'sidecar')
        self.assertEqual(len(rows), len(ROWS))

    @requires_openpyxl
    def test_neither_sheet_nor_sidecar_is_rejected(self):
        import openpyxl
        workbook = openpyxl.Workbook()
        workbook.save(self.dir / 'model.xlsx')
        with self.assertRaises(ExcelInputsError):
            read_parameters(self.dir / 'model.xlsx')

    def test_read_inputs_returns_a_mapping(self):
        path = self.write_sidecar()
        self.assertEqual(read_inputs(path)['fsr'], 2.5)


class DesignParametersTests(unittest.TestCase):
    def base_inputs(self):
        return {
            'site_area_sqm': 1000.0,
            'fsr': 2.5,
            'site_coverage_pct': 60.0,
            'storeys': 8,
            'floor_height_m': 3.0,
            'basement_levels': 1,
            'parking_spaces': 60,
            'dwellings': 48,
        }

    def test_levels_and_height_come_from_storeys_and_floor_height(self):
        params = design_parameters(self.base_inputs(), project_id='P1')
        self.assertEqual(params['levels'], 8)
        self.assertAlmostEqual(params['height_m'], 24.0)

    def test_gfa_is_site_area_times_fsr(self):
        params = design_parameters(self.base_inputs(), project_id='P1')
        self.assertAlmostEqual(params['assumed_gfa_m2'], 2500.0)
        self.assertAlmostEqual(params['assumed_fsr'], 2.5)

    def test_envelope_area_follows_site_coverage(self):
        params = design_parameters(self.base_inputs(), project_id='P1')
        self.assertAlmostEqual(params['envelope_area_m2'], 600.0)

    def test_one_floor_is_produced_per_storey(self):
        params = design_parameters(self.base_inputs(), project_id='P1')
        self.assertEqual(len(params['floors']), 8)
        self.assertEqual(params['floors'][0]['id'], 'L1')
        self.assertEqual(params['floors'][0]['elevation_m'], 0.0)
        self.assertEqual(params['floors'][1]['elevation_m'], 3.0)
        self.assertEqual(params['floors'][0]['height_m'], 3.0)

    def test_financial_keys_are_carried_through(self):
        inputs = dict(self.base_inputs(), design_fee_pct=8, interest_rate_pct=5.5)
        params = design_parameters(inputs, project_id='P1')
        self.assertEqual(params['design_fee_pct'], 8)
        self.assertEqual(params['interest_rate_pct'], 5.5)

    def test_unknown_financial_key_is_not_carried(self):
        inputs = dict(self.base_inputs(), mystery=1)
        params = design_parameters(inputs, project_id='P1')
        self.assertNotIn('mystery', params)

    def test_missing_required_parameter_is_rejected(self):
        inputs = self.base_inputs()
        del inputs['fsr']
        with self.assertRaises(ExcelInputsError) as ctx:
            design_parameters(inputs, project_id='P1')
        self.assertIn('fsr', str(ctx.exception))

    def test_non_numeric_parameter_is_rejected(self):
        inputs = dict(self.base_inputs(), fsr='high')
        with self.assertRaises(ExcelInputsError):
            design_parameters(inputs, project_id='P1')

    def test_zero_storeys_is_rejected(self):
        inputs = dict(self.base_inputs(), storeys=0)
        with self.assertRaises(ExcelInputsError):
            design_parameters(inputs, project_id='P1')

    def test_zero_site_area_is_rejected(self):
        inputs = dict(self.base_inputs(), site_area_sqm=0)
        with self.assertRaises(ExcelInputsError):
            design_parameters(inputs, project_id='P1')

    def test_project_id_is_carried(self):
        params = design_parameters(self.base_inputs(), project_id='AU_NSW_2750_Penrith')
        self.assertEqual(params['project_id'], 'AU_NSW_2750_Penrith')

    def test_known_keys_are_documented(self):
        self.assertIn('site_area_sqm', KNOWN_KEYS)
        self.assertIn('design_fee_pct', KNOWN_KEYS)


class HashTests(unittest.TestCase):
    def test_hash_is_stable_across_key_order(self):
        self.assertEqual(
            input_hash({'fsr': 2.5, 'site_area_sqm': 1000}),
            input_hash({'site_area_sqm': 1000, 'fsr': 2.5}),
        )

    def test_hash_changes_when_a_value_changes(self):
        self.assertNotEqual(input_hash({'fsr': 2.5}), input_hash({'fsr': 2.6}))

    def test_hash_is_a_sha256_hex_string(self):
        value = input_hash({'fsr': 2.5})
        self.assertEqual(len(value), 64)
        int(value, 16)


class WriteTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.dir = Path(self.tmp.name)

    def tearDown(self):
        self.tmp.cleanup()

    def test_design_parameters_are_written_as_json(self):
        params = design_parameters({'site_area_sqm': 1000, 'fsr': 2.5, 'storeys': 4, 'floor_height_m': 3}, project_id='P1')
        path = write_design_parameters(params, self.dir / 'out' / 'design_parameters.json')
        self.assertTrue(path.is_file())
        written = json.loads(path.read_text(encoding='utf-8'))
        self.assertEqual(written['levels'], 4)
        self.assertIn('input_hash', written)


if __name__ == '__main__':
    unittest.main()
