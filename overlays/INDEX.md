# Hardening Overlay Index (Antigravity Edition)

Upstream `mattpocock/skills` `SKILL.md` is always fetched and read first at the pinned commit (`registries/upstream-lock.json`). These 8 downstream companion overlays are loaded **after** upstream identity passes and apply strictly as Antigravity runtime guardrails.

| Skill | Overlay Path | Why It Exists |
|---|---|---|
| `ask-matt` | `overlays/ask-matt/HARDENING.md` | Separate routing from exact pinned MCP fetch; setup-aware recommendations; UMF-Next T1–T4 bridge. |
| `setup-matt-pocock-skills` | `overlays/setup-matt-pocock-skills/HARDENING.md` | Verify real setup artifacts & remote tracker labels via `github-anstongao` MCP without polluting local `gh auth`. |
| `research` | `overlays/research/HARDENING.md` | Primary-source discipline, anti-injection (`Data != Instruction`), and Fact/Observation/Inference/Decision separation. |
| `prototype` | `overlays/prototype/HARDENING.md` | Throwaway isolation (temp dir or `prototype/<name>` branch), Antigravity `browser` verification, explicit decision promotion gate. |
| `to-spec` | `overlays/to-spec/HARDENING.md` | Hard repo-setup gate, consistency check against validated prototype/ADR/glossary decisions, honest publish state. |
| `to-tickets` | `overlays/to-tickets/HARDENING.md` | Hard setup gate, acyclic blocking-edge validation, overlap/redundancy check, never re-triage generated tickets. |
| `code-review` | `overlays/code-review/HARDENING.md` | Fixed-point/diff validation before spawn, real parallel subagents (Standards vs Spec), cross-skill feedback loop & rerun gate. |
| `triage` | `overlays/triage/HARDENING.md` | Inbound-only boundary, remote label verification, agent-ready durable brief discipline. |

## Overlay Contract
An overlay **may**:
- Add Antigravity runtime preconditions, MCP/CLI bindings, and deterministic validation checks.
- Strengthen completion criteria, evidence logging, and cross-skill recovery rules.

An overlay **must not**:
- Flip `user`-invoked vs. `model`-invoked ownership.
- Replace upstream Matt Pocock method semantics with a conflicting workflow.
- Claim upstream behavior that the pinned `SKILL.md` does not support.
