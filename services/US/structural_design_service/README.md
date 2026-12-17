# United States — Structural Design Service

## Status

| Dimension | Value |
|---|---|
| Work lifecycle | Proposed |
| Owner decision | Undecided |
| Deliverable status | Draft |

## What this service would deliver

Structural design guidance for United States projects: the applicable design standards, the member and connection checks, and the design documentation that accompanies a permit set.

## Current state

Reference library only. This folder holds published structural design guides from the American Institute of Steel Construction and nothing else. There is no implementation, no adapter, and no service code.

The reference documents are third-party material. Their official titles and filenames are preserved unchanged, and they are not vendored into Git: the repository tracks the folder structure and this README, while the documents themselves stay local.

## Intended first step

Structural design is a licensed professional activity in every United States jurisdiction, and no part of it may be automated into a client deliverable. The realistic scope for AIYO is:

1. A jurisdiction shared package, `packages/United_States_Shared`, holding adapters to the standards and reference data.
2. A scope that stops at pre-design screening: identifying which standards apply, producing a design basis document, and preparing the data a designer needs.
3. A documented boundary between what AIYO prepares and what a licensed engineer signs.

## Rules this service must follow

- It may import `packages/All_Countries_Shared` and any jurisdiction shared package, and must never import another service.
- No output may claim to be a stamped or sealed design.
- Third-party reference material keeps its original names and is never committed to Git.
