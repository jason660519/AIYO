"""Internal evidence checks. An archive comparison never authorises a submission."""
from collections import Counter
from dataclasses import dataclass
from typing import Protocol

from .domain import DocCategory, DocSet, DocStatus
from .pathway import GateStatus


@dataclass(frozen=True)
class Sheet:
    number: str
    frame: str
    discipline: str
    scale_denominator: int
    true_north: bool
    scale_bar: bool


class DrawingSource(Protocol):
    def sheets(self, entry_id: str) -> tuple[Sheet, ...]: ...


@dataclass(frozen=True)
class Asset:
    id: str
    file: str
    kind: str
    sha256: str
    reviewed_hash: str = ''


def filled(value):
    return isinstance(value, str) and value.strip().casefold() not in ('', 'tbc', 'unknown', 'n/a')


def check(docset: DocSet, assets: tuple[Asset, ...], drawings: DrawingSource, forms: dict,
          *, format_review: str = '', resolved: tuple[str, ...] = ()) -> dict:
    issues = {key: [] for key in ('G5', 'G6', 'G7', 'G8', 'G9')}
    entries = {e.id: e for e in docset.entries if e.status is not DocStatus.WAIVED}
    supplied = {item.id: item for item in assets}
    counts = Counter(item.file.casefold() for item in assets)
    numbers = set()
    for item in assets:
        if not filled(item.id) or not filled(item.file) or counts[item.file.casefold()] != 1:
            issues['G6'].append(f'{item.id}: unnamed or duplicate file')
        if docset.g1_gate is GateStatus.PASS and (item.id not in entries or
                                                 entries[item.id].category.value != item.kind):
            issues['G6'].append(f'{item.id}: not mapped to active document of same kind')
        if not item.sha256 or item.reviewed_hash != item.sha256:
            issues['G8'].append(f'{item.id}: missing or unreviewed file')
        if not item.file.lower().endswith('.pdf'):
            issues['G9'].append(f'{item.id}: expected PDF')
        if item.kind != 'drawing':
            continue
        sheets = drawings.sheets(item.id)
        if not sheets:
            issues['G5'].append(f'{item.id}: missing drawing schedule')
        for sheet in sheets:
            key = sheet.number.strip().casefold()
            scale = sheet.scale_denominator
            if (not filled(key) or key in numbers or not filled(sheet.frame)
                    or not filled(sheet.discipline) or sheet.true_north is not True
                    or sheet.scale_bar is not True or type(scale) is not int or scale <= 0
                    or sheet.discipline.casefold() == 'landscape' and scale not in (100, 200)
                    or sheet.discipline.casefold() == 'escp' and scale > 500):
                issues['G5'].append(f'{item.id}: check sheet {key} frame, number, scale and north')
            numbers.add(key)
    if not numbers:
        issues['G5'].append('Drawing schedule required')
    if not any(item.kind == 'report' for item in assets):
        issues['G6'].append('Technical report index required')
    if len(supplied) != len(assets):
        issues['G6'].append('Duplicate document ID')
    for key, entry in entries.items():
        if key not in supplied:
            gate = {DocCategory.DRAWING: 'G5', DocCategory.REPORT: 'G6'}.get(entry.category, 'G8')
            issues[gate].append(f'{key}: missing {entry.title_en}')
    for field in ('applicant', 'site', 'proposal', 'owner_consent_ref', 'design_verification_ref'):
        if not filled(forms.get(field)):
            issues['G7'].append(f'{field}: required for apartment review')
    for ref in ('owner_consent_ref', 'design_verification_ref'):
        item = supplied.get(forms.get(ref))
        if not item or item.kind != 'form':
            issues['G7'].append(f'{ref}: missing form evidence')
    if forms.get('owner_consent_ref') and forms.get('owner_consent_ref') == forms.get('design_verification_ref'):
        issues['G7'].append('Distinct design and owner evidence required')
    if not entries:
        issues['G8'].append('Empty register')
    for gap in docset.gaps:
        if gap.category == 'missing_data' or gap.id not in resolved:
            issues['G9'].append(gap.id)
    for row in docset.compliance_rows:
        if row.assessment.value == 'TBC' and (row.ref not in resolved or any(
                entry.category is DocCategory.COMPLIANCE and row.ref in entry.requirement_refs
                for entry in entries.values())):
            issues['G9'].append(row.ref)
    if not filled(format_review):
        issues['G9'].append('Lodgement guidelines review outstanding')
    status = {'G1': docset.g1_gate.value}
    active = docset.g1_gate is GateStatus.PASS
    for gate, gaps in issues.items():
        status[gate] = ('blocked' if gaps else 'pass') if active else 'not_run'
        active = active and not gaps
    return dict(gates=status, issues=issues, exportable=active)
