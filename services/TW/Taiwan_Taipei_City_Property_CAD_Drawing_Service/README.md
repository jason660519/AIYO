# Taiwan, Taipei City — Property CAD Drawing Service

## Status

| Dimension | Value |
|---|---|
| Work lifecycle | Proposed |
| Owner decision | Undecided |
| Deliverable status | Draft |

## What this service would deliver

The drawing and massing output for a Taipei City project: the 3D massing preview, the floor and elevation sheets, and the drawing register that tracks each sheet and its review status.

## Current state

Scaffold only. No implementation, no data source, and no legal coverage has been verified. The folder holds this README and nothing else.

## Intended first step

The Australian CAD Drawing Service already implements a Sculta-backed massing preview. That implementation lives in `packages/All_Countries_Shared` and is jurisdiction neutral, so this service should reuse it rather than rebuild it. It needs:

1. A drawing register format, with the naming and sheet numbering rules for Taiwan.
2. A decision on whether Blender is used after the G4 go decision, as in the Australian workflow.
3. A template library for the drawings it will issue.

## Rules this service must follow

- It may import `packages/All_Countries_Shared` and `packages/Taiwan_Taipei_City_Shared`, and must never import another service.
- Preview output is an envelope only. It is never certified GFA, statutory compliance, or a construction drawing.
