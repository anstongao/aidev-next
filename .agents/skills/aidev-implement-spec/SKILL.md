---
name: aidev-implement-spec
description: Orchestrate multi-ticket specification implementation in Antigravity across ready task-graph frontiers using isolated subagents or run_workflow, TDD discipline, and final two-axis code review.
---

# AiDev Implement-Spec Orchestrator (Antigravity Native)

Upgrades Matt Pocock's `implement-spec` (user-invoked) to Antigravity's native subagent & workflow capabilities while enforcing repo preflight, TDD, and honest evidence states.

## Gate 1: Explicit Invocation & Preflight
1. Confirm the user explicitly asked to implement a spec / ticket set (`implement-spec` is `user`-invoked).
2. Fetch pinned upstream `skills/engineering/implement-spec/SKILL.md` (plus `implement/SKILL.md` and `tdd/SKILL.md`) from `mattpocock/skills` via `github-anstongao` MCP.
3. Run `.agents/rules/03-preflight-and-evidence.md`:
   - Confirm writable workspace, git status, real test/typecheck/lint commands, and tracker source (local `.scratch/<feature>/issues/` or GitHub Issues via `github-anstongao` MCP).
   - If setup/tickets are missing or ambiguous, stop and report `blocked by missing prerequisite`.

## Gate 2: Task Graph & Integration Branch
1. Read the spec and every ticket's blocking edges (`blockedBy` / `blocks`); validate the graph is acyclic and has no hidden overlap.
2. Create or confirm the dedicated integration branch (never run destructive git commands; preserve existing user work).
3. Partition tickets into **ready frontiers** (tickets with all blockers satisfied and disjoint write scopes).

## Gate 3: Frontier Execution
- **Single ready ticket or overlapping files**: execute directly in sequence using `tdd` (red -> green -> refactor) and commit each verified ticket cleanly.
- **Multiple independent ready tickets (non-overlapping files)**:
  - Spawn fresh isolated subagents (`invoke_subagent` with `TypeName: "self"`, `Workspace: "branch"` or `"share"`, or orchestrate via `run_workflow` for large graphs) — one fresh implementer per ticket so contexts stay inside the smart zone.
  - Each implementer must drive `tdd` at agreed seams, run targeted tests + typechecks, and return exact commands + observed results.
  - Integrate each verified ticket onto the integration branch in dependency order; resolve conflicts deliberately and re-run the full test suite.
- If a ticket hits a gnarly failure, delegate focused diagnosis (`diagnosing-bugs`) instead of guessing.
- If implementation evidence contradicts the spec or renders a later ticket redundant, pause and revise the authoritative spec/ticket graph.

## Gate 4: Verification, Two-Axis Review & Archival
1. Run the **full test suite, typecheck, and lint** on the integration branch and record exact observed outputs.
2. Run `.agents/skills/aidev-code-review/SKILL.md` over `<base>...HEAD` (parallel Standards + Spec subagents). Fix findings, commit fixes on top, and re-verify.
3. Draft the PR body using upstream `pr/SKILL.md` (only claim published if actually published via `github-anstongao` MCP).
4. Optionally archive test + review evidence to `Google Drive/AiDev-Vault/02_REVIEW_AND_TEST_EVIDENCE/` via `aidev-vault-sync`.
