# Terminology guide

Development Feasibility · R02 · Guide
Created (Asia/Shanghai) 2026-12-15 · OpenAI · GPT-6 (version undisclosed) · Codex
Updated (Australia/Sydney) 2026-12-18 · Repointed at the terminology registries

**Purpose.** Help a new team member read and write technical terms in this service consistently, and keep the registries current. This guide references the rules; it does not replace them.

### 1. Sources of truth

Term definitions live in the registries under [`terminology/`](../../../terminology/README.md), one file per professional category. A term is defined in exactly one registry. The deep-dive notes in `terminology/AU/NSW_Construction_and_DA_Terminology/` explain a topic at length; they must not define or redefine a term.

### 2. Reading

Every entry carries the English original, its Traditional Chinese counterpart, the source it came from, and a status. An entry that is still Draft has not been checked against its source instrument. Check a definition against the issuing authority before relying on it.

### 3. Writing

Follow the [Language & Glossary Policy](../../../CONTRIBUTING.md#language--glossary-policy). Write the full English term and its abbreviation once, then link to the registry entry that owns the term. New links use the canonical anchor `#<id>`; the legacy `#<id>-zh` anchor keeps working.

### 4. Quality checks

Run `python3 scripts/ci/check_terminology_ids_and_links.py` from the repository root. It fails when an anchor is duplicated, when a registry index misses one of its terms, or when a link points at the wrong registry.

### 5. Maintenance

Update an entry by its stable identifier and keep both anchors. Never rename an id: add an entry and leave the old one in place so historical links keep resolving.
