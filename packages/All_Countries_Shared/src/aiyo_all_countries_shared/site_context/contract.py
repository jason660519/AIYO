"""Versioned Port contract for the cross-country elevation and site context sources.

The Port is the only seam a jurisdiction adapter may bind to. Vendor payloads
never cross it: adapters convert their own formats into the request and result
schemas declared in `schemas/`.
"""

import json
from pathlib import Path
import re
from typing import Protocol

from jsonschema import Draft202012Validator, ValidationError

from .domain import CentreWgs84, ElevationRequest, ElevationResult, ERROR_CATEGORIES


VERSION = '1.0.0'
MAJOR = int(VERSION.split('.')[0])
SCHEMAS = Path(__file__).resolve().parent / 'schemas'
CONTRACT_VERSION_PATTERN = re.compile(r'^\d+\.\d+\.\d+$')


class ContractError(ValueError):
    """Raised when a payload does not satisfy the Port contract."""


class UnsupportedVersion(ContractError):
    """Raised when a payload carries an unsupported contract version."""


class ElevationPort(Protocol):
    """A vendor-neutral elevation source.

    An adapter declares the precision tier it serves and the design stages
    its licence allows; the waterfall in `use_case.py` decides which source
    may answer a request.
    """

    tier: str
    allowed_stages: tuple[str, ...]

    def fetch_elevation(self, request: dict) -> dict:
        """Return an elevation result for the validated request payload."""


class SiteContextPort(Protocol):
    """A vendor-neutral parcel, neighbour, road and tree context source.

    The context payload keeps the same envelope rules as the elevation Port;
    its dedicated request and result schemas land with the first jurisdiction
    adapter.
    """

    def fetch_site_context(self, request: dict) -> dict:
        """Return a site context result for the validated request payload."""


def _validate(kind, value):
    """Validate a payload against the versioned schema for its kind."""
    version = value.get('contract_version') if isinstance(value, dict) else None
    if not isinstance(version, str) or not CONTRACT_VERSION_PATTERN.fullmatch(version):
        raise UnsupportedVersion(f'unsupported elevation contract version: {version!r}')
    if int(version.split('.')[0]) != MAJOR:
        raise UnsupportedVersion(f'unsupported elevation contract major version: {version!r}')
    try:
        json.dumps(value, allow_nan=False)
        schema = json.loads((SCHEMAS / f'{kind}-v1.json').read_text())
        Draft202012Validator(schema).validate(value)
    except (ValidationError, ValueError, TypeError) as exc:
        raise ContractError(f'invalid elevation {kind}') from exc


def request_from_dict(payload: dict) -> ElevationRequest:
    """Rebuild the domain request model from a wire request payload."""
    centre = payload['center_wgs84']
    return ElevationRequest(
        request_id=payload['request_id'],
        centre_wgs84=CentreWgs84(lat=centre['lat'], lon=centre['lon']),
        radius_m=payload['radius_m'],
        target_crs=payload['target_crs'],
        local_origin_mode=payload['local_origin_mode'],
        contour_interval_m=payload['contour_interval_m'],
        required_stage=payload['required_stage'],
    )


def result_to_dict(result: ElevationResult) -> dict:
    """Convert the domain result model into its wire payload."""
    return {
        'contract_version': result.contract_version,
        'request_id': result.request_id,
        'input_hash': result.input_hash,
        'status': result.status,
        'surface_type': result.surface_type,
        'elevation_tier': result.elevation_tier,
        'units': result.units,
        'datum': result.datum,
        'grid_resolution_m': result.grid_resolution_m,
        'stats': None if result.stats is None else {
            'min_elevation_m': result.stats.min_elevation_m,
            'max_elevation_m': result.stats.max_elevation_m,
            'mean_slope_pct': result.stats.mean_slope_pct,
        },
        'artifacts': [{'kind': artifact.kind, 'path': artifact.path}
                      for artifact in result.artifacts],
        'provenance': None if result.provenance is None else {
            'source_id': result.provenance.source_id,
            'retrieved_at': result.provenance.retrieved_at,
            'datum': result.provenance.datum,
            'vertical_accuracy_m': result.provenance.vertical_accuracy_m,
            'license': result.provenance.license,
            'allowed_stages': list(result.provenance.allowed_stages),
        },
        'error': None if result.error is None else {
            'category': result.error.category,
            'retryable': result.error.retryable,
            'message': result.error.message,
        },
    }


def validate_request(request):
    """Validate an elevation request payload against the v1 contract.

    Args:
        request: the wire request payload.

    Raises:
        ContractError: when the payload breaks the request schema or its hash.
    """
    _validate('request', request)
    try:
        rebuilt = request_from_dict(request)
    except (KeyError, TypeError, ValueError) as exc:
        raise ContractError('invalid elevation request') from exc
    if rebuilt.input_hash != request['input_hash']:
        raise ContractError('request input_hash does not match the request payload')


def validate_result(result, request):
    """Validate an elevation result payload against the v1 contract.

    Args:
        result: the wire result payload.
        request: the wire request payload the result answers.

    Raises:
        ContractError: when the payload breaks the result schema or the
            identity of the request it answers.
    """
    _validate('result', result)
    for key in ('contract_version', 'request_id', 'input_hash'):
        if result[key] != request[key]:
            raise ContractError(f'result {key} does not match request')
    if result['status'] == 'ok' and result['datum'] != result['provenance']['datum']:
        raise ContractError('result datum does not match the provenance datum')


def make_request(request, *, contract_version=VERSION):
    """Build the wire request payload for an elevation request.

    Args:
        request: the domain ElevationRequest to publish.
        contract_version: the contract version to stamp on the payload.

    Returns:
        The validated request payload.
    """
    payload = {
        'contract_version': contract_version,
        'request_id': request.request_id,
        'input_hash': request.input_hash,
        'center_wgs84': {'lat': request.centre_wgs84.lat, 'lon': request.centre_wgs84.lon},
        'radius_m': request.radius_m,
        'target_crs': request.target_crs,
        'local_origin_mode': request.local_origin_mode,
        'contour_interval_m': request.contour_interval_m,
        'required_stage': request.required_stage,
    }
    validate_request(payload)
    return payload


def _empty_result(request, status, category, retryable, message):
    return {
        'contract_version': request['contract_version'],
        'request_id': request['request_id'],
        'input_hash': request['input_hash'],
        'status': status,
        'surface_type': None,
        'elevation_tier': None,
        'units': 'm',
        'datum': None,
        'grid_resolution_m': None,
        'stats': None,
        'artifacts': [],
        'provenance': None,
        'error': {'category': category, 'retryable': bool(retryable), 'message': message},
    }


def failed_result(request, category, retryable, message):
    """Build a structured failure result that carries no elevation value.

    Args:
        request: the wire request payload the failure answers.
        category: one of the standard error categories.
        retryable: whether the caller may retry the same request.
        message: a safe, vendor-free explanation.

    Returns:
        The failed result payload.
    """
    if category not in ERROR_CATEGORIES:
        raise ValueError(f'unknown error category: {category!r}')
    return _empty_result(request, 'failed', category, retryable, message)


def missing_result(request, category, retryable, message):
    """Build an explicit missing-value result for an exhausted waterfall.

    The result states that no elevation exists for the request; it never
    carries a zero elevation in place of the missing value.

    Args:
        request: the wire request payload the outcome answers.
        category: one of the standard error categories.
        retryable: whether the caller may retry the same request.
        message: a safe, vendor-free explanation.

    Returns:
        The missing result payload.
    """
    if category not in ERROR_CATEGORIES:
        raise ValueError(f'unknown error category: {category!r}')
    return _empty_result(request, 'missing', category, retryable, message)
