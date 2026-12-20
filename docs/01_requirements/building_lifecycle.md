---
doc_type: service_scope
title: AI Building Lifecycle Platform
status: Draft
updated_at: "2026-12-21"
---

# AI Building Lifecycle Platform

A developer reviewing a changed design needs to know which drawings, calculations and application documents still agree. This proposed AIYO service connects existing work through a revision history. [Product requirements](product_requirements.md#41-canonical-gates) define the study gates. [The owner log](../00_management/decision_log.md#2026-12-21) records the service boundary.

## Customer journey

The first study can start on vacant land or with an existing building. For redevelopment, retain the survey and identify what stays and what may be demolished. Each study can stop early. The later stages show a possible product direction. They carry no delivery commitment.

```mermaid
flowchart TD
    A["Address and parcel confirmation"] --> B["G0 scope and G1 planning screen"]
    B --> C["G2 options and G3 appraisal"]
    C --> D{"G4 decision"}
    D -->|Park or drop| E["Record reasons and missing evidence"]
    D -->|Proceed| F["G5 design and application preparation"]
    F --> G{"Professional review"}
    G -->|Revise yield or cost| C
    G -->|Revise documents| F
    G -->|Future scope| H["Detailed design and procurement"]
    H --> I["Demolition if required and construction"]
    I -->|Site change| H
    I --> J["Testing and as-built records"]
    J --> K["Handover to property management"]
    K --> L["Maintenance and renewal"]
    L -->|Redevelop| A
```

## Pilot acceptance

1. Select a baseline and a revised option for the same parcel set. Preserve both, including the reason for the change, evidence dates and responsible reviewer.
2. Change one setback. Show the affected plans, sections, shadow study, yield, appraisal and application references. Flag results that cannot be recomputed. Preserve independently verified unaffected items.
3. Let the reviewer trace each changed sheet and statement to its source revision. Block release of a mixed or incomplete pack. Keep preparation and independent review outcomes separate.
4. Reopen the baseline without overwriting the revision. Record the review decision and any open questions. A complete draft still requires professional review. AIYO does not lodge or certify it.

Measure review time, stale references missed, false alarms and rework per accepted revision. Compare with a manually reviewed baseline before expanding scope.

## Future handover

Link each installed asset to its verified as-built record, commissioning evidence, warranty, maintenance schedule and accountable recipient. Keep proposed, approved and installed records distinct. Feed authorised, de-identified operating lessons into later briefs. Access, retention and transfer rights remain open design questions.
