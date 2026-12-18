"""Verification of elevation results (Python standard library only).

Verification runs on the wire payload an adapter returns. It answers the
questions the JSON Schema cannot: is the artifact path safe, is the
provenance complete, is the vertical accuracy honest, do the artifact kinds
match the declared surface, and may the tier serve the requested stage.
"""

from .domain import ARTIFACT_SURFACE_TYPES, ELEVATION_TIERS, SURFACE_TYPES, tier_permits_stage


PROVENANCE_FIELDS = ('source_id', 'retrieved_at', 'datum', 'vertical_accuracy_m', 'license',
                     'allowed_stages')


class VerificationError(ValueError):
    """Raised when an elevation result fails verification."""


def is_safe_relative_path(path):
    """True when the artifact path stays inside the artifact root."""
    if not isinstance(path, str) or not path:
        return False
    parts = path.split('/')
    if any(part in ('', '.', '..') for part in parts):
        return False
    return '\\' not in path and ':' not in path and not path.startswith('/')


def verify_artifact_path(path):
    """Raise VerificationError unless the artifact path is a safe relative path."""
    if not is_safe_relative_path(path):
        raise VerificationError('artifact path must be a safe relative path')


def verify_provenance(provenance):
    """Raise VerificationError unless the provenance block is present and complete.

    The block carries exactly the six standard fields, and the vertical
    accuracy is never zero: an unknown accuracy is null, not a false zero.
    """
    if provenance is None:
        raise VerificationError('result must carry a provenance block')
    missing = [field for field in PROVENANCE_FIELDS if field not in provenance]
    if missing:
        raise VerificationError(f'provenance is missing: {", ".join(missing)}')
    unexpected = [field for field in provenance if field not in PROVENANCE_FIELDS]
    if unexpected:
        raise VerificationError('provenance carries unexpected fields')
    accuracy = provenance['vertical_accuracy_m']
    if accuracy is not None:
        if type(accuracy) not in (int, float):
            raise VerificationError('vertical_accuracy_m must be a number or null')
        if accuracy == 0:
            raise VerificationError('vertical_accuracy_m must never be zero')
        if accuracy < 0:
            raise VerificationError('vertical_accuracy_m must not be negative')
    if not provenance['allowed_stages']:
        raise VerificationError('provenance must list the allowed design stages')


def verify_artifact_kinds(surface_type, artifacts):
    """Raise VerificationError unless every artifact kind matches the surface type.

    A DTM result may not carry a DSM artifact and the other way round: the
    two surfaces are never mixed.
    """
    if surface_type not in SURFACE_TYPES:
        raise VerificationError('result must declare a DTM or DSM surface type')
    for artifact in artifacts:
        kind = artifact.get('kind')
        if kind not in ARTIFACT_SURFACE_TYPES:
            raise VerificationError(f'unknown artifact kind: {kind!r}')
        if ARTIFACT_SURFACE_TYPES[kind] != surface_type:
            raise VerificationError('artifact kind does not match the surface type')


def verify_result(result, request):
    """Verify an elevation result against the request it answers.

    Args:
        result: the wire result payload.
        request: the wire request payload the result answers.

    Returns:
        The verified result payload.

    Raises:
        VerificationError: when the result breaks a verification rule.
    """
    if result.get('status') != 'ok':
        raise VerificationError('only a successful elevation result can be verified')
    verify_provenance(result.get('provenance'))
    for artifact in result.get('artifacts') or []:
        verify_artifact_path(artifact.get('path'))
    verify_artifact_kinds(result.get('surface_type'), result.get('artifacts') or [])
    tier = result.get('elevation_tier')
    if tier not in ELEVATION_TIERS:
        raise VerificationError('result must declare a known elevation tier')
    if not tier_permits_stage(tier, request['required_stage']):
        raise VerificationError('elevation tier is not permitted for the requested stage')
    return result
