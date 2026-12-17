"""Domain core for the DA document set contract (`da-docset.v1`).

Derives a deterministic, pathway-consistent `DocSet`, `ComplianceRow` items,
and `GapItem` register from `nsw-casepack.v2` and `da-baseline.v1`. Pure domain
core: no filesystem, CLI, template, wall-clock, or third-party dependencies
(Ports & Adapters standard).
"""

from __future__ import annotations

from collections.abc import Collection
from dataclasses import dataclass
from enum import Enum
from hashlib import sha256
import json
import re

from aiyo_au_nsw_development_application.baseline.domain import (
    VERSION as BASELINE_VERSION,
    Baseline,
    Instrument,
    RequiredLevel,
    Requirement,
    is_dual_track,
    select_requirements,
)
from aiyo_au_nsw_shared.functions.casepack import VERSION_V2, CasePack, Proposal
from aiyo_all_countries_shared.evidence.domain import ControlAssessment, ControlStatus, EvidenceStatus, assess_control

from .pathway import GateStatus, PathwayDecision, cost_gaps, determine_pathway

VERSION = 'da-docset.v1'

_NUMBER_RE = re.compile(r'([0-9]+(?:\.[0-9]+)?)')
_RATIO_TO_ONE_RE = re.compile(r'^\s*([0-9]+(?:\.[0-9]+)?)\s*:\s*1\s*$')


class DocSetError(Exception):
    """Raised when inputs violate `da-docset.v1` preconditions."""


class DocCategory(str, Enum):
    FORM = 'form'
    COMPLIANCE = 'compliance'
    NARRATIVE = 'narrative'
    DRAWING = 'drawing'
    REPORT = 'report'
    REGISTER = 'register'


class DocStatus(str, Enum):
    READY = 'READY'
    DRAFT = 'DRAFT'
    TBC = 'TBC'
    WAIVED = 'WAIVED'
    BLOCKED = 'BLOCKED'
    FAILED = 'FAILED'


class ComplianceAssessment(str, Enum):
    COMPLIES = 'Complies'
    DOES_NOT_COMPLY = 'Does not comply'
    NOT_APPLICABLE = 'Not applicable'
    TBC = 'TBC'


@dataclass(frozen=True)
class DocProvenance:
    source_ids: tuple[str, ...]
    baseline_version: str
    template_id: str
    template_version: str
    renderer_version: str
    generated_at: str
    hash: str

    def as_dict(self) -> dict:
        return {
            'source_ids': list(self.source_ids),
            'baseline_version': self.baseline_version,
            'template_id': self.template_id,
            'template_version': self.template_version,
            'renderer_version': self.renderer_version,
            'generated_at': self.generated_at,
            'hash': self.hash,
        }


@dataclass(frozen=True)
class DocNaming:
    pattern: str
    resolved: str

    def as_dict(self) -> dict:
        return {
            'pattern': self.pattern,
            'resolved': self.resolved,
        }


@dataclass(frozen=True)
class DocEntry:
    id: str
    title_zh: str
    title_en: str
    category: DocCategory
    requirement_refs: tuple[str, ...]
    status: DocStatus
    produces: tuple[str, ...]
    evidence: tuple[str, ...]
    naming: DocNaming
    provenance: DocProvenance

    def as_dict(self) -> dict:
        return {
            'id': self.id,
            'title_zh': self.title_zh,
            'title_en': self.title_en,
            'category': self.category.value,
            'requirement_refs': list(self.requirement_refs),
            'status': self.status.value,
            'produces': list(self.produces),
            'evidence': list(self.evidence),
            'naming': self.naming.as_dict(),
            'provenance': self.provenance.as_dict(),
        }


@dataclass(frozen=True)
class ComplianceRow:
    ref: str
    clause: str
    requirement_text: str
    proposed: str
    assessment: ComplianceAssessment
    evidence: tuple[str, ...]
    needs_clause_4_6: bool = False
    note: str = ''

    def as_dict(self) -> dict:
        data: dict[str, object] = {
            'ref': self.ref,
            'clause': self.clause,
            'requirement_text': self.requirement_text,
            'proposed': self.proposed,
            'assessment': self.assessment.value,
            'evidence': list(self.evidence),
            'needs_clause_4_6': self.needs_clause_4_6,
        }
        if self.note:
            data['note'] = self.note
        return data


@dataclass(frozen=True)
class GapItem:
    id: str
    category: str
    severity: str
    status: str
    description: str
    ref: str = ''

    def as_dict(self) -> dict:
        data: dict[str, object] = {
            'id': self.id,
            'category': self.category,
            'severity': self.severity,
            'status': self.status,
            'description': self.description,
        }
        if self.ref:
            data['ref'] = self.ref
        return data


@dataclass(frozen=True)
class DocSet:
    version: str
    casepack_ref: str
    pathway: str
    determiner: str
    g1_gate: GateStatus
    pathway_decision: PathwayDecision
    baseline_ref: str
    as_of: str
    dual_track: bool
    dual_track_note: str
    entries: tuple[DocEntry, ...]
    compliance_rows: tuple[ComplianceRow, ...]
    gaps: tuple[GapItem, ...]
    revision: str
    generated_at: str
    renderer_version: str

    def as_dict(self) -> dict:
        return {
            'version': self.version,
            'casepack_ref': self.casepack_ref,
            'pathway': self.pathway,
            'determiner': self.determiner,
            'g1_gate': self.g1_gate.value,
            'pathway_decision': self.pathway_decision.as_dict(),
            'baseline_ref': self.baseline_ref,
            'as_of': self.as_of,
            'dual_track': self.dual_track,
            'dual_track_note': self.dual_track_note,
            'entries': [entry.as_dict() for entry in self.entries],
            'compliance_rows': [row.as_dict() for row in self.compliance_rows],
            'gaps': [gap.as_dict() for gap in self.gaps],
            'revision': self.revision,
            'generated_at': self.generated_at,
            'renderer_version': self.renderer_version,
        }


def _sha256_json(payload: object) -> str:
    canonical = json.dumps(payload, sort_keys=True, separators=(',', ':'))
    return sha256(canonical.encode('utf-8')).hexdigest()


def _ssd_appendix_code(index: int) -> str:
    """Convert 1-based appendix index to SSD double-letter code (A..Z, AA..ZZ)."""
    if index < 1:
        raise DocSetError(f'Appendix index must be >= 1, got {index}')
    chars: list[str] = []
    n = index
    while n > 0:
        n, rem = divmod(n - 1, 26)
        chars.append(chr(ord('A') + rem))
    return ''.join(reversed(chars))


def _appendix_naming(pathway: str, index: int, doc_type: str) -> DocNaming:
    if pathway == 'ssd':
        code = _ssd_appendix_code(index)
        return DocNaming(
            pattern='Appendix {AA} - {DocType}.pdf',
            resolved=f'Appendix {code} - {doc_type}.pdf',
        )
    return DocNaming(
        pattern='Appendix {n} - {DocType}.pdf',
        resolved=f'Appendix {index} - {doc_type}.pdf',
    )


def _build_entry(
    *,
    entry_id: str,
    title_zh: str,
    title_en: str,
    category: DocCategory,
    requirement_refs: tuple[str, ...],
    status: DocStatus,
    produces: tuple[str, ...],
    evidence: tuple[str, ...],
    naming: DocNaming,
    source_ids: tuple[str, ...],
    baseline_version: str,
    renderer_version: str,
    generated_at: str,
    template_id: str = 'TBC',
    template_version: str = 'TBC',
) -> DocEntry:
    content_hash = _sha256_json({
        'id': entry_id,
        'title_zh': title_zh,
        'title_en': title_en,
        'category': category.value,
        'requirement_refs': list(requirement_refs),
        'status': status.value,
        'produces': list(produces),
        'evidence': list(evidence),
        'naming': naming.as_dict(),
        'source_ids': list(source_ids),
        'baseline_version': baseline_version,
        'template_id': template_id,
        'template_version': template_version,
        'renderer_version': renderer_version,
        'generated_at': generated_at,
    })
    provenance = DocProvenance(
        source_ids=source_ids,
        baseline_version=baseline_version,
        template_id=template_id,
        template_version=template_version,
        renderer_version=renderer_version,
        generated_at=generated_at,
        hash=content_hash,
    )
    return DocEntry(
        id=entry_id,
        title_zh=title_zh,
        title_en=title_en,
        category=category,
        requirement_refs=requirement_refs,
        status=status,
        produces=produces,
        evidence=evidence,
        naming=naming,
        provenance=provenance,
    )


def _main_document_entries(
    pathway: str,
    *,
    casepack_source_ids: tuple[str, ...],
    baseline_version: str,
    renderer_version: str,
    generated_at: str,
) -> list[DocEntry]:
    if pathway == 'ssd':
        specs = (
            (
                'DOC-SCOPING',
                '範疇界定報告 (Scoping Report)',
                'Scoping Report',
                DocCategory.NARRATIVE,
                DocStatus.DRAFT,
                'Scoping Report.pdf',
            ),
            (
                'DOC-SEARS',
                '部長環境評估要求 (SEARs)',
                "Secretary's Environmental Assessment Requirements (SEARs)",
                DocCategory.REGISTER,
                DocStatus.TBC,
                'SEARs.pdf',
            ),
            (
                'DOC-EIS',
                '環境影響評估報告 (EIS)',
                'Environmental Impact Statement (EIS)',
                DocCategory.NARRATIVE,
                DocStatus.DRAFT,
                'Environmental Impact Statement (EIS).pdf',
            ),
        )
    else:
        specs = (
            (
                'DOC-SEE',
                '環境影響說明書 (SEE)',
                'Statement of Environmental Effects (SEE)',
                DocCategory.NARRATIVE,
                DocStatus.DRAFT,
                'Statement of Environmental Effects (SEE).pdf',
            ),
        )

    entries: list[DocEntry] = []
    for entry_id, title_zh, title_en, category, status, resolved in specs:
        naming = DocNaming(pattern='{DocType}.pdf', resolved=resolved)
        entries.append(
            _build_entry(
                entry_id=entry_id,
                title_zh=title_zh,
                title_en=title_en,
                category=category,
                requirement_refs=(),
                status=status,
                produces=(resolved,),
                evidence=(),
                naming=naming,
                source_ids=casepack_source_ids,
                baseline_version=baseline_version,
                renderer_version=renderer_version,
                generated_at=generated_at,
            )
        )
    return entries


def _parse_single_limit(value: str) -> float | None:
    ratio_match = _RATIO_TO_ONE_RE.match(value)
    if ratio_match:
        return float(ratio_match.group(1))
    matches = _NUMBER_RE.findall(value)
    if len(matches) != 1:
        return None
    try:
        return float(matches[0])
    except ValueError:
        return None


def _confirmed_control_limit(
    casepack: CasePack,
    assessments: dict[str, ControlAssessment],
    control_name: str,
) -> tuple[float | None, str]:
    assessment = assessments.get(control_name)
    if assessment is None or assessment.status is not ControlStatus.CONSISTENT:
        return None, ''
    for control in casepack.controls:
        if control.name == control_name:
            values = sorted({
                f.value
                for f in control.findings
                if f.status is EvidenceStatus.CONFIRMED and f.value.strip()
            })
            if len(values) == 1:
                return _parse_single_limit(values[0]), values[0]
    return None, ''


def _derive_compliance_row(
    req: Requirement,
    entry_id: str,
    casepack: CasePack,
    assessments: dict[str, ControlAssessment],
) -> ComplianceRow:
    if req.required_level is RequiredLevel.WAIVED:
        return ComplianceRow(
            ref=req.id,
            clause=req.clause,
            requirement_text=req.text,
            proposed='N/A (waived)',
            assessment=ComplianceAssessment.NOT_APPLICABLE,
            evidence=(entry_id,),
        )

    proposal = casepack.proposal
    assert proposal is not None
    req_sig = f'{req.id} {req.clause} {req.text}'.lower()

    if 'height' in req_sig and 'height' in assessments:
        return _compare_numeric_control(
            req=req,
            entry_id=entry_id,
            proposed_val=proposal.height_m,
            unit=' m',
            control_name='height',
            casepack=casepack,
            assessments=assessments,
        )

    if ('fsr' in req_sig or 'floor space ratio' in req_sig) and 'fsr' in assessments:
        return _compare_numeric_control(
            req=req,
            entry_id=entry_id,
            proposed_val=proposal.fsr,
            unit=':1',
            control_name='fsr',
            casepack=casepack,
            assessments=assessments,
        )

    return ComplianceRow(
        ref=req.id,
        clause=req.clause,
        requirement_text=req.text,
        proposed='TBC',
        assessment=ComplianceAssessment.TBC,
        evidence=(entry_id,),
    )


def _compare_numeric_control(
    *,
    req: Requirement,
    entry_id: str,
    proposed_val: float | None,
    unit: str,
    control_name: str,
    casepack: CasePack,
    assessments: dict[str, ControlAssessment],
) -> ComplianceRow:
    if proposed_val is None:
        return ComplianceRow(
            ref=req.id,
            clause=req.clause,
            requirement_text=req.text,
            proposed='TBC',
            assessment=ComplianceAssessment.TBC,
            evidence=(entry_id,),
            note=f'Missing proposal value for {control_name}',
        )

    proposed_text = f'{proposed_val:g}{unit}'
    limit, raw_limit = _confirmed_control_limit(casepack, assessments, control_name)
    if limit is None:
        return ComplianceRow(
            ref=req.id,
            clause=req.clause,
            requirement_text=req.text,
            proposed=proposed_text,
            assessment=ComplianceAssessment.TBC,
            evidence=(entry_id,),
            note=f'Control {control_name!r} has no single confirmed numeric limit',
        )

    if proposed_val <= limit:
        return ComplianceRow(
            ref=req.id,
            clause=req.clause,
            requirement_text=req.text,
            proposed=proposed_text,
            assessment=ComplianceAssessment.COMPLIES,
            evidence=(entry_id,),
            note=f'Within confirmed control limit ({raw_limit})',
        )

    return ComplianceRow(
        ref=req.id,
        clause=req.clause,
        requirement_text=req.text,
        proposed=proposed_text,
        assessment=ComplianceAssessment.DOES_NOT_COMPLY,
        evidence=(entry_id,),
        needs_clause_4_6=True,
        note=f'Exceeds confirmed control limit ({raw_limit}); Clause 4.6 variation required',
    )


def _proposal_missing_gaps(proposal: Proposal) -> list[GapItem]:
    checks = (
        *((key, 'high', label) for key, label in cost_gaps(proposal).items()),
        ('height_m', 'medium', 'Proposed building height (height_m)'),
        ('storeys', 'medium', 'Proposed storey count (storeys)'),
        ('fsr', 'medium', 'Proposed floor space ratio (fsr)'),
        ('dwellings', 'medium', 'Proposed dwelling count (dwellings)'),
        ('parking', 'medium', 'Proposed car parking count (parking)'),
    )
    gaps: list[GapItem] = []
    for field_name, severity, label in checks:
        if severity == 'high' or getattr(proposal, field_name) is None:
            gaps.append(
                GapItem(
                    id=f'GAP-DATA-{field_name.upper()}',
                    category='missing_data',
                    severity=severity,
                    status='to_supplement',
                    description=f'TBC: missing {label}; cannot fabricate value',
                    ref=f'proposal.{field_name}',
                )
            )
    return gaps


def _resolve_doc_category(raw: str, req_id: str) -> DocCategory:
    try:
        return DocCategory(raw)
    except ValueError as error:
        raise DocSetError(
            f'Requirement {req_id!r} has invalid doc_category {raw!r}'
        ) from error


def derive_docset(
    casepack: CasePack,
    baseline: Baseline,
    *,
    triggers: Collection[str] = frozenset(),
    as_of_year: int = 2026,
    generated_at: str = 'TBC',
    renderer_version: str = 'core-only',
) -> DocSet:
    """Deterministically derive a `da-docset.v1` from `nsw-casepack.v2` and `da-baseline.v1`."""
    if casepack.version != VERSION_V2:
        raise DocSetError(
            f'derive_docset requires {VERSION_V2!r}, got {casepack.version!r}'
        )
    if casepack.proposal is None:
        raise DocSetError('derive_docset requires casepack.proposal to be present')
    if baseline.version != BASELINE_VERSION:
        raise DocSetError(
            f'derive_docset requires baseline version {BASELINE_VERSION!r}, '
            f'got {baseline.version!r}'
        )

    parcel_part = ','.join(p.parcel_id for p in casepack.address.parcels)
    proposal_hash = _sha256_json(casepack.proposal.as_dict())
    casepack_ref = f'{casepack.version}:{casepack.jurisdiction.code}:{parcel_part}:{proposal_hash}'
    baseline_ref = f'{baseline.version}:{baseline.jurisdiction}:{baseline.as_of}'
    baseline_version = f'{baseline.version}@{baseline.as_of}'

    decision = determine_pathway(
        casepack.proposal,
        jurisdiction_code=casepack.jurisdiction.code,
        as_of_year=as_of_year,
        lodgement_year=baseline.lodgement_year,
        declared_pathway=casepack.pathway,
    )

    dual_track = is_dual_track(baseline, as_of_year)
    dual_track_note = decision.dual_track_note
    if dual_track and not dual_track_note:
        dual_track_note = (
            f'Dual-track baseline: lodged {baseline.lodgement_year} vs as-of {as_of_year}'
        )

    gaps: list[GapItem] = []

    if decision.gate_status is not GateStatus.PASS:
        if decision.gate_status is GateStatus.BLOCKED:
            gaps.append(
                GapItem(
                    id='GAP-G1-BLOCKED',
                    category='gate_g1',
                    severity='high',
                    status='blocked',
                    description=decision.basis,
                    ref='G1',
                )
            )
        else:
            for idx, contradiction in enumerate(decision.contradictions, start=1):
                gaps.append(
                    GapItem(
                        id=f'GAP-G1-FAIL-{idx}',
                        category='gate_g1',
                        severity='high',
                        status='contradiction',
                        description=contradiction,
                        ref='G1',
                    )
                )
        gaps.extend(_proposal_missing_gaps(casepack.proposal))

        return _finalize_docset(
            casepack_ref=casepack_ref,
            decision=decision,
            baseline_ref=baseline_ref,
            as_of=casepack.as_of,
            dual_track=dual_track,
            dual_track_note=dual_track_note,
            entries=(),
            compliance_rows=(),
            gaps=tuple(gaps),
            generated_at=generated_at,
            renderer_version=renderer_version,
        )

    pathway = decision.pathway
    casepack_source_ids = tuple(sorted(casepack.sources.keys()))
    instruments: dict[str, Instrument] = {inst.id: inst for inst in baseline.instruments}
    control_assessments: dict[str, ControlAssessment] = {
        ctrl.name: assess_control(ctrl) for ctrl in casepack.controls
    }

    entries = _main_document_entries(
        pathway,
        casepack_source_ids=casepack_source_ids,
        baseline_version=baseline_version,
        renderer_version=renderer_version,
        generated_at=generated_at,
    )

    selected = select_requirements(baseline, pathway, frozenset(triggers))

    # Group requirements that intentionally target the same named document while
    # preserving deterministic first-seen order.
    grouped: dict[tuple[str, str], list[Requirement]] = {}
    for req in selected:
        category = _resolve_doc_category(req.doc_category, req.id)
        group_key = (
            (category.value, req.doc_title_en)
            if req.doc_title_en
            else (category.value, f'__req__:{req.id}')
        )
        grouped.setdefault(group_key, []).append(req)

    compliance_rows: list[ComplianceRow] = []

    for appendix_idx, req_group in enumerate(grouped.values(), start=1):
        first = req_group[0]
        category = _resolve_doc_category(first.doc_category, first.id)
        title_en = first.doc_title_en or f'{first.clause} ({first.id})'
        title_zh = first.doc_title_zh or title_en
        entry_id = f'DOC-APP-{appendix_idx:02d}'

        all_waived = all(r.required_level is RequiredLevel.WAIVED for r in req_group)
        if all_waived:
            status = DocStatus.WAIVED
        elif category in (DocCategory.DRAWING, DocCategory.REPORT, DocCategory.FORM):
            status = DocStatus.TBC
        else:
            status = DocStatus.DRAFT

        naming = _appendix_naming(pathway, appendix_idx, title_en)
        evidence_expected = tuple(
            dict.fromkeys(item for r in req_group for item in r.evidence_expected)
        )
        source_ids = tuple(
            sorted(
                set(casepack_source_ids)
                | {
                    instruments[r.instrument_id].source_ref
                    for r in req_group
                    if r.instrument_id in instruments
                }
            )
        )
        entry = _build_entry(
            entry_id=entry_id,
            title_zh=title_zh,
            title_en=title_en,
            category=category,
            requirement_refs=tuple(r.id for r in req_group),
            status=status,
            produces=(naming.resolved,),
            evidence=evidence_expected,
            naming=naming,
            source_ids=source_ids,
            baseline_version=baseline_version,
            renderer_version=renderer_version,
            generated_at=generated_at,
        )
        entries.append(entry)

        if status is DocStatus.TBC:
            severity = (
                'medium'
                if category in (DocCategory.DRAWING, DocCategory.REPORT)
                else 'low'
            )
            gaps.append(
                GapItem(
                    id=f'GAP-DOC-{entry_id}',
                    category='missing_evidence',
                    severity=severity,
                    status='missing',
                    description=f'TBC: awaiting external input for {title_en}',
                    ref=entry_id,
                )
            )

        for req in req_group:
            row = _derive_compliance_row(req, entry_id, casepack, control_assessments)
            compliance_rows.append(row)
            if row.needs_clause_4_6:
                gaps.append(
                    GapItem(
                        id=f'GAP-CL46-{req.id}',
                        category='clause_4_6',
                        severity='high',
                        status='to_supplement',
                        description=(
                            f'Clause 4.6 / MERIT variation required for {req.clause} '
                            f'({req.id}): proposed {row.proposed}'
                        ),
                        ref=req.id,
                    )
                )

    gaps.extend(_proposal_missing_gaps(casepack.proposal))

    return _finalize_docset(
        casepack_ref=casepack_ref,
        decision=decision,
        baseline_ref=baseline_ref,
        as_of=casepack.as_of,
        dual_track=dual_track,
        dual_track_note=dual_track_note,
        entries=tuple(entries),
        compliance_rows=tuple(compliance_rows),
        gaps=tuple(gaps),
        generated_at=generated_at,
        renderer_version=renderer_version,
    )


def _finalize_docset(
    *,
    casepack_ref: str,
    decision: PathwayDecision,
    baseline_ref: str,
    as_of: str,
    dual_track: bool,
    dual_track_note: str,
    entries: tuple[DocEntry, ...],
    compliance_rows: tuple[ComplianceRow, ...],
    gaps: tuple[GapItem, ...],
    generated_at: str,
    renderer_version: str,
) -> DocSet:
    revision = _sha256_json({
        'version': VERSION,
        'casepack_ref': casepack_ref,
        'pathway': decision.pathway,
        'determiner': decision.determiner,
        'g1_gate': decision.gate_status.value,
        'pathway_decision': decision.as_dict(),
        'baseline_ref': baseline_ref,
        'as_of': as_of,
        'dual_track': dual_track,
        'dual_track_note': dual_track_note,
        'entries': [entry.as_dict() for entry in entries],
        'compliance_rows': [row.as_dict() for row in compliance_rows],
        'gaps': [gap.as_dict() for gap in gaps],
        'generated_at': generated_at,
        'renderer_version': renderer_version,
    })
    return DocSet(
        version=VERSION,
        casepack_ref=casepack_ref,
        pathway=decision.pathway,
        determiner=decision.determiner,
        g1_gate=decision.gate_status,
        pathway_decision=decision,
        baseline_ref=baseline_ref,
        as_of=as_of,
        dual_track=dual_track,
        dual_track_note=dual_track_note,
        entries=entries,
        compliance_rows=compliance_rows,
        gaps=gaps,
        revision=revision,
        generated_at=generated_at,
        renderer_version=renderer_version,
    )
