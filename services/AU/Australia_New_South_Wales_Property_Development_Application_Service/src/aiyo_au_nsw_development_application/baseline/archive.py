"""Read-only adapters. Archive observations are never statutory requirements."""
from hashlib import sha256
import json
from pathlib import Path
import re

from .domain import Baseline, BaselineError, baseline_from_dict


class LockedBaseline:
    def __init__(self, file: Path, revision: str):
        self.file = file
        self.revision = revision

    def load(self, jurisdiction: str, as_of: str) -> Baseline:
        if self.file.is_symlink():
            raise BaselineError('Linked baseline')
        baseline = baseline_from_dict(json.loads(self.file.read_text(encoding='utf-8')))
        if (baseline.jurisdiction, baseline.as_of, baseline.revision) != (
            jurisdiction, as_of, self.revision
        ):
            raise BaselineError('Baseline jurisdiction, date or revision mismatch')
        return baseline


def read_audit(file: Path) -> dict:
    """Extract traceable checklist items from the English audit, preserving duplicates."""
    if file.is_symlink() or file.parent.is_symlink() or file.parent.parent.is_symlink():
        raise BaselineError('Linked archives are not supported')
    data = file.read_bytes()
    statuses = {'4.1 Present': 'present', '4.2 Missing': 'missing',
                '4.3 Needs Revision': 'to_supplement'}
    status = None
    items = []
    lines = data.decode('utf-8-sig').splitlines() + ['']
    for number, line in enumerate(lines, 1):
        if re.match(r'^#+\s+Part 2\b', line):
            break
        if line.startswith('#'):
            heading = re.match(r'^#+\s+(4\.1 Present|4\.2 Missing|4\.3 Needs Revision)\b', line)
            status = statuses[heading[1]] if heading else None
        elif status:
            bullet = re.match(r'^(?:[-*]|\d+\.)\s+(.+)', line)
            table = line.startswith('|') and not re.fullmatch(r'[|: -]+', line)
            if bullet or (table and not re.fullmatch(r'[|: -]+', lines[number])):
                items.append(dict(line=number, status=status, item=bullet[1] if bullet else line))
    if {item['status'] for item in items} != set(statuses.values()):
        raise BaselineError(f'Incomplete audit checklist found in {file.name}')
    return dict(case=file.parent.parent.name, audit=file.name, sha256=sha256(data).hexdigest(),
                requirements=items)


def inventory(root: Path) -> list[dict]:
    if root.is_symlink():
        raise BaselineError('Linked archives are not supported')
    cases = []
    for folder in sorted(root.iterdir()):
        if not folder.is_dir() or folder.name.startswith('.'):
            continue
        if folder.is_symlink() or (folder / '_DA_Audit').is_symlink():
            raise BaselineError('Linked case')
        audits = list(folder.glob('_DA_Audit/*.md'))
        if len(audits) != 1:
            raise BaselineError(f'Expected one audit for {folder.name}')
        case = read_audit(audits[0])
        case['files'] = sorted(str(f.relative_to(folder)) for f in folder.rglob('*')
                               if not f.is_symlink() and f.is_file()
                               and f.suffix.lower() in {'.pdf', '.docx', '.txt'})
        cases.append(case)
    return cases
