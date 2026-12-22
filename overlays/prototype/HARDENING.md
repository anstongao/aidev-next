# Hardening Overlay: `prototype`

- **Upstream**: `skills/engineering/prototype/SKILL.md` (`model`-invoked — preserved)

## Throwaway Lifecycle & Verification Guardrails
1. **Single Design Question**: Before writing code, state the exact question the prototype must answer (e.g., state model feel, API ergonomics, or UI layout variation). Refuse to build a full feature disguised as a prototype.
2. **Strict Isolation (No Main-Branch Leakage)**:
   - Place throwaway code either in an isolated `prototype/<slug>` Git branch (off `main`) or an explicit temporary/scratch directory (`<scratch>/prototype-<slug>/`).
   - Never leave prototype scaffolding on `main` or production branches unless the user explicitly promotes it into a real implementation ticket.
3. **Antigravity Visual / Interactive Verification**:
   - For HTML/UI prototypes, verify rendering and interactions directly with Antigravity's `browser` subagent (or `generative_ui` for lightweight interactive mocks) instead of guessing visual behavior from source code alone.
4. **Decision Promotion Gate**:
   - Close every prototype by summarizing the **validated decision** (and any rejected options + evidence) and folding that decision back into `grill-with-docs`, `docs/adr/`, or `to-spec` (referencing the `prototype/<slug>` branch as primary source if kept).
