"""Local DA preparation only. No submission or external delivery."""
import argparse
import csv
from hashlib import file_digest
from html import escape
import json
from pathlib import Path
from shutil import copyfile

from aiyo_au_nsw_development_application.baseline.archive import LockedBaseline
from aiyo_au_nsw_development_application.docgen import build
from aiyo_au_nsw_development_application.docset.lodgement import Asset, Sheet
from aiyo_au_nsw_shared.functions.casepack import VERSION_V2, load_casepack


class Schedule:
    def __init__(self, data):
        self.data = data

    def sheets(self, entry_id):
        return tuple(Sheet(**s) for s in self.data.get(entry_id, ()))


def read_asset(folder, row):
    name = row['file']
    if not name or name in ('.', '..') or Path(name).name != name or '\\' in name:
        raise ValueError('Expected flat archive filenames')
    path = folder / name
    if path.is_symlink() or folder.is_symlink():
        raise ValueError('Linked sources not allowed')
    digest = ''
    if path.is_file():
        with path.open('rb') as f:
            if f.read(5) == b'%PDF-':
                f.seek(0)
                digest = file_digest(f, 'sha256').hexdigest()
    return Asset(row['id'], name, row['kind'], digest, row.get('reviewed_hash', ''))


def safe_cell(value):
    if value is None or value == '':
        return 'TBC'
    text = str(value)
    return "'" + text if text.lstrip().startswith(('=', '+', '-', '@')) else text


def write_review(out, package):
    out.mkdir(parents=True, exist_ok=False)
    (out / 'manifest.json').write_text(json.dumps(package, ensure_ascii=False, indent=2) + '\n')
    with (out / 'drawings.csv').open('w', newline='', encoding='utf-8-sig') as stream:
        writer = csv.writer(stream)
        writer.writerow(['ID', 'Page', 'Sheet', 'Frame', 'Discipline', 'Scale denominator',
                         'True north', 'Scale bar'])
        for key, sheets in package['schedule'].items():
            for page, sheet in enumerate(sheets, 1):
                writer.writerow([safe_cell(v) for v in (key, page, *sheet.values())])
    for key in ('register', 'reports'):
        with (out / (key + '.csv')).open('w', newline='', encoding='utf-8-sig') as stream:
            writer = csv.writer(stream)
            writer.writerow(['ID', 'Document', 'Category', 'SHA-256', 'Reviewed hash', 'Status'])
            for row in package[key]:
                writer.writerow([safe_cell(v) for v in row.values()])
    fields = package['forms']
    parts = ['<!doctype html><meta charset="utf-8"><title>DA review</title>',
             '<style>@page{size:A4;margin:16mm}body{font:14px/1.4 system-ui;color:#193249;max-width:850px;margin:3% auto}b{color:#943c12}h2{border-top:1px solid #abc;font-size:16px}p{margin:5px 0}</style>',
             '<b>INTERNAL REVIEW ONLY</b>',
             '<h1>Development application</h1>',
             '<p>Site · ' + escape(fields['site']) + '</p>',
             '<p>Revision · ' + package['package_revision'][:16] + '</p>']
    for key, title in [('proposal', 'Proposal'), ('applicant', 'Applicant'),
                       ('owner_consent_ref', 'Owner consent'),
                       ('design_verification_ref', 'Design verification')]:
        parts.append(f'<p>{title} · {escape(fields.get(key) or "TBC")}</p>')
    parts.append(f"<p>Register · {len(package['register'])} &nbsp; · &nbsp; "
                 f"Technical reports · {len(package['reports'])}</p>")
    parts.append('<p>Unrun gates show review leads only.</p>')
    for gate, state in package['gates'].items():
        parts.append(f'<h2>{gate} · {state}</h2>')
        reasons = package['issues'].get(gate, [package['review']['docset']['pathway_decision']['basis']])
        if reasons:
            parts.append('<p>' + escape(reasons[0]) + '</p>')
            if len(reasons) > 1:
                parts.append(f'<p>+ {len(reasons)-1} · See manifest.json</p>')
    (out / 'cover.html').write_text(''.join(parts))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('action', choices=('build', 'gap', 'export'))
    for key in ('pack', 'baseline', 'evidence', 'folder', 'output'):
        parser.add_argument(key, type=Path)
    args = parser.parse_args()
    pack = load_casepack(args.pack, allowed_versions=(VERSION_V2,))
    spec = json.loads(args.evidence.read_text())
    baseline = LockedBaseline(args.baseline, spec['baseline_revision']).load(
        pack.jurisdiction.code, pack.as_of)
    assets = tuple(read_asset(args.folder, r) for r in spec['assets'])
    package = build(pack, baseline, assets, Schedule(spec.get('sheets', {})),
                    spec.get('fields', {}), triggers=spec.get('triggers', []),
                    signoff=spec.get('signoff'))
    print(package['gates'])
    if args.action == 'export' and not package['exportable']:
        return 2
    write_review(args.output, package)
    if args.action == 'export':
        files = args.output / 'files'
        files.mkdir()
        for item in assets:
            destination = files / item.file
            copyfile(args.folder / item.file, destination)
            with destination.open('rb') as f:
                if file_digest(f, 'sha256').hexdigest() != item.sha256:
                    raise ValueError('Source changed during export')
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
