"""Geometry helpers: projection, area, and parcel/feature overlap."""

import unittest

from aiyo_au_nsw_shared.functions.spatial import (
    METRES_PER_DEGREE_LAT,
    classify_layer_overlaps,
    polygon_overlap,
    project_rings,
    signed_area,
)

# At the equator one degree of latitude and longitude are both METRES_PER_DEGREE_LAT.
DEG = 1.0 / METRES_PER_DEGREE_LAT


def square(west, south, size=10.0):
    """A closed square of `size` metres, as WGS84 lon/lat rings."""
    d = size * DEG
    return [[(west, south), (west + d, south), (west + d, south + d), (west, south + d)]]


class ProjectRingsTests(unittest.TestCase):
    def test_origin_maps_to_zero(self):
        projected = project_rings([[(10.0, -20.0), (10.0001, -20.0), (10.0001, -20.0001)]], (10.0, -20.0))
        self.assertEqual(len(projected), 1)
        self.assertAlmostEqual(projected[0][0][0], 0.0, places=6)
        self.assertAlmostEqual(projected[0][0][1], 0.0, places=6)

    def test_latitude_span_becomes_metres(self):
        d = 10.0 * DEG
        projected = project_rings([[(0.0, 0.0), (0.0, d), (0.0, 2 * d)]], (0.0, 0.0))
        self.assertAlmostEqual(projected[0][2][1], 20.0, places=6)

    def test_ring_with_fewer_than_three_points_is_dropped(self):
        projected = project_rings([[(0.0, 0.0), (0.0001, 0.0)]], (0.0, 0.0))
        self.assertEqual(projected, [])


class SignedAreaTests(unittest.TestCase):
    def test_counter_clockwise_square_has_positive_area(self):
        self.assertAlmostEqual(signed_area([(0.0, 0.0), (10.0, 0.0), (10.0, 10.0), (0.0, 10.0)]), 100.0)

    def test_clockwise_square_has_negative_area(self):
        self.assertAlmostEqual(signed_area([(0.0, 0.0), (0.0, 10.0), (10.0, 10.0), (10.0, 0.0)]), -100.0)

    def test_degenerate_ring_has_no_area(self):
        self.assertEqual(signed_area([(0.0, 0.0), (1.0, 1.0)]), 0.0)


class PolygonOverlapTests(unittest.TestCase):
    def test_identical_parcel_and_feature_cover_the_whole_parcel(self):
        parcel = square(0.0, 0.0)
        metrics = polygon_overlap(parcel, parcel)
        self.assertIsNotNone(metrics)
        self.assertAlmostEqual(metrics['coverage_ratio'], 1.0, places=4)
        self.assertAlmostEqual(metrics['overlap_area_m2'], metrics['parcel_area_m2'], places=2)
        self.assertAlmostEqual(metrics['parcel_area_m2'], 100.0, delta=0.5)

    def test_half_overlap_reports_half_the_parcel_area(self):
        metrics = polygon_overlap(square(0.0, 0.0), square(5.0 * DEG, 0.0))
        self.assertIsNotNone(metrics)
        self.assertAlmostEqual(metrics['coverage_ratio'], 0.5, places=3)

    def test_distant_feature_reports_no_overlap(self):
        metrics = polygon_overlap(square(0.0, 0.0), square(1000.0, 1000.0))
        self.assertIsNotNone(metrics)
        self.assertAlmostEqual(metrics['coverage_ratio'], 0.0, places=6)
        self.assertAlmostEqual(metrics['overlap_area_m2'], 0.0, places=6)


class ClassifyLayerOverlapsTests(unittest.TestCase):
    def feature(self, rings, **attrs):
        return {'attributes': {'id': 'F1', **attrs}, 'geometry': {'rings': rings}}

    def test_no_features_is_no_result(self):
        self.assertEqual(classify_layer_overlaps(square(0.0, 0.0), []), ('no_result', []))

    def test_single_full_coverage_feature_is_a_candidate(self):
        parcel = square(0.0, 0.0)
        status, rows = classify_layer_overlaps(parcel, [self.feature(parcel)])
        self.assertEqual(status, 'candidate')
        self.assertEqual(rows[0]['overlap']['relation'], 'full_coverage')

    def test_feature_sharing_only_the_edge_is_a_boundary_touch(self):
        parcel = square(0.0, 0.0)
        edge = square(10.0 * DEG, 0.0)
        status, rows = classify_layer_overlaps(parcel, [self.feature(edge)])
        self.assertEqual(status, 'boundary_touch_only')
        self.assertEqual(rows[0]['overlap']['relation'], 'boundary_touch')

    def test_two_material_features_split_the_control(self):
        parcel = square(0.0, 0.0)
        left = square(-5.0 * DEG, 0.0)
        right = square(5.0 * DEG, 0.0)
        status, rows = classify_layer_overlaps(parcel, [self.feature(left), self.feature(right)])
        self.assertEqual(status, 'split_control')
        self.assertEqual(len(rows), 2)

    def test_feature_without_geometry_is_never_dropped(self):
        # The documented invariant is that an intersecting feature is never dropped.
        # A feature whose geometry cannot be measured carries no overlap metrics,
        # and the returned status must not claim a measured relationship.
        status, rows = classify_layer_overlaps(square(0.0, 0.0), [{'attributes': {'id': 'F1'}}])
        self.assertEqual(len(rows), 1)
        self.assertEqual(rows[0]['id'], 'F1')
        self.assertNotIn('overlap', rows[0])
        self.assertIn(status, {'multiple', 'candidate'})


if __name__ == '__main__':
    unittest.main()
