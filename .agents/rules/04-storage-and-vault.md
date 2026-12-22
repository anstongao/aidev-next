---
trigger: model_decision
description: Enforce GitHub vs Google Drive AiDev-Vault storage boundaries, owner-only ACL checks, versioned naming, and SHA-256 readback verification whenever persisting engineering outputs.
---

# Storage Boundaries & AiDev-Vault Persistence

1. **Classify Before Saving**:
   - System rules, orchestrator skills, overlays, catalog/lock registries, templates, scripts -> GitHub (`anstongao/aidev-next`).
   - Project code, tests, project `GLOSSARY.md`, project `docs/adr/` -> the **target project repository**.
   - Durable cross-session specs, review/test evidence, retrospectives, learning notes, handoffs, upstream sync reports -> `Google Drive/AiDev-Vault/`.
2. **Drive Folder Mapping** (`Google Drive/AiDev-Vault/`):
   - `00_LEGACY_ARCHIVE/` — Read-only historical backups (never write routine outputs here)
   - `01_SPECS_AND_ADRS/` — Specs, Wayfinder decision maps, ADRs & primary-source research notes
   - `02_REVIEW_AND_TEST_EVIDENCE/` — Two-axis code-review reports, TDD/debugging evidence logs
   - `03_RETRO_AND_LEARNING/` — Session retrospectives & upstream update Chinese learning notes
   - `04_HANDOFFS/` — Portable cross-session continuation handoffs
   - `05_UPSTREAM_SYNC_REPORTS/` — Upstream `mattpocock/skills` drift & compatibility audit reports
3. **Write Preflight & Mandatory Readback**:
   - Locate `AiDev-Vault` dynamically via `gdrive readonly search` (never hardcode private Drive folder IDs inside GitHub files).
   - Never run destructive commands (`trash`, `empty-trash`) or widen sharing (`anyone` / `domain`) unless explicitly requested.
   - Verify owner-only ACL via `gdrive readonly permissions <folder_id>` before uploading.
   - Use versioned filenames (`YYYYMMDD_<project-or-topic>_<slug>.md` or `.json`).
   - After every upload, read back metadata/content (`gdrive readonly info` + `gdrive readonly download`) and compare SHA-256 checksums before marking the artifact `persisted`.
