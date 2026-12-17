"""DA baseline domain model (`da-baseline.v1`) and output port (`BaselineSource`).

Contains pure planning-requirement structures and deterministic selection rules
with no filesystem, CLI, or template dependencies (Ports & Adapters standard).
"""

from .domain import (
    VALID_PATHWAYS,
    VERSION,
    Applicability,
    Baseline,
    BaselineError,
    BaselineSource,
    Instrument,
    InstrumentKind,
    RequiredLevel,
    Requirement,
    baseline_from_dict,
    is_dual_track,
    select_requirements,
)

__all__ = [
    'VALID_PATHWAYS',
    'VERSION',
    'Applicability',
    'Baseline',
    'BaselineError',
    'BaselineSource',
    'Instrument',
    'InstrumentKind',
    'RequiredLevel',
    'Requirement',
    'baseline_from_dict',
    'is_dual_track',
    'select_requirements',
]
