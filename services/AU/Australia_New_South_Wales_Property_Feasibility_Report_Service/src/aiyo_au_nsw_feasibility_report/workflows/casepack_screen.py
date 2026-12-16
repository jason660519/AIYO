"""Real-data pilot CLI: run the G0 -> G1 -> Stage 1 report path on one case pack.

Usage: python -m aiyo_au_nsw_feasibility_report.workflows.casepack_screen --casepack PATH [--out DIR] [--purpose TEXT]

The run resolves and confirms the scope (G0), screens the candidate options (G1),
then writes the three Stage 1 deliverables. Every output is marked as unverified
real data: ``synthetic: false`` plus a provenance block. Nothing here is a
planning approval. Exit 2 means the pack, the request or the pipeline was invalid.
"""

from __future__ import annotations

import argparse
from hashlib import sha256
import json
from pathlib import Path
import sys

from jsonschema import Draft202012Validator, ValidationError

from aiyo_all_countries_shared.intake.domain import assess
from aiyo_au_nsw_feasibility_report.reports.domain import ReportError, assemble, validate
from aiyo_all_countries_shared.evidence.engine import screen, summarise

from aiyo_au_nsw_shared.functions.adapter import NswAtlas
from aiyo_au_nsw_shared.functions.casepack import CasePackError, load_casepack

SCHEMA_DIR = Path(__file__).resolve().parents[3] / 'schemas' / 'screening'
MANIFEST_VERSION = 'g1.nsw.pilot.v1'


def confirmed_scope(atlas: NswAtlas, pack, purpose: str):
    """Run the G0 gate for real: list candidates, then confirm the scope revision."""
    included = [p.parcel_id for p in pack.address.parcels]
    listing = assess(atlas, pack.address.canonical, purpose, included, [], None)
    if listing.status != 'confirmation_required':
        raise CasePackError(f'G0 did not reach confirmation: {listing.status}')
    confirmed = assess(atlas, pack.address.canonical, purpose, included, [],
                       listing.scope.revision)
    if confirmed.status != 'confirmed':
        raise CasePackError(f'G0 confirmation failed: {confirmed.status}')
    return confirmed.scope


def screen_pack(atlas: NswAtlas, pack, purpose: str) -> dict:
    scope = confirmed_scope(atlas, pack, purpose)
    result = screen(atlas, pack.jurisdiction.code,
                    tuple(p.parcel_id for p in scope.address.parcels), purpose, pack.as_of)
    return {
        'version': 'g1.v1', 'synthetic': False, 'status': 'screened',
        'jurisdiction': result.jurisdiction, 'purpose': result.purpose, 'as_of': result.as_of,
        'parcel_ids': list(result.parcel_ids), 'revision': result.revision,
        'delivery_blocked': result.delivery_blocked, 'block_reasons': list(result.block_reasons),
        'controls': [{'name': c.name, 'status': c.status, 'critical': c.critical,
                      'detail': c.detail, 'sources': list(c.sources)} for c in result.controls],
        'options': [{'name': o.name, 'status': o.status, 'basis': o.basis,
                     'evidence': list(o.evidence), 'missing': list(o.missing),
                     'holding': list(o.holding)} for o in result.options],
        'summary': summarise(result.options),
        'provenance': atlas.provenance(pack.jurisdiction.code),
    }


def main(argv=None):
    parser = argparse.ArgumentParser(prog='aiyo_au_nsw_feasibility_report.workflows.casepack_screen')
    parser.add_argument('--casepack', required=True, help='path to a local case pack')
    parser.add_argument('--out', default='.')
    parser.add_argument('--purpose', default='Launch proposal')
    args = parser.parse_args(argv)

    try:
        pack = load_casepack(args.casepack)
        atlas = NswAtlas([pack])
        result = screen_pack(atlas, pack, args.purpose)
        validator = Draft202012Validator(
            json.loads((SCHEMA_DIR / 'result-v1.json').read_text()))
        validator.validate(result)
        bundle = assemble(result, pack.address.canonical, pack.sources)
        validate(bundle, result)
    except (CasePackError, ReportError, ValueError, ValidationError) as error:
        print(f'Invalid pilot run: {error}', file=sys.stderr)
        return 2

    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)
    manifest = {'version': MANIFEST_VERSION, 'report_id': bundle.report_id,
                'revision': bundle.revision, 'jurisdiction': result['jurisdiction'],
                'as_of': result['as_of'], 'synthetic': False,
                'delivery_blocked': result['delivery_blocked'], 'files': []}
    for name, content in bundle.files.items():
        (out / name).write_bytes(content)
        manifest['files'].append({'name': name, 'bytes': len(content),
                                  'sha256': sha256(content).hexdigest()})
    print(json.dumps(manifest, sort_keys=True))
    return 0


if __name__ == '__main__':
    sys.exit(main())
