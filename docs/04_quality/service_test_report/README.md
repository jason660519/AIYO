---
doc_type: folder_readme
id: SVC-TR-000
title: Service Test Report Folder
status: Draft
version: "1.0"
updated_at: "2026-12-18"
related: "./../quality_assurance.md"
---

# Service Test Reports

This folder holds the executed test evidence for the Python services and shared packages in the AIYO workspace. The strategy that defines what a test is, what level it sits at, and when it may be written lives in [QA-001 Quality Assurance Strategy](../quality_assurance.md). The plan that defines which suite must exist for which module lives in [TP-001 Unit Test Plan](../test_plan.md).

Web and Mobile surfaces have their own report folders (`04_quality/web_test_report/` and `04_quality/mobile_test_report/`). Those remain empty until those surfaces exist. A service report is never a substitute for a web or mobile report.

## When to write a report

A report records what was actually executed, so it may only be written after a run. It is written when one of these happens:

- A gate reaches its exit criteria and the suite is green for the affected modules.
- A release candidate is cut and the full workspace suite is re-run.
- A regression is fixed and the full suite is re-run.

## Required content

Every report carries the YAML frontmatter of [the template](./service_test_report_template.md) and records:

| Field | Meaning |
|---|---|
| `run_id` | Stable identifier of the run, for example `2026-12-18-baseline` |
| `commit` | The Git commit the run was executed against |
| `command` | The exact command that produced the result |
| `environment` | Python version, uv version, operating system, and whether the engine binary was available |
| `result` | The pass, fail, and skip counts exactly as reported |
| `gates_covered` | Which gates the run supports |
| `not_covered` | What was deliberately not covered, and why |

## Rules

- A report never claims a result that was not produced by a recorded command.
- A skipped test is reported as skipped, with the environment variable or dependency that would enable it.
- A report that cannot be reproduced from its own `command` field is not a valid report.
- Reports are evidence, not plans. When a plan changes, the plan file changes and the report records what was true at run time.

## Current reports

| Run | Date | Scope | Result |
|---|---|---|---|
| [baseline](./baseline_2026-12-18.md) | 2026-12-18 | Full workspace suite | 178 passed, 3 skipped |
