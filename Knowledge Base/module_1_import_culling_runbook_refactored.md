# Module 1 — Import & Culling: Refactor Output

**Aligned to:** Portrait Photography Knowledge Base v1.1
**Module identity (per KB Module Structure):** Module 1 — Import & Culling

---

## SECTION A — Refactoring Summary

**Changed:**
- Split the original flat, numbered structure into the three required layers. Software mechanics (view modes, shortcuts, panel/filter navigation) moved to Layer A. The pass-by-pass workflow (First Pass → Second Pass → Maybe Resolution → Completion) moved to Layer B. Thresholds, constraints, and pass/fail conditions moved to Layer C.
- Resolved a numbering collision in the source document (two unrelated sections were both labelled "2." and two were both labelled "3.") by removing the old flat numbering entirely in favour of the layer structure.
- Converted the original standalone "WHY" section into short **Rationale** notes attached directly to the Layer B step they explain, so reasoning stays next to the action it justifies instead of living in a disconnected block.
- Added one small interface clarification: the original said "Filter: GREEN only" / "Filter: YELLOW only" without naming the mechanism. Added the standard Library Filter Bar (`\`) + Attribute-row colour swatch as the mechanic in Layer A. This is a clarification of an already-stated action, not a new workflow concept.
- Added explicit Knowledge Base cross-references for the two reject conditions that map to existing KB rules (focus, exposure/shadow, highlight clipping).

**Preserved:**
- All classification logic and key bindings (6/7/8 → Red/Yellow/Green ↔ Reject/Maybe/Keep).
- The full pass sequence and every rule within it: no-zoom-in-First-Pass, the hesitation-defaults-to-Red rule, demotion-only in Second Pass, mandatory resolution of every Maybe, and the Module 1 exit state (Green = output, Red = excluded, Yellow = zero).
- All original rationale content — nothing was dropped, only relocated next to the step it explains.

**Why this is an improvement:** Thresholds and procedure no longer share the same paragraph. Changing a threshold (e.g. the hesitation default, or the exposure reject condition) now means editing Layer C only — the procedural steps in Layer B don't need to be touched, and vice versa. The interface mechanics in Layer A are now isolated reference material that later modules can point back to without redefining Lightroom shortcuts.

---

## SECTION B — Knowledge Base Alignment Review

**Relevant KB categories:** Focus, Lighting — referenced only, not owned by this module.

**Relevant KB rules:**
- **FOC-01** (near-eye focus lock) — backs the "subject out of focus, especially eyes" reject condition.
- **FOC-03** (eyelash micro-contrast at 100%) — backs the Second Pass zoom-based focus check.
- **LIT-01** (shadow detail preservation) — backs "blocked shadows" as part of the unrecoverable-exposure reject condition.
- **LIT-03** (specular highlight clipping threshold) — backs "clipped highlights" as part of the same reject condition.

**No alignment required:** Eyes, Expression, Pose, Composition, Background, Colour, Lightroom Workflow, Photoshop Escalation, Retouching, Quality Control, Session Consistency, Delivery & Archive. These categories govern diagnostic, editing, and delivery decisions that happen after the KEEP set leaves this module — per the brief for Module 1, they're correctly excluded from a culling-only module.

**Ownership note:** Per KB v1.1's Module Structure, FOC-01, FOC-03, LIT-01, and LIT-03 are owned by **Module 2 (Diagnostic Scan)**, not Module 1. This module reflects only the threshold implication needed to make an outright-reject decision; it does not duplicate or re-own the underlying diagnostic logic. This is consistent with KB Rule Management Principle 5 ("Modules consume rules from the Knowledge Base; modules do not own the underlying logic").

---

## SECTION C — Potential Rule Conflicts

**No conflicts found** between the existing module and Knowledge Base v1.1.

**One gap worth flagging for future validation (not a conflict):** the reject condition "wrong subject or unusable framing" has no corresponding KB rule — it currently exists only as a Module 1–local decision rule with no Knowledge Base backing. Two options going forward: formalise it as a KB rule in a future revision (likely under Composition or a new Framing category), or confirm it's intentionally scoped as culling-only logic that will never need KB backing. No action taken here, since this refactor is not permitted to create new KB rules.

**No terminology conflicts:** the KB doesn't mandate Keep/Maybe/Reject as canonical terms, so this module's Green/Yellow/Red ↔ Keep/Maybe/Reject mapping doesn't conflict with anything upstream.

---

## SECTION D — Refactored Module

### LAYER A — Interface Layer

**A.1 — Workspace setup**
- View mode: Loupe View — `E`
- Hide side panels: `Tab`
- Cycle screen lighting: `L` (Standard → Dim → Lights Out)
- Full-screen mode (optional, preference-dependent): `Shift + Tab`

**A.2 — Auto Advance**
- Enable via: `Photo` menu → `Auto Advance`
- Effect: every rating or colour-label action automatically advances to the next image.

**A.3 — Classification key mapping**
- `6` = Colour Label Red
- `7` = Colour Label Yellow
- `8` = Colour Label Green

**A.4 — Filtering by colour label**
- Open the Library Filter Bar (`\`) → Attribute row → click the colour swatch matching the label you want isolated (Green, Yellow, or Red).

**A.5 — Focus inspection**
- In Loupe View, hold `Spacebar` (or press `Z`) to zoom to 100% and inspect critical focus.

---

### LAYER B — Process Layer

**B.0 — Session preparation**
1. Apply workspace setup (A.1).
2. Enable Auto Advance (A.2).
3. Import the session's images into the working catalog.

**B.1 — First Pass: Rapid Classification**
1. View each image in Loupe, no zoom (constraint: C-1).
2. Make one decision per image, within 2–3 seconds:
   - `8` → Green (Keep)
   - `7` → Yellow (Maybe)
   - `6` → Red (Reject)
3. If undecided within that window, apply the hesitation default (C-2).
4. Continue through the full set with Auto Advance active.

*Rationale: speed is intentionally prioritised over accuracy here — this pass exists to cut volume fast, with refinement deliberately deferred to B.2 and B.3.*

**B.2 — Second Pass: Green Set Review**
1. Filter to Green only (A.4).
2. Switch to Loupe (A.1) and zoom to 100% (A.5) to check focus and technical quality.
3. Reclassify within the limits of C-3:
   - Demote Green → Red if the image fails inspection.
   - Demote Green → Yellow if it's uncertain but still possible.
4. No promotions during this pass.

*Rationale: First Pass optimises for speed, not accuracy — this pass exists to catch technical failures before any editing time is spent on a frame.*

**B.3 — Maybe Resolution Pass**
1. Filter to Yellow only (A.4).
2. Review each Yellow image individually.
3. Resolve every image per C-4:
   - `8` → Green (Keep)
   - `6` → Red (Reject)
4. Continue until no Yellow images remain.

*Rationale: unresolved ambiguity creates downstream inefficiency — editing uncertain images wastes effort and produces an inconsistent final gallery.*

**B.4 — Module Completion**
1. Confirm the catalog matches the Module 1 exit state (C-5).
2. Hand off the Green set — this is the final KEEP set and the complete input to Module 2 (Diagnostic Scan).

---

### LAYER C — Decision Rules Layer

**Module-local decision rules** (specific to Module 1's culling logic — not Knowledge Base entries):

- **C-1 — No-zoom constraint (First Pass):** zooming is prohibited during the First Pass. Zooming this early introduces analytical bias before the global-impression pass is complete.
- **C-2 — Hesitation default:** if a classification decision takes longer than ~2–3 seconds, default to Red (Reject). Intentional speed-over-leniency bias for the First Pass only.
- **C-3 — Second Pass reclassification constraint:** from Green, only demotion is permitted (→ Yellow or → Red). Promotion into Green is not permitted during this pass.
- **C-4 — Maybe is non-terminal:** Yellow is a temporary state, not a holding category. No image may remain Yellow at module exit.
- **C-5 — Module 1 exit criteria:** the module is complete only when Green = final KEEP set, Red = excluded set, and Yellow count = 0. If any Yellow images remain, B.3 must continue.
- **C-6 — Immediate reject conditions:** reject outright (no Maybe state) if any of the following apply:
  - Subject is out of focus, particularly the eyes — see KB FOC-01, FOC-03.
  - Motion blur affects subject clarity.
  - Exposure failure is unrecoverable: simultaneous clipped highlights and blocked shadows — see KB LIT-01, LIT-03.
  - Wrong subject, or framing that is unusable. *(No KB rule currently backs this condition — see Section C above.)*
- **C-7 — Default bias under uncertainty:** when uncertain between Keep and Reject, default to Reject unless there is a clear compositional or emotional justification to Keep.

**Knowledge Base references** (informational — these rules are owned by Module 2, not Module 1; listed here only because they justify the thresholds in C-6):

- KB FOC-01 — near-eye focus lock
- KB FOC-03 — eyelash micro-contrast standard at 100% zoom
- KB LIT-01 — shadow detail preservation
- KB LIT-03 — specular highlight clipping threshold

