"""Assemble one Stage 1 G1 report bundle from one screening result.

Three deliverables share a single report ID, revision and parcel list:
`14_Feasibility_Report_Stage1.pdf`, `01_Address_Match.json` and `Sources.csv`.
`validate` proves the three stay consistent so the PRD MVP-07 check has a
machine-verifiable form.
"""

import csv
import io
import json
from dataclasses import dataclass
from hashlib import sha256
from textwrap import wrap

from aiyo_all_countries_shared.evidence.domain import OptionStatus

from aiyo_all_countries_shared.pdf import render_pdf

PDF_NAME = '14_Feasibility_Report_Stage1.pdf'
JSON_NAME = '01_Address_Match.json'
CSV_NAME = 'Sources.csv'

RECOMMENDATIONS = {
    'blocked': 'Conditional: a critical check is unavailable. Do not rely on this screening yet.',
    'conflict': 'Hold: sources conflict on a required control. Resolve the conflict before deciding.',
    'proceed': 'Proceed: at least one option warrants the next round of checks.',
    'conditional': 'Conditional: no option is cleared yet. Complete the open checks first.',
    'stop': 'Stop: every listed option has traceable exclusion evidence.',
}


class ReportError(Exception):
    """Raised when a bundle cannot be assembled or fails consistency checks."""


@dataclass(frozen=True)
class Bundle:
    report_id: str
    revision: str
    files: dict[str, bytes]

    @property
    def text(self) -> str:
        return self.files[PDF_NAME].decode('latin-1')


def make_report_id(jurisdiction: str, parcel_ids) -> str:
    data = json.dumps({'jurisdiction': jurisdiction, 'parcel_ids': sorted(parcel_ids)},
                      sort_keys=True, separators=(',', ':'))
    return 'RPT-' + sha256(data.encode()).hexdigest()[:16]


def recommendation(result: dict) -> str:
    options = result['options']
    if result['delivery_blocked']:
        return RECOMMENDATIONS['blocked']
    if any(o['status'] == OptionStatus.CONDITIONAL_ON_CONFLICT for o in options):
        return RECOMMENDATIONS['conflict']
    if any(o['status'] == OptionStatus.WORTH_INVESTIGATING for o in options):
        return RECOMMENDATIONS['proceed']
    if any(o['status'] == OptionStatus.CONDITIONAL_ON_UNKNOWN for o in options):
        return RECOMMENDATIONS['conditional']
    return RECOMMENDATIONS['stop']


def _source_rows(result: dict, sources: dict) -> list[dict]:
    used = sorted({s for c in result['controls'] for s in c['sources']})
    rows = []
    for source_id in used:
        source = sources.get(source_id)
        if source is None:
            raise ReportError(f'Unknown source referenced by report: {source_id}')
        rows.append({'source_id': source.source_id, 'title': source.title, 'clause': source.clause,
                     'effective_date': source.effective_date, 'retrieved_at': source.retrieved_at,
                     'url': source.url})
    return rows


def _next_checks(result: dict) -> list[str]:
    checks = []
    for option in result['options']:
        for name in option['missing']:
            checks.append(f'Obtain the missing {name} check for: {option["name"]}')
        for name in option['holding']:
            checks.append(f'Resolve the {name} source conflict for: {option["name"]}')
    return sorted(set(checks)) or ['No open checks for the listed options.']


def _data_note(result: dict) -> str:
    if result.get('synthetic', True):
        return 'Synthetic data. This is not a planning approval or a design.'
    return ('Real jurisdictional data, unverified. Screening only; not a planning approval or a '
            'design, and not for release.')


def _flood_notice(result: dict, source_rows: list[dict]) -> list[str]:
    flood = next((c for c in result['controls'] if c['name'] == 'flood'), None)
    if result['delivery_blocked'] or not flood or flood['status'] != 'unknown':
        return []
    lines = [
        '',
        '*** FLOOD NOT CHECKED ***',
        'This report does not show whether the land is flood affected. Do not read it as flood free.',
        'Obtain a s10.7 planning certificate from the council before relying on any option.',
    ]
    for row in source_rows:
        if row['source_id'] in flood['sources'] and row['source_id'] != 'NSW-FLOOD':
            lines += [f'{row["title"]}:', f'  {row["url"]}']
    return lines


def _pdf_lines(result: dict, address: str, source_rows: list[dict]) -> list[str]:
    parcel_text = ', '.join(result['parcel_ids'])
    counts = summarise_from(result)
    lines = [
        'Development Opportunity Screening - Stage 1 (Screening only)',
        _data_note(result),
        *_flood_notice(result, source_rows),
        '',
        f'Report ID: {result["_report_id"]}',
        f'Revision:  {result["revision"]}',
        f'As of:     {result["as_of"]}',
        f'Address:   {address}',
        f'Jurisdiction: {result["jurisdiction"]}',
        f'Parcels:   {parcel_text}',
        f'Purpose:   {result["purpose"]}',
        '',
        '1. Summary',
        f'Recommendation: {recommendation(result)}',
        'Options: ' + '  '.join(f'{k}={v}' for k, v in sorted(counts.items())),
        f'Delivery blocked: {"yes" if result["delivery_blocked"] else "no"}',
    ]
    lines += [f'  Blocked by: {reason}' for reason in result['block_reasons']]
    lines += ['', '2. Planning and site controls']
    for control in result['controls']:
        flag = 'critical' if control['critical'] else 'supporting'
        lines.append(f'[{control["status"]}] {control["name"]} ({flag}) - {control["detail"]}')
        if control['sources']:
            lines.append(f'  sources: {", ".join(control["sources"])}')
    lines += ['', '3. Options']
    for option in result['options']:
        lines.append(f'[{option["status"]}] {option["name"]}')
        lines.append(f'  {option["basis"]}')
        if option['evidence']:
            lines.append(f'  evidence: {", ".join(option["evidence"])}')
        if option['missing']:
            lines.append(f'  missing: {", ".join(option["missing"])}')
        if option['holding']:
            lines.append(f'  hold: {", ".join(option["holding"])}')
    lines += ['', '4. Next checks']
    lines += [f'- {check}' for check in _next_checks(result)]
    lines += ['', '5. Sources']
    for row in source_rows:
        lines.append(f'{row["source_id"]} | {row["clause"]} | eff {row["effective_date"]} '
                     f'| read {row["retrieved_at"]} | {row["url"]}')
    return [part for line in lines for part in _fit(line)]


def _fit(line: str) -> list[str]:
    """Wrap to the page width, keeping URLs and source IDs whole."""
    indent = ' ' * (len(line) - len(line.lstrip()) + 2)
    return wrap(line, 95, subsequent_indent=indent, break_long_words=False,
                break_on_hyphens=False) or ['']


def summarise_from(result: dict) -> dict[str, int]:
    counts = {status.value: 0 for status in OptionStatus}
    for option in result['options']:
        counts[option['status']] += 1
    return counts


def assemble(result: dict, address: str, sources: dict) -> Bundle:
    if result.get('status') != 'screened':
        raise ReportError(f'Cannot assemble a report for status {result.get("status")!r}')
    report_id = make_report_id(result['jurisdiction'], result['parcel_ids'])
    source_rows = _source_rows(result, sources)
    synthetic = bool(result.get('synthetic', True))

    address_match = {
        'version': 'g1.report.v1', 'synthetic': synthetic, 'report_id': report_id,
        'revision': result['revision'], 'as_of': result['as_of'],
        'jurisdiction': result['jurisdiction'], 'formatted_address': address,
        'parcels': list(result['parcel_ids']),
        'match_confidence': 'synthetic' if synthetic else 'jurisdiction-record',
    }
    if result.get('provenance'):
        address_match['provenance'] = result['provenance']
    buffer = io.StringIO()
    fields = ['source_id', 'title', 'clause', 'effective_date', 'retrieved_at', 'url',
              'report_id', 'revision']
    writer = csv.DictWriter(buffer, fieldnames=fields, lineterminator='\n')
    writer.writeheader()
    for row in source_rows:
        writer.writerow(row | {'report_id': report_id, 'revision': result['revision']})

    stamped = result | {'_report_id': report_id}
    pdf = render_pdf(_pdf_lines(stamped, address, source_rows))
    files = {
        PDF_NAME: pdf,
        JSON_NAME: (json.dumps(address_match, indent=2, sort_keys=True) + '\n').encode(),
        CSV_NAME: buffer.getvalue().encode(),
    }
    return Bundle(report_id, result['revision'], files)


def validate(bundle: Bundle, result: dict) -> None:
    """Raise ReportError unless the three deliverables agree on identity and facts."""
    try:
        address_match = json.loads(bundle.files[JSON_NAME])
        rows = list(csv.DictReader(io.StringIO(bundle.files[CSV_NAME].decode())))
    except (KeyError, ValueError, UnicodeDecodeError) as error:
        raise ReportError(f'Bundle is unreadable: {error}') from error

    if address_match.get('report_id') != bundle.report_id or \
            address_match.get('revision') != bundle.revision:
        raise ReportError('Address Match JSON disagrees on report ID or revision')
    if list(address_match.get('parcels', [])) != sorted(result['parcel_ids']):
        raise ReportError('Address Match JSON parcel list disagrees with the screening result')
    synthetic = bool(result.get('synthetic', True))
    if address_match.get('synthetic') is not synthetic:
        raise ReportError('Address Match JSON disagrees on the synthetic data flag')
    if not synthetic:
        if not address_match.get('provenance'):
            raise ReportError('A real-data report must carry provenance')
        if address_match.get('provenance') != result.get('provenance'):
            raise ReportError('Address Match JSON provenance disagrees with the screening result')
    if any(row.get('report_id') != bundle.report_id or row.get('revision') != bundle.revision
           for row in rows):
        raise ReportError('Sources.csv disagrees on report ID or revision')
    if rows and rows[0].get('source_id') == '':
        raise ReportError('Sources.csv has an empty source row')

    cited = {s for c in result['controls'] for s in c['sources']}
    listed = {row['source_id'] for row in rows}
    if cited - listed:
        raise ReportError(f'Sources.csv is missing cited sources: {sorted(cited - listed)}')

    text = bundle.text
    if bundle.report_id not in text or bundle.revision not in text:
        raise ReportError('PDF does not carry the report ID and revision')
    if summarise_from(result) != result['summary']:
        raise ReportError('Report summary counts disagree with the option list')
    for option in result['options']:
        if option['name'].split(' (')[0] not in text:
            raise ReportError(f'PDF is missing option: {option["name"]}')
