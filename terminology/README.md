---
doc_type: terminology_index
id: TERM-INDEX
title: AIYO Terminology Index
status: Draft
version: "1.0"
updated_at: "2026-12-18"
related: "../CONTRIBUTING.md"
---

# TERM-INDEX · AIYO Terminology Index

This folder holds the authoritative term registries and the deep-dive notes that support them. A term is defined in exactly one registry.

## Registries

| File | Scope | Terms |
|---|---|---|
| [PROJECT_TECHNICAL_TERMS_EN_TW.md](PROJECT_TECHNICAL_TERMS_EN_TW.md) | Project, product and agent vocabulary shared by every jurisdiction | 19 |
| [AU_CONSTRUCTION_TECHNICAL_TERMS_EN_TW.md](AU_CONSTRUCTION_TECHNICAL_TERMS_EN_TW.md) | Australian construction and development application terms | 36 |
| [AU_STRUCTURAL_TECHNICAL_TERMS_EN_TW.md](AU_STRUCTURAL_TECHNICAL_TERMS_EN_TW.md) | Structural design terms | 2 |
| [AU_SURVEYING_TECHNICAL_TERMS_EN_TW.md](AU_SURVEYING_TECHNICAL_TERMS_EN_TW.md) | Surveying and elevation terms | 10 |
| [AU_CAD_DRAWING_TECHNICAL_TERMS_EN_TW.md](AU_CAD_DRAWING_TECHNICAL_TERMS_EN_TW.md) | Drawing and model exchange terms | 11 |

## Naming

`<SCOPE>_TECHNICAL_TERMS_EN_TW.md` — the scope in upper snake case, then the fixed suffix. `EN_TW` marks a bilingual file: the English original and its Traditional Chinese counterpart sit in the same entry.

## Anchor policy

Every term carries two explicit anchors, the canonical `#<id>` and the legacy `#<id>-zh`. Links written before 2026-12-18 use the legacy form. Anchors are explicit `<a id>` tags rather than heading slugs, so rewording a heading never breaks a link. An id is unique across all registries.

## Adding a term

1. Put it in the registry that owns its scope. If no registry fits, add one and record it in the table above.
2. Give it an id that is unique across all registries, and write both anchors.
3. Fill in English, abbreviation, 繁體中文, meaning, 意義, source and scope. An entry without a source stays Draft.
4. Add a row to the index table at the top of that registry.
5. Run `python3 scripts/ci/check_terminology_ids_and_links.py`.

## Deep-dive notes

`AU/NSW_Construction_and_DA_Terminology/` holds topic notes: long-form material such as GFA inclusions and exclusions with court references, foundation selection, load combinations and septic systems. They are not registries. They link to the registries for definitions and must not redefine a term.

## Checks

`python3 scripts/ci/check_terminology_ids_and_links.py` verifies that every registry anchor is unique and paired, that every registry index lists its own terms, that no link points at a directory with an anchor, and that every anchor link resolves to the registry that owns it.
