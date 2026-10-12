# Portrait Photography Operating System — Architecture Review

**Inputs reviewed:** Knowledge Base v1.1; Refactored Modules 1–4 (Import & Culling, Diagnostic Scan, Lightroom Edit Pipeline, Photoshop Escalation)
**Scope:** Findings only. No documents modified, no rules created, no reassignments performed.

---

## SECTION A — Executive Summary

The four refactored modules are internally well-formed and individually self-consistent — each has clean Layer A/B/C separation, explicit input/output handoffs, and traceable KB citations where citations exist. The system's weakness isn't structure, it's **utilization**: of the 30 Knowledge Base rules owned by Modules 1–4, only 12 (40%) are actively exercised by any procedure. Three findings are significant enough to matter before image-driven validation begins:

1. **A structural contradiction, not just a gap.** The Expression category's own trigger conditions (burst-sequence comparison) are incompatible with Module 2's Absolute Isolation Constraint, which prohibits exactly that kind of comparison. This isn't an unexercised rule — it's a rule that *cannot* be exercised under its current owning module's operating method.
2. **A tag that doesn't do anything yet.** Module 2 produces three edit-readiness tags specifically to differentiate downstream handling, but Module 3 processes every image through the identical 8-step pipeline regardless of tag value. The tag is recorded but not consumed.
3. **Low rule utilization concentrated in one module.** Module 2 alone owns 21 of the system's 42 rules but exercises only 6 of them (29%). Eyes, Expression, Pose, and Background are at 0% exercise.

None of these are contradictions that make the system unusable — but they mean a meaningful share of what the Knowledge Base claims the system checks for isn't actually checked anywhere yet, which matters directly for the Readiness Decision in Section I.

---

## SECTION B — Knowledge Base Coverage Report

**Rule inventory (KB v1.1):** 42 rules across 14 categories, owned across Modules 1–8. Modules 1–4 collectively own 30 of these (Module 1: 0, Module 2: 21, Module 3: 6, Module 4: 3). Modules 5–8 own the remaining 12 and are out of scope for this review since those modules haven't been refactored yet.

**Actively consumed (cited by rule ID in at least one of Modules 1–4):**
FOC-01, FOC-03, LIT-01, LIT-03, COMP-01, COMP-03, COL-01, COL-03, LRW-01, LRW-03, PSE-01, PSE-02 — **12 rules**.

**Not meaningfully represented in any module (owned by Modules 2–4, unexercised):**

| Category | Unexercised rules | Exercise rate |
|---|---|---|
| Focus | FOC-02 | 2/3 |
| Eyes | EYE-01, EYE-02, EYE-03 | 0/3 |
| Expression | EXP-01, EXP-02, EXP-03 | 0/3 — see Section D, structural issue |
| Pose | POS-01, POS-02, POS-03 | 0/3 |
| Lighting | LIT-02 | 2/3 |
| Composition | COMP-02 | 2/3 |
| Background | BG-01, BG-02, BG-03 | 0/3 |
| Colour | COL-02 | 2/3 — pending reassignment, see Section D |
| Lightroom Workflow | LRW-02 | 2/3 — pending reassignment, see Section D |
| Photoshop Escalation | PSE-03 | 1/3 cleanly (PSE-02 cited but ambiguous, see Section E) |

**Over-scoped categories:** Eyes, Expression, Pose, Background — each has 3 rules assigned to Module 2 and 0 exercised. Of these, Background is the most defensible gap (Module 2's Tonal Structure step is adjacent in spirit, just not a precise match); Eyes and Pose have no corresponding step at all; Expression has a deeper problem than scope (Section D).

**Under-scoped areas:** two judgment calls Module 2 actually needs have no KB rule at all — whether a background colour shift between setups is intentional or a WB fault (Module 2 C-9), and whether subject/background tonal merging is acceptable (Module 2, Step 4). Module 1's previously-unbacked "wrong subject/unusable framing" condition has since been added as **CAND-001 / CAND-002** in the Knowledge Base (Proposed status) — note these use a category, "Culling," that isn't in the KB's official 14-category list (Section G).

---

## SECTION C — Module Coverage Report

**Module procedures without supporting KB rules:**
- Module 2's WB-discrepancy judgment (C-9) and tonal-merging judgment (Step 4) — no KB rule, no candidate proposed yet (unlike Module 1's equivalent gap).
- Module 4's Step 3 stage list includes **Dodge & Burn** and general **Cleanup**, but cites no rule. **RET-03** ("dodge and burn must follow the light direction established at capture") and **RET-01/RET-02** already exist in the KB and are directly relevant — they're just owned by Module 5 and not cross-referenced here even as forward pointers. This is a closer miss than the other gaps: the rule already exists and fits, it's simply not cited.

**Module concepts that exist only inside modules and look like KB candidates:**
- Module 3's **Clean-Commercial Constraint** (realism / subtlety / clarity / restraint) and **Mask Discipline Rule** ("masks are corrective, not creative") are both generalizable quality standards, not Module-3-specific mechanics — they read like they could outlive Module 3's specific step sequence and apply equally to Module 5's retouching work. Candidates for formalization, not yet proposed.
- Module 2's two unbacked judgment calls (above) are also reasonable future candidates, likely under Background or a new white-balance-adjacent slot in Colour.

**Module-local rules correctly *not* proposed as KB candidates:** Module 1's hesitation-default, demotion-only, and Maybe-is-non-terminal rules are specific to its own three-state classification mechanic, not general portrait-quality standards — these are appropriately scoped as module-local and shouldn't migrate to the KB.

---

## SECTION D — Ownership Review

**Strongest finding: Expression (EXP-01/02/03) is plausibly owned by the wrong module.**
Each Expression rule's own TRIGGER condition requires multi-image comparison: "selecting the 'best expression' from a burst sequence," "burst-mode selection," "building a final gallery from multiple expressions or poses." Module 2's defining constraint (C-4, Absolute Isolation) explicitly prohibits this: *"Evaluate each portrait as a completely independent asset... Compare View and Survey View are not used during the diagnostic scan."* This isn't a coverage gap that more diagnostic steps could fix — Module 2's core method structurally cannot perform the comparison Expression rules require. **Module 1 (Import & Culling)** is the more plausible owner: it's where multiple frames from the same setup are actually viewed in sequence and judged against each other, and its existing C-7 ("clear compositional or emotional justification to Keep") already gestures at exactly this judgment without formally owning it.

**Already-tracked candidate:** COL-02 and LRW-02 → Module 7 (Session Consistency). This is logged in the KB's own "Architecture Rules" section as Architecture Review Candidate #1, raised during the Module 3 review. Still pending — OWNING MODULE for both still reads Module 3.

**Not flagged as ownership issues (distinguishing from coverage gaps):** Pose, Eyes, and Background rules are all single-image evaluable and don't conflict with Module 2's isolation method — their absence from the current procedure is a scope/completeness gap, not a wrong-module problem. RET-03's relevance to Module 4's Dodge & Burn stage is a citation gap, not an ownership problem — Module 5 remains the correct owner of execution-level retouching rules even though Module 4 previews the stage name.

---

## SECTION E — Conflict Analysis

**Direct contradiction candidate: PSE-02 vs. Module 4's Return Condition.** Already self-flagged in Module 4's own review. KB PSE-02 permits Lightroom global-tone work after Photoshop escalation, restricting only the escalated element. Module 4 states Lightroom becomes "delivery + export environment only" after return — which, read strictly, forbids the global-tone work PSE-02 permits. Unresolved; both readings remain possible.

**Structural contradiction: Expression's trigger vs. Module 2's isolation method.** Covered in Section D. Listed again here because it satisfies this section's "conflicting interpretation" criterion from a different angle: it's not that two parties read the same rule differently — it's that the rule's own precondition and its owning module's core constraint cannot both be true at once.

**Shared responsibility, not yet a contradiction: the Photoshop escalation decision appears in three places.** Module 2 (C-11, triggered by frame-perimeter cleanup), Module 3 (C-3, the No-Over-Correction rule), and Module 4 (C-1, the "Core Decision Gate") all independently invoke LRW-03/PSE-01 logic to flag an image for Photoshop. None of the three modules states whether an earlier flag (e.g., Module 2 noticing flyaway hair) is binding, advisory, or simply redundant with Module 4's later, more formal gate. This isn't a contradiction today because all three would likely agree on most images, but the relationship between the three checkpoints — informing vs. duplicating vs. overriding — is unstated.

---

## SECTION F — Module Boundary Analysis

**Module 1 → Module 2: procedurally clean, conceptually has a seam.** The Green-set handoff is explicit on both sides. The seam is the Expression/Pose question from Section D — Module 1 makes an informal "emotional justification" call without owning Expression, and Module 2 owns Expression without being able to apply it.

**Module 2 → Module 3: the cleanest boundary in the system, with one unresolved branch.** The handoff (defect log + one of three state tags) is explicit and both modules describe it identically. However, Module 3's actual procedure doesn't branch on the tag value — a `REQUIRES PS`-tagged image is run through the same 8-step global+local pipeline as a `READY FOR GLOBAL EDIT` image before Module 4 ever evaluates it. Whether that's intended (full Lightroom stabilization always happens first, regardless of tag) or a gap (the tag should fast-track or filter something) isn't stated anywhere.

**Module 3 → Module 4: clean and explicit.** Module 4's entry condition names Module 3 completion outright, and Module 3's escalation rule names Module 4 as the destination. No issues found beyond the shared-responsibility note in Section E.

**Content that belongs in Module 5, not Module 4:** confirmed. Module 4's Step 3 (File setup → Layer structure → Cleanup → Liquify → Optional frequency separation → Dodge & Burn → Colour refinement → Eyes enhancement → Final sharpening → Integrity check) is Photoshop *retouching execution*, which the KB's own Module Structure assigns to Module 5. Module 4 already flagged this in its own review; this audit confirms it and adds that two specific stages in that list (Cleanup, Dodge & Burn) have directly-relevant KB rules (RET-01/02, RET-03) sitting unused in Module 5's territory.

---

## SECTION G — Architecture Risks

- **Validation loop can't close for 18 of 30 in-scope rules.** The KB's own Rule Lifecycle (Provisional → Validated via image analysis) requires a module to actually exercise a rule against an image. Eyes, Expression, Pose, Background, and the scattered singles (FOC-02, LIT-02, COMP-02, COL-02, LRW-02, PSE-03) have no module step that would ever touch them — they cannot move out of Provisional status under the system as currently built.
- **Category drift.** CAND-001/CAND-002 use "Culling" as a category, which isn't among the KB's 14 official categories. Small, but if left unresolved, candidate rules accumulate under categories the schema doesn't recognize.
- **Three-checkpoint escalation logic with no stated hierarchy** (Section E) — low risk today, but the risk grows as Modules 5–8 are added and more checkpoints potentially reference the same gate.
- **Modules 5–8 don't exist yet**, so Retouching, Quality Control, Session Consistency, and Delivery & Archive — 12 rules, and the two pending COL-02/LRW-02 candidates — are entirely outside what's been validated so far. This isn't a defect in Modules 1–4, but it bounds how much of the overall system "readiness" can mean right now.

---

## SECTION H — Recommended Actions

*(Listed as candidates for the operator's decision — none performed here.)*

1. Resolve the PSE-02 / Module 4 Return Condition wording — pick a reading and make it explicit.
2. Decide Expression's ownership — Module 1 is the candidate raised in Section D — and separately decide whether Pose, Eyes, and Background get added to Module 2's procedure or get reassigned/descoped.
3. Action or continue deferring the existing COL-02/LRW-02 → Module 7 candidate already logged in the KB.
4. Decide whether Module 2's edit-readiness tags should branch Module 3's processing, or formally confirm the uniform-pipeline behavior is intended.
5. Reconcile Module 4's Step 3 stage list with Module 5 once that module is refactored, and consider citing RET-01/02/03 at that point.
6. Resolve the "Culling" category — fold into an existing category or formally add it to the KB's category list.
7. Clarify the relationship between the three Photoshop-escalation checkpoints (Modules 2, 3, 4).

---

## SECTION I — Readiness Decision

**Is the Knowledge Base sufficiently mature?** Structurally yes — consistent schema, clear lifecycle, working candidate-tracking process (visible in its own Architecture Rules section). Substantively, partially — meaningful interpretation ambiguity (PSE-02) and category drift (Culling) remain open.

**Are Modules 1–4 sufficiently aligned?** Mostly at the boundary/handoff level, not yet at the rule-utilization level. The Module 2→3 tag-handling gap and the Expression contradiction are real alignment problems, not cosmetic ones.

**Blockers:** the Expression/Isolation contradiction (Section D/E) and the 40% overall rule-utilization rate (concentrated almost entirely in Module 2's unexercised categories) mean that running image-driven validation now would validate only a narrow slice of what the Knowledge Base claims the system evaluates — and would do so against a Module 2 whose own procedure can't honor one of its assigned categories as written.

**NOT READY FOR IMAGE VALIDATION**

Justification: the system is structurally sound enough that none of these findings require a redesign, but two of them — the Expression/Isolation contradiction and the unused edit-readiness tag — are working-method problems, not missing-detail problems, and they sit on the critical path of any image actually moving through Modules 1→4. Validating images against the system today would either silently skip Expression evaluation entirely or require violating Module 2's own isolation rule to perform it. Resolving the items in Section H's first four points would be sufficient to revisit this decision; the remaining points (categories, citations, escalation hierarchy) are lower-stakes and don't need to block a first validation pass.

