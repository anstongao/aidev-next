# Hardening Overlay: `to-tickets`

- **Upstream**: `skills/engineering/to-tickets/SKILL.md` (`user`-invoked — preserved)

## Preconditions & Graph Integrity Guardrails
1. **Hard Setup Gate**: Verify `docs/agents/issue-tracker.md` exists before publishing. For local Markdown trackers, enforce upstream conventions (one feature folder, one spec file, one file per ticket, explicit status and blocking edges). For GitHub trackers, use `github-anstongao` MCP (`issue_write` / `sub_issue_write`) and verify created issue IDs.
2. **Tracer-Bullet & Dependency Validation**:
   Before finalizing tickets, deterministically check:
   - **Acyclic graph**: no circular `blockedBy` / `blocks` loops.
   - **Hidden dependencies**: shared schema/interface/migration prerequisites are explicitly modeled as blocking edges (distinguish wide expand–contract refactors from thin vertical slices).
   - **No overlap / redundancy**: two tickets must not silently edit the same behavior or duplicate an already-solved requirement.
   - **Testability**: every ticket states a concrete verification seam / acceptance criterion.
3. **Never Re-Triage Planning Tickets**: Tickets emitted by `to-tickets` are already agent-ready planning outputs; never route them back through `triage`.
4. **Recoverable Plan**: If later `tdd`, `prototype`, or `code-review` proves a ticket redundant or exposes a missing dependency, update the ticket set immediately instead of forcing stale tickets through.
