---
name: aidev-vault-sync
description: Read from and persist durable AiDev-Next runtime artifacts into Google Drive/AiDev-Vault/ with owner-only ACL verification, versioned naming, and mandatory SHA-256 readback checks.
---

# AiDev-Vault Sync (Google Drive Persistence)

Manages all reads and writes to `Google Drive/AiDev-Vault/` using Antigravity's native `gdrive` CLI.

## Folder Map (`Google Drive/AiDev-Vault/`)
| Subfolder | Purpose | Template |
|---|---|---|
| `00_LEGACY_ARCHIVE/` | Read-only historical backups (do not write routine outputs) | — |
| `01_SPECS_AND_ADRS/` | Cross-project specs, Wayfinder maps, ADRs, research notes | `templates/spec.md`, `templates/adr.md` |
| `02_REVIEW_AND_TEST_EVIDENCE/` | Two-axis `code-review` reports, TDD & debugging evidence | `templates/code-review-report.md` |
| `03_RETRO_AND_LEARNING/` | `retro` reports & Chinese upstream learning notes | `templates/retro-report.md`, `templates/upstream-learning-note.md` |
| `04_HANDOFFS/` | Portable cross-session continuation handoffs | `templates/handoff.md` |
| `05_UPSTREAM_SYNC_REPORTS/` | Upstream `mattpocock/skills` drift & compatibility audits | `templates/upstream-learning-note.md` |

## Write Protocol (Mandatory Every Time)
1. **Resolve Dynamically**: Locate `AiDev-Vault` and the target subfolder via `gdrive readonly search` / `gdrive readonly ls` (never hardcode private folder IDs in GitHub repos).
2. **Verify Owner-Only ACL**: Run `gdrive readonly permissions <folder_id> --json`. Confirm only the owner has access; never widen sharing (`anyone` / `domain`) unless explicitly requested.
3. **Prepare Versioned Local File**: Write the artifact locally using `YYYYMMDD_<project-or-topic>_<slug>.md` (or `.json`) and compute its local SHA-256 (`python3 scripts/aidev_tool.py hash <file>`).
4. **Upload**: Run `gdrive mutate upload <local_file> --parent <subfolder_id>` (or `gdrive mutate update` only when explicitly updating a tracked mutable file). Never run `trash` / `empty-trash` unless explicitly instructed.
5. **Mandatory Readback & SHA-256 Check**:
   - Capture the returned Drive file ID.
   - Download the uploaded file back to a temporary path via `gdrive readonly download <file_id> --out <tmp_verify>`.
   - Compare local SHA-256 against readback SHA-256.
   - Only if bytes match identically may you report the artifact as **`persisted`** (include file name, Drive folder path, file ID, and SHA-256).
6. **Rate-Limit Handling**: If Google Drive API returns transient `403 rateLimitExceeded`, wait briefly and retry the single call; never fabricate a success state.
