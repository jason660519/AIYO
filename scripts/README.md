# Scripts

Lightweight automation scripts organized by purpose (not by country). Country-specific parameters live in data/rule files rather than duplicated scripts.

## Directory Layout

- `ci/` — Read-only verification scripts used by GitHub Actions PR checks and local pre-flight checks.
  - `ci/rules/` — Country-specific validation rule configs (e.g., `AU.json`).
- `scheduled/` — Recurring jobs, one folder per task. Every one is registered in [`scheduled/README.md`](scheduled/README.md).
- `case-studies/` — (Reserved) Batch maintenance scripts for case studies (e.g., index generation, bulk rename).
- `dev/` — (Reserved) Local development helpers.
- `release/` — (Reserved) Build, packaging, and deployment scripts.

> Standalone multi-file tools with their own dependencies or docs belong in `tools/`, not `scripts/`.

## Local Pre-push Checks

`.githooks/pre-push` runs the checks that match the files being pushed. Enable it once per clone:

```bash
git config core.hooksPath .githooks
```

GitHub Actions runs the same checks on pull requests. Direct pushes to `main` are not checked there.

## Naming Prefixes

- `check_*` — Read-only validation (exits `0` on pass, `1` on violation).
- `gen_*` / `build_*` — Generates derived files.
- `fix_*` / `migrate_*` — Modifies existing files or folders (support `--dry-run`).

## Inventory

| Script | Purpose | Trigger |
| --- | --- | --- |
| `scripts/ci/check_case_study_names.py` | Validate case study folder names against `CONTRIBUTING.md` | `pre-push` hook, GitHub Actions PR check & manual |
| `scripts/ci/check_terminology_ids_and_links.py` | Check terminology ids and links | `pre-push` hook, GitHub Actions PR check & manual |

## Usage Examples

```bash
# Check a single folder name before creating it
uv run python scripts/ci/check_case_study_names.py --name AU_NSW_2750_Penrith_64_Union_Road_2022_10F_Apt_Approved

# Check all case study folders under 'case_studies/'
uv run python scripts/ci/check_case_study_names.py

# Check only folders added/renamed in the current branch (PR CI mode)
uv run python scripts/ci/check_case_study_names.py --changed-only --base origin/main
```
