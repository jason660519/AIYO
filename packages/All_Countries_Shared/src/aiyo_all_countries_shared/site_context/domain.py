"""Cross-country elevation and site-context domain rules (standard library only).

This module owns the vendor-neutral vocabulary of the elevation Port: the
request and result models, the elevation tier ordering, the design stage
policy and the waterfall selection rule. It must never import a third-party
library, a jurisdiction package or a vendor SDK.
"""

from dataclasses import asdict, dataclass
from datetime import datetime
import hashlib
import json
import math
import re


ELEVATION_TIERS = (
    'tier_1_registered_survey',
    'tier_2_gov_lidar',
    'tier_3_calibrated_drone',
    'tier_4_regional_dem',
    'tier_5_global_dem',
)

# Design stages each tier class may serve, from the elevation waterfall table.
TIER_ALLOWED_STAGES = {
    'tier_1_registered_survey': ('G0', 'G1', 'G2', 'G3', 'G4', 'G5'),
    'tier_2_gov_lidar': ('G0', 'G1', 'G2', 'G3', 'G4'),
    'tier_3_calibrated_drone': ('G0', 'G1', 'G2', 'G3'),
    'tier_4_regional_dem': ('G0', 'G1', 'G2'),
    'tier_5_global_dem': ('G0', 'G1'),
}

SURFACE_TYPES = ('DTM', 'DSM')

# Every artifact kind belongs to exactly one surface type; DTM and DSM never mix.
ARTIFACT_SURFACE_TYPES = {
    'dem_geotiff': 'DTM',
    'contours_geojson': 'DTM',
    'spot_height_points_geojson': 'DTM',
    'dsm_geotiff': 'DSM',
    'building_footprints_geojson': 'DSM',
}

ERROR_CATEGORIES = ('unavailable', 'rate_limited', 'auth_error', 'no_coverage', 'adapter_error')
RETRYABLE_ERROR_CATEGORIES = ('unavailable', 'rate_limited', 'adapter_error')

STAGES = ('G0', 'G1', 'G2', 'G3', 'G4', 'G5')
LOCAL_ORIGIN_MODES = ('parcel_sw_corner', 'parcel_centroid', 'site_centroid', 'request_center')
RESULT_STATUSES = ('ok', 'failed', 'missing')

_ISO_UTC = re.compile(r'^\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}(\.\d+)?Z$')


def digest(value):
    """Return a stable SHA-256 hex digest for a JSON-serialisable value."""
    return hashlib.sha256(json.dumps(value, sort_keys=True, separators=(',', ':'),
                                     allow_nan=False).encode()).hexdigest()


def finite(value, label):
    """Raise ValueError unless the value is a finite real number."""
    if type(value) not in (int, float) or not math.isfinite(value):
        raise ValueError(f'{label} must be finite')


def is_iso_utc(value):
    """True when the value is an ISO 8601 UTC timestamp such as 2026-12-17T06:00:00Z."""
    if not isinstance(value, str) or not _ISO_UTC.fullmatch(value):
        return False
    try:
        datetime.strptime(value[:-1],
                          '%Y-%m-%dT%H:%M:%S.%f' if '.' in value else '%Y-%m-%dT%H:%M:%S')
    except ValueError:
        return False
    return True


class ProviderError(Exception):
    """Raised by an elevation adapter to signal a mapped error category."""

    def __init__(self, category, message='Elevation provider failed'):
        """Record the error category and a safe message for the Port result."""
        if category not in ERROR_CATEGORIES:
            raise ValueError(f'unknown error category: {category!r}')
        super().__init__(message)
        self.category = category
        self.message = message


@dataclass(frozen=True)
class CentreWgs84:
    """A WGS84 latitude and longitude pair."""

    lat: float
    lon: float

    def __post_init__(self):
        """Reject coordinates that are not finite or out of range."""
        finite(self.lat, 'latitude')
        finite(self.lon, 'longitude')
        if not -90 <= self.lat <= 90:
            raise ValueError('latitude must be within -90..90')
        if not -180 <= self.lon <= 180:
            raise ValueError('longitude must be within -180..180')


@dataclass(frozen=True)
class ElevationRequest:
    """A vendor-neutral elevation lookup request."""

    request_id: str
    centre_wgs84: CentreWgs84
    radius_m: float
    target_crs: str
    local_origin_mode: str
    contour_interval_m: float
    required_stage: str

    def __post_init__(self):
        """Reject request fields that no adapter could honour."""
        if (not isinstance(self.request_id, str)
                or not re.fullmatch(r'[A-Za-z0-9_-]+', self.request_id)):
            raise ValueError('request_id must use letters, digits, underscore or dash')
        finite(self.radius_m, 'radius')
        if self.radius_m <= 0:
            raise ValueError('radius_m must be positive')
        if not isinstance(self.target_crs, str) or not self.target_crs.strip():
            raise ValueError('target_crs must be a non-empty string')
        if self.local_origin_mode not in LOCAL_ORIGIN_MODES:
            raise ValueError(f'unknown local origin mode: {self.local_origin_mode!r}')
        finite(self.contour_interval_m, 'contour interval')
        if self.contour_interval_m <= 0:
            raise ValueError('contour_interval_m must be positive')
        if self.required_stage not in STAGES:
            raise ValueError(f'unknown design stage: {self.required_stage!r}')

    @property
    def input_hash(self):
        """Digest of the site inputs, excluding the request identifier."""
        payload = {key: value for key, value in asdict(self).items() if key != 'request_id'}
        return digest(payload)


@dataclass(frozen=True)
class Provenance:
    """The provenance block every external elevation result must carry."""

    source_id: str
    retrieved_at: str
    datum: str
    vertical_accuracy_m: float | None
    license: str
    allowed_stages: tuple[str, ...]

    def __post_init__(self):
        """Reject incomplete provenance and a zero vertical accuracy."""
        if not isinstance(self.source_id, str) or not self.source_id.strip():
            raise ValueError('source_id must be a non-empty string')
        if not is_iso_utc(self.retrieved_at):
            raise ValueError('retrieved_at must be an ISO 8601 UTC timestamp')
        if not isinstance(self.datum, str) or not self.datum.strip():
            raise ValueError('datum must be a non-empty string')
        if self.vertical_accuracy_m is not None:
            finite(self.vertical_accuracy_m, 'vertical accuracy')
            if self.vertical_accuracy_m <= 0:
                raise ValueError('vertical_accuracy_m must be null or greater than zero')
        if not isinstance(self.license, str) or not self.license.strip():
            raise ValueError('license must be a non-empty string')
        if not self.allowed_stages:
            raise ValueError('allowed_stages must list at least one design stage')
        for stage in self.allowed_stages:
            if stage not in STAGES:
                raise ValueError(f'unknown design stage: {stage!r}')


@dataclass(frozen=True)
class Artifact:
    """A delivered elevation artifact with its declared kind."""

    kind: str
    path: str

    def __post_init__(self):
        """Reject unknown artifact kinds and empty paths."""
        if self.kind not in ARTIFACT_SURFACE_TYPES:
            raise ValueError(f'unknown artifact kind: {self.kind!r}')
        if not isinstance(self.path, str) or not self.path.strip():
            raise ValueError('artifact path must be a non-empty string')


@dataclass(frozen=True)
class ElevationStats:
    """Elevation statistics measured over the requested radius."""

    min_elevation_m: float
    max_elevation_m: float
    mean_slope_pct: float

    def __post_init__(self):
        """Reject non-finite statistics and an inverted elevation range."""
        finite(self.min_elevation_m, 'min elevation')
        finite(self.max_elevation_m, 'max elevation')
        finite(self.mean_slope_pct, 'mean slope')
        if self.max_elevation_m < self.min_elevation_m:
            raise ValueError('max_elevation_m must not be below min_elevation_m')


@dataclass(frozen=True)
class ErrorInfo:
    """The structured error carried by an unsuccessful elevation result."""

    category: str
    retryable: bool
    message: str

    def __post_init__(self):
        """Reject categories outside the standard error taxonomy."""
        if self.category not in ERROR_CATEGORIES:
            raise ValueError(f'unknown error category: {self.category!r}')
        if type(self.retryable) is not bool:
            raise ValueError('retryable must be a boolean')
        if not isinstance(self.message, str) or not self.message.strip():
            raise ValueError('message must be a non-empty string')


@dataclass(frozen=True)
class ElevationResult:
    """A vendor-neutral elevation result."""

    contract_version: str
    request_id: str
    input_hash: str
    status: str
    surface_type: str | None
    elevation_tier: str | None
    units: str
    datum: str | None
    grid_resolution_m: float | None
    stats: ElevationStats | None
    artifacts: tuple[Artifact, ...]
    provenance: Provenance | None
    error: ErrorInfo | None

    def __post_init__(self):
        """Reject results that mix surfaces, omit provenance or fabricate elevation."""
        if self.status not in RESULT_STATUSES:
            raise ValueError(f'unknown result status: {self.status!r}')
        if self.units != 'm':
            raise ValueError('units must be metres')
        if self.status == 'ok':
            if self.surface_type not in SURFACE_TYPES:
                raise ValueError('a successful result must declare a surface type')
            if self.elevation_tier not in ELEVATION_TIERS:
                raise ValueError('a successful result must declare an elevation tier')
            if self.provenance is None:
                raise ValueError('a successful result must carry provenance')
            if not self.artifacts:
                raise ValueError('a successful result must carry at least one artifact')
            if self.stats is None:
                raise ValueError('a successful result must carry elevation statistics')
            if not isinstance(self.datum, str) or not self.datum.strip():
                raise ValueError('a successful result must declare a datum')
            if self.grid_resolution_m is None:
                raise ValueError('a successful result must declare a grid resolution')
            finite(self.grid_resolution_m, 'grid resolution')
            if self.grid_resolution_m <= 0:
                raise ValueError('grid_resolution_m must be positive')
            if self.error is not None:
                raise ValueError('a successful result must not carry an error')
            if self.provenance.datum != self.datum:
                raise ValueError('datum must match the provenance datum')
            for artifact in self.artifacts:
                if ARTIFACT_SURFACE_TYPES[artifact.kind] != self.surface_type:
                    raise ValueError('artifact kind does not match the surface type')
        else:
            if self.error is None:
                raise ValueError('an unsuccessful result must carry an error')
            if (self.artifacts or self.stats or self.provenance or self.surface_type
                    or self.elevation_tier or self.datum or self.grid_resolution_m):
                raise ValueError('an unsuccessful result must not carry elevation data')


def tier_rank(tier):
    """Return the waterfall position of a tier; lower is more precise."""
    try:
        return ELEVATION_TIERS.index(tier)
    except ValueError:
        raise ValueError(f'unknown elevation tier: {tier!r}') from None


def tier_permits_stage(tier, stage):
    """True when the tier accuracy class may be used at the given design stage."""
    if stage not in STAGES:
        raise ValueError(f'unknown design stage: {stage!r}')
    if tier not in TIER_ALLOWED_STAGES:
        raise ValueError(f'unknown elevation tier: {tier!r}')
    return stage in TIER_ALLOWED_STAGES[tier]


@dataclass(frozen=True)
class TierCandidate:
    """An elevation source offered to the waterfall."""

    tier: str
    allowed_stages: tuple[str, ...]

    def __post_init__(self):
        """Reject unknown tiers and unknown design stages."""
        object.__setattr__(self, 'allowed_stages', tuple(self.allowed_stages))
        tier_rank(self.tier)
        if not self.allowed_stages:
            raise ValueError('allowed_stages must list at least one design stage')
        for stage in self.allowed_stages:
            if stage not in STAGES:
                raise ValueError(f'unknown design stage: {stage!r}')

    def permits(self, stage):
        """True when the source licence and the tier class both allow the stage."""
        return stage in self.allowed_stages and tier_permits_stage(self.tier, stage)


def select_tier(candidates, required_stage):
    """Return the most precise available tier permitted for the stage.

    Args:
        candidates: ordered TierCandidate entries offered to the waterfall.
        required_stage: the design stage the elevation must satisfy.

    Returns:
        The best permitted tier, or None when no candidate may serve the stage.
    """
    if required_stage not in STAGES:
        raise ValueError(f'unknown design stage: {required_stage!r}')
    permitted = [candidate for candidate in candidates if candidate.permits(required_stage)]
    if not permitted:
        return None
    return min(permitted, key=lambda candidate: tier_rank(candidate.tier)).tier
