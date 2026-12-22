# Hardening Overlay: `setup-matt-pocock-skills`

- **Upstream**: `skills/engineering/setup-matt-pocock-skills/SKILL.md` (`user`-invoked — preserved)

## Antigravity Runtime Adaptations
1. **Zero Local Account Pollution**:
   - Upstream templates reference `gh` CLI (`gh repo view`, `gh label create`). In Antigravity, **never** modify local `gh auth`, `~/.gitconfig`, macOS Keychain, or `~/.ssh`.
   - When configuring a GitHub tracker for repositories under the user's connected GitHub account, record **`github-anstongao` MCP** (or the workspace's already-authorized read-only/MCP remote) in `docs/agents/issue-tracker.md` instead of running `gh auth login`.
   - For local solo repos without a remote, prefer the upstream **local Markdown** tracker (`.scratch/<feature>/`).
2. **Real Exploration & Interactive Confirmation**:
   - Inspect actual files (`GEMINI.md`, `AGENTS.md`, `CLAUDE.md`, `GLOSSARY.md`, `docs/adr/`, `docs/agents/`) before proposing edits. Prefer editing `GEMINI.md` or `AGENTS.md` if present (never create competing duplicates).
   - Use Antigravity's `ask_question` when confirming tracker type or layout choices.
3. **Completion & Label Verification Gate**:
   - Setup is `persisted` only after `docs/agents/issue-tracker.md`, `docs/agents/domain.md` (and `docs/agents/triage-labels.md` when `triage` is enabled) are actually written and read back.
   - Writing label names into `docs/agents/triage-labels.md` is **not** proof those labels exist on GitHub. Verify remote labels via `github-anstongao` MCP (`get_label`) or explicitly mark remote label creation `NOT EXECUTED`.
