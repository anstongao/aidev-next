# Hardening Overlay: `to-spec`

- **Upstream**: `skills/engineering/to-spec/SKILL.md` (`user`-invoked — preserved)

## Preconditions & Consistency Guardrails
1. **Hard Setup Gate**: Run `.agents/rules/03-preflight-and-evidence.md` first. Confirm `docs/agents/issue-tracker.md` exists and is readable. Never infer tracker setup from `.scratch/` alone. If missing, stop with `blocked by missing prerequisite` and recommend `setup-matt-pocock-skills`.
2. **Synthesize, Don't Hallucinate**: `to-spec` synthesizes what was already decided in the conversation, `GLOSSARY.md`, ADRs, and validated prototypes/research. Surface unresolved contradictions explicitly rather than inventing silent assumptions.
3. **Consistency Check Against Validated Interfaces & Decisions**:
   - Cross-check terminology against `GLOSSARY.md`.
   - Cross-check affected module seams and interfaces against actual inspected repo files (not guessed paths).
   - Ensure decisions from any `wayfinder` map or `prototype` are faithfully reflected.
4. **Honest Publication State**:
   - Drafting a spec in chat is `drafted`.
   - Writing `.scratch/<feature>/spec.md` or `docs/SPEC.md` is `persisted`.
   - Creating a real GitHub Issue via `github-anstongao` MCP (`issue_write`) and reading back its issue number/URL is `published`.
   - Never describe a drafted Markdown spec as published to the tracker.
