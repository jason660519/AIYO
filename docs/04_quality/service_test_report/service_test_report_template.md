---
doc_type: test_report
id: SVC-TR-<run_id>
title: <Service or Package> Test Report
status: Draft
version: "1.0"
updated_at: "<YYYY-MM-DD>"
run_id: "<YYYY-MM-DD>-<scope>"
commit: "<git sha>"
command: "<exact command>"
gates_covered: []
status_note: "Draft — replace every placeholder before submitting"
---

# <Service or Package> Test Report — <YYYY-MM-DD>

## 1. Run Identity

| Field | Value |
|---|---|
| Run ID | `<run_id>` |
| Commit | `<git sha>` |
| Branch | `<branch>` |
| Date | `<YYYY-MM-DD>` |
| Executed by | `<name or agent>` |

## 2. Command

```bash
<exact command>
```

## 3. Environment

| Component | Version |
|---|---|
| Python | `<version>` |
| uv | `<version>` |
| OS | `<platform>` |
| External engine binaries | `<available or absent>` |

## 4. Result

| Suite | Tests | Passed | Failed | Skipped |
|---|---|---|---|---|
| `<suite>` | `<n>` | `<n>` | `<n>` | `<n>` |
| **Total** | `<n>` | `<n>` | `<n>` | `<n>` |

Paste the verbatim final summary line of the run below.

```
<verbatim pytest summary>
```

## 5. Skipped Tests

| Test | Reason | How to enable |
|---|---|---|
| `<test id>` | `<reason>` | `<environment variable or dependency>` |

## 6. Gate Coverage

| Gate | Covered | Evidence |
|---|---|---|
| G0 | Yes / No | `<test id or artifact>` |
| G1 | Yes / No | `<test id or artifact>` |
| G2 | Yes / No | `<test id or artifact>` |
| G3 | Yes / No | `<test id or artifact>` |
| G4 | Yes / No | `<test id or artifact>` |
| G5 | Not applicable | G5 is a human design activity, not an automated gate |

## 7. Not Covered

| Item | Why | Follow-up |
|---|---|---|
| `<item>` | `<reason>` | `<issue or owner>` |

## 8. Defects Raised

| ID | Severity | Summary | Regression test |
|---|---|---|---|
| `<id>` | S1–S4 | `<summary>` | `<test id>` |

## 9. Conclusion

State plainly whether the run supports the gate exit criteria, and list the conditions that remain open.
