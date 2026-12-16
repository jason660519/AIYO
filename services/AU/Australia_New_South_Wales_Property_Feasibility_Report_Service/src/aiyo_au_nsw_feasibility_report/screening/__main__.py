"""G1 screening CLI: read one request on stdin, print one result on stdout.

The request resolves a synthetic address to parcels and a jurisdiction, then
screens the candidate options for the given purpose. Exit 2 means invalid
input; a valid request always exits 0, so check the `status` field.
"""

from __future__ import annotations

import json
from pathlib import Path
import sys

from jsonschema import Draft202012Validator, ValidationError

from aiyo_all_countries_shared.evidence.engine import screen, summarise
from aiyo_au_nsw_feasibility_report.screening.synthetic import AS_OF, ScreeningResolver, SyntheticEvidence

RESOLVER = ScreeningResolver()
PROVIDER = SyntheticEvidence()


def validator(name):
    path = Path(__file__).resolve().parents[3] / 'schemas' / 'screening' / f'{name}-v1.json'
    return Draft202012Validator(json.loads(path.read_text()))


def unique_fields(pairs):
    if len(dict(pairs)) != len(pairs):
        raise ValueError('Duplicate request field')
    return dict(pairs)


def empty_result(status, purpose):
    return {
        'version': 'g1.v1', 'synthetic': True, 'status': status, 'jurisdiction': None,
        'purpose': purpose, 'as_of': AS_OF, 'parcel_ids': [], 'revision': None,
        'delivery_blocked': True, 'block_reasons': [status], 'controls': [], 'options': [],
        'summary': summarise(()),
    }


def render(jurisdiction, parcels, purpose):
    result = screen(PROVIDER, jurisdiction, tuple(p.parcel_id for p in parcels), purpose, AS_OF)
    counts = summarise(result.options)
    return {
        'version': 'g1.v1', 'synthetic': True, 'status': 'screened',
        'jurisdiction': result.jurisdiction, 'purpose': result.purpose, 'as_of': result.as_of,
        'parcel_ids': list(result.parcel_ids), 'revision': result.revision,
        'delivery_blocked': result.delivery_blocked, 'block_reasons': list(result.block_reasons),
        'controls': [
            {'name': c.name, 'status': c.status, 'critical': c.critical,
             'detail': c.detail, 'sources': list(c.sources)} for c in result.controls],
        'options': [
            {'name': o.name, 'status': o.status, 'basis': o.basis, 'evidence': list(o.evidence),
             'missing': list(o.missing), 'holding': list(o.holding)} for o in result.options],
        'summary': counts,
    }


def decide(query, purpose):
    match = RESOLVER.resolve(' '.join(query.split()))
    if not match or not match.parcels:
        return empty_result('address_required', purpose)
    relevant = [p for p in match.parcels]
    codes = {p.jurisdiction.code for p in relevant}
    if any(p.jurisdiction.supported is not True for p in relevant) or \
            any(not PROVIDER.known(code) for code in codes):
        return empty_result('unsupported_jurisdiction', purpose)
    return render(codes.pop(), match.parcels, purpose)


def main():
    try:
        request = json.load(sys.stdin, object_pairs_hook=unique_fields)
        validator('request').validate(request)
    except (ValueError, ValidationError) as error:
        print(f'Invalid G1 request: {error}', file=sys.stderr)
        return 2

    result = decide(request['query'], request['purpose'])
    output = json.dumps(result, ensure_ascii=False)
    validator('result').validate(json.loads(output))
    print(output)
    return 0


if __name__ == '__main__':
    sys.exit(main())
