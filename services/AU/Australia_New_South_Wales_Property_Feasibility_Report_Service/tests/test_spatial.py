"""Synthetic tests for pure-Python GIS parcel-to-layer overlap classification."""
import json
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
import unittest

from aiyo_au_nsw_shared.functions.casepack import casepack_from_dict
from aiyo_au_nsw_feasibility_report.workflows.pilot import run
from aiyo_au_nsw_shared.functions.public_data import PublicData
from aiyo_au_nsw_shared.functions.spatial import classify_layer_overlaps, polygon_overlap
from aiyo_au_nsw_shared.functions.synthetic_casepack import SYNTHETIC_CASEPACK_V2


def rect(x0, y0, x1, y1, *, ccw=False):
    pts = [[x0, y0], [x1, y0], [x1, y1], [x0, y1], [x0, y0]]
    return [pts if ccw else list(reversed(pts))]


class SpatialOverlapTests(unittest.TestCase):
    def setUp(self):
        # Synthetic ~100 m x 100 m parcel near Penrith latitude (-33.75).
        self.parcel = rect(150.6900, -33.7500, 150.6910, -33.7490)

    def test_full_coverage_plus_shared_boundary_touch(self):
        main_zone = {'attributes': {'MAX_B_H': '20 m'}, 'geometry': {'rings': rect(150.6895, -33.7505, 150.6910, -33.7485)}}
        adjacent_zone = {'attributes': {'MAX_B_H': '24 m'}, 'geometry': {'rings': rect(150.6910, -33.7505, 150.6920, -33.7485)}}
        status, rows = classify_layer_overlaps(self.parcel, [main_zone, adjacent_zone])
        self.assertEqual(status, 'candidate_with_boundary_touch')
        self.assertEqual(len(rows), 2)
        self.assertEqual(rows[0]['overlap']['relation'], 'full_coverage')
        self.assertAlmostEqual(rows[0]['overlap']['coverage_ratio'], 1.0, places=4)
        self.assertEqual(rows[1]['overlap']['relation'], 'boundary_touch')
        self.assertEqual(rows[1]['overlap']['coverage_ratio'], 0.0)

    def test_genuine_split_control_across_parcel(self):
        west_60 = {'attributes': {'MAX_B_H': '20 m'}, 'geometry': {'rings': rect(150.6895, -33.7505, 150.6906, -33.7485)}}
        east_40 = {'attributes': {'MAX_B_H': '24 m'}, 'geometry': {'rings': rect(150.6906, -33.7505, 150.6920, -33.7485)}}
        status, rows = classify_layer_overlaps(self.parcel, [west_60, east_40])
        self.assertEqual(status, 'split_control')
        self.assertEqual([r['overlap']['relation'] for r in rows], ['partial_overlap', 'partial_overlap'])
        self.assertAlmostEqual(rows[0]['overlap']['coverage_ratio'], 0.6, places=3)
        self.assertAlmostEqual(rows[1]['overlap']['coverage_ratio'], 0.4, places=3)

    def test_concave_l_shaped_zone_covers_three_quarters(self):
        # L-shaped polygon covering entire parcel except top-right quarter (0.5 x 0.5).
        l_ring = [[
            [150.6900, -33.7500],
            [150.6910, -33.7500],
            [150.6910, -33.7495],
            [150.6905, -33.7495],
            [150.6905, -33.7490],
            [150.6900, -33.7490],
            [150.6900, -33.7500],
        ]]
        metrics = polygon_overlap(self.parcel, l_ring)
        self.assertIsNotNone(metrics)
        self.assertAlmostEqual(metrics['coverage_ratio'], 0.75, places=3)

    def test_polygon_with_hole_subtracts_interior_cutout(self):
        # ESRI convention: outer ring CW, hole ring CCW covering central 25% (0.5 x 0.5).
        outer_cw = rect(150.6895, -33.7505, 150.6915, -33.7485, ccw=False)[0]
        hole_ccw = rect(150.69025, -33.74975, 150.69075, -33.74925, ccw=True)[0]
        metrics = polygon_overlap(self.parcel, [outer_cw, hole_ccw])
        self.assertIsNotNone(metrics)
        self.assertAlmostEqual(metrics['coverage_ratio'], 0.75, places=3)

    def test_winding_order_invariance_and_missing_geometry_fallback(self):
        ccw_parcel = rect(150.6900, -33.7500, 150.6910, -33.7490, ccw=True)
        cw_zone = rect(150.6900, -33.7500, 150.6905, -33.7490, ccw=False)
        metrics = polygon_overlap(ccw_parcel, cw_zone)
        self.assertIsNotNone(metrics)
        self.assertAlmostEqual(metrics['coverage_ratio'], 0.5, places=3)

        status, rows = classify_layer_overlaps(self.parcel, [{'attributes': {'A': 1}}, {'attributes': {'A': 2}}])
        self.assertEqual(status, 'multiple')
        self.assertEqual(rows, [{'A': 1}, {'A': 2}])

    def test_pilot_include_geometry_classifies_boundary_touch_and_split(self):
        temp = TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        pack = casepack_from_dict(SYNTHETIC_CASEPACK_V2)

        def transport(req):
            url = req.full_url
            if '/8/query' in url:
                return json.dumps({
                    'features': [{'attributes': {'lotidstring': '10//DP900001'}, 'geometry': {'rings': self.parcel}}]
                }).encode()
            if '/14/query' in url:
                return json.dumps({
                    'features': [
                        {'attributes': {'MAX_B_H': '20 m'}, 'geometry': {'rings': rect(150.6895, -33.7505, 150.6910, -33.7485)}},
                        {'attributes': {'MAX_B_H': '24 m'}, 'geometry': {'rings': rect(150.6910, -33.7505, 150.6920, -33.7485)}},
                    ]
                }).encode()
            return json.dumps({
                'features': [{'attributes': {'LABEL': 'MU1'}, 'geometry': {'rings': rect(150.6895, -33.7505, 150.6915, -33.7485)}}]
            }).encode()

        client = PublicData(Path(temp.name), transport)
        result = run(client, 'Sample', [(pack, None)], include_geometry=True)
        height = result['maps']['10//DP900001']['height']
        self.assertEqual(height['status'], 'candidate_with_boundary_touch')
        self.assertEqual(len(height['features']), 2)
        self.assertIn('10//DP900001/height/candidate_with_boundary_touch', result['cases'][0]['review'])
        self.assertEqual(result['maps']['10//DP900001']['zone']['status'], 'candidate')


if __name__ == '__main__':
    unittest.main()
