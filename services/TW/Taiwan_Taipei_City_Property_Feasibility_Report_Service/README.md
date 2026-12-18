# Taiwan, Taipei City — Property Feasibility Report Service

## Status

| Dimension | Value |
|---|---|
| Work lifecycle | Proposed |
| Owner decision | Undecided |
| Deliverable status | Draft |

## What this service would deliver

A feasibility screening and report outcome for a Taipei City development site: site intake, planning control screening, massing and yield options, and a financial feasibility report.

## Current state

Scaffold only. No implementation, no data source, and no legal coverage has been verified. The folder holds this README and nothing else.

## Intended first step

Before any code is written, this service needs the same foundations the Australian services have:

1. A jurisdiction shared package, `packages/Taiwan_Taipei_City_Shared`, holding the Taipei public data adapters, spatial checks, and land use rule tables. The folder is reserved but empty.
2. A product requirements document that states the gates this service owns.
3. A decision on the underlying data sources: Taipei cadastral and zoning layers, and the local government open data endpoints.

## Rules this service must follow

- It may import `packages/All_Countries_Shared` and `packages/Taiwan_Taipei_City_Shared`, and must never import another service.
- Every external data read goes through a Port defined in `packages/All_Countries_Shared`, with a schema, a test double, and a provenance block. See [CONTRIBUTING.md](../../../CONTRIBUTING.md).
- No claim about Taipei law, zoning or yield is made until a dated primary source is recorded. Nothing here is legal advice.
