# Hardening Overlay: `ask-matt`

- **Upstream**: `skills/engineering/ask-matt/SKILL.md` (`user`-invoked — preserved)
- **Antigravity Companion**: `.agents/skills/aidev-router/SKILL.md`

## Preconditions & Guardrails
1. **Routing != Retrieval**: Choosing a Skill name via `ask-matt` does not load its procedure. Always resolve the recommended Skill through `registries/skill-catalog.json` + exact pinned MCP fetch before executing it or recommending that any step be skipped.
2. **UMF-Next Escalation Guard**: If the user's task is better handled as a T1–T4 artifact (Prompt, RAG plan, standalone `SKILL.md`, Agent architecture) instead of T5 software engineering, state that explicitly and recommend `anstongao/umf-next` (`umf-router`).
3. **Setup-Aware Routing**: Before recommending tracker-dependent flows (`to-spec`, `to-tickets`, `triage`, `wayfinder`), check whether the workspace already has `docs/agents/issue-tracker.md`; if missing, surface `setup-matt-pocock-skills` as a clear prerequisite instead of assuming setup exists.
4. **No Catalog Dump**: Recommend **1 primary next move** (with 1–2 plausible alternatives if branching is genuine) and explain *why* in concise Chinese.
5. **Experimental Quarantine**: Never recommend `skills/in-progress/*` (`experimental: true`) for routine production work without flagging its experimental status and asking explicit approval.
