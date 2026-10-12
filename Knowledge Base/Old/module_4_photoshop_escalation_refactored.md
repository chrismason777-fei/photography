# Module 4 — Photoshop Escalation System: Refactor Output

**Aligned to:** Portrait Photography Knowledge Base v1.1
**Module identity (per KB Module Structure):** Module 4 — Photoshop Escalation

---

## SECTION A — Refactoring Summary

**Changed:**
- Reorganised into Layer A / B / C using the established convention (A.x interface, B.0 + B.x process, C-x decision rules).
- Unlike Module 3, this source *does* contain genuine interface/configuration mechanics — file format setup (TIFF, 16-bit, ProPhoto RGB) and the numbered layer-folder structure (01–06). Pulled these into Layer A rather than leaving them buried inside the Step 3 workflow description.
- Consolidated the Escalation Rule (§2), the exclusion list (§3), the locked scope (§4), and the Lightroom/Photoshop boundary rule (§5) into Layer C as five named decision rules — these were four separate prose sections in the original, all functioning as the same kind of gate logic.
- Relocated the "WHY" section's rationale onto the rule it explains.
- Added explicit KB citations where the existing rule already matched (PSE-01, PSE-02; inbound reference to LRW-03).
- Dropped the "STATUS: LOCKED" and "Where you are now" closing sections — these are progress narration about the manual-building process itself, not part of the operational module, and weren't asked to be preserved as workflow content.

**Preserved:** the full HIGH-SEVERITY escalation criteria (structural correction, complex distraction removal, texture-level correction, composite-level adjustments), the exclusion list, the locked Photoshop scope, the Lightroom/Photoshop division of responsibility, the 4-step workflow sequence including the 10-stage Photoshop processing list, and all rationale.

**Why the structure is improved:** the original interleaved four different decision-rule sections (§2–§5) with the one workflow-sequence section (§6) that actually depends on them, plus mechanics (file format, layer folders) embedded mid-step. Layer C now holds all the gating logic in one place; Layer B is purely "what happens in what order"; Layer A holds the two genuine pieces of software configuration.

---

## SECTION B — Knowledge Base Alignment Review

**Relevant KB categories (owned by Module 4 per KB v1.1):** Photoshop Escalation.

**Rules exercised:**
- **PSE-01** (escalation triggered by task type, not image importance) — backs the Core Decision Gate (C-1).
- **PSE-02** (escalated structural element stays in Photoshop; Lightroom global tone is fine afterward, but not on that element) — relevant to the Return Condition (C-4) — see the conflict noted in Section C.

**Not exercised:** **PSE-03** (Photoshop work preserves non-destructive layer history — adjustment layers, smart objects, masks — rather than flattening early). Nothing in this source addresses non-destructive practice explicitly, though the numbered layer-folder structure (A.2) implies a layer-based approach. Flagged in Section C.

**Inbound reference:** **KB LRW-03** (Module 3-owned) — the rule that triggers entry into this module in the first place (the signal to escalate).

**No alignment required:** all other categories — owned by Modules 1, 2, 3, 5, 6, 7, 8 and not this module's concern.

---

## SECTION C — Potential Rule Conflicts

**Possible conflict — Lightroom's role after Photoshop return.**
KB **PSE-02** states that once an image is escalated, returning to Lightroom for *global tone* is fine afterward — only the escalated structural element itself must stay off-limits to further Lightroom edits. This module's Return Condition (§6, Step 4) states that once Photoshop work is complete, "Lightroom becomes: delivery + export environment only."

Two readings are possible:
- **Compatible reading:** "delivery + export environment" is meant to include the kind of final global-tone polishing PSE-02 permits, and simply excludes touching the escalated element — in which case there's no real conflict, just imprecise phrasing.
- **Conflicting reading:** "delivery + export environment **only**" means no editing of any kind happens in Lightroom post-Photoshop, which would be stricter than what PSE-02 actually permits.

I haven't resolved this — doing so would mean rewriting the rule rather than flagging it. The original wording is preserved as-is in Layer C (C-4) with a pointer back to this section. Recommend clarifying intent before this boundary gets relied on operationally.

**Gap — PSE-03 not exercised.** As noted in Section B, non-destructive layer practice isn't addressed in this source. The layer-folder structure (A.2) suggests it's assumed, not stated. Worth making explicit once Module 5 (Photoshop Retouching) — where the actual layer work happens — is refactored.

**Structural observation, not a conflict:** Step 3's 10-stage list (File setup → Layer structure → Cleanup → Liquify → Optional frequency separation → Dodge & Burn → Colour refinement → Eyes enhancement → Final sharpening → Integrity check) describes Photoshop *retouching execution* — which, per the KB's Module Structure, is owned by **Module 5 (Photoshop Retouching)**, not Module 4 (Photoshop Escalation). I've kept it here since the source explicitly placed it under this module's workflow sequence and removing it would mean deleting content rather than restructuring it. Flagging for when Module 5 is refactored: that module will likely cover this same ground in more detail, and the two should be reconciled then (either Module 4 keeps a one-line pointer to Module 5, or Module 5 cross-references this list rather than restating it).

---

## SECTION D — Refactored Module

### LAYER A — Interface Layer

**A.1 — File setup configuration**
- File format for Photoshop work: TIFF
- Bit depth: 16-bit
- Colour space: ProPhoto RGB

**A.2 — Layer organisation**
- Organise work using the numbered layer-folder structure: 01–06 (folder contents as defined in the existing Photoshop methodology — not detailed further in the source document for this module).

---

### LAYER B — Process Layer

**B.0 — Entry Condition**
Input: an image that has completed Module 3 (Lightroom Edit Pipeline) — globally corrected, locally balanced, structurally stable. No image enters this module's evaluation before that.

**B.1 — Step 1: Confirm Module 3 Completion**
Verify the image is globally corrected, locally balanced, and structurally stable before evaluating escalation.

**B.2 — Step 2: Evaluate Escalation Criteria**
1. Check the image against the HIGH-SEVERITY escalation conditions (C-1) and the exclusion conditions (C-2).
2. If at least one HIGH-SEVERITY condition exists → proceed to B.3 (Photoshop).
3. If none exist → proceed directly to export; this module's workflow ends here for this image.

**B.3 — Step 3: Photoshop Processing**
Once inside Photoshop, follow these stages in exact order (constraint: C-5):
1. File setup (A.1: TIFF, 16-bit, ProPhoto RGB)
2. Layer structure (A.2: 01–06 folders)
3. Cleanup
4. Liquify
5. Optional frequency separation
6. Dodge & Burn
7. Colour refinement
8. Eyes enhancement
9. Final sharpening
10. Integrity check

*Note: stages 3–10 describe Photoshop retouching execution, which is owned by Module 5 per the KB's Module Structure — see Section C.*

**B.4 — Step 4: Return Condition**
The image returns to Lightroom when Photoshop adjustments are complete, no further structural changes are required, and the final polish stage is complete. After return, Lightroom's role is constrained per C-4 — see Section C for a flagged ambiguity in that boundary.

---

### LAYER C — Decision Rules Layer

**C-1 — HIGH-SEVERITY Escalation Conditions (Core Decision Gate)**
An image escalates to Photoshop only if at least one of the following exists and Lightroom cannot resolve it cleanly — see **KB PSE-01**:
- **Structural subject correction** — facial/body geometry beyond Lightroom's masking limits; clothing/posture distortion that breaks realism if left uncorrected.
- **Complex distraction removal** — objects intersecting the subject that can't be cleanly removed in Lightroom; background elements requiring reconstruction, not simple reduction.
- **Texture-level correction beyond Lightroom capability** — skin inconsistencies requiring controlled texture separation (frequency separation use case); repeated lighting/lens artifacts Lightroom tools can't fix.
- **Composite-level adjustments** — combining elements from multiple frames; rebuilding missing or corrupted visual information.

**C-2 — Exclusion Conditions (Do Not Escalate)**
Do not escalate to Photoshop if the only issue is:
- Incorrect exposure (Module 3 handles this).
- Off white balance (Module 3 handles this).
- Wrong global contrast (Module 3 handles this).
- Skin smoothing alone (Module 3's masking should handle this).
Using Photoshop for any of these makes the workflow structurally incorrect.

**C-3 — Locked Scope (What Photoshop Is Responsible For)**
Photoshop is only responsible for: cleanup of temporary imperfections; structural correction (Liquify); advanced texture work (frequency separation); light-shaping refinement (Dodge & Burn); precision colour correction (localised skin/object-level issues); final polish and output-level refinement.

**C-4 — Lightroom/Photoshop Boundary Rule**
Photoshop never fixes what Lightroom failed to plan correctly — it only refines what Lightroom has already stabilised. Once an image returns from Photoshop, "Lightroom becomes: delivery + export environment only." *(See Section C — this phrasing may or may not align with KB PSE-02's allowance for Lightroom global-tone work post-escalation; flagged, not resolved.)*

**C-5 — No-Deviation Constraint (Photoshop Stage Order)**
Once inside Photoshop, the defined stage order (B.3) must be followed exactly — no reordering or skipping.

**Knowledge Base references used in this module:** PSE-01 (owned by Module 4). PSE-02 referenced but with a flagged ambiguity (see Section C). PSE-03 not exercised (see Section C). Inbound reference: LRW-03 (owned by Module 3) — the rule that triggers entry into this module.

