"""G1 report CLI: read one screening result on stdin, write the Stage 1 bundle.

Usage: python -m aiyo_au_nsw_feasibility_report.reports [--out DIR] [--address TEXT]
Reads the JSON produced by ``python -m aiyo_au_nsw_feasibility_report.screening`` and writes the three
Stage 1 deliverables, then prints a manifest with the report ID and file hashes.
Exit 2 means the input was invalid or not a completed screening.
"""

import argparse
from hashlib import sha256
import json
from pathlib import Path
import sys

from aiyo_au_nsw_feasibility_report.screening.synthetic import SOURCES

from aiyo_au_nsw_feasibility_report.reports.domain import ReportError, assemble, validate

MANIFEST_VERSION = 'g1.report.v1'


def main(argv=None):
    parser = argparse.ArgumentParser(prog='aiyo_au_nsw_feasibility_report.reports')
    parser.add_argument('--out', default='.')
    parser.add_argument('--address', default='Synthetic site')
    args = parser.parse_args(argv)

    try:
        result = json.load(sys.stdin)
        bundle = assemble(result, args.address, SOURCES)
        validate(bundle, result)
    except (ValueError, ReportError) as error:
        print(f'Invalid G1 report input: {error}', file=sys.stderr)
        return 2

    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)
    manifest = {'version': MANIFEST_VERSION, 'report_id': bundle.report_id,
                'revision': bundle.revision, 'files': []}
    for name, content in bundle.files.items():
        (out / name).write_bytes(content)
        manifest['files'].append({'name': name, 'bytes': len(content),
                                  'sha256': sha256(content).hexdigest()})
    print(json.dumps(manifest, sort_keys=True))
    return 0


if __name__ == '__main__':
    sys.exit(main())
