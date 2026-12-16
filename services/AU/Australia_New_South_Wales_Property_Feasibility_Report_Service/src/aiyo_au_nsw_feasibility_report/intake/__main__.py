from dataclasses import asdict
import json
from pathlib import Path
import sys

from jsonschema import Draft202012Validator, ValidationError

from aiyo_all_countries_shared.intake.domain import assess
from aiyo_au_nsw_feasibility_report.intake.synthetic import SyntheticResolver


def validator(name):
    path = Path(__file__).resolve().parents[3] / 'schemas' / 'intake' / f'{name}-v1.json'
    return Draft202012Validator(json.loads(path.read_text()))


def unique_fields(pairs):
    if len(dict(pairs)) != len(pairs):
        raise ValueError('Duplicate request field')
    return dict(pairs)


def main():
    try:
        request = json.load(sys.stdin, object_pairs_hook=unique_fields)
        validator('request').validate(request)
    except (ValueError, ValidationError) as error:
        print(f'Invalid G0 request: {error}', file=sys.stderr)
        return 2

    decision = assess(SyntheticResolver(), request['query'], request.get('purpose', ''),
                      request.get('included', []), request.get('excluded', []),
                      request.get('confirm'))
    result = {
        'version': 'g0.v1', 'synthetic': True, 'status': decision.status,
        'payment_eligible': decision.payment_eligible,
        'revision': decision.scope.revision if decision.scope else None,
        'scope': asdict(decision.scope) if decision.scope else None,
    }
    output = json.dumps(result, ensure_ascii=False)
    validator('result').validate(json.loads(output))
    print(output)
    return 0


if __name__ == '__main__':
    sys.exit(main())
