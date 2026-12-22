# AiDev-Next — 1-Page Architecture Specification

## 1. Goal
Transform `AiDevSystem-MattPocock` (V2.2-RC2, originally designed around ChatGPT Project retrieval limits, Codex handoffs, and rclone Drive archives) into an **Antigravity-native software engineering execution harness** (`anstongao/aidev-next`) that:
- Keeps **system definitions, routing, overlays, and deterministic guardrails** in private GitHub (`anstongao/aidev-next`).
- Loads **authoritative upstream engineering methods** (`mattpocock/skills`) dynamically at a **commit-pinned ref** via `github-anstongao` MCP without duplicating the upstream repository.
- Stores **durable runtime outputs and evidence** in `Google Drive/AiDev-Vault/` (owner-only, SHA-256 readback verified).
- Launches cleanly via `/aidev-boot` (matching `/pacs-boot` and `/umf-boot`) with zero local Git/SSH/Keychain pollution.

## 2. Non-Goals
- Never fork or silently rewrite Matt Pocock's upstream method semantics.
- Never mirror the full `mattpocock/skills` repository or `FULL_MIRROR` wrapper files into GitHub or Google Drive.
- Never require `rclone.conf` Base64 GitHub Actions secrets or ChatGPT's `ACTIVE_RELEASE.json` dual-project ceremony.
- Never store real credentials, private business source code, or private Drive folder IDs inside `anstongao/aidev-next`.

## 3. Minimal Architecture
```text
User Request (/aidev-boot)
  │
  ▼
anstongao/aidev-next (GitHub MCP, private)
  ├── GEMINI.md + .agents/rules/ (Constitution, Routing, Preflight, Vault)
  ├── registries/upstream-lock.json + registries/skill-catalog.json (Pinned SHA & 39 Skills)
  ├── .agents/skills/ (Antigravity-native orchestrators: router, code-review, implement-spec, upstream-sync, vault-sync)
  ├── overlays/ (8 downstream Hardening Overlays)
  └── scripts/ (aidev_tool.py + Antigravity PreToolUse/PostToolUse hooks)
  │
  ├── On-demand exact fetch (ref=<pinned_commit>) ──▶ mattpocock/skills (GitHub public, read-only)
  ├── Live engineering workspace ───────────────────▶ Target Repo (files, shell, tests, browser, subagents)
  └── Durable outputs (gdrive CLI + SHA-256) ───────▶ Google Drive/AiDev-Vault/ (owner-only)
```

## 4. Antigravity Compatibility Matrix (Upgraded from V2.1/V2.2)
| Upstream Capability | Legacy ChatGPT Status | Antigravity Status | Key Mechanism / Upgrade |
|---|---|---|---|
| `ask-matt` routing | Native | **Native** | `aidev-router` + exact `skill-catalog.json` lookup |
| `grill-me` / `grill-with-docs` | Native / Compatible | **Native** | Interactive `ask_question` + direct `GLOSSARY.md`/ADR writes |
| `domain-modeling` | Compatible | **Native** | Direct repo inspection & `GLOSSARY.md` / `docs/adr/` persistence |
| `setup-matt-pocock-skills` | Compatible | **Native** | Preflight-verified; adapts GitHub tracker to `github-anstongao` MCP when avoiding `gh auth` |
| `to-spec` / `to-tickets` / `wayfinder` | Compatible | **Native** | Hard setup gate (`overlays/*/HARDENING.md`); GitHub MCP or local `.scratch/` |
| `prototype` | Compatible | **Native** | Isolated temp/branch + Antigravity `browser` subagent visual verification |
| `research` | Native | **Native** | Background `research` subagent + `search_web` + fact/inference/decision ledger |
| `tdd` / `diagnosing-bugs` / `implement` | Degraded -> Native | **Native** | Real shell execution, red-green loops, observed command evidence |
| `implement-spec` | **Degraded** | **Native** | `aidev-implement-spec` with parallel subagents / `run_workflow` across ready frontier |
| `code-review` | Compatible | **Native** | `aidev-code-review` spawns real parallel **Standards** + **Spec** subagents |
| `improve-codebase-architecture` | Compatible | **Native** | Full codebase scan + interactive visual report (`generative_ui` or HTML) |
| `triage` / `pr` / `retro` / `wizard` | Compatible | **Native** | GitHub MCP issues/PRs; deterministic hook/guardrail upgrades in `retro` |
| `git-guardrails-claude-code` | Unsupported (Claude-only) | **Upgraded Native** | `scripts/hooks/pre_tool_git_guard.py` for Antigravity `PreToolUse` |
| `teach` / `wait-what` / `handoff` / `to-questionnaire` | Native | **Native** | Stateful workspace + `AiDev-Vault/04_HANDOFFS/` persistence |

## 5. Done Criteria
1. `python3 scripts/aidev_tool.py validate-repo .` passes with 0 errors.
2. `python3 -m unittest discover -s scripts/tests -v` passes 100%.
3. `anstongao/aidev-next` (private) is pushed via `github-anstongao` MCP and read back cleanly.
4. `Google Drive/AiDev-Vault/` subfolders exist with owner-only ACL, legacy zip is archived in `00_LEGACY_ARCHIVE/`, and initial upstream sync report is uploaded and verified via readback + SHA-256.
