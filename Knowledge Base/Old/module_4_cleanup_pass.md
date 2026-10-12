# Module 4 — Photoshop Escalation: Final Cleanup Pass

**Reviewed against:** Module 5 — Photoshop Retouching (current), Knowledge Base v1.1
**Nature of this document:** analysis and recommended edits only. The live Module 4 file has not been modified — see Section E for how to proceed.

---

## SECTION A — Items to Remove

None. Every piece of Module-5-owned content currently in Module 4 is referenced from elsewhere within the module — B.3's stage list is referenced by C-5, and A.1/A.2 are referenced from inside B.3. Deleting any of them outright (with nothing left in their place) would leave a dangling reference in whatever remains. Each candidate below is therefore handled as a Replace or a Convert-to-reference, not a silent removal.

---

## SECTION B — Items to Replace

**Item B-1**

> "**Not exercised:** **PSE-03** (Photoshop work preserves non-destructive layer history — adjustment layers, smart objects, masks — rather than flattening early). Nothing in this source addresses non-destructive practice explicitly, though the numbered layer-folder structure (A.2) implies a layer-based approach. Flagged in Section C."

**Disposition:** Replace.

**Replacement text:**
> "**PSE-03** (Photoshop work preserves non-destructive layer history — adjustment layers, smart objects, masks — rather than flattening early) is owned by Module 4 but operationalised in Module 5, where its TRIGGER condition ("any Photoshop retouching session") is actually met — see Module 5, C-4."

---

**Item B-2**

> "**Gap — PSE-03 not exercised.** As noted in Section B, non-destructive layer practice isn't addressed in this source. The layer-folder structure (A.2) suggests it's assumed, not stated. Worth making explicit once Module 5 (Photoshop Retouching) — where the actual layer work happens — is refactored."

**Disposition:** Replace.

**Replacement text:**
> "**Resolved — PSE-03 now operationalised in Module 5.** Module 5 (Photoshop Retouching) has since been created and makes PSE-03 explicit at C-4 (non-destructive layer stack preserved throughout retouching execution). Module 4 itself does not perform retouching work and has no further action to take on this rule beyond ownership."

---

**Item B-3**

> "**Structural observation, not a conflict:** Step 3's 10-stage list (File setup → Layer structure → Cleanup → Liquify → Optional frequency separation → Dodge & Burn → Colour refinement → Eyes enhancement → Final sharpening → Integrity check) describes Photoshop *retouching execution* — which, per the KB's Module Structure, is owned by **Module 5 (Photoshop Retouching)**, not Module 4 (Photoshop Escalation). I've kept it here since the source explicitly placed it under this module's workflow sequence and removing it would mean deleting content rather than restructuring it. Flagging for when Module 5 is refactored: that module will likely cover this same ground in more detail, and the two should be reconciled then (either Module 4 keeps a one-line pointer to Module 5, or Module 5 cross-references this list rather than restating it)."

**Disposition:** Replace.

**Replacement text:**
> "**Resolved — reconciled with Module 5.** Module 5 (Photoshop Retouching) has been created and now owns the full execution detail (expanded into Cleanup, Healing, Clone work, Liquify, Frequency Separation, Dodge & Burn, Colour Refinement, Eye Enhancement, Sharpening, and Retouching Integrity Checks — see Module 5, B.1–B.8). Step 3 in this module has been converted to a one-line pointer; the file setup and layer organisation mechanics (formerly A.1/A.2) have moved to Module 5, A.1–A.2."

---

**Item B-4**

> "**Knowledge Base references used in this module:** PSE-01, PSE-02 (owned by Module 4, both now explicitly reflected — see C-1 and C-4). PSE-03 not exercised (see Section C). Inbound reference: LRW-03 (owned by Module 3) — the rule that triggers entry into this module."

**Disposition:** Replace.

**Replacement text:**
> "**Knowledge Base references used in this module:** PSE-01, PSE-02 (owned by Module 4, both explicitly reflected — see C-1 and C-4). PSE-03 (owned by Module 4, operationalised in Module 5 — see Module 5, C-4). Inbound reference: LRW-03 (owned by Module 3) — the rule that triggers entry into this module."

---

## SECTION C — Items to Convert to References

**Item C-1**

> "**A.1 — File setup configuration**
> - File format for Photoshop work: TIFF
> - Bit depth: 16-bit
> - Colour space: ProPhoto RGB"

> "**A.2 — Layer organisation**
> - Organise work using the numbered layer-folder structure: 01–06 (folder contents as defined in the existing Photoshop methodology — not detailed further in the source document for this module)."

**Disposition:** Convert to cross-reference (both items, one combined replacement).

**Replacement text:**
> "*Photoshop session configuration (file format/bit depth/colour space, and layer organisation) is owned by Module 5 — see Module 5, A.1–A.2.*"

---

**Item C-2**

> "**B.3 — Step 3: Photoshop Processing**
> Once inside Photoshop, follow these stages in exact order (constraint: C-5):
> 1. File setup (A.1: TIFF, 16-bit, ProPhoto RGB)
> 2. Layer structure (A.2: 01–06 folders)
> 3. Cleanup
> 4. Liquify
> 5. Optional frequency separation
> 6. Dodge & Burn
> 7. Colour refinement
> 8. Eyes enhancement
> 9. Final sharpening
> 10. Integrity check
>
> *Note: stages 3–10 describe Photoshop retouching execution, which is owned by Module 5 per the KB's Module Structure — see Section C.*"

**Disposition:** Convert to cross-reference.

**Replacement text:**
> "**B.3 — Step 3: Photoshop Retouching Execution**
> Once escalated, retouching execution proceeds per Module 5 (Photoshop Retouching), B.1–B.8. Module 4 does not define or duplicate that sequence."

---

**Item C-3**

> "**C-5 — No-Deviation Constraint (Photoshop Stage Order)**
> Once inside Photoshop, the defined stage order (B.3) must be followed exactly — no reordering or skipping."

**Disposition:** Convert to cross-reference.

**Replacement text:**
> "**C-5 — No-Deviation Constraint (Photoshop Stage Order)**
> Once inside Photoshop, the stage order defined in Module 5 (B.1–B.8) must be followed exactly — no reordering or skipping."

---

**Out of strict scope, flagged incidentally (not itemized above):** Section A's own refactoring-summary narrative — specifically the bullet beginning "Unlike Module 3, this source *does* contain genuine interface/configuration mechanics..." and the "Preserved:" line's mention of "the 10-stage Photoshop processing list" — will read as historically inaccurate once Items C-1 and C-2 above are applied. These are commentary about a past refactoring decision, not content "owned by Module 5" themselves, so they weren't put through the Remove/Replace/Convert test above. Worth a footnote update when this cleanup is applied, but they're a different kind of edit than the rest of this pass.

---

## SECTION D — Resulting Module 4 Structure

After applying Sections B and C, Module 4 would read structurally as:

- **Header + Revision note** — unchanged, plus (optionally) a second revision note for this cleanup pass.
- **SECTION A — Refactoring Summary** — unchanged except the incidental footnote noted above.
- **SECTION B — Knowledge Base Alignment Review** — PSE-01 bullet unchanged; PSE-02 bullet unchanged; PSE-03 bullet updated (Item B-1).
- **SECTION C — Potential Rule Conflicts** — the now-resolved PSE-02 note stays as-is (already resolved in the prior pass); Items B-2 and B-3 update the two remaining open notes to "Resolved."
- **SECTION D — Refactored Module**
  - **LAYER A** — single pointer line replacing A.1/A.2 (Item C-1).
  - **LAYER B** — B.0, B.1, B.2 unchanged; B.3 replaced with a one-line pointer (Item C-2); B.4 unchanged.
  - **LAYER C** — C-1, C-2, C-3, C-4 unchanged; C-5 updated to point at Module 5 (Item C-3); closing KB-references line updated (Item B-4).

Escalation logic (C-1), exclusion criteria (C-2), the locked-scope boundary rule (C-3), the return condition (B.4), the Lightroom/Photoshop boundary rule (C-4), and the PSE-01/PSE-02 implementations are untouched by any item above.

**Note on C-3:** "Locked Scope (What Photoshop Is Responsible For)" lists technique names that overlap with Module 5's stage names (cleanup, Liquify, frequency separation, Dodge & Burn). It was deliberately *not* included above — C-3 defines the Lightroom/Photoshop boundary (what general category of work belongs to Photoshop at all), which the task asked to preserve, while Module 5 defines execution detail for that same category. Different level of abstraction, not a duplicate.

---

## SECTION E — Final Recommendation

Four items replace stale "open/flagged" commentary with resolved cross-references (Section B), and three items convert duplicated execution content into pointers at Module 5 (Section C). Nothing here touches escalation criteria, exclusion criteria, the return condition, the Lightroom/Photoshop boundary rule, or the PSE-01/PSE-02 implementations — all of those are confirmed unchanged in Section D.

This document is the analysis only; the live Module 4 file hasn't been edited. Let me know if you'd like these seven items applied directly.

**MODULE 4 SHOULD BE UPDATED**

