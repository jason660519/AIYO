---
doc_type: terminology_registry
id: TERM-AU-STRUCTURAL
title: AU Structural Technical Terms (EN / 繁中)
status: Draft
version: "1.0"
updated_at: "2026-12-18"
scope: AU
related: "./README.md"
---

# TERM-AU-STRUCTURAL · AU Structural Technical Terms (EN / 繁中)

Structural design vocabulary used by the feasibility and drawing services. Load combinations recorded here are case values from one study, not general code rules.

**Anchor policy.** Every term carries two explicit anchors: the canonical `#<id>` and the legacy `#<id>-zh`. Links written before 2026-12-18 use the legacy form and keep working; new links should use the canonical form. Anchors are explicit `<a id>` tags, so rewording a heading never breaks a link.

**Currency.** Planning instruments and standards change. Every entry records its source and carries a status. An entry leaves Draft only after its source instrument has been checked and dated. Verify against the instrument in force before relying on a definition; nothing here is legal or planning advice.

## Index

| Anchor | Abbreviation | English | 繁體中文 | Status |
|---|---|---|---|---|
| [`#sls`](#sls) | SLS | Serviceability Limit State | 使用極限狀態 | Draft |
| [`#uls`](#uls) | ULS | Ultimate Limit State | 極限狀態 | Draft |

## Terms

<a id="sls"></a><a id="sls-zh"></a>
### SLS · Serviceability Limit State ｜ 使用極限狀態

- **English** — Serviceability Limit State
- **Abbreviation** — SLS
- **Meaning** — The limit state governing serviceability. The ten-storey apartment study uses the combination G + 0.4Q. That is a case value, not a general code rule.
- **意義** — 規範使用性能的極限狀態；本案十層公寓採用的組合為 G + 0.4Q，屬案例值而非通用規範值。
- **Source** — [service_load_sls_vs_ultimate_load_uls.md](AU/NSW_Construction_and_DA_Terminology/service_load_sls_vs_ultimate_load_uls.md)
- **Scope / Status** — AU · Draft

<a id="uls"></a><a id="uls-zh"></a>
### ULS · Ultimate Limit State ｜ 極限狀態

- **English** — Ultimate Limit State
- **Abbreviation** — ULS
- **Meaning** — The limit state governing strength. The study uses 1.2G + 1.5Q for gravity and G + 0.3Q + Eu for seismic. Both are case values.
- **意義** — 規範強度的極限狀態；本案採用 1.2G + 1.5Q（重力）與 G + 0.3Q + Eu（地震），皆為案例值。
- **Source** — [service_load_sls_vs_ultimate_load_uls.md](AU/NSW_Construction_and_DA_Terminology/service_load_sls_vs_ultimate_load_uls.md)
- **Scope / Status** — AU · Draft
