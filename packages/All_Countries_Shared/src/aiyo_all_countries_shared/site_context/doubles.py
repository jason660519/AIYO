"""Offline test doubles for the elevation Port.

Every double answers from synthetic data only, so the suite stays offline and
deterministic.
"""

from .contract import result_to_dict, validate_request
from .domain import (Artifact, ElevationResult, ElevationStats, ProviderError, Provenance,
                     TIER_ALLOWED_STAGES)


RETRIEVED_AT = '2026-12-17T06:00:00Z'


class SuccessDouble:
    """Offline double serving one elevation tier."""

    def __init__(self, tier='tier_4_regional_dem', *, allowed_stages=None, source_id=None,
                 surface_type='DTM', vertical_accuracy_m=0.5):
        """Configure the tier, licence stages and surface the double serves."""
        self.tier = tier
        self.allowed_stages = (tuple(allowed_stages) if allowed_stages
                               else TIER_ALLOWED_STAGES[tier])
        self.source_id = source_id or f'mock-{tier}'
        self.surface_type = surface_type
        self.vertical_accuracy_m = vertical_accuracy_m

    def fetch_elevation(self, request):
        """Return a valid elevation result for the request."""
        validate_request(request)
        if self.surface_type == 'DTM':
            artifacts = (Artifact(kind='dem_geotiff', path=f'mock/{self.tier}/elevation_dtm.tif'),
                         Artifact(kind='contours_geojson',
                                  path=f'mock/{self.tier}/contours.geojson'))
        else:
            artifacts = (Artifact(kind='dsm_geotiff', path=f'mock/{self.tier}/elevation_dsm.tif'),
                         Artifact(kind='building_footprints_geojson',
                                  path=f'mock/{self.tier}/buildings.geojson'))
        result = ElevationResult(
            contract_version=request['contract_version'],
            request_id=request['request_id'],
            input_hash=request['input_hash'],
            status='ok',
            surface_type=self.surface_type,
            elevation_tier=self.tier,
            units='m',
            datum='AHD',
            grid_resolution_m=2.0,
            stats=ElevationStats(min_elevation_m=27.42, max_elevation_m=29.18, mean_slope_pct=1.4),
            artifacts=artifacts,
            provenance=Provenance(source_id=self.source_id, retrieved_at=RETRIEVED_AT,
                                  datum='AHD', vertical_accuracy_m=self.vertical_accuracy_m,
                                  license='CC BY 4.0', allowed_stages=self.allowed_stages),
            error=None,
        )
        return result_to_dict(result)


class FailureDouble:
    """Offline double that fails with one of the standard error categories."""

    def __init__(self, category='unavailable', *, tier='tier_5_global_dem', allowed_stages=None):
        """Configure the error category, tier and licence stages of the failure."""
        self.category = category
        self.tier = tier
        self.allowed_stages = (tuple(allowed_stages) if allowed_stages
                               else TIER_ALLOWED_STAGES[tier])

    def fetch_elevation(self, request):
        """Raise the configured error category for the request."""
        validate_request(request)
        raise ProviderError(self.category, f'Simulated elevation failure: {self.category}')
