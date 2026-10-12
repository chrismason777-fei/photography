# Module 5 — Photoshop Retouching

**Aligned to:** Portrait Photography Knowledge Base v1.1
**Module identity (per KB Module Structure):** Module 5 — Photoshop Retouching
**Built from:** Module 4's Step 3 (10-stage Photoshop processing list), extracted and expanded per the architecture review's finding that this content belongs here, not in Module 4.

---

## SECTION A — Module Boundary Review

**Note on KB drift since the last review:** the Knowledge Base has already been updated to reflect two of the architecture review's earlier findings — EXP-01/02/03 now show OWNING MODULE: Module 1 (was Module 2), and COL-02/LRW-02 now show OWNING MODULE: Module 7 (was Module 3). Neither change affects this module, but it confirms the review-and-reassign loop is functioning. RET-01/02/03 and PSE-03 are unchanged from the versions used to build Module 4.

**The Module 4 / Module 5 split, as instructed:**

| Stays in Module 4 | Moves to Module 5 |
|---|---|
| Escalation decision (C-1, HIGH-SEVERITY conditions) | Cleanup, Healing, Clone work |
| Entry criteria (B.0–B.1) | Liquify |
| Exclusion criteria (C-2) | Frequency Separation |
| Return condition (B.4) | Dodge & Burn |
| Lightroom/Photoshop boundary (C-4) | Colour Refinement |
| | Eye Enhancement |
| | Sharpening |
| | Retouching Integrity Checks |

This is a clean responsibility split: Module 4 answers *whether and when* an image enters/exits Photoshop; Module 5 answers *what happens while it's there*. No part of Module 5 below re-evaluates whether escalation was warranted — that's treated as already decided on entry (B.0, C-1).

**What still needs cleanup in Module 4 (not done here — see Section C):** Module 4's current text (the version with the PSE-02 revision) still contains A.1 (file setup), A.2 (layer organisation), and the full B.3 ten-stage list. Per this task's boundary, those three pieces now duplicate what Module 5 owns. They weren't removed as part of this task — Module 4 wasn't in scope to edit here — but Section C below recommends the trim.

**One open question carried forward, not resolved here:** the architecture review noted three separate places across Modules 2–4 that independently invoke Photoshop-escalation logic. Creating Module 5 doesn't add a fourth — Module 5 takes escalation as a given input — but it doesn't resolve the existing three-checkpoint question either.

---

## SECTION B — Module 5 — Photoshop Retouching

### LAYER A — Interface Layer

**A.1 — File setup configuration** *(moved from Module 4)*
- File format for Photoshop work: TIFF
- Bit depth: 16-bit
- Colour space: ProPhoto RGB

**A.2 — Layer organisation** *(moved from Module 4)*
- Organise work using the numbered layer-folder structure: 01–06 (folder-to-stage contents are not specified in any source document reviewed so far — same caveat carried over from Module 4).

**A.3 — Non-destructive technique baseline** *(operationalises KB PSE-03)*
- Work on duplicated/stamped layers, adjustment layers, smart objects, and layer masks — not directly on the base imported layer.
- The base layer is not flattened, merged, or painted on directly at any stage in Layer B below. Flattening happens only at final export, which is outside this module (Module 8 — Delivery & Archive).

---

### LAYER B — Retouching Workflow Layer

**B.0 — Entry Condition**
Input: an image that has already passed Module 4 — at least one HIGH-SEVERITY escalation condition was confirmed, and Module 4's entry/exclusion criteria were already applied. Module 5 does not re-run or second-guess that decision (constraint: C-1).

**B.1 — Stage 1: Cleanup, Healing & Clone Work**
1. Remove temporary imperfections — blemishes, stray hairs, dust, sensor spots.
2. Address the specific complex-distraction-removal condition that triggered escalation (objects intersecting the subject; background elements needing reconstruction), per Module 4's C-1.
3. Work on duplicated/stamped layers, not the base layer (A.3).

**B.2 — Stage 2: Liquify (Structural Correction)**
1. Apply structural correction for the facial/body geometry or clothing/posture distortion identified at escalation.
2. Keep corrections proportional and anatomically plausible — see C-5.
3. Apply through a non-destructive Liquify approach (smart object) where the tool supports it (A.3).

**B.3 — Stage 3: Frequency Separation** *(optional — only where the escalation reason involves skin-texture correction)*
1. Separate texture and tone into independent layers.
2. Correct tone and texture independently; do not let a tone correction blur or flatten the texture layer.
3. Skip this stage entirely if the escalation reason doesn't involve skin texture — see C-2 / KB RET-01.

**B.4 — Stage 4: Dodge & Burn**
1. Identify the light direction already established at capture (from Module 2/3 diagnostic and edit records, where available).
2. Sculpt local exposure only in that same direction — see C-3 / KB RET-03.
3. Apply on a dedicated non-destructive Dodge & Burn layer (A.3), never directly on the base image.

**B.5 — Stage 5: Colour Refinement**
1. Correct the specific localised colour issue identified at diagnosis or escalation (redness, sallow tone, a colour cast at a garment-skin boundary).
2. Keep the correction targeted to the flagged region. Broad/global colour grading is Module 3's responsibility, not Module 5's — see C-1.

**B.6 — Stage 6: Eye Enhancement**
1. Refine catchlight clarity, iris detail, and sclera tone precisely, without altering the eye's natural shape or position.
2. Where a Module 2 diagnostic flag exists for the eyes (KB EYE-01/EYE-02 — Module 2-owned), refine what was flagged; Module 5 doesn't perform its own eye diagnosis.

**B.7 — Stage 7: Sharpening**
1. Apply final, targeted sharpening appropriate to the image's intended output size and viewing medium.
2. Avoid halo or artificial edge artifacts — see C-6.

**B.8 — Stage 8: Retouching Integrity Check**
1. Compare the retouched result against the pre-retouch state at both 100% pixel zoom and full-fit zoom.
2. Confirm against the acceptance criteria in C-7.
3. Confirm the layer stack remains non-destructive and unflattened (A.3, C-4).
4. Once the image passes, it satisfies Module 4's Return Condition — Module 5 does not redefine that boundary, only meets it.

---

### LAYER C — Decision Rules Layer

**C-1 — No Re-Evaluation of Escalation (Boundary Constraint)**
Module 5 does not re-decide whether an image should have been escalated to Photoshop — that determination belongs to Module 4 (**KB PSE-01**) and is treated as settled on entry (B.0). Module 5's decisions govern *how* retouching is executed, not *whether* it happens. Global/non-localised colour or tone work is out of scope here — that's Module 3.

**C-2 — Texture Preservation Threshold**
**KB RET-01.** Skin must retain texture appropriate to the subject's age at final viewing size. Texture-free skin is an over-retouch fault regardless of how clean it looks at a glance. Applies to Cleanup, Frequency Separation, and any smoothing pass (B.1, B.3).

**C-3 — Feature Preservation Default**
**KB RET-02.** Permanent or semi-permanent features (moles, scars, asymmetries) are not removed by default. Removal requires an explicit instruction recorded before work begins on that feature; absence of such an instruction means the feature stays.

**C-4 — Non-Destructive Workflow Requirement**
**KB PSE-03**, made explicit here since this is the module where the rule's TRIGGER condition ("any Photoshop retouching session") actually applies. The layer stack (adjustment layers, smart objects, masks) is preserved throughout B.1–B.8. The file is not flattened until export (Module 8). Flattening early forfeits the ability to revise without a full re-edit.

**C-5 — Liquify Restraint**
Structural correction must remain proportional and anatomically plausible. *(Module-local — no exact KB rule backs this; candidate for future KB formalisation, same treatment as other unbacked judgment calls flagged in Modules 1–4.)*

**C-6 — Sharpening Restraint**
Sharpening must not introduce haloing or artificial edge artifacts. *(Module-local — no exact KB rule backs this; same candidate-flagging treatment as C-5.)*

**C-7 — Retouching Integrity Check Acceptance Criteria**
Before treating an image as having met Module 4's Return Condition, confirm all of:
- Skin texture is present at final viewing size — **C-2 / KB RET-01**.
- No permanent/semi-permanent feature was altered without explicit instruction — **C-3 / KB RET-02**.
- Dodge & Burn direction matches the original capture light — **KB RET-03**.
- Liquify corrections remain proportional — **C-5**.
- No visible sharpening artifacts — **C-6**.
- The layer stack remains non-destructive and unflattened — **C-4 / KB PSE-03**.

If any criterion fails, return to the relevant stage in Layer B rather than proceeding to Module 4's Return Condition.

**Knowledge Base references used in this module:** RET-01 (C-2), RET-02 (C-3), RET-03 (C-7) — all owned by Module 5. PSE-03 (C-4) — owned by Module 4, cross-referenced here since this is where its trigger condition is actually met. Inbound boundary reference: PSE-01 (Module 4) — basis for C-1's no-re-evaluation constraint.

---

## SECTION C — Recommended Future Simplifications to Module 4

*(Recommendations only — Module 4 was not edited as part of this task.)*

1. **Remove A.1 (File setup configuration) and A.2 (Layer organisation)** from Module 4. Both now belong to Module 5 (A.1/A.2 above), since they're retouching-session configuration, not escalation-gate logic.
2. **Replace Module 4's B.3 (the 10-stage Photoshop processing list) with a one-line pointer** — e.g. "Once escalated, retouching execution proceeds per Module 5, B.1–B.8" — rather than restating the stage list in both modules.
3. **Trim Module 4's C-5 (No-Deviation Constraint, Photoshop Stage Order)** to a pointer at the same time, since the actual stage order now lives in Module 5's Layer B.
4. **Revisit Module 4's Section B/C notes about PSE-03 and the Step 3/Module 5 overlap** — both were written as open flags anticipating this exact module. Once 1–3 above are done, those notes can be marked resolved rather than open, the same way the PSE-02 ambiguity was marked resolved in the last revision.
5. Not recommended for action, but worth carrying forward: the three-checkpoint Photoshop-escalation question from the architecture review (Modules 2, 3, and 4 each independently invoking escalation logic) is unaffected by this change and remains open.

