---
doc_type: test_plan
id: TP-001
title: AIYO Unit Test Plan
status: Draft
version: "1.0"
updated_at: "2026-12-18"
related: "./../04_00_QA_QualityAssurance_測試與驗收/quality_assurance.md"
---

# TP-001 · Unit Test Plan

This plan states where AIYO test files live, how they are named and structured, which suites must exist for each module type, and what "done" means for a change. It applies to every package and service in the workspace.

Executed evidence is recorded separately in [`04_quality/service_test_report/`](./service_test_report/README.md).

Read [QA-001 Quality Assurance Strategy](../04_00_QA_QualityAssurance_測試與驗收/quality_assurance.md) for test levels, gate coverage, and defect handling.

## 1. Test Layout

Every package and service keeps its tests in a `tests/` directory beside `src/`, at the same level:

```
packages/<Package_Name>/tests/test_<module>.py
services/<Country>/<Service_Name>/tests/test_<module>.py
```

Rules:

- Test files are named `test_<module>.py`, mirroring the module under test. A module `massing_3d/verify.py` is tested by `test_massing_3d_verify.py`.
- A test file never sits outside `tests/`. A test inside a case folder, a template folder, or a database folder is unreachable by CI and invisible to Git, because the ignore allowlist only permits `tests/` paths.
- Test fixtures are frozen JSON, GeoJSON, or small synthetic case packs stored beside the suite. Real case documents are never used as fixtures.
- Each package and service has one `tests/` directory; do not split tests by country, gate, or author.

## 2. Test Style

- Use `unittest` (`unittest.TestCase`, `unittest.main()`) so the suite runs with the standard library alone. `pytest` may be used as the runner.
- Every test method is offline. No test opens a network connection, reads a private case folder, or depends on the current date.
- External engines are exercised through the adapter's double. Tests that need the real binary are skipped with a message naming the environment variable that enables them.
- Assert on the contract, not on prose. Check schema validity, error categories, and the absence of vendor fields crossing a Port.
- One behaviour per test method. Name the method after the rule it protects.

## 3. Required Suites per Module Type

| Module type | Required test files |
|---|---|
| Pure domain | `test_<module>.py` covering the calculation and its validation errors |
| Port contract | `test_<module>.py` covering request and result schema validation, version mismatch, and artifact path safety |
| Use case | `test_<module>.py` covering orchestration, fallback order, and failure propagation |
| Adapter | `test_<module>.py` covering field conversion, exception classification, and the provenance block |
| CLI entry point | `test_<module>.py` covering exit codes and error output |

## 4. Suite Inventory and Coverage State

| Suite | Files | Tests | Covers |
|---|---|---|---|
| `packages/All_Countries_Shared` | 4 | 29 | Intake and evidence domain, 3D massing contracts and verification, Sculta CLI adapter, import boundaries |
| `services/AU/Australia_New_South_Wales_Property_Development_Application_Service` | 4 | 46 | DA baseline, document set generation, gap analysis, archive review |
| `services/AU/Australia_New_South_Wales_Property_Feasibility_Report_Service` | 12 | 103 | Intake, screening, benchmarking, blind tests, NSW adapters, reporting |
| **Total** | **20** | **178** | 3 tests skipped until the `sculta` binary is installed |

Coverage gaps to close, in priority order:

1. `packages/Australia_New_South_Wales_Shared` ships 10 modules and no `tests/` directory at all. It must have one — `packages/README.md` already requires it.
2. `services/AU/Australia_New_South_Wales_Property_CAD_Drawing_Service` has no `tests/` directory.
3. `dcf_shared_database/QA/test_floor_parameters.py` sits outside `tests/` and is ignored by Git. Move it into `tests/` so CI can run it.
4. No Python test job exists in CI. Add one so the 178 tests run on every pull request.

## 5. Commands

Run everything from the repository root:

```bash
uv sync
uv run --all-packages python -m pytest \
  packages/All_Countries_Shared/tests \
  services/AU/Australia_New_South_Wales_Property_Development_Application_Service/tests \
  services/AU/Australia_New_South_Wales_Property_Feasibility_Report_Service/tests
```

One suite only:

```bash
uv run --all-packages python -m pytest packages/All_Countries_Shared/tests
```

Without `pytest`, using the standard library alone:

```bash
uv run --all-packages python -m unittest discover -s packages/All_Countries_Shared/tests
```

## 6. Definition of Done

A change is done when:

- New behaviour ships with a test that fails without the change.
- The full suite is green from the repository root.
- The import boundary check passes.
- A new external integration ships a Port, a schema, a double, and a provenance-bearing result.
- No test reaches the network.

## 7. When This Plan Is Reviewed

This plan is reviewed when a new gate, a new package, or a new external integration is added. Test reports are recorded separately under `04_02` and `04_03`, and are written only after a run has produced reproducible output.
