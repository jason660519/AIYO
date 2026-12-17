---
doc_type: quality_assurance_strategy
id: QA-001
title: AIYO Quality Assurance Strategy
status: Draft
version: "1.0"
updated_at: "2026-12-18"
related: "./../04_01_TP_TestPlan_測試計畫/test_plan.md"
---

# QA-001 · Quality Assurance Strategy

This document defines how AIYO proves that its outputs are trustworthy. It covers scope, test levels, defect handling, and the entry and exit criteria that each design gate must meet.

The executable plan — where test files live, which module needs which suite, and the exact commands — lives in [TP-001 Unit Test Plan](../04_01_TP_TestPlan_測試計畫/test_plan.md). The binding conventions live in [CONTRIBUTING.md](../../CONTRIBUTING.md). Evidence of executed runs is recorded separately under `04_02` and `04_03`.

## 1. Scope

In scope:

- All Python code under `packages/` and `services/`.
- Every Port contract and JSON Schema that crosses a module or package boundary.
- Every adapter that reads external data (government geodata, council tables, external CLI engines).

Out of scope:

- Statutory or legal compliance. No test in this repository certifies GFA, building height, or DA acceptance.
- Visual output fidelity of rendered drawings. Contract-level checks only; appearance review is a human activity.
- Performance and load testing, until a service reaches a public release candidate.

## 2. Test Levels

| Level | Scope | Runs in CI | Belongs to |
|---|---|---|---|
| **Unit** | One module or pure function, no I/O | Yes | The package or service that owns the module |
| **Contract** | A Port request and result against its JSON Schema | Yes | The package that defines the Port |
| **Integration** | An adapter against a frozen fixture of real external data | Yes | The jurisdiction package that owns the adapter |
| **Live integration** | An adapter against the real external endpoint | No — opt-in by environment variable | The jurisdiction package that owns the adapter |
| **Acceptance** | A named case study produces a reviewable output | No — manual | The service that delivers the outcome |

Rules that follow from this table:

- **Unit, contract, and integration tests never touch the network.** They use `doubles.py` or frozen fixtures.
- **Live integration tests are opt-in** and are skipped by default, so an external outage cannot fail CI. The skipped state must be visible in the output rather than hidden.
- **Acceptance tests never commit private drawings, client documents, or case data as fixtures.** A fixture must be either synthetic, frozen public data, or a redacted extract.

## 3. Test Doubles

A module that reads external data must expose a Port and ship a test double beside it:

```
<domain>/
  domain.py       pure logic, no third-party imports
  contract.py     Protocol plus versioned JSON Schema
  use_case.py     orchestration, depends on the Port only
  doubles.py      SuccessDouble, FailureDouble
  <adapter>.py    the real implementation
```

The double must be able to produce both a success and a failure result, because the failure path is where error taxonomy and fallback behaviour actually get exercised.

## 4. Gate Coverage

The G0–G5 gates defined in the engineering workflow map to test levels as follows. The table records intended coverage; the current state of each row is maintained in TP-001.

| Gate | What it produces | Minimum test level |
|---|---|---|
| G0 | Site intake and parameter capture | Unit + contract |
| G1 | Planning control screening against dated sources | Unit + integration (frozen source data) |
| G2 | Massing envelope preview (Sculta) | Contract + integration (frozen request/result fixtures) |
| G3 | Financial feasibility | Unit on the calculation module; the workbook itself is reviewed, not unit tested |
| G4 | Owner decision and option reconciliation | Unit on the comparison logic; acceptance by the owner |
| G5 | Sample, coordinated disciplines, issued sheets | Acceptance only — a human process, not a code milestone |

A gate is not a test milestone. G5 in particular has no automated pass condition, so "wait until G0–G5 all run" is not a usable trigger for documentation work.

## 5. Entry and Exit Criteria

**Entry criteria for a gate**

- The previous gate's exit criteria are met and its decision is recorded.
- The module under test has a Port, a schema, and a double before any adapter is written.
- No private case data is used as a fixture.

**Exit criteria for a gate**

- Every new module ships with unit and contract tests that pass offline.
- The import boundary check passes.
- The full workspace test suite is green.
- Known gaps are recorded as explicit limitations in the deliverable, not left implicit.

## 6. Defect Handling

| Severity | Definition | Response |
|---|---|---|
| **S1** | Wrong output delivered to a client, or data loss | Stop the gate; fix before any further work |
| **S2** | Contract violated, or an external failure is misclassified | Fix before the gate exit |
| **S3** | Wrong or missing coverage, documentation drift | Fix in the current cycle |
| **S4** | Cosmetic or internal consistency | Backlog |

Every S1 and S2 defect must have a regression test added in the same change. A defect without a test is not closed.

## 7. Evidence

- Executed service and package runs are recorded in [`04_quality/service_test_report/`](./service_test_report/README.md).
- Executed runs for the Web and Mobile surfaces are recorded in `04_quality/web_test_report/` and `04_quality/mobile_test_report/` once those surfaces exist.
- Until then, the evidence of a green suite is the command output in the pull request and in the development log.
- Development logs and handoff prompts under `dev-logs/` are local-only and are never treated as verification records for a client deliverable.
