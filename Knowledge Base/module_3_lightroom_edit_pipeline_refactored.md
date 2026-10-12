# Module 3 — Lightroom Edit Pipeline: Refactor Output

**Aligned to:** Portrait Photography Knowledge Base v1.1
**Module identity (per KB Module Structure):** Module 3 — Lightroom Edit Pipeline

---

## SECTION A — Refactoring Summary

**Changed:**
- Reorganised into Layer A / B / C using the same numbering convention established for Modules 1 and 2 (A.x interface, B.0 + B.x process steps, C-x decision rules).
- Merged the original's "Global-first rule" into the "Order-of-operations rule" below it — the former was just the first half of the latter, stated twice. Now a single ordering constraint (C-1).
- Separated the Quality Control Pass into its action (perform the check — Layer B) and its actual pass/fail criteria (Layer C), which were previously fused into one checklist.
- Relocated the "WHY" section's rationale onto the steps it explains, as short *Rationale* notes — same treatment as Modules 1 and 2.
- Tagged each Layer B step with its KB category.
- Added explicit KB citations where the existing rule already matched (COL-01, COL-03, LRW-01, LRW-03).

**Preserved:** all 8 development steps (4 global + 4 local), the QC checklist exactly as specified, the Clean-Commercial constraint, the Mask Discipline rule, the No-Over-Correction/Photoshop-escalation rule, and all rationale.

**Flag — this module breaks the established Layer A pattern.** Unlike Modules 1 and 2, this source document contains **no Lightroom-specific interface mechanics at all** — no keyboard shortcuts, panel names, or tool references anywhere. Every instruction is phrased as a corrective goal ("reduce oversaturation," "lift shadows") rather than a UI action ("drag the Saturation slider in the HSL panel"). I did not invent mechanics to fill this gap, since that would introduce new content not present in the source. Layer A is therefore minimal here — see Section C for the two ways to resolve this.

**Why the structure is improved:** the ordering logic, the escalation trigger, and the QC criteria were previously stated as separate prose blocks that didn't reference each other even though they govern the same 8 steps. They're now centralised in Layer C, so the step list in Layer B can be read purely as "what to do," with "why it's in this order" and "when it's good enough" answered in one place each.

---

## SECTION B — Knowledge Base Alignment Review

**Relevant KB categories (owned by Module 3 per KB v1.1):** Colour, Lightroom Workflow.

**Rules exercised by the current procedure:**
- **COL-01** (skin-tone hue priority) — Step 4 (Global Colour Stabilisation).
- **COL-03** (saturation evaluated against skin first) — Step 4.
- **LRW-01** (global before local/masked) — the Order-of-Operations constraint.
- **LRW-03** (task type, not slider force, triggers PS escalation) — the No-Over-Correction rule.

**Not exercised (see Section C):** **COL-02** (consistent grading direction across a delivered set), **LRW-02** (single base preset established per session before per-image refinement).

**No alignment required:** Focus, Eyes, Expression, Pose, Lighting, Composition, Background — owned by Module 2; this module consumes their output rather than re-evaluating them. Photoshop Escalation and Retouching — owned by Modules 4/5, referenced here only as forward pointers. Quality Control, Session Consistency, Delivery & Archive — owned by Modules 6–8.

---

## SECTION C — Potential Rule Conflicts

**No direct contradictions found** between the module and Knowledge Base v1.1.

**Gap 1 — minimal Layer A (structural, not a rule conflict).** As noted in Section A, the source defines zero Lightroom mechanics for any of the 8 steps. Two ways to resolve this in a future pass: (a) treat this module as intentionally "judgment-level" — it tells a competent Lightroom editor *what* to achieve and leaves *how to click* to their existing fluency, consistent with this being a Clean & Commercial *standard* rather than a UI tutorial like Modules 1–2; or (b) add explicit panel/tool references to bring it in line with the other modules' level of detail. No action taken here — adding mechanics unilaterally would mean inventing content not in the source.

**Gap 2 — two KB rules with no corresponding step, both session-level.**
- **LRW-02** (a single base preset is established per session, before per-image refinement) — this module is written entirely at single-image granularity; there's no step that establishes or applies a session-wide base setting.
- **COL-02** (grading direction stays consistent across one delivered set) — same root cause: nothing here operates above the single image.

Both gaps share the same cause, which suggests a cleaner resolution than just adding steps to this module: **LRW-02 and COL-02 may actually belong under Module 7 (Session Consistency)** rather than Module 3, since they're specifically about cross-image consistency within a session — which is Module 7's stated purpose in the KB's Module Structure, not Module 3's. Flagging this as a re-ownership candidate rather than a missing-step problem. Left unresolved here, since reassigning OWNING MODULE values is a Knowledge Base edit, and this refactor isn't permitted to create or re-author KB rules.

---

## SECTION D — Refactored Module

### LAYER A — Interface Layer

*No software-specific mechanics (keyboard shortcuts, panel names, tool paths) are specified in the source document for this module — see Section C. Layer A is intentionally minimal here rather than filled with invented detail.*

---

### LAYER B — Process Layer

**B.0 — Input**
This module's input is the Module 2 output: a KEEP-set image carrying a logged defect list and one of the three edit-readiness state tags (`READY FOR GLOBAL EDIT`, `REQUIRES STRATEGIC ATTENTION`, or `REQUIRES PS`). No artistic improvisation — every adjustment below maps to a controlled correction pipeline responding to that diagnostic input.

**B.1 — Step 1: Global Exposure Correction** *(KB category: Lightroom Workflow)*
1. Set overall exposure to achieve neutral subject visibility.
2. Prioritise subject readability over background aesthetics.
3. Recover highlights where possible without flattening subject contrast.
4. Lift shadows only to restore structural detail, not mood.

*Rationale: global exposure defines the perceptual baseline. Corrections made before this stage is stable produce inconsistent, invalid results downstream.*

**B.2 — Step 2: White Balance Normalisation** *(KB category: Lightroom Workflow)*
1. Correct the neutral reference first, with skin tone taking priority in portraits.
2. Remove visible colour casts introduced by lighting conditions.
3. Avoid creative warming/cooling at this stage. Target: believable real-world lighting consistency.

*Rationale: see B.1 — see KB LRW-01.*

**B.3 — Step 3: Global Contrast Alignment** *(KB category: Lightroom Workflow)*
1. Establish midtone clarity.
2. Prevent crushed shadows or clipped highlights.
3. Ensure subject/background separation through tonal structure, not saturation.

**B.4 — Step 4: Global Colour Stabilisation** *(KB category: Colour)*
1. Reduce oversaturation where it distorts realism — see KB COL-03.
2. Align skin tones to the natural perceptual range — see KB COL-01.
3. Suppress background colour dominance if it competes with the subject.

*— End of Global Development Phase. No masking begins until Steps 1–4 are stable: see C-1.*

**B.5 — Step 5: Subject Isolation Mask** *(KB category: Lightroom Workflow)*
1. Apply masks only after global balance is stable (constraint: C-1).
2. Typical operations: a subtle exposure lift on the subject if needed; micro-contrast enhancement for facial clarity; controlled clarity adjustment, avoiding texture over-emphasis.
3. The subject must remain natural, not "processed" — see C-4.

**B.6 — Step 6: Skin Tone Refinement (if applicable)** *(KB category: Colour)*
1. Smooth tonal inconsistencies — not texture removal.
2. Correct local colour imbalance (red/green shifts).
3. Avoid plastic skin rendering; texture must remain intact.

*Rationale: skin refinement depends on a stable global tonal/colour context. Doing this earlier becomes invalid once global WB/exposure shifts.*

**B.7 — Step 7: Background Control** *(adjacent to KB category: Background — Module 2-owned; this step corrects, not detects)*
1. Reduce distraction through subtle exposure or saturation reduction.
2. Do not "beautify" the background beyond its supporting role.
3. Ensure the subject remains the dominant visual anchor.

*Rationale: in commercial portrait work, background only supports subject hierarchy. Over-processing it reduces client usability and commercial flexibility.*

**B.8 — Step 8: Edge and Transition Correction** *(KB category: Lightroom Workflow)*
1. Refine mask boundaries.
2. Ensure no halos or artificial separation artifacts.
3. Maintain natural light falloff behaviour.

*— End of Local Development Phase.*

**B.9 — Lightroom Quality Control Pass**
Before moving to Photoshop or export, check the image against the acceptance criteria in C-2. If it fails any criterion, return to the relevant step above rather than proceeding.

---

### LAYER C — Decision Rules Layer

**C-1 — Order-of-Operations Constraint (Strict)**
Fixed sequence, no reordering: Exposure → White Balance → Contrast structure → Global colour stabilisation → Subject masking → Skin refinement → Background control → Edge refinement → QC pass. All global steps (1–4) must be complete before any masking begins — see **KB LRW-01**.

**C-2 — Lightroom QC Pass Acceptance Criteria**
Before moving to Photoshop or export, the image must satisfy all of:
- Subject is visually dominant at first glance.
- Skin tones remain natural under neutral viewing.
- No region feels over-edited.
- Tonal structure remains coherent at full image scale.

**C-3 — No-Over-Correction / Photoshop Escalation Rule**
If a problem requires extreme correction, flag for Photoshop escalation rather than forcing a Lightroom compromise. The need for extreme correction is itself the trigger — see **KB LRW-03**, forward-pointing to **KB PSE-01** (Module 4).

**C-4 — Clean-Commercial Constraint**
All edits must satisfy:
- **Realism** — no stylisation bias.
- **Subtlety** — no visible editing signature.
- **Clarity** — subject immediately readable.
- **Restraint** — no exaggerated contrast or clarity effects.

**C-5 — Mask Discipline Rule**
Masks are corrective, not creative. If a mask introduces aesthetic interpretation, it is overused.

**C-6 — Global Colour Stabilisation Reference**
Step 4's actions are backed by **KB COL-01** (skin-tone hue takes priority over mood grading) and **KB COL-03** (saturation pushes are evaluated against skin first).

**Knowledge Base references used in this module:** COL-01, COL-03, LRW-01, LRW-03 (all owned by Module 3). Forward pointer: PSE-01 (owned by Module 4). Not currently exercised: COL-02, LRW-02 — see Section C above.

