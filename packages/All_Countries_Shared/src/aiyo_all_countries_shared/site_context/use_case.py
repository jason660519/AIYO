"""The cross-country elevation waterfall.

The waterfall lives in the use case, never inside a single adapter: sources
are tried in the order the caller supplies, and the first acceptable result
wins. When every source fails the outcome is an explicit missing value, not
a fabricated elevation.
"""

from copy import deepcopy
from dataclasses import dataclass

from .contract import (ContractError, VERSION, make_request, missing_result, validate_result)
from .domain import (ProviderError, RETRYABLE_ERROR_CATEGORIES, TierCandidate, select_tier,
                     tier_permits_stage)
from .verify import VerificationError, verify_result


@dataclass(frozen=True)
class ElevationAttempt:
    """One source attempt recorded by the waterfall."""

    tier: str | None
    source_id: str | None
    status: str
    category: str | None
    message: str | None


@dataclass(frozen=True)
class ElevationOutcome:
    """The waterfall outcome for one elevation request."""

    request: dict
    result: dict
    attempts: tuple[ElevationAttempt, ...]
    preferred_tier: str | None
    selected_tier: str | None

    @property
    def resolved(self):
        """True when a source supplied an elevation."""
        return self.result['status'] == 'ok'

    @property
    def missing(self):
        """True when no source could supply an elevation."""
        return self.result['status'] == 'missing'


def _source_id(result):
    provenance = result.get('provenance') or {}
    return provenance.get('source_id')


def _try_provider(provider, candidate, wire, stage):
    """Run one source and return its attempt record plus any accepted result."""
    try:
        raw = provider.fetch_elevation(deepcopy(wire))
    except ProviderError as exc:
        return (ElevationAttempt(candidate.tier, None, 'failed', exc.category, exc.message), None)
    except Exception:
        # Adapter internals must never leak across the Port.
        return (ElevationAttempt(candidate.tier, None, 'failed', 'adapter_error',
                                 'Elevation adapter failed'), None)
    if not isinstance(raw, dict):
        return (ElevationAttempt(candidate.tier, None, 'failed', 'adapter_error',
                                 'Elevation adapter returned a malformed result'), None)
    try:
        validate_result(raw, wire)
    except ContractError:
        return (ElevationAttempt(candidate.tier, None, 'failed', 'adapter_error',
                                 'Elevation result failed validation'), None)
    if raw['status'] != 'ok':
        error = raw['error'] or {}
        return (ElevationAttempt(candidate.tier, _source_id(raw), 'failed', error.get('category'),
                                 error.get('message')), None)
    if not tier_permits_stage(raw['elevation_tier'], stage):
        message = f'tier {raw["elevation_tier"]} is not permitted for stage {stage}'
        return (ElevationAttempt(candidate.tier, _source_id(raw), 'failed', 'no_coverage',
                                 message), None)
    try:
        verify_result(raw, wire)
    except VerificationError:
        return (ElevationAttempt(candidate.tier, _source_id(raw), 'failed', 'adapter_error',
                                 'Elevation result failed verification'), None)
    return (ElevationAttempt(candidate.tier, _source_id(raw), 'ok', None, None), deepcopy(raw))


def _missing_outcome(wire, attempts):
    categories = [attempt.category for attempt in attempts if attempt.category]
    category = categories[-1] if categories else 'no_coverage'
    return missing_result(wire, category, category in RETRYABLE_ERROR_CATEGORIES,
                          'No elevation source satisfied the request')


def resolve_elevation(request, providers, *, contract_version=VERSION):
    """Resolve an elevation request through the ordered source waterfall.

    Args:
        request: the domain ElevationRequest to resolve.
        providers: the ordered elevation sources to try, most precise first.
        contract_version: the contract version to stamp on the request payload.

    Returns:
        An ElevationOutcome holding the accepted result, or an explicit
        missing-value result when no source could serve the request.
    """
    wire = make_request(request, contract_version=contract_version)
    stage = wire['required_stage']
    ordered = list(providers)
    candidates = [TierCandidate(provider.tier, provider.allowed_stages) for provider in ordered]
    preferred = select_tier(candidates, stage)
    attempts: list[ElevationAttempt] = []
    for provider, candidate in zip(ordered, candidates):
        if not candidate.permits(stage):
            attempts.append(ElevationAttempt(candidate.tier, None, 'skipped', None,
                                             f'source not permitted for stage {stage}'))
            continue
        attempt, accepted = _try_provider(provider, candidate, wire, stage)
        attempts.append(attempt)
        if accepted is not None:
            return ElevationOutcome(wire, accepted, tuple(attempts), preferred,
                                    accepted['elevation_tier'])
    return ElevationOutcome(wire, _missing_outcome(wire, attempts), tuple(attempts),
                            preferred, None)
