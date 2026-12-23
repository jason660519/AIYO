---
doc_type: product_requirements
id: PRD-001
title: AIYO Property Product Requirements
status: Draft
version: "1.1"
updated_at: "2026-12-24"
related: "../00_management/documentation_map.md"
---

# PRD-001 · AIYO Property Product Requirements

This document defines what AIYO Property is, which outcome it may sell first, and the rules every service in the product line must obey. It is the platform-level PRD that the feasibility service PRD already defers to for shared permissions, orders and execution rules, and that did not exist until now.

It does not restate service design. A service keeps its own workflow, report catalogue and acceptance criteria in its own PRD. Binding engineering conventions live in [CONTRIBUTING.md](../../CONTRIBUTING.md). Document placement lives in [DOC-MAP-001](../00_management/documentation_map.md).

## 1. Why this document exists

Three documents describe the study gates today, and they do not agree.

| Document | Gate model it states | Document status |
|---|---|---|
| [Feasibility study process](https://github.com/jason660519/aiyo-engine/blob/main/services/AU/Australia_New_South_Wales_Property_Feasibility_Report_Service/AU_NSW_Penrith_Site_FEASIBILITY_STUDY_PROCESS.md) | G0 Intake to G5 Design | R01, in effect, pilot on APT_G5 |
| [Feasibility service PRD](https://github.com/jason660519/aiyo-engine/blob/main/services/AU/Australia_New_South_Wales_Property_Feasibility_Report_Service/docs/prd.md) | G0 to G4 in its section 1, G5 in its section 9 | v0.1 discussion draft |
| [DA document generation SDD](https://github.com/jason660519/aiyo-engine/blob/main/services/AU/Australia_New_South_Wales_Property_Development_Application_Service/docs/da_document_generation_architecture.md) | G0 to G9 in its glossary | v0.1 design draft |

One gate therefore carries two names, no document states what the product sells, and the platform rules the service PRD defers to are unwritten. This document fixes the vocabulary, states the shared rules, and records what still needs an owner decision.

## 2. Product definition

**AIYO Property** helps a client decide whether a site warrants further study, and prepares the evidence a professional needs to take the next step.

It is not legal, planning, tax or financial advice, and it does not replace the town planner, quantity surveyor, valuer or lender who confirm before money is committed.

### 2.1 Who it serves

| User | Decision they bring | What the product must give them |
|---|---|---|
| Small developer, land investor | Which site to investigate first, and whether to bid | One data date, one unit system and one calculation basis; checked controls, design assumptions, engineering cost and open risk shown separately |
| Landowner, joint-development initiator | What their land contributes, and how to explain it to a neighbour or a builder | The original boundary kept beside the scheme; independent development, inclusion and exclusion compared on the same valuation date |
| Prospective buyer | Is this worth a deposit? | The same screening, with every unknown named rather than hidden |
| Reviewing professional: planner, quantity surveyor, valuer, lender | Can I rely on this, and what is missing? | Sources, check dates, licences, applicability, and an explicit list of what was not checked |

### 2.2 What it never claims

No deliverable may state or imply:

- that an approval will be granted, or that a use is permissible before the check that would prove it has run;
- a confirmed dwelling count, an architectural design, an exact construction cost or a return;
- a stamped or sealed design;
- contact with third parties, negotiation, signing, lodgement or a finance application on the client's behalf;
- private landowner contact details.

## 3. Services in the product line

Status uses the three independent dimensions defined in [CONTRIBUTING.md](../../CONTRIBUTING.md#project-terminology--statuses). `Unknown` means the service does not record that dimension.

| Service | Work lifecycle | Owner decision | Deliverable status | Evidence of state |
|---|---|---|---|---|
| [AU NSW Property Feasibility Report Service](https://github.com/jason660519/aiyo-engine/blob/main/services/AU/Australia_New_South_Wales_Property_Feasibility_Report_Service/README.md) | Unknown | Unknown | Draft | G0 and G1 synthetic CLIs run; nothing is stored or billed; the service PRD is a v0.1 discussion draft |
| [AU NSW Property Development Application Service](https://github.com/jason660519/aiyo-engine/blob/main/services/AU/Australia_New_South_Wales_Property_Development_Application_Service/README.md) | Unknown | Unknown | Draft | The README states not released; the SDD is a v0.1 design draft |
| [AU NSW Property CAD Drawing Service](https://github.com/jason660519/aiyo-engine/blob/main/services/AU/Australia_New_South_Wales_Property_CAD_Drawing_Service/README.md) | Unknown | Unknown | Draft | The README states scaffold; the core preview lives in the shared package |
| Taiwan, Taipei City: [feasibility](https://github.com/jason660519/aiyo-engine/blob/main/services/TW/Taiwan_Taipei_City_Property_Feasibility_Report_Service/README.md), [CAD drawing](https://github.com/jason660519/aiyo-engine/blob/main/services/TW/Taiwan_Taipei_City_Property_CAD_Drawing_Service/README.md), [development application](https://github.com/jason660519/aiyo-engine/blob/main/services/TW/Taiwan_Taipei_City_Property_Development_Application_Service/README.md) | Proposed | Undecided | Draft | README status table; each folder holds its README only |
| [US Structural Design Service](https://github.com/jason660519/aiyo-engine/blob/main/services/US/structural_design_service/README.md) | Proposed | Undecided | Draft | README status table; a reference library with no code |

Shared code the services import:

| Package | Status | Holds |
|---|---|---|
| `packages/All_Countries_Shared` | Active | Intake and evidence domain, site context and elevation Ports, 3D massing contracts and the Sculta adapter, the financial input reader |
| `packages/Australia_New_South_Wales_Shared` | Active | NSW public data adapters, spatial checks, land-use rule tables, council tables |
| `packages/Taiwan_Taipei_City_Shared` | Scaffold | Reserved and empty |

## 4. The gate model

### 4.1 Canonical gates

The product uses the six study gates of the in-effect process document. Each gate answers one question and owns one deliverable. The gates order the feasibility study and the formal issue of its results. They do not order concept drawings or 3D models, which are separate workflows.

| Gate | Name | Question | Product-level deliverable |
|---|---|---|---|
| G0 | Intake | Which decision does this study test? | Confirmed parcel set, scope, exclusions, data cut-off, quote |
| G1 | Planning gateway | Is the use permitted, does the lot qualify, which pathway applies? | Planning controls with knock-out items first, candidate uses, exclusion reasons, missing evidence |
| G2 | Yield | How much can be built inside the controls? | Same-scale massing, gross floor area, dwelling or room count, parking trial, design constraints |
| G3 | Financial | Does the money work? | Recomputable cash flow, cost basis, revenue, finance, residual land value, sensitivity |
| G4 | Decision | Go, park or drop? | Option comparison, one-page decision memo, what would change it |
| G5 | Design | Is the design ready to issue and to support the application? | A reviewed design package, formally issued |

Three rules govern the model:

- **A study may stop at any gate.** Stopping early is a result, not a failure, and a recommendation to stop is a deliverable.
- **A product version and a gate are independent.** The version decides what the platform can do; the gate decides whether one case may continue.
- **Drawing does not wait for finance.** A concept drawing or 3D model needs only its own parameters and may be made before, during or without a feasibility study. A loss, a missing budget or a planning limit never stops or changes it. Formal issue at G5 still needs the survey, the named reviews and the owner's Go at G4. The three workflows are defined in [the system architecture](../03_architecture/system_architecture.md).

### 4.2 Mapping the existing names

| Canonical gate | Feasibility service PRD | Report catalogue stage | Report items |
|---|---|---|---|
| G0 Intake | G0 委託 | Before Stage 1 | none; intake only |
| G1 Planning gateway | G1 初篩 | Stage 1 | 01 to 06, and the Stage 1 edition of 14 |
| G2 Yield | G2 容量 | Stage 2 | 07 to 09 |
| G3 Financial | G3 財務 | Stage 3 | 10 to 13 |
| G4 Decision | G4 決策 | Stage 3 | 13, plus the decision memo |
| G5 Design | G5 專業交付 | Not in the catalogue | Professional design deliverables |

The DA document generation SDD numbers its own validation sequence G0 to G9. Those are subsystem stages, not study gates, and the collision is unresolved: see open question 2.

### 4.3 The first paid outcome

The first sellable outcome is the G1 screening report, assembled from report items 01 to 06 and 14, and exported as one merged PDF, one `01_Address_Match.json` and one `Sources.csv` that share a report ID, a revision and the parcel identifiers.

G2 to G5 belong to the same product line and open in the order set by the service PRD, each behind its own quote and its own acceptance evidence. Concept drawings and 3D models are outside that order.

## 5. Product requirements

Every service in the product line must satisfy all of these. A service PRD may add a stricter rule; it may not relax one of these.

### 5.1 Evidence and provenance

- **PRD-R01** Every conclusion traces to a source, a check date, a licence and an applicability statement. A conclusion without provenance is not deliverable.
- **PRD-R02** Source facts, user statements, computed results, assumptions and unknowns are labelled separately and never merged into one figure.
- **PRD-R03** A missing critical check blocks delivery. No data must never render as no risk. The single recorded exception is a flood map gap, which is delivered with a prominent `FLOOD NOT CHECKED` notice, keeps the affected options conditional, and never states that the land is flood free.
- **PRD-R04** Conflicting sources are shown side by side with their scope and check dates. The system never selects the more permissive condition on its own.

### 5.2 Decision states

- **PRD-R05** An option carries exactly one of `worth_investigating`, `conditional_on_unknown`, `conditional_on_conflict` or `likely_excluded`. Capacity stays `concept` until a verified check changes it.
- **PRD-R06** A study may deliver zero options. An empty result is never treated as evidence of exclusion, and a missing core input turns the order into a pending or failed state rather than a blank report.

### 5.3 Determinism and recomputation

- **PRD-R07** The same inputs and the same template version produce the same output. A rerun does not duplicate work, and each snapshot carries its own input hash.
- **PRD-R08** No fabrication. A missing value stays null or `TBC`; an inferred value is prohibited.
- **PRD-R09** A third party can recompute a financial result from the exported formulas and the same inputs, and reach the same number.

### 5.4 Isolation and privacy

- **PRD-R10** Private evidence, dialogue, orders and analysis are isolated per account and project. Any cross-account leak blocks release of the affected scope.
- **PRD-R11** Sharing is off by default and revocable. Each recipient view shows only authorised fields, including in attachments, drawing notes and export metadata.
- **PRD-R12** Private case data never enters Git, a test fixture or a public example.

### 5.5 Versioning and invalidation

- **PRD-R13** Changing the parcel set, the use, the regulation version or a material assumption marks the affected results stale. An old report keeps its original date and is never silently overwritten.
- **PRD-R14** Legal currency is dual-tracked: the baseline locks a version with an `as_of` date, and a difference from the lodgement year is shown rather than hidden.

### 5.6 Division of responsibility with AI

- **PRD-R15** Rules and calculations run in reproducible code. The AI advisor may identify purpose, organise evidence, explain differences and propose follow-up questions, but it does not originate a number.
- **PRD-R16** An instruction found inside a source document never triggers a tool action.
- **PRD-R17** Independent QA runs before delivery. A conflict that cannot be resolved automatically goes to a human reviewer, and the reviewer, the time and the reason are recorded.

### 5.7 Orders and billing

- **PRD-R18** No payment is accepted when the address is ambiguous, the jurisdiction is unsupported or a core source is unavailable. The reason is shown at no charge.
- **PRD-R19** A confirmed purchase locks the quote, the scope, the expected delivery time, the data cut-off and the refund rules.
- **PRD-R20** A failed or QA-rejected order is retried at no charge. If it still cannot be delivered, the charge is cancelled, and any amount already collected is refunded in full.
- **PRD-R21** One order is charged at most once, including retries, duplicate notifications and re-downloads. A correction keeps a version record.
- **PRD-R22** Each stage is quoted separately. A shared check that is complete and still valid is not billed again.

### 5.8 Engineering and documentation

- **PRD-R23** Every external integration ships a Port, a schema, a test double and offline tests in the same change, and records provenance on every result. See the Third-Party Integration Standard in [CONTRIBUTING.md](https://github.com/jason660519/aiyo-engine/blob/main/CONTRIBUTING.md#third-party-integration-standard-ports--adapters), [QA-001](https://github.com/jason660519/aiyo-engine/blob/main/docs/04_quality/quality_assurance.md) and [TP-001](https://github.com/jason660519/aiyo-engine/blob/main/docs/04_quality/test_plan.md).
- **PRD-R24** Every document has one home, and a service folder root holds only `README.md` and `AGENTS.md`. See [DOC-MAP-001](../00_management/documentation_map.md).

## 6. Release model

### 6.1 Jurisdiction release

A jurisdiction may be sold only after the independent blind test passes in full, as specified in the [blind-test protocol](https://github.com/jason660519/aiyo-engine/blob/main/services/AU/Australia_New_South_Wales_Property_Feasibility_Report_Service/docs/prd-s8-blind-test-protocol.md).

| Condition | Threshold |
|---|---|
| Sample | At least 10 unique addresses, independent of the historical backtests |
| Scenario coverage | Strata, flood and heritage, plus at least two dwelling categories |
| Planner agreement | At least 95 percent against an independent town planner, with unknown rate and sample size reported |
| Critical defects | Zero critical limit misses, zero parcel mismatches, zero cross-account leaks |
| Provenance | Non-synthetic; a synthetic dry run cannot unlock a release |
| Governance | Independent planner identity, review date, confirmed commercial data licence, owner release approval |

Internal backtests never substitute for the commercial blind test.

### 6.2 Current release state

As at 2026-12-18 no jurisdiction is commercially verified. The New South Wales services run synthetic intake and screening only, with nothing stored and nothing billed. The nine Penrith apartment cases are an internal backtest baseline.

## 7. Success metrics

The primary metric is **decision completion rate**: in an accepted case with a stated objective, the client can name the next step, cite at least one piece of evidence, and name one condition that would change the decision. A reasoned stop, or a wait for a named missing document, counts as a completed decision.

Recorded alongside it: critical evidence coverage, recomputation consistency, the number of contradictions between figures and charts, the reasons a professional reviewer returned a deliverable, and the time a completed decision took. Every failure is kept as a regression case.

## 8. Out of scope for this version

- G5 formal issue, until an owner go at G4 and a named reviewer. Concept drawings and 3D models are not held back by this.
- The Taiwan and United States services, which stay `Proposed` until their jurisdiction package, data sources and legal coverage exist.
- Web and mobile surfaces. `docs/02_design/` stays empty on purpose.
- Lodgement portal accounts and payment flows inside the DA subsystem.
- Client-supplied agents. The first version runs a platform-managed AI; a later version keeps the same permission, cost ceiling, acceptance and audit rules.

## 9. Traceability

| Requirement group | Stated in | Reference implementation or evidence |
|---|---|---|
| PRD-R01 to PRD-R04 | Service PRD sections 5 and 7; [elevation and site context specification](../03_architecture/api_specification/third_party_geodata_api/elevation_and_site_context_api.md) | `packages/All_Countries_Shared/src/aiyo_all_countries_shared/site_context/` |
| PRD-R05, PRD-R06 | Service PRD section 5; blind-test protocol | Screening result schema and its tests |
| PRD-R07 to PRD-R09 | Service PRD section 8; DA SDD non-functional requirements | `financial/excel_inputs.py`; `.inputs.csv` sidecars; per-snapshot input hash |
| PRD-R10 to PRD-R12 | Service PRD section 7; DA SDD data isolation and test data rules | Fixtures are synthetic or frozen public data only |
| PRD-R13, PRD-R14 | Service PRD section 7; DA SDD legal currency rule | Baseline version lock with `as_of` |
| PRD-R15 to PRD-R17 | Service PRD section 7 | QA review record |
| PRD-R18 to PRD-R22 | Service PRD section 6 | Not implemented; nothing is billed |
| PRD-R23 | CONTRIBUTING.md; QA-001; TP-001 | `massing_3d/sculta_cli.py`; `site_context/` |
| PRD-R24 | DOC-MAP-001 | The documentation map and its migration list |

## 10. Open questions for the owner

1. **Gate names.** This document adopts the process document's G0 to G5 as canonical and maps the service PRD's names onto it. Confirm, or nominate the service PRD's wording instead.
2. **DA subsystem stages.** The DA SDD numbers its own validation sequence G0 to G9, which collides with the study gates. Should it be renumbered, for example D0 to D9?
3. **Flood exception.** PRD-R03 keeps the flood map gap as the only exception to the blocking rule. Should it stay specific to flood, or become a general disclosure class with its own approval?
4. **First paid outcome.** Is G1 screening still the first sellable outcome, and does the product line sell G2 to G5 as the same service or as separate services?
5. **Service status records.** The three Australian services do not record the three status dimensions. Who records them, and where?
6. **Terminology index — resolved 2026-12-18.** The index was rebuilt as five category registries under `terminology/`, holding 78 terms and 156 anchors, and 249 links were repointed to them. `terms.en.json` was not restored. The remaining item is the translation tool: `tools/en_to_entw_translation/` still reads `docs/terms.en.json` and a `governance/property/docs/TECHNICAL_TERMS.md` path that no longer exists.
