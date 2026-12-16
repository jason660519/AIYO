"""Batch NSW G0-G1 screening and blind cross-check scoring harness.

Runs ``screen_address`` over a manifest of NSW addresses, records aggregate
public-source cache/latency metrics, emits blind review templates
(``crosscheck_template.json`` and ``crosscheck_sheet.csv``) stripped of AIYO
verdicts, and scores completed blind judgements against PRD §8 gates via
``aiyo_au_nsw_feasibility_report.screening.blind_test.evaluate_blind_test_pack``.

Honesty rule: any non-independent-planner review (such as ``ai_crosscheck``)
always forces ``synthetic=True`` and ``commercial_release_ready=False`` with an
explicit governance blocker.
"""
from __future__ import annotations

import argparse
import csv
from datetime import date
import json
from dataclasses import replace
from pathlib import Path
import re
import sys
from time import perf_counter
from typing import Mapping, Sequence

from aiyo_au_nsw_feasibility_report.screening.benchmark import (
    BenchmarkCase,
    BenchmarkError,
    ExpectedControl,
    ExpectedOption,
)
from aiyo_au_nsw_feasibility_report.screening.blind_test import (
    BlindTestGovernance,
    evaluate_blind_test_pack,
)

from aiyo_au_nsw_shared.functions.public_data import PublicData
from aiyo_au_nsw_feasibility_report.workflows.screen import screen_address

BATCH_VERSION = 'nsw.batch.v1'
CROSSCHECK_TEMPLATE_VERSION = 'nsw.crosscheck.v1'
CROSSCHECK_SCORE_VERSION = 'nsw.crosscheck.score.v1'
AI_CROSSCHECK_BLOCKER = (
    'Synthetic / AI cross-check cannot satisfy PRD §8 commercial blind test'
)

CASE_ID_PATTERN = re.compile(r'[A-Za-z0-9][A-Za-z0-9._-]{0,63}')

EXPECTED_CONTROL_FIELDS: tuple[tuple[str, str, bool], ...] = (
    ('expected_zoning_status', 'zoning', True),
    ('expected_height_status', 'height', True),
    ('expected_fsr_status', 'fsr', True),
    ('expected_heritage_status', 'heritage', True),
    ('expected_flood_status', 'flood', True),
)

CROSSCHECK_CSV_COLUMNS: tuple[str, ...] = (
    'case_id',
    'address',
    'parcel_ids',
    'scenario_tags',
    'expected_zoning_status',
    'expected_height_status',
    'expected_fsr_status',
    'expected_heritage_status',
    'expected_flood_status',
    'expected_primary_option',
    'expected_delivery_blocked',
    'expected_permitted_uses',
    'reviewer_notes',
)


def _write_json(path: Path, payload: Mapping) -> None:
    path.write_text(
        json.dumps(payload, indent=2, sort_keys=True) + '\n',
        encoding='utf-8',
    )


def _clean_str(value: object, label: str) -> str:
    if not isinstance(value, str) or not value.strip():
        raise ValueError(f'{label} must be a non-empty string')
    return value.strip()


def _parse_bool_optional(value: object, label: str) -> bool | None:
    if value is None:
        return None
    if isinstance(value, bool):
        return value
    if isinstance(value, str):
        text = value.strip().casefold()
        if not text:
            return None
        if text in ('true', 'yes', '1'):
            return True
        if text in ('false', 'no', '0'):
            return False
    raise BenchmarkError(f'{label} must be a bool, boolean string, or blank; got {value!r}')


def _parse_str_list(value: object, label: str) -> list[str]:
    if isinstance(value, str):
        parts = [p.strip() for p in value.split(';') if p.strip()]
        return parts
    if isinstance(value, (bytes, bytearray)) or not isinstance(value, Sequence):
        raise ValueError(f'{label} must be a sequence of strings')
    result: list[str] = []
    for item in value:
        result.append(_clean_str(item, label))
    return result


def _compare_uses(expected: str, actual: Mapping) -> str:
    """Score the reviewer's permitted uses against the system's Land Use Table reading."""
    value = next((c.get('value', '') for c in actual.get('controls') or []
                  if c.get('name') == 'permissibility'), '')
    if 'permitted: ' not in value:
        return 'unknown'

    def terms(text: str) -> set[str]:
        parts = {p.strip().casefold() for p in text.replace(',', ';').split(';')}
        return parts - {'', 'none'}

    same = terms(expected) == terms(value.split('permitted: ', 1)[1])
    return 'consistent' if same else 'conflict'


def _summarize_controls(screen_result: Mapping) -> list[dict]:
    controls = screen_result.get('controls') or []
    casepack = screen_result.get('casepack') or {}
    finding_values: dict[str, str] = {}
    for cp_ctrl in casepack.get('controls') or []:
        name = cp_ctrl.get('name')
        if not isinstance(name, str):
            continue
        vals = [
            str(f.get('value')).strip()
            for f in (cp_ctrl.get('findings') or [])
            if isinstance(f, Mapping) and str(f.get('value') or '').strip()
        ]
        finding_values[name] = ' | '.join(dict.fromkeys(vals))

    summarized: list[dict] = []
    for ctrl in controls:
        name = ctrl['name']
        summarized.append({
            'name': name,
            'status': ctrl['status'],
            'critical': bool(ctrl['critical']),
            'value': finding_values.get(name, ''),
            'detail': ctrl['detail'],
            'sources': list(ctrl.get('sources') or []),
        })
    return summarized


def _aggregate_metrics(events: Sequence[Mapping], elapsed_ms: int) -> dict:
    return {
        'network': sum(1 for e in events if not e.get('cached')),
        'cache_hits': sum(1 for e in events if e.get('cached')),
        'bytes': sum(int(e.get('bytes') or 0) for e in events),
        'elapsed_ms': elapsed_ms,
    }


def _normalize_entries(entries: Sequence[Mapping]) -> list[dict]:
    if isinstance(entries, (str, bytes)) or not isinstance(entries, Sequence) or not entries:
        raise ValueError('entries must be a non-empty sequence of case mappings')
    normalized: list[dict] = []
    seen_ids: set[str] = set()
    for idx, entry in enumerate(entries):
        if not isinstance(entry, Mapping):
            raise ValueError(f'Manifest entry at index {idx} must be a mapping')
        case_id = _clean_str(entry.get('case_id'), f'entry[{idx}].case_id')
        if not CASE_ID_PATTERN.fullmatch(case_id):
            raise ValueError(f'Invalid case_id {case_id!r}; use alphanumeric, dot, underscore or hyphen')
        if case_id in seen_ids:
            raise ValueError(f'Duplicate case_id in manifest: {case_id!r}')
        seen_ids.add(case_id)
        query = _clean_str(entry.get('query'), f'entry[{case_id}].query')
        tags = _parse_str_list(entry.get('scenario_tags'), f'entry[{case_id}].scenario_tags')
        if not tags:
            raise ValueError(f'entry[{case_id}].scenario_tags must be non-empty')
        raw_purpose = entry.get('purpose')
        purpose = 'Housing' if raw_purpose is None else _clean_str(raw_purpose, f'entry[{case_id}].purpose')
        raw_account = entry.get('account_id')
        account_id = (
            f'acct-{case_id.lower()}'
            if raw_account is None
            else _clean_str(raw_account, f'entry[{case_id}].account_id')
        )
        normalized.append({
            'case_id': case_id,
            'query': query,
            'scenario_tags': tags,
            'purpose': purpose,
            'account_id': account_id,
        })
    return normalized


def _write_crosscheck_templates(out_path: Path, *, as_of: str, cases: Sequence[Mapping]) -> None:
    template_cases: list[dict] = []
    for item in cases:
        template_cases.append({
            'case_id': item['case_id'],
            'address': item['address'] or item['query'],
            'parcel_ids': list(item['parcel_ids']),
            'scenario_tags': list(item['scenario_tags']),
            'account_id': item['account_id'],
            'expected_zoning_status': '',
            'expected_height_status': '',
            'expected_fsr_status': '',
            'expected_heritage_status': '',
            'expected_flood_status': '',
            'expected_primary_option': '',
            'expected_delivery_blocked': '',
            'expected_permitted_uses': '',
            'reviewer_notes': '',
        })

    template_payload = {
        'version': CROSSCHECK_TEMPLATE_VERSION,
        'as_of': as_of,
        'blind_review_instructions': (
            'Complete expected_* fields independently without inspecting AIYO screening outputs. '
            'Valid control statuses: consistent, conflict, unknown. '
            'Valid primary option statuses: worth_investigating, conditional_on_unknown, '
            'conditional_on_conflict, likely_excluded. '
            'Valid expected_delivery_blocked: true or false. '
            'expected_permitted_uses: residential uses the LEP table permits, '
            'separated by semicolons, or "none".'
        ),
        'governance': {
            'independent_planner_id': '',
            'review_date': '',
            'commercial_licence_ref': '',
            'release_approver': '',
        },
        'cases': template_cases,
    }
    _write_json(out_path / 'crosscheck_template.json', template_payload)

    csv_path = out_path / 'crosscheck_sheet.csv'
    with csv_path.open('w', newline='', encoding='utf-8') as handle:
        writer = csv.DictWriter(handle, fieldnames=CROSSCHECK_CSV_COLUMNS)
        writer.writeheader()
        for row in template_cases:
            writer.writerow({
                'case_id': row['case_id'],
                'address': row['address'],
                'parcel_ids': ';'.join(row['parcel_ids']),
                'scenario_tags': ';'.join(row['scenario_tags']),
                'expected_zoning_status': '',
                'expected_height_status': '',
                'expected_fsr_status': '',
                'expected_heritage_status': '',
                'expected_flood_status': '',
                'expected_primary_option': '',
                'expected_delivery_blocked': '',
                'expected_permitted_uses': '',
                'reviewer_notes': '',
            })


def run_batch(
    client: PublicData,
    entries: Sequence[dict],
    *,
    as_of: str,
    out_dir: Path,
    generate_reports: bool = False,
) -> dict:
    """Screen a batch of NSW addresses and emit summary + blind cross-check templates."""
    normalized = _normalize_entries(entries)
    out_path = Path(out_dir)
    out_path.mkdir(parents=True, exist_ok=True)

    started = perf_counter()
    batch_event_start = len(client.events)

    case_summaries: list[dict] = []
    status_counts: dict[str, int] = {}

    for entry in normalized:
        case_id = entry['case_id']
        case_out = (out_path / 'cases' / case_id) if generate_reports else None
        case_event_start = len(client.events)
        case_started = perf_counter()

        result = screen_address(
            client,
            entry['query'],
            as_of=as_of,
            purpose=entry['purpose'],
            out_dir=case_out,
        )

        case_elapsed_ms = round((perf_counter() - case_started) * 1000)
        case_events = client.events[case_event_start:]
        status = result['status']
        status_counts[status] = status_counts.get(status, 0) + 1

        layers_raw = result.get('layers') or {}
        layer_statuses = {
            layer: info.get('status')
            for layer, info in layers_raw.items()
            if isinstance(info, Mapping)
        }

        case_summaries.append({
            'case_id': case_id,
            'query': entry['query'],
            'purpose': entry['purpose'],
            'account_id': entry['account_id'],
            'scenario_tags': entry['scenario_tags'],
            'status': status,
            'address': result.get('address'),
            'jurisdiction': result.get('jurisdiction'),
            'parcel_ids': list(result.get('parcel_ids') or []),
            'strata': bool(result.get('strata', False)),
            'strata_parcels': list(result.get('strata_parcels') or []),
            'delivery_blocked': bool(result['delivery_blocked']),
            'block_reasons': list(result.get('block_reasons') or []),
            'controls': _summarize_controls(result),
            'options': list(result.get('options') or []),
            'layer_statuses': layer_statuses,
            'candidates_count': len(result.get('candidates') or []),
            'report': result.get('report'),
            'metrics': _aggregate_metrics(case_events, case_elapsed_ms),
        })

    total_elapsed_ms = round((perf_counter() - started) * 1000)
    batch_events = client.events[batch_event_start:]

    batch_summary = {
        'version': BATCH_VERSION,
        'as_of': as_of,
        'synthetic': False,
        'commercial_release_ready': False,
        'case_count': len(case_summaries),
        'status_counts': status_counts,
        'metrics': _aggregate_metrics(batch_events, total_elapsed_ms),
        'cases': case_summaries,
    }

    _write_json(out_path / 'batch_summary.json', batch_summary)
    _write_crosscheck_templates(out_path, as_of=as_of, cases=case_summaries)
    return batch_summary


def score_crosscheck(
    batch_summary: dict,
    judgements: dict,
    *,
    reviewer_kind: str = 'ai_crosscheck',
) -> dict:
    """Score completed blind judgements against a batch screening summary.

    Any ``reviewer_kind`` other than ``'independent_planner'`` forces
    ``BlindTestGovernance(synthetic=True, ...)`` so ``commercial_release_ready``
    is strictly ``False`` with an explicit blocker while still reporting real
    agreement, unknown, critical miss, parcel mismatch, and discrepancy metrics.
    """
    if not isinstance(reviewer_kind, str) or not reviewer_kind.strip():
        raise BenchmarkError('reviewer_kind must be a non-empty string')
    reviewer_kind_clean = reviewer_kind.strip()

    if not isinstance(batch_summary, Mapping) or not isinstance(batch_summary.get('cases'), Sequence):
        raise BenchmarkError('batch_summary must be a mapping containing a cases sequence')
    if not isinstance(judgements, Mapping) or not isinstance(judgements.get('cases'), Sequence):
        raise BenchmarkError('judgements must be a mapping containing a cases sequence')

    summary_by_id: dict[str, Mapping] = {}
    for item in batch_summary['cases']:
        if not isinstance(item, Mapping) or not isinstance(item.get('case_id'), str):
            raise BenchmarkError('Every batch_summary case must be a mapping with case_id')
        cid = item['case_id'].strip()
        if cid in summary_by_id:
            raise BenchmarkError(f'Duplicate case_id in batch_summary: {cid!r}')
        summary_by_id[cid] = item

    benchmark_cases: list[BenchmarkCase] = []
    actual_by_id: dict[str, dict] = {}

    for jcase in judgements['cases']:
        if not isinstance(jcase, Mapping):
            raise BenchmarkError('Every judgement case must be a mapping')
        raw_cid = jcase.get('case_id')
        if not isinstance(raw_cid, str) or not raw_cid.strip():
            raise BenchmarkError('Every judgement case must have a non-empty case_id')
        cid = raw_cid.strip()
        if cid not in summary_by_id:
            raise BenchmarkError(f'Judgement references unknown case_id {cid!r}')
        actual = summary_by_id[cid]

        raw_parcels = jcase.get('parcel_ids')
        if raw_parcels is None:
            raw_parcels = actual.get('parcel_ids') or []
        try:
            parcel_ids = tuple(_parse_str_list(raw_parcels, f'judgement[{cid}].parcel_ids'))
        except ValueError as exc:
            raise BenchmarkError(str(exc)) from exc

        raw_tags = jcase.get('scenario_tags')
        if raw_tags is None:
            raw_tags = actual.get('scenario_tags') or []
        try:
            scenario_tags = tuple(_parse_str_list(raw_tags, f'judgement[{cid}].scenario_tags'))
        except ValueError as exc:
            raise BenchmarkError(str(exc)) from exc

        expected_controls: list[ExpectedControl] = []
        for field_name, ctrl_name, critical in EXPECTED_CONTROL_FIELDS:
            raw_val = jcase.get(field_name)
            if isinstance(raw_val, str) and raw_val.strip():
                expected_controls.append(
                    ExpectedControl(
                        name=ctrl_name,
                        expected_status=raw_val.strip(),
                        critical=critical,
                    )
                )
            elif raw_val is not None and not isinstance(raw_val, str):
                raise BenchmarkError(f'judgement[{cid}].{field_name} must be a string')

        expected_options: list[ExpectedOption] = []
        raw_opt = jcase.get('expected_primary_option')
        if isinstance(raw_opt, str) and raw_opt.strip():
            expected_options.append(
                ExpectedOption(name='primary_option', expected_status=raw_opt.strip())
            )
        elif raw_opt is not None and not isinstance(raw_opt, str):
            raise BenchmarkError(f'judgement[{cid}].expected_primary_option must be a string')

        expected_blocked = _parse_bool_optional(
            jcase.get('expected_delivery_blocked'),
            f'judgement[{cid}].expected_delivery_blocked',
        )

        address = str(jcase.get('address') or actual.get('address') or actual.get('query') or '').strip()
        account_id = jcase.get('account_id') or actual.get('account_id')

        benchmark_cases.append(
            BenchmarkCase(
                case_id=cid,
                parcel_ids=parcel_ids,
                scenario_tags=scenario_tags,
                expected_controls=tuple(expected_controls),
                expected_options=tuple(expected_options),
                expected_delivery_blocked=expected_blocked,
                address=address,
                account_id=account_id,
            )
        )

        actual_controls = [
            {'name': c['name'], 'status': c['status']}
            for c in (actual.get('controls') or [])
            if isinstance(c, Mapping)
        ]
        raw_actual_options = [
            {'name': o['name'], 'status': o['status']}
            for o in (actual.get('options') or [])
            if isinstance(o, Mapping)
        ]
        actual_options = list(raw_actual_options)
        if raw_actual_options and not any(o['name'] == 'primary_option' for o in actual_options):
            actual_options.append({
                'name': 'primary_option',
                'status': raw_actual_options[0]['status'],
            })

        raw_uses = jcase.get('expected_permitted_uses')
        if isinstance(raw_uses, str) and raw_uses.strip():
            expected_controls.append(
                ExpectedControl(name='permitted_uses', expected_status='consistent', critical=True))
            benchmark_cases[-1] = replace(
                benchmark_cases[-1], expected_controls=tuple(expected_controls))
            actual_controls.append(
                {'name': 'permitted_uses', 'status': _compare_uses(raw_uses, actual)})

        actual_by_id[cid] = {
            'parcel_ids': list(actual.get('parcel_ids') or []),
            'controls': actual_controls,
            'options': actual_options,
            'delivery_blocked': bool(actual.get('delivery_blocked', True)),
            'account_id': actual.get('account_id'),
            'cross_account_leak': bool(actual.get('cross_account_leak', False)),
        }

    raw_gov = judgements.get('governance')
    gov_in: Mapping = raw_gov if isinstance(raw_gov, Mapping) else {}
    is_independent_planner = reviewer_kind_clean == 'independent_planner'

    governance = BlindTestGovernance(
        synthetic=(not is_independent_planner) or bool(gov_in.get('synthetic', False)),
        independent_planner_id=(
            str(gov_in.get('independent_planner_id')).strip()
            if gov_in.get('independent_planner_id')
            else None
        ),
        review_date=(
            str(gov_in.get('review_date')).strip()
            if gov_in.get('review_date')
            else None
        ),
        commercial_licence_ref=(
            str(gov_in.get('commercial_licence_ref')).strip()
            if gov_in.get('commercial_licence_ref')
            else None
        ),
        release_approver=(
            str(gov_in.get('release_approver')).strip()
            if gov_in.get('release_approver')
            else None
        ),
    )

    readiness = evaluate_blind_test_pack(benchmark_cases, actual_by_id, governance)

    blockers = list(readiness.governance_blockers)
    if not is_independent_planner:
        blockers = [
            AI_CROSSCHECK_BLOCKER
            if b == 'Synthetic dry run cannot satisfy PRD §8 commercial blind test'
            else b
            for b in blockers
        ]
        if AI_CROSSCHECK_BLOCKER not in blockers:
            blockers.append(AI_CROSSCHECK_BLOCKER)

    commercial_ready = bool(readiness.commercial_release_ready) and is_independent_planner

    return {
        'version': CROSSCHECK_SCORE_VERSION,
        'reviewer_kind': reviewer_kind_clean,
        'commercial_release_ready': commercial_ready,
        'governance_blockers': blockers,
        'agreement_rate': readiness.benchmark.agreement_rate,
        'unknown_rate': readiness.benchmark.unknown_rate,
        'critical_limit_misses': readiness.benchmark.critical_limit_misses,
        'parcel_mismatches': readiness.benchmark.parcel_mismatches,
        'cross_account_leaks': readiness.benchmark.cross_account_leaks,
        'sample_size': readiness.benchmark.sample_size,
        'unique_addresses': readiness.benchmark.unique_addresses,
        'covered_scenarios': list(readiness.benchmark.covered_scenarios),
        'covered_dwelling_scenarios': list(readiness.covered_dwelling_scenarios),
        'prd_s8_eligible': readiness.benchmark.prd_s8_eligible,
        'governance': readiness.governance.as_dict(),
        'benchmark': readiness.benchmark.as_dict(),
        'cases': [c.as_dict() for c in readiness.benchmark.cases],
    }


def _load_manifest_entries(manifest_path: Path) -> tuple[list[dict], str | None]:
    raw = json.loads(manifest_path.read_text(encoding='utf-8'))
    if isinstance(raw, list):
        return raw, None
    if isinstance(raw, dict):
        entries = raw.get('entries') if 'entries' in raw else raw.get('cases')
        if not isinstance(entries, list):
            raise ValueError('Manifest object must contain an "entries" or "cases" list')
        as_of = raw.get('as_of')
        return entries, as_of if isinstance(as_of, str) else None
    raise ValueError('Manifest JSON must be a list of entries or an object containing "entries"')


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        prog='aiyo_au_nsw_feasibility_report.workflows.batch_screen',
        description='Batch NSW G0-G1 screening and blind cross-check scoring harness.',
    )
    sub = parser.add_subparsers(dest='command', required=True)

    run_p = sub.add_parser('run', help='Run batch screening across a manifest of NSW addresses.')
    run_p.add_argument('manifest', type=Path, help='Path to manifest JSON file')
    run_p.add_argument('--out', required=True, type=Path, help='Output directory')
    run_p.add_argument('--as-of', default=None, help='ISO date YYYY-MM-DD (defaults to manifest as_of or today)')
    run_p.add_argument('--cache', type=Path, default=None, help='HTTP cache directory (defaults to <out>/cache)')
    run_p.add_argument('--reports', action='store_true', help='Emit per-case Stage 1 report bundles')

    score_p = sub.add_parser('score', help='Score completed blind judgements against batch_summary.json.')
    score_p.add_argument('batch_summary', type=Path, help='Path to batch_summary.json')
    score_p.add_argument('judgements', type=Path, help='Path to completed judgements JSON')
    score_p.add_argument(
        '--reviewer-kind',
        choices=('ai_crosscheck', 'independent_planner'),
        default='ai_crosscheck',
        help='Reviewer classification (only independent_planner may unlock commercial release)',
    )
    score_p.add_argument('--out', type=Path, default=None, help='Optional output file for score JSON')

    args = parser.parse_args(argv)

    if args.command == 'run':
        try:
            entries, manifest_as_of = _load_manifest_entries(args.manifest)
            as_of = args.as_of or manifest_as_of or date.today().isoformat()
            cache_dir = args.cache if args.cache is not None else (args.out / 'cache')
            client = PublicData(cache_dir)
            summary = run_batch(
                client,
                entries,
                as_of=as_of,
                out_dir=args.out,
                generate_reports=bool(args.reports),
            )
        except (OSError, ValueError, json.JSONDecodeError) as exc:
            print(f'Batch run error: {exc}', file=sys.stderr)
            return 2

        stdout_payload = {
            'version': summary['version'],
            'as_of': summary['as_of'],
            'case_count': summary['case_count'],
            'status_counts': summary['status_counts'],
            'metrics': summary['metrics'],
            'commercial_release_ready': summary['commercial_release_ready'],
            'out_dir': str(args.out),
        }
        print(json.dumps(stdout_payload, indent=2, sort_keys=True))
        return 0

    if args.command == 'score':
        try:
            batch_summary = json.loads(args.batch_summary.read_text(encoding='utf-8'))
            judgements = json.loads(args.judgements.read_text(encoding='utf-8'))
            scored = score_crosscheck(
                batch_summary,
                judgements,
                reviewer_kind=args.reviewer_kind,
            )
            if args.out is not None:
                args.out.parent.mkdir(parents=True, exist_ok=True)
                _write_json(args.out, scored)
        except (OSError, ValueError, BenchmarkError, json.JSONDecodeError) as exc:
            print(f'Cross-check score error: {exc}', file=sys.stderr)
            return 2

        print(json.dumps(scored, indent=2, sort_keys=True))
        return 0

    return 2


if __name__ == '__main__':
    raise SystemExit(main())
