---
trigger: model_decision
description: Run lightweight repository preflight checks before tracker-dependent or code-mutating workflows, enforce evidence states, manage prototype throwaway lifecycles, and propagate cross-skill feedback.
---

# Repository Preflight, Lifecycle & Evidence Discipline

## 1. Repository Preflight Gate
Before tracker-dependent or repo-mutating engineering work, inspect the target repo and classify:
- **Access**: workspace read/write, shell/tests, git read/write, browser subagent, tracker (`none` / `local .scratch/` / `github-anstongao MCP` / `other`).
- **Domain Docs** (soft condition): read `GLOSSARY.md` / `GLOSSARY-MAP.md` and `docs/adr/` if present.
- **Setup State** (hard gate for `to-spec`, `to-tickets`, `triage`, `wayfinder`; conditional gate for `implement`, `implement-spec`, `code-review`):
  - Verify `docs/agents/issue-tracker.md` (and `docs/agents/triage-labels.md` if triaging) actually exists and is readable.
  - Never infer setup merely because `.scratch/` exists.
  - If setup is missing, report `blocked by missing prerequisite` and recommend running `setup-matt-pocock-skills` (do not silently execute that user-invoked workflow).
  - For GitHub trackers, check remote labels via `github-anstongao` MCP before claiming they exist.
- **Execution Baseline**: discover the repo's real test/typecheck/lint commands before inventing new ones.
- End preflight with an explicit status: `ready`, `ready with degradation`, or `blocked by missing prerequisite`.

## 2. Evidence State Ledger
Never inflate a weaker state into a stronger claim:
`designed` -> `drafted` -> `persisted` -> `inspected` -> `executed` -> `tested` -> `committed` -> `published`.
- Record exact command, target ref, observed output, and scope (targeted vs full suite) for execution claims.
- "Test written" != "test passed"; "PR body drafted" != "PR published"; "ticket Markdown drafted" != "tracker issue created".

## 3. Prototype Lifecycle & Cross-Skill Feedback
- **Prototype**: throwaway evidence only. Keep it in an isolated temp path or `prototype/<name>` branch off `main`; promote validated **decisions** into Spec/ADR rather than letting prototype shells leak into production code.
- **Cross-Skill Feedback**: if TDD proves a ticket redundant, `code-review` finds the spec flawed, `prototype` disproves an interface, or `diagnosing-bugs` reveals a missing acceptance case, update the authoritative earlier artifact and downstream dependants instead of pushing stale plans through.
- **Negative Results Are First-Class**: "No refactor recommended", "ticket redundant", and "blocked by missing setup" are valid engineering outcomes.
