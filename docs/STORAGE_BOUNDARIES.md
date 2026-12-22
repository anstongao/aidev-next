# Storage Boundaries: GitHub vs. Google Drive

To avoid split-brain documentation, mirror bloat, and secret leakage, **AiDev-Next** enforces a strict boundary between GitHub and Google Drive.

## 1. GitHub (`anstongao/aidev-next`, Private) — System & Adapter Single Source of Truth
Stores version-controlled rules, orchestrator skills, pinned indexes, overlays, templates, and deterministic tools:
- `GEMINI.md`, `BOOT_PROMPT.md`, `README.md`, `boot/aidev-boot/SKILL.md`
- `docs/` (`SPEC.md`, `STORAGE_BOUNDARIES.md`, `UPSTREAM_PROVENANCE.md`)
- `registries/` (`upstream-lock.json`, `skill-catalog.json`)
- `.agents/rules/`, `.agents/skills/`, `.agents/plugins/aidev-next/plugin.json`
- `overlays/` (8 downstream `HARDENING.md` companion files)
- `templates/` and `scripts/` (`aidev_tool.py`, `install_boot.py`, `hooks/`, `tests/`)

**Must NEVER enter GitHub**:
- API keys, OAuth tokens, `rclone.conf`, passwords, private keys
- Private Google Drive file/folder IDs or personal account records
- Private business source code (e.g. target client/product repos)
- Full copied mirrors of `mattpocock/skills` (fetched live at the pinned commit via MCP)

## 2. Target Software Repositories — Live Project Code & Project Docs
When working on an actual software project, project-specific code, tests, `GLOSSARY.md`, `docs/adr/`, `docs/SPEC.md`, and local `.scratch/<feature>/` live inside **that target repository**, not inside `aidev-next`.

## 3. Google Drive (`AiDev-Vault/`, Owner-Only) — Durable Runtime Outputs & Archives
Stores durable cross-session engineering artifacts, review evidence, learning records, and upstream evolution audits:

```text
Google Drive/AiDev-Vault/
├── 00_LEGACY_ARCHIVE/            # Read-only historical backups (e.g. V2.2-AUTO zip)
├── 01_SPECS_AND_ADRS/            # Cross-project specs, Wayfinder decision maps, research notes
├── 02_REVIEW_AND_TEST_EVIDENCE/  # Two-axis code-review reports, TDD/debugging evidence logs
├── 03_RETRO_AND_LEARNING/        # Session retrospectives & Chinese upstream learning notes
├── 04_HANDOFFS/                  # Portable cross-session continuation handoffs
└── 05_UPSTREAM_SYNC_REPORTS/     # Upstream mattpocock/skills drift & compatibility audit reports
```

## 4. Persistence & Verification Rules
1. **Owner-Only ACL**: Verify `AiDev-Vault/` and target subfolder permissions are owner-only before writing; never broaden sharing (`anyone` / `domain`) unless explicitly requested.
2. **Versioned Filenames**: Use `YYYYMMDD_<project-or-topic>_<slug>.md` (or `.json`) rather than silently overwriting historical records.
3. **Mandatory Readback & SHA-256**: Every Drive upload/copy must be followed by an actual readback (`gdrive readonly info` / `download` + SHA-256 comparison). Only then may an artifact be labeled `persisted`.
4. **Relationship with Peer Vaults**:
   - `Google Drive/UMF-Archive/` <- `anstongao/umf-next` meta-framework briefs & milestone snapshots
   - `Google Drive/PACS-Vault/` <- `anstongao/pacs-next` source capsules, learning records & personal capability outputs
   - `Google Drive/AiDev-Vault/` <- `anstongao/aidev-next` software engineering specs, reviews, retros, handoffs & upstream sync audits
