import json
from pathlib import Path
import re
from typing import Protocol

from jsonschema import Draft202012Validator, ValidationError

from .domain import Model, calculate, polygon_area


VERSION = '1.1.0'
LEGACY_VERSION = '1.0.0'
SCHEMAS = Path(__file__).resolve().parent / 'schemas'


class ContractError(ValueError):
    pass


class UnsupportedVersion(ContractError):
    pass


class RenderPreview(Protocol):
    def render(self, request: dict) -> dict: ...


def _validate(kind, value):
    version = value.get('contract_version') if isinstance(value, dict) else None
    if not isinstance(version, str) or not re.fullmatch(r'1\.[0-9]+\.[0-9]+', version):
        raise UnsupportedVersion(f'unsupported preview contract version: {version!r}')
    try:
        json.dumps(value, allow_nan=False)
        schema = json.loads((SCHEMAS / f'{kind}-v1.json').read_text())
        Draft202012Validator(schema).validate(value)
    except (ValidationError, ValueError, TypeError) as exc:
        raise ContractError(f'invalid preview {kind}') from exc


def validate_request(request):
    _validate('request', request)
    ids = [f['id'] for f in request['floors']]
    if len(ids) != len(set(ids)):
        raise ContractError('duplicate floor IDs')
    try:
        for floor in request['floors']:
            polygon_area(tuple(tuple(p) for p in floor['outline_m']))
    except ValueError as exc:
        raise ContractError(str(exc)) from exc


def make_request(model: Model, job_id: str, scenario_id: str, *, contract_version=VERSION):
    calculations = calculate(model)
    request = dict(contract_version=contract_version, job_id=job_id, scenario_id=scenario_id,
                   input_hash=calculations.input_hash, units='m', origin=[0, 0, 0],
                   axes='x-east,y-north,z-up', north=[0, 1, 0],
                   camera_views=['north-up', 'street-south', 'iso'], formats=['png', 'glb'],
                   floors=[dict(id=f.id, outline_m=[list(p) for p in f.outline_m],
                                elevation_m=f.elevation_m, height_m=f.height_m)
                           for f in model.floors])
    validate_request(request)
    return request


def validate_result(result, request):
    _validate('result', result)
    for key in ('contract_version', 'job_id', 'scenario_id', 'input_hash'):
        if result[key] != request[key]:
            raise ContractError(f'result {key} does not match request')
    shared_model = request['contract_version'] != LEGACY_VERSION
    paths, outputs = set(), set()
    for artifact in result['artifacts']:
        path = artifact['path']
        parts = path.split('/')
        if (any(p in ('', '.', '..') for p in parts) or '\\' in path or ':' in path
                or path.startswith('/') or not path.endswith('.'+artifact['format'])):
            raise ContractError('artifact path must be a safe relative path')
        view, fmt = artifact['view'], artifact['format']
        if view is None and (not shared_model or fmt != 'glb'):
            raise ContractError('only a v1.1 shared GLB may be model-level')
        if shared_model and fmt == 'glb' and view is not None:
            raise ContractError('v1.1 GLB must be a shared model-level artifact')
        output = (view, fmt)
        if path in paths or output in outputs:
            raise ContractError('duplicate artifact')
        paths.add(path)
        outputs.add(output)
    if shared_model:
        expected = {(view, 'png') for view in request['camera_views'] if 'png' in request['formats']}
        if 'glb' in request['formats']:
            expected.add((None, 'glb'))
    else:
        expected = {(view, fmt) for view in request['camera_views'] for fmt in request['formats']}
    if result['status'] == 'succeeded' and outputs != expected:
        raise ContractError('missing or unexpected preview artifacts')


def failed_result(request, category, retryable, message, *, adapter=None, engine=None):
    return dict(contract_version=request['contract_version'], job_id=request['job_id'],
                scenario_id=request['scenario_id'], input_hash=request['input_hash'],
                status='failed', artifacts=[],
                error=dict(category=category, retryable=retryable, message=message),
                adapter=adapter or dict(name='unavailable', version='unknown'),
                engine=engine or dict(name='unavailable', version='unknown'))
