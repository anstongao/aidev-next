# Hardening Overlay: `code-review`

- **Upstream**: `skills/engineering/code-review/SKILL.md` (`model`-invoked — preserved)
- **Antigravity Native Orchestrator**: `.agents/skills/aidev-code-review/SKILL.md`

## Antigravity Review Guardrails
1. **Validate Fixed Point & Diff First**:
   - Verify `git rev-parse <fixed-point>` and non-empty `git diff <fixed-point>...HEAD` (or `git diff HEAD` when explicitly reviewing uncommitted work) **before** spawning subagents.
   - Never fabricate a commit SHA or review a diff you did not actually inspect.
2. **True Parallel Isolation (Fallback-Safe)**:
   - Spawn **Standards** and **Spec** as two separate read-only subagents (`invoke_subagent` with `TypeName: "research"`) in parallel so neither axis pollutes the other.
   - Only fall back to sequential isolated passes if subagent invocation is unavailable, and state that explicitly.
3. **No Merging or Cross-Axis Reranking**:
   - Report `## Standards` and `## Spec` side by side.
   - Distinguish documented repo standard violations (hard) from Fowler smell baseline heuristics (judgement calls); repo standards override the baseline; skip rules already enforced by automated linters/formatters.
4. **Bidirectional Feedback Loop & Rerun Gate**:
   - Explicitly classify whether each actionable finding requires a **code fix** or a **spec revision** (when evidence shows the spec itself was wrong).
   - After fixes are applied, re-run automated checks and a fresh review pass before declaring the review clean.
