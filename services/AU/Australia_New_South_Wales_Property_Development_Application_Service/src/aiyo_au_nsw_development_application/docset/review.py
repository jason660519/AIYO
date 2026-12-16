"""Draft review projections. No changes to the da-docset.v1 wire format."""
from collections import Counter
from collections.abc import Collection

from aiyo_au_nsw_development_application.baseline.domain import Baseline, select_requirements
from aiyo_au_nsw_shared.functions.casepack import CasePack
from .domain import DocSetError, derive_docset
from .pathway import GateStatus

SEE = (
    'Introduction', 'Subject site', 'Site analysis', 'Development proposal',
    'Statutory situation', 'Planning assessment', 'Conclusion',
)
EIS = (
    'Signed declaration', 'Executive summary', 'Introduction', 'Site analysis',
    'Strategic context', 'Development proposal', 'Statutory context',
    'Stakeholder engagement', 'Impact assessment', 'Project justification',
    'Conclusion', 'Response to submissions and supplements',
)
IMPACTS = (
    'Site suitability', 'Access and traffic', 'Streetscape and design', 'Services',
    'Privacy, views and overshadowing', 'Social and economic effects', 'Flora and fauna',
)


def skeleton(pathway: str) -> list[dict]:
    if pathway not in ('local_da', 'rsd', 'ssd'):
        raise DocSetError('Unknown main document')
    topics = {
        'Planning assessment': IMPACTS + ('Draft instruments', 'DCP', 'Public interest'),
        'Statutory situation': ('Zoning and permissibility', 'SEPP', 'LEP'),
        'Statutory context': ('SEARs', 'EP&A s4.15', 'EPBC cross-reference'),
        'Impact assessment': IMPACTS + ('Mitigation and monitoring',),
    }
    return [dict(title=t, status='TBC', topics=list(topics.get(t, ())))
            for t in (EIS if pathway == 'ssd' else SEE)]


def review(pack: CasePack, baseline: Baseline, *, triggers: Collection[str] = (),
           as_of_year: int) -> dict:
    _, result = prepare(pack, baseline, triggers=triggers, as_of_year=as_of_year)
    return result


def prepare(pack: CasePack, baseline: Baseline, *, triggers: Collection[str], as_of_year: int):
    if (pack.jurisdiction.code, pack.as_of) != (baseline.jurisdiction, baseline.as_of):
        raise DocSetError('Review requires matching jurisdiction and date')
    if str(as_of_year) != baseline.as_of[:4]:
        raise DocSetError('Review year differs from baseline')
    docset = derive_docset(pack, baseline, triggers=triggers, as_of_year=as_of_year)
    result = dict(docset=docset.as_dict(), baseline_revision=baseline.revision,
                  sections=[], coverage=None, unresolved=[], release_ready=False)
    if docset.g1_gate is not GateStatus.PASS:
        return docset, result
    if docset.pathway not in baseline.pathway_scope:
        raise DocSetError('Pathway outside baseline')
    expected = select_requirements(baseline, docset.pathway, triggers)
    rows = docset.compliance_rows
    if Counter(r.id for r in expected) != Counter(r.ref for r in rows):
        raise DocSetError('Missing or duplicate compliance rows')
    result['unresolved'] = [row.ref for row in rows if row.assessment.value == 'TBC']
    result.update(sections=skeleton(docset.pathway),
                  coverage=coverage(baseline, expected, [r.as_dict() for r in rows]))
    return docset, result


def coverage(baseline, requirements, rows):
    counts = {}
    for inst in baseline.instruments:
        refs = {req.id for req in requirements if req.instrument_id == inst.id}
        matched = [r for r in rows if r['ref'] in refs and r['assessment']]
        counts[inst.id] = dict(expected=len(refs), populated=len(matched),
                               unresolved=sum(r['assessment'] == 'TBC' for r in matched))
    return counts


def archive_comparison(baseline: Baseline, pathway: str, source_ref: str) -> dict:
    """Compare an observed submission's checklist in isolation, never issue a DocSet."""
    if pathway not in baseline.pathway_scope or not source_ref.strip():
        raise DocSetError('Missing historical route or evidence')
    requirements = select_requirements(baseline, pathway)
    rows = [dict(ref=req.id, clause=req.clause, requirement=req.text,
                 evidence=list(req.evidence_expected), assessment='TBC') for req in requirements]
    return dict(mode='archive_only', release_ready=False, pathway=pathway,
                source_ref=source_ref, baseline_revision=baseline.revision,
                sections=skeleton(pathway), rows=rows,
                coverage=coverage(baseline, requirements, rows))
