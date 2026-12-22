# Upstream Provenance & Baseline Audit

## Pinned Upstream Source
- **Repository**: `https://github.com/mattpocock/skills`
- **License**: MIT
- **Pinned Commit SHA**: `6634aff3416b6cd9cc6ac825ab68349096ff35eb` (2026-12-19, `main`)
- **Package Version**: `1.3.2`
- **Observed Inventory at Pinned Commit**: 240 tracked files, **39 Skills**:
  - `engineering`: 20 (11 `user`-invoked, 9 `model`-invoked)
  - `productivity`: 7 (5 `user`-invoked, 2 `model`-invoked)
  - `misc`: 3 (0 `user`-invoked, 3 `model`-invoked)
  - `in-progress` (`experimental: true`): 9 (8 `user`-invoked, 1 `model`-invoked)

## Delta Observed: Legacy V2.2-RC2 Snapshot (`fe3b143`) -> Antigravity Baseline (`6634aff`)
Comparison computed deterministically against `UPSTREAM-MANIFEST-fe3b143d813e0d9f0b22531e4e4c5f239745d643.json` (205 files, 40 skills):
- **Added (41 files)**: notably `skills/in-progress/ea/SKILL.md` (renamed from `chief-of-staff`) + changesets and `.out-of-scope/` notes.
- **Removed (6 files)**: `CLAUDE.md` (consolidated into `AGENTS.md`), `skills/in-progress/chief-of-staff/*`, `skills/misc/setup-pre-commit/*`, `skills/productivity/teach/GLOSSARY-FORMAT.md`.
- **Modified (39 files)**: key semantic improvements integrated into the pinned baseline:
  - `code-review`: removed 400-word sub-agent report cap; supports reviewing uncommitted changes.
  - `implement`: fetches originating spec and reviews all commits made in the session.
  - `implement-spec`: delegates debugging, shapes PR body, and preserves review reports.
  - `tdd`: added explicit mock-drift prevention guidance.
  - `wayfinder`: requires `Not yet specified` to be empty before completion; research tickets always block grilling tickets; supports prototype tickets.
  - `prototype`: reads existing branch files before proposing throwaway prototypes.
  - `handoff`: uses dated handoff filenames.
  - `wizard`: re-prompts on undecodable `.env` values instead of wiping them.
  - `setup-matt-pocock-skills`: bounded-context support, GitLab MR template update (`glab mr note create`), removed symlink setup line.

## Immutability & Upgrade Contract
1. `mattpocock/skills` is treated as **read-only upstream authority**. At runtime, Antigravity fetches the exact `SKILL.md` at `registries/upstream-lock.json` commit via `github-anstongao` MCP.
2. All 8 Antigravity hardening overlays live strictly downstream in `overlays/<skill>/HARDENING.md`.
3. Upgrading to a newer upstream commit requires running `.agents/skills/aidev-upstream-sync/SKILL.md` (`python3 scripts/aidev_tool.py diff-upstream`), reviewing semantic/invocation changes, updating `registries/upstream-lock.json` + `registries/skill-catalog.json`, and committing after user approval.
