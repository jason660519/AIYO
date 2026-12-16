"""Compare public references with a local backtest. Never write back to a case pack."""
import argparse
from collections import defaultdict
from dataclasses import asdict
import json
from pathlib import Path
from time import perf_counter

from aiyo_au_nsw_shared.functions.casepack import VERSION_V2, load_casepack
from aiyo_au_nsw_shared.functions.public_data import LAYERS, LOT, SOURCES, PublicData, digest
from aiyo_au_nsw_shared.functions.spatial import classify_layer_overlaps


def locations(row):
    for location in row.get('Location') or []:
        for lot in location.get('Lot') or []:
            pid = f"{lot.get('Lot', '')}/{lot.get('Section') or ''}/{lot.get('PlanLabel', '')}"
            if LOT.fullmatch(pid):
                yield pid


def compare(pack, reference, rows):
    ids = sorted(p.parcel_id for p in pack.address.parcels if LOT.fullmatch(p.parcel_id))
    matches = [r for r in rows if r['CouncilApplicationNumber'] == reference]
    case = dict(id=pack.jurisdiction.code, reference=reference, archive_parcels=ids,
                application='out_of_scope' if not reference else 'not_returned',
                review=[], release_ready=False)
    if not reference:
        case['review'].append('separate_filing_source')
    if len(matches) != 1:
        if matches:
            case['application'] = 'ambiguous'
        elif reference:
            case['review'].append('no_application_match')
        return case
    row, = matches
    case['application'] = 'reference_match'
    case['observed'] = {k: row.get(k) for k in (
        'PlanningPortalApplicationNumber', 'DateLastUpdated', 'LodgementDate',
        'DeterminationDate', 'ApplicationStatus', 'DeterminationAuthority',
        'CostOfDevelopment', 'NumberOfNewDwellings')}
    case['addresses'] = [l.get('FullAddress') for l in row.get('Location') or []]
    reported = sorted(set(locations(row)))
    case['reported_parcels'] = reported
    if not reported or reported != ids:
        case['review'].append('parcel_scope')
    if (pack.proposal.dwellings is not None and row.get('NumberOfNewDwellings') is not None
            and pack.proposal.dwellings != row['NumberOfNewDwellings']):
        case['review'].append('dwelling_count')
    return case


def run(client, council, cases, *, include_geometry=False):
    start = perf_counter()
    first = len(client.events)
    errors = []

    def attempt(source, fn, *args):
        position = len(client.events)
        try:
            return fn(*args)
        except (OSError, ValueError, KeyError, TypeError, AttributeError) as exc:
            errors.append(dict(source=source, reason=type(exc).__name__))
            return None
        finally:
            for event in client.events[position:]:
                event['purpose'] = source

    refs = [ref for _, ref in cases if ref]
    rows = attempt('applications', client.applications, council, refs) if refs else []
    reports = []
    for pack, ref in cases:
        report = compare(pack, ref, rows or [])
        if ref and rows is None:
            report['application'] = 'unavailable'
        reports.append(report)
    ids = {pid for r in reports for pid in r['archive_parcels']}
    lots = attempt('lots', client.lots, ids) if ids else []
    # Additional public identifiers are candidates only. Never alter the original scope.
    extra = {pid for r in reports for pid in r.get('reported_parcels', ())} - ids
    candidates = attempt('lot_candidates', client.lots, extra) if extra else []
    indexed = defaultdict(list)
    for feature in (lots or []) + (candidates or []):
        indexed[feature['attributes']['lotidstring']].append(feature)
    maps = {}
    for pid in sorted(ids | extra):
        features = indexed[pid]
        if len(features) != 1:
            failed = (candidates if pid in extra else lots) is None
            maps[pid] = dict(status='unavailable' if failed else
                             'ambiguous' if features else 'not_returned')
            continue
        feature, = features
        rings = (feature.get('geometry') or {}).get('rings')
        entry = maps[pid] = dict(status='candidate', attributes=feature['attributes'])
        for layer in LAYERS:
            if include_geometry:
                raw_features = attempt(pid + '/' + layer, lambda l=layer, r=rings: client.intersect(l, r, include_geometry=True))
                if raw_features is None:
                    status, values = 'unavailable', None
                else:
                    status, values = classify_layer_overlaps(rings, raw_features)
            else:
                values = attempt(pid + '/' + layer, client.intersect, layer, rings)
                status = ('unavailable' if values is None else 'no_result' if not values
                          else 'multiple' if len(values) > 1 else 'candidate')
            entry[layer] = dict(status=status, features=values)
    for r in reports:
        r['map_refs'] = sorted(set(r['archive_parcels']) | set(r.get('reported_parcels', [])))
        for pid in r['map_refs']:
            for layer in LAYERS:
                status = maps[pid].get(layer, {}).get('status')
                if status and status != 'candidate':
                    r['review'].append(f'{pid}/{layer}/{status}')
        if not r['map_refs'] or any(maps[pid]['status'] != 'candidate' for pid in r['map_refs']):
            r['review'].append('incomplete_cadastre')
    events = client.events[first:]
    return dict(mode='backtest', prd_s8_eligible=False, release_ready=False,
                sources={k: asdict(v) for k, v in SOURCES.items()}, council=council,
                cases=reports, maps=maps, errors=errors, requests=events,
                metrics=dict(network=sum(not e['cached'] for e in events),
                             cache_hits=sum(e['cached'] for e in events),
                             bytes=sum(e['bytes'] for e in events),
                             elapsed_ms=round((perf_counter() - start) * 1000)))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('manifest', type=Path)
    parser.add_argument('packs', type=Path)
    parser.add_argument('output', type=Path)
    parser.add_argument('--overlap', action='store_true',
                        help='Request layer geometries and compute parcel overlap ratios.')
    args = parser.parse_args()
    manifest = json.loads(args.manifest.read_text())
    packs = [load_casepack(p, allowed_versions=(VERSION_V2,))
             for p in sorted(args.packs.glob('*.casepack.json'))]
    refs = manifest['public_references']
    if not packs or len(packs) != len(refs) or {p.jurisdiction.code for p in packs} != set(refs):
        parser.error('Provide exactly one public reference or null per case')
    if any(ref is not None and not isinstance(ref, str) for ref in refs.values()):
        parser.error('Use a council reference or null')
    if any(not p.proposal or p.provenance.release_ready for p in packs):
        parser.error('Expected unreleased backtest packs with proposals')
    result = run(PublicData(args.output / 'cache'), manifest['council'],
                 [(p, refs[p.jurisdiction.code]) for p in packs],
                 include_geometry=args.overlap)
    result['manifest_hash'] = digest(args.manifest.read_bytes())
    result['inputs'] = {f.name: digest(f.read_bytes()) for f in args.packs.glob('*.casepack.json')}
    (args.output / 'observations.json').write_text(json.dumps(result, indent=2) + '\n')
    print(result['metrics'], result['errors'])
    return 1 if result['errors'] else 0


if __name__ == '__main__':
    raise SystemExit(main())
