---
name: aidev-code-review
description: Run Antigravity-native two-axis parallel code review (Standards + Spec) against a fixed Git point or uncommitted diff using isolated subagents, preserving upstream code-review semantics and overlays/code-review/HARDENING.md.
---

# AiDev Two-Axis Parallel Code Review (Antigravity Native)

Upgrades Matt Pocock's `code-review` from sequential fallback to **true parallel Antigravity subagents** (`invoke_subagent`) with isolated context windows.

## Prerequisites
1. Fetch pinned upstream `skills/engineering/code-review/SKILL.md` from `mattpocock/skills` (commit from `registries/upstream-lock.json`) and `overlays/code-review/HARDENING.md` from `anstongao/aidev-next`.
2. Pin and validate the diff target BEFORE spawning subagents:
   - Fixed point (`main`, tag, commit SHA, `HEAD~N`): verify `git rev-parse <fixed-point>` succeeds and `git diff <fixed-point>...HEAD` is non-empty; also capture `git log <fixed-point>..HEAD --oneline`.
   - Uncommitted working-tree review (when explicitly requested): capture `git status --short` and `git diff HEAD`.
   - Fail fast here if the ref is invalid or diff is empty.
3. Locate the originating Spec (issue ref in commits -> user-supplied path -> `docs/` / `specs/` / `.scratch/`). If none exists, record "no spec available" and skip the Spec subagent.
4. Discover repo standards files (`CODING_STANDARDS.md`, `CONTRIBUTING.md`, `GEMINI.md`, `AGENTS.md`, linter configs).

## Parallel Execution (`invoke_subagent`)
Launch **both read-only subagents in the same turn** (`TypeName: "research"`, fresh context windows):
1. **Standards Reviewer** (`Role: "Standards Code Reviewer"`):
   - Pass exact diff command, commit list, discovered standards files, and the **full Fowler smell baseline** from upstream `code-review/SKILL.md`.
   - Instruct it to report per file/hunk: (a) documented standard violations (citing file + rule), and (b) baseline smells labeled explicitly as judgement calls (repo standard overrides baseline; skip what tooling enforces).
2. **Spec Reviewer** (`Role: "Spec Conformance Reviewer"`, omitted if no spec):
   - Pass exact diff command, commit list, and exact spec path/content.
   - Instruct it to report: (a) missing/partial requirements, (b) unrequested scope creep, (c) wrong implementations — quoting exact spec lines.

Stop calling tools and wait for both subagents to report back.

## Aggregation & Feedback Gate
1. Present both reports separately under `## Standards` and `## Spec` (do **not** merge or rerank across axes).
2. End with a one-line per-axis summary (finding count + worst issue within each axis).
3. **Cross-Skill Feedback**: Explicitly state whether each actionable finding routes back to **implementation** or **spec revision**. After fixes are applied, re-run verification and a fresh review pass before claiming clean.
4. Optionally archive the structured report (using `templates/code-review-report.md`) to `Google Drive/AiDev-Vault/02_REVIEW_AND_TEST_EVIDENCE/` via `aidev-vault-sync`.
