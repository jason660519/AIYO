# Terminology guide

Development Feasibility · R02 · Guide
Created (Asia/Shanghai) 2026-12-15 · OpenAI · GPT-6 (version undisclosed) · Codex
Updated (Australia/Sydney) 2026-12-16 · Migrated to English-only original under Phase D Batch 2

**Purpose.** Help a new team member read and write technical terms in this service consistently, and keep the glossary current. This guide references the rules; it does not replace them.

### 1. Sources of truth

Use the [English registry](../../governance/property/docs/terms.en.json) and the separate [Traditional Chinese resource](../../governance/property/docs/terms.zh-TW.json). Existing links into [TECHNICAL_TERMS.md](../../governance/property/docs/TECHNICAL_TERMS.md) remain valid.

### 2. Reading

Use the English source or request a translated edition. Check definitions against the issuing authority.

### 3. Writing

Follow [sections 5 and 6](../../governance/project-terminology.md#5-bilingual-documents). Define and link the English name and abbreviation once. Keep translated prose out of the original.

### 4. Quality checks

Run `npm test` and `npm run translate:glossary` from the repository root.

### 5. Maintenance

Update structured records by stable identifier. Retain historical link anchors.
