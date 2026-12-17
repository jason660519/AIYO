# Taiwan, Taipei City — Property Development Application Service

## Status

| Dimension | Value |
|---|---|
| Work lifecycle | Proposed |
| Owner decision | Undecided |
| Deliverable status | Draft |

## What this service would deliver

The development application document set for a Taipei City project: the forms required for the relevant approval pathway, the supporting reports, and a gap analysis against the evidence on hand.

## Current state

Scaffold only. No implementation, no data source, and no legal coverage has been verified. The folder holds this README and nothing else.

## Intended first step

Taipei approval pathways differ from the NSW pathways the Australian service implements, so this service must not be a copy of it. It needs:

1. A documented pathway decision matrix, as a domain baseline under `knowledge/`.
2. A blank official forms register listing the forms the service will prepare.
3. A jurisdiction shared package for the local government portal and cadastral data.

## Rules this service must follow

- It may import `packages/All_Countries_Shared` and `packages/Taiwan_Taipei_City_Shared`, and must never import another service.
- The Australian service's domain baselines are not reusable as-is; they describe NSW requirements.
- No claim about Taipei approval requirements is made until a dated primary source is recorded.
