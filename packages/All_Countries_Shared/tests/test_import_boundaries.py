"""Dependencies point from services to shared packages and never sideways."""
import ast
from pathlib import Path
import unittest

ROOT = Path(__file__).resolve().parents[3]
SHARED = 'aiyo_all_countries_shared'


def allowed(owner: str) -> set[str]:
    if owner == SHARED:
        return {SHARED}
    if owner.endswith('_shared'):
        return {SHARED, owner}
    region = owner.removeprefix('aiyo_').rsplit('_feasibility_report', 1)[0]
    region = region.rsplit('_development_application', 1)[0]
    if owner == 'aiyo_au_nsw_cad_drawing':
        return {SHARED, owner, 'aiyo_au_shared', 'aiyo_au_nsw_shared'}
    return {SHARED, f'aiyo_{region}_shared', owner}


def imported(path: Path):
    for node in ast.walk(ast.parse(path.read_text())):
        if isinstance(node, ast.Import):
            yield from (alias.name for alias in node.names)
        elif isinstance(node, ast.ImportFrom) and node.level == 0:
            yield node.module


class ImportBoundaryTests(unittest.TestCase):
    def test_no_package_imports_sideways_or_downwards(self):
        sources = sorted((ROOT / 'packages').glob('*/src/aiyo_*')) + \
            sorted((ROOT / 'services').glob('*/*_Service/src/aiyo_*'))
        self.assertGreaterEqual(len(sources), 4)
        broken = [
            f'{path.relative_to(ROOT)} imports {name}'
            for source in sources for path in source.rglob('*.py') for name in imported(path)
            if name.startswith('aiyo_') and name.split('.')[0] not in allowed(source.name)
        ]
        self.assertEqual(broken, [])
