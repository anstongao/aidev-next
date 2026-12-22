# AiDev-Next (Antigravity Edition)

**AiDev-Next** refactors `AiDevSystem-MattPocock` (V2.2-RC2, originally engineered for ChatGPT Projects + Codex + rclone) into a lean, native **Antigravity + Gemini + GitHub MCP + Google Drive** software engineering execution system.

## Position in Your Personal AI Operating System
| System | GitHub Repo (Private) | Local Boot | Google Drive Vault | Core Responsibility |
|---|---|---|---|---|
| **UMF-Next v2.0** | `anstongao/umf-next` | `/umf-boot` | `UMF-Archive/` | Meta-commander: diagnoses complexity (`T1`–`T5`) and picks optimal frameworks |
| **PACS-Next** | `anstongao/pacs-next` | `/pacs-boot` | `PACS-Vault/` | Personal capability OS: source intelligence, knowledge reconstruction & evidence-based learning |
| **AiDev-Next** | `anstongao/aidev-next` | `/aidev-boot` | `AiDev-Vault/` | **Software engineering execution engine**: pinned Matt Pocock methods + Antigravity native orchestration |

## Key Upgrades Over V2.2-RC2 (ChatGPT/Codex)
1. **Zero Upstream Mirror Bloat & Zero rclone Secrets**: `anstongao/aidev-next` stores only the adapter layer, pinned lockfile (`registries/upstream-lock.json`), authoritative 39-skill catalog (`registries/skill-catalog.json`), 8 hardening overlays, and Antigravity-native orchestrators. Upstream `SKILL.md` files are fetched on demand at the exact pinned commit from `mattpocock/skills` via `github-anstongao` MCP.
2. **True Parallel Subagents (Degraded -> Native)**:
   - `aidev-code-review` runs **Standards** and **Spec** reviews in genuine parallel Antigravity subagents (`invoke_subagent`) with isolated context windows.
   - `aidev-implement-spec` executes ready-frontier tickets concurrently across isolated subagents or `run_workflow`.
3. **Antigravity Native Interaction & Verification**:
   - Interactive grilling (`ask_question`), visual prototype & UI bug verification (`browser` subagent), and architecture visualization (`generative_ui`).
4. **Deterministic Guardrails & Hooks**:
   - `scripts/hooks/pre_tool_git_guard.py` upgrades `git-guardrails-claude-code` to block destructive git commands and accidental secret writes in Antigravity.
   - `scripts/aidev_tool.py` provides zero-dependency deterministic validation, skill resolution, repo preflight checks, and upstream diff auditing.

## Quick Start
1. **Option A (Local Slash Command — same UX as `/pacs-boot` & `/umf-boot`)**:
   ```bash
   python3 scripts/install_boot.py
   ```
   Then run `/aidev-boot` in any Antigravity chat.
2. **Option B (Remote Boot Prompt)**:
   Copy the prompt from `BOOT_PROMPT.md` into Antigravity.

## Repository Map
```text
aidev-next/
├── GEMINI.md                          # Thin root operating contract
├── BOOT_PROMPT.md                     # Copy-paste remote boot prompt
├── README.md                          # Overview & usage guide
├── boot/aidev-boot/SKILL.md           # Local /aidev-boot slash-command definition
├── docs/
│   ├── SPEC.md                        # 1-page architecture spec & compatibility matrix
│   ├── STORAGE_BOUNDARIES.md          # GitHub vs Google Drive AiDev-Vault boundary
│   └── UPSTREAM_PROVENANCE.md         # Pinned mattpocock/skills baseline & diff audit
├── registries/
│   ├── upstream-lock.json             # Lightweight pinned commit SHA & manifest digest anchors
│   ├── upstream-files.json            # Full 240-file SHA-256 map (loaded only during upstream diff)
│   └── skill-catalog.json             # Authoritative 39-skill catalog (invocation/experimental/overlay)
├── .agents/
│   ├── rules/                         # Progressive context rules (constitution, routing, preflight, vault)
│   ├── skills/                        # Antigravity-native orchestrators (router, code-review, implement-spec, upstream-sync, vault-sync)
│   └── plugins/aidev-next/plugin.json # Antigravity plugin & hooks manifest
├── overlays/                          # 8 downstream Hardening Overlays (never mutating upstream)
├── templates/                         # Spec, ADR, Code Review, Retro, Handoff, Upstream Learning templates
└── scripts/
    ├── aidev_tool.py                  # Deterministic stdlib CLI (validate-repo, resolve, preflight, diff-upstream, hash)
    ├── install_boot.py                # Installs /aidev-boot into ~/.gemini/config/skills/
    ├── hooks/                         # Antigravity PreToolUse git/secret guard & PostToolUse syntax check
    └── tests/test_aidev_tool.py       # Automated unit tests
```

## Deterministic Verification
```bash
python3 scripts/aidev_tool.py validate-repo .
python3 scripts/aidev_tool.py resolve registries/skill-catalog.json code-review
python3 scripts/aidev_tool.py preflight .
python3 -m unittest discover -s scripts/tests -v
```
