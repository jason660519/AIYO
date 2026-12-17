"""DA document set domain core (`da-docset.v1`) and NSW pathway decision tree.

Pure domain rules for Gate G1 pathway determination, document-set derivation,
compliance rows, and gap analysis (Ports & Adapters standard).
"""

from .domain import (
    VERSION,
    ComplianceAssessment,
    ComplianceRow,
    DocCategory,
    DocEntry,
    DocNaming,
    DocProvenance,
    DocSet,
    DocSetError,
    DocStatus,
    GapItem,
    derive_docset,
)
from .pathway import (
    GateStatus,
    PathwayDecision,
    determine_pathway,
)

__all__ = [
    'VERSION',
    'ComplianceAssessment',
    'ComplianceRow',
    'DocCategory',
    'DocEntry',
    'DocNaming',
    'DocProvenance',
    'DocSet',
    'DocSetError',
    'DocStatus',
    'GapItem',
    'GateStatus',
    'PathwayDecision',
    'derive_docset',
    'determine_pathway',
]
