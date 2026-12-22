---
name: aidev-router
description: Route any software engineering situation to the smallest sufficient Matt Pocock / AiDev-Next Skill flow (Chinese-adapted ask-matt), check UMF-Next T1-T5 fit, and verify repo preflight before starting.
---

# AiDev Router (Antigravity Edition of `ask-matt`)

Use this skill when the user starts a session, asks what to do next, or describes a software engineering situation without naming a specific Skill.

## Step 1: Check Scope (UMF-Next T1–T5 Guard)
- If the request is **not** software engineering (e.g., pure Meta Prompt, RAG design, standalone `SKILL.md` drafting, or general learning outside a coding task), recommend switching to or composing with **`anstongao/umf-next`** (`umf-router`) or **`anstongao/pacs-next`** rather than forcing heavy engineering ceremony.
- For genuine software engineering work (T5), continue below.

## Step 2: Classify the Situation (Do Not Dump the Catalog)
Identify the user's current stage and propose **2–3 plausible moves**, recommending **1** with a concise explanation of *why* it fits:
- **Idea / Feature is fuzzy**:
  - In a repo -> `grill-with-docs` (uses interactive `ask_question` + updates `GLOSSARY.md` & ADRs)
  - No repo yet -> `grill-me`
  - Unsettled UI/state question needing runnable proof -> `prototype` (verified with Antigravity `browser` subagent if visual)
- **Too large for one session**:
  - Destination clear, route foggy -> `wayfinder` -> `to-spec`
  - Scope clear -> `to-spec` -> `to-tickets`
- **Ready to build**:
  - Single ticket / modest slice -> `implement` (drives `tdd` + `aidev-code-review`)
  - Whole spec task graph -> `aidev-implement-spec` (parallel frontier subagents + integration `aidev-code-review`)
- **Bug / Flake / Performance regression**: `diagnosing-bugs` (red-capable feedback loop first)
- **Review branch / uncommitted diff / PR**: `aidev-code-review` (parallel Standards + Spec subagents)
- **Architecture / Codebase health**: `improve-codebase-architecture` + `codebase-design`
- **Inbound bugs / external PRs**: `triage` (never re-triage `to-tickets` output)
- **Need primary-source technical facts**: `research`
- **Learn / Confused / Handoff / Retro**: `teach` / `wait-what` / `handoff` / `retro`
- **Check or adopt upstream `mattpocock/skills` updates**: `aidev-upstream-sync`

## Step 3: Resolve Upstream Identity & Hardening Overlay
Before executing any upstream Skill:
1. Read `registries/skill-catalog.json` and `registries/upstream-lock.json`.
2. Verify `invocation` (`user` vs `model`) and `experimental` (`false` for production).
3. Fetch the exact upstream `SKILL.md` from `mattpocock/skills` at the pinned commit via `github-anstongao` MCP.
4. If `overlay` is present, read `overlays/<skill>/HARDENING.md` and apply it.
5. Apply `.agents/rules/03-preflight-and-evidence.md` for tracker-dependent or code-mutating workflows.
