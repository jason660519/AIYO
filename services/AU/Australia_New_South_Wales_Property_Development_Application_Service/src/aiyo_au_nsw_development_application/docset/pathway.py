"""NSW approval pathway decision tree and Gate G1 consistency check.

Implements the deterministic rules in `pathway_decision_matrix.md` (§1 and §2) under
EP&A Act 1979 s4.36 and SEPP (Planning Systems) 2021 Schedules 1, 2 and 6.
Missing monetary inputs (QS CIV or EDC) block Gate G1 rather than fabricating values
(ADR-002 N3).
"""

from __future__ import annotations

from dataclasses import dataclass
from enum import Enum

from aiyo_au_nsw_shared.functions.casepack import Proposal

SSD_DETERMINER = 'Minister / IPC'
RSD_DETERMINER_2026 = 'LPP (on behalf of Planning Panel from 2026-01-16)'
RSD_DETERMINER_PRE_2026 = 'Sydney Western City Planning Panel (SWCPP)'
LOCAL_DA_DETERMINER = 'Council / LPP'

GREATER_SYDNEY_REGIONS = frozenset({'greater_sydney', 'city_of_sydney'})


class GateStatus(str, Enum):
    PASS = 'pass'
    FAIL = 'fail'
    BLOCKED = 'blocked'


@dataclass(frozen=True)
class PathwayDecision:
    pathway: str
    determiner: str
    basis: str
    gate_status: GateStatus
    contradictions: tuple[str, ...] = ()
    dual_track_note: str = ''

    def as_dict(self) -> dict:
        return {
            'pathway': self.pathway,
            'determiner': self.determiner,
            'basis': self.basis,
            'gate_status': self.gate_status.value,
            'contradictions': list(self.contradictions),
            'dual_track_note': self.dual_track_note,
        }


def _rsd_determiner(year: int) -> str:
    return RSD_DETERMINER_2026 if year >= 2026 else RSD_DETERMINER_PRE_2026


def _is_city_of_sydney(jurisdiction_code: str, region: str) -> bool:
    jur_upper = jurisdiction_code.upper()
    return ('SYDNEY' in jur_upper and 'CITY' in jur_upper) or region == 'city_of_sydney'


def cost_regime(proposal: Proposal) -> str | None:
    """PS 25-004 savings provisions use portal submission, not the review date."""
    submitted = proposal.original_submitted_on if proposal.is_modification else proposal.submitted_on
    if submitted:
        return 'CIV' if submitted < '2024-03-04' else 'EDC'
    year = proposal.submission_year
    if proposal.is_modification or not year or year == 2024:
        return None
    return 'CIV' if year < 2024 else 'EDC'


def cost_gaps(p: Proposal) -> dict[str, str]:
    if p.ministerial_ssd:
        return {}
    regime = cost_regime(p)
    if regime is None:
        key = 'original_submitted_on' if p.is_modification else 'submitted_on'
        return {key: 'submission date for CIV/EDC transition'}
    category = p.category.strip().lower()
    if (regime == 'CIV' and category == 'seniors_or_public_housing'
            and (p.dwellings or 0) > 75):
        return {}
    name = regime.lower()
    gaps = {}
    if regime == 'EDC' and p.edc_excludes_gst is not True:
        gaps['edc_excludes_gst'] = 'EDC excluding GST'
    if category == 'residential_infill_affordable' and p.infill_applicable is not False:
        if p.infill_applicable is None:
            gaps['infill_applicable'] = 'Housing SEPP applicability'
        if p.permissible is not True:
            gaps['permissible'] = 'permissibility under applicable instruments'
        if p.region.strip().lower() not in GREATER_SYDNEY_REGIONS | {'regional'}:
            gaps['region'] = 'verified threshold region'
        key = 'residential_' + name + '_aud'
        if not getattr(p, key):
            gaps[key] = 'residential-component ' + regime
        source = 'residential_' + name + '_qs_ref'
        if not getattr(p, source):
            gaps[source] = 'QS source for residential ' + regime
        if gaps:
            return gaps
        if getattr(p, key) > _infill_threshold(p):
            return {}
    if not getattr(p, name + '_qs_ref'):
        gaps[name + '_qs_ref'] = 'QS source for whole-project ' + regime
    if not getattr(p, name + '_aud'):
        gaps[name + '_aud'] = 'whole-project ' + regime
    return gaps


def _infill_threshold(p: Proposal) -> int:
    return 75_000_000 if p.region.strip().lower() in GREATER_SYDNEY_REGIONS else 30_000_000


def _route(p: Proposal, jurisdiction: str, year: int) -> tuple[str, str, str]:
    if p.ministerial_ssd:
        return 'ssd', SSD_DETERMINER, 'EP&A Act s4.36(3) Ministerial Order / HDA'
    category = p.category.strip().lower()
    region = p.region.strip().lower()
    regime = cost_regime(p)
    gaps = cost_gaps(p)
    if gaps:
        return 'tbc', 'TBC', 'TBC: missing ' + ', '.join(gaps.values())
    legacy = regime == 'CIV'
    total = p.civ_aud if legacy else p.edc_aud
    if category == 'residential_infill_affordable' and p.infill_applicable:
        component = p.residential_civ_aud if legacy else p.residential_edc_aud
        threshold = _infill_threshold(p)
        if component > threshold:
            return 'ssd', SSD_DETERMINER, f'Sch 1 cl 26A residential {regime} > AUD {threshold}'
    elif category in ('build_to_rent', 'seniors_or_public_housing', 'hotel_or_commercial_tourist'):
        if not legacy:
            return 'tbc', 'TBC', 'TBC: category-specific EDC test requires review'
        if category == 'seniors_or_public_housing':
            if (p.dwellings or 0) > 75 or total > 30_000_000:
                return 'ssd', SSD_DETERMINER, 'Legacy seniors/public housing CIV or dwelling test'
        elif category == 'build_to_rent':
            if total > (50_000_000 if region in GREATER_SYDNEY_REGIONS else 30_000_000):
                return 'ssd', SSD_DETERMINER, 'Legacy build-to-rent CIV threshold'
        elif total > 100_000_000:
            return 'ssd', SSD_DETERMINER, 'Legacy hotel/commercial CIV threshold'
    elif category not in ('general', 'general_residential', 'specified_rsd',
                           'residential_infill_affordable'):
        return 'tbc', 'TBC', 'TBC: unclassified development'
    threshold = 5_000_000 if category == 'specified_rsd' else 30_000_000
    if total > threshold and not _is_city_of_sydney(jurisdiction, region):
        return 'rsd', _rsd_determiner(year), f'Whole-project {regime} > AUD {threshold}'
    return 'local_da', LOCAL_DA_DETERMINER, f'No modelled SSD/RSD trigger using {regime}'


def determine_pathway(
    proposal: Proposal,
    *,
    jurisdiction_code: str = '',
    as_of_year: int = 2026,
    lodgement_year: int | None = None,
    declared_pathway: str | None = None,
) -> PathwayDecision:
    pathway, determiner, basis = _route(proposal, jurisdiction_code, as_of_year)
    dual_track_note = ''
    if lodgement_year is not None and lodgement_year != as_of_year:
        dual_track_note = f'Lodged {lodgement_year} vs as-of {as_of_year}'
        if pathway == 'rsd':
            dual_track_note += f' ({_rsd_determiner(lodgement_year)} vs {determiner})'

    contradictions: list[str] = []
    gate_status = GateStatus.BLOCKED if pathway == 'tbc' else GateStatus.PASS
    if declared_pathway is not None:
        declared_norm = declared_pathway.strip().lower()
        if declared_norm and declared_norm != 'tbc' and pathway != 'tbc':
            if declared_norm != pathway:
                gate_status = GateStatus.FAIL
                contradictions.append(
                    f'G1 pathway contradiction: declared {declared_norm!r} '
                    f'differs from computed {pathway!r} ({basis})'
                )

    return PathwayDecision(
        pathway=pathway,
        determiner=determiner,
        basis=basis,
        gate_status=gate_status,
        contradictions=tuple(contradictions),
        dual_track_note=dual_track_note,
    )
