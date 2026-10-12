# Portrait Photography Knowledge Base v1.1

## Status: Operational

### Purpose

This Knowledge Base is the authoritative rule repository for the Portrait Photography Operating Manual.

It contains standards, decision rules, thresholds, constraints, and validation criteria used across Modules 1–8.

The Knowledge Base does not contain workflow procedures. Procedures belong inside the modules themselves.

The purpose of the Knowledge Base is to prevent the same logic from being repeatedly recreated across multiple modules and to ensure consistency throughout the editing system.

## Knowledge Base Maintenance

When a rule is revised:

- Do not delete the original rule immediately.
- Mark the previous rule as Deprecated or Superseded.
- Record the replacement rule ID where applicable.
- Update LAST VALIDATED when a rule is confirmed through image analysis

---

## Module Structure

### Module 1
Import & Culling

### Module 2
Diagnostic Scan

### Module 3
Lightroom Edit Pipeline

### Module 4
Photoshop Escalation

### Module 5
Photoshop Retouching

### Module 6
Quality Control

### Module 7
Session Consistency

### Module 8
Delivery & Archive

---

## Knowledge Base Categories

- Focus
- Eyes
- Expression
- Pose
- Lighting
- Composition
- Background
- Colour
- Lightroom Workflow
- Photoshop Escalation
- Retouching
- Quality Control
- Session Consistency
- Delivery & Archive

Categories are organisational groupings only and do not imply module ownership.

---

## Rule Lifecycle

### Provisional
A rule that has been adopted but has not yet been validated against a sufficient number of portrait analyses.

### Validated
A rule that has been repeatedly confirmed through image analysis and practical editing sessions.

### Deprecated
A rule that has been superseded, contradicted by evidence, or is no longer considered useful.

### Superseded
A rule that has been replaced by a newer and more accurate rule.

---

## Rule Schema

Each rule should use the following structure:

RULE ID

CATEGORY

RULE

TRIGGER

IMPACT

STATUS

OWNING MODULE

DISCOVERED IN

LAST VALIDATED

NOTES

---

## Default Values

Unless otherwise specified:

STATUS: Provisional

DISCOVERED IN: Knowledge Base v1.0

LAST VALIDATED: Not Yet Validated

NOTES: None

OWNING MODULE: As specified in rule entry

---

## Rule Management Principles

1. Rules are evidence-driven.

2. New rules should originate from image analysis, workflow review, or repeated editing observations.

3. Rules should remain concise and operational.

4. Rules should be challenged regularly rather than assumed to be permanently correct.

5. Modules consume rules from the Knowledge Base; modules do not own the underlying logic.

6. The Knowledge Base is the single source of truth for decision-making criteria across the entire portrait workflow system.

---

## 1. Focus

**FOC-01**
- CATEGORY: Focus
- RULE: Critical focus must lock on the near eye in single-subject portraits, regardless of pose orientation.
- TRIGGER: Subject's face is at an angle to camera (3/4 or profile-leaning shots).
- IMPACT: A soft far eye is acceptable; a soft near eye renders the image unusable regardless of other technical merit.
- OWNING MODULE: Module 2

**FOC-02**
- CATEGORY: Focus
- RULE: Focus plane must account for aperture; eyes-only sharpness is required when shooting wider than f/2.8.
- TRIGGER: Aperture wider than f/2.8 with standard headshot framing.
- IMPACT: At wide apertures, depth of field cannot cover both eyes on an angled head, so eye selection must be deliberate, not automatic.
- OWNING MODULE: Module 2

**FOC-03**
- CATEGORY: Focus
- RULE: An image is only "in focus" by this standard if eyelash micro-contrast is visible at 100%; apparent sharpness without lash detail is treated as a soft frame.
- TRIGGER: Evaluating focus accuracy at full resolution.
- IMPACT: Prevents passing frames that look sharp at thumbnail size but fail under print or client scrutiny.
- OWNING MODULE: Module 2

---

## 2. Eyes

**EYE-01**
- CATEGORY: Eyes
- RULE: Catchlights must sit above the pupil's centre-line, never below it.
- TRIGGER: Any frontal or 3/4 lighting setup with a visible eye.
- IMPACT: Catchlights below centre create a tired or hollow look regardless of exposure or expression quality.
- OWNING MODULE: Module 2

**EYE-02**
- CATEGORY: Eyes
- RULE: Sclera (eye white) colour must not drift warmer than a mild bluish-white relative to skin; yellow or red tint is treated as a colour fault.
- TRIGGER: Reviewing colour grade or skin-tone adjustments.
- IMPACT: Off-colour sclera reads as illness or poor processing even when skin tones are otherwise correct.
- OWNING MODULE: Module 2

**EYE-03**
- CATEGORY: Eyes
- RULE: Asymmetry between the two eyes (size, openness, gaze) is acceptable only up to the point it doesn't disrupt perceived eye contact with the viewer.
- TRIGGER: Candid or low-energy frames where one eye is more closed than the other.
- IMPACT: Sets the threshold between natural asymmetry (keeper) and distracting flaw (reject).
- OWNING MODULE: Module 2

---

## 3. Expression

**EXP-01**
- CATEGORY: Expression
- RULE: A genuine expression is defined by visible engagement of the muscles around the eyes, not by mouth shape alone.
- TRIGGER: Selecting the "best expression" from a burst sequence.
- IMPACT: Prevents selecting a technically-smiling but emotionally flat frame.
- OWNING MODULE: Module 1

**EXP-02**
- CATEGORY: Expression
- RULE: Micro-expressions (mid-blink, mid-laugh, mid-word) are disqualifying regardless of how flattering the rest of the frame is.
- TRIGGER: Burst-mode selection.
- IMPACT: Protects against delivering frames that look subtly "off" to a client even when the flaw is hard to articulate.
- OWNING MODULE: Module 1

**EXP-03**
- CATEGORY: Expression
- RULE: Expression consistency across a delivered set matters more than peak intensity in any single frame.
- TRIGGER: Building a final gallery from multiple expressions or poses.
- IMPACT: Wildly inconsistent emotional tone reads as disjointed even if each individual frame is strong.
- OWNING MODULE: Module 1

---

## 4. Pose

**POS-01**
- CATEGORY: Pose
- RULE: The neck must show at least subtle separation from the shoulder line; full compression ("turtle neck") is a fault, not a style choice.
- TRIGGER: Shoulders squared to camera, or hands raised near the face.
- IMPACT: One of the most common flaws clients notice without being able to name it.
- OWNING MODULE: Module 2

**POS-02**
- CATEGORY: Pose
- RULE: A hand in the front third of the frame's depth must be turned to show an edge or back-of-hand angle, never flattened directly toward the lens.
- TRIGGER: Any pose placing a hand close to camera.
- IMPACT: Flat-on hands appear disproportionately large and pull attention from the face.
- OWNING MODULE: Module 2

**POS-03**
- CATEGORY: Pose
- RULE: Weight must be visibly shifted onto one leg/hip in standing poses; even weight distribution is treated as a posing fault.
- TRIGGER: Full-length or 3/4-length standing portraits.
- IMPACT: Even weight distribution produces a stiff, static silhouette.
- OWNING MODULE: Module 2

---

## 5. Lighting

**LIT-01**
- CATEGORY: Lighting
- RULE: Key-to-fill ratio must preserve visible shadow detail on the face's shadow side; pure black shadow with no detail is a fault unless explicitly art-directed.
- TRIGGER: Any single-key or key+fill setup.
- IMPACT: Lost shadow detail cannot be recovered in post without introducing noise or flattening the image.
- OWNING MODULE: Module 2

**LIT-02**
- CATEGORY: Lighting
- RULE: Light direction is judged by nose-shadow placement, not overall brightness; a nose shadow crossing the lip is disqualifying.
- TRIGGER: Light positioned above and to the side of the face.
- IMPACT: This artifact is highly visible to clients even without any photography knowledge.
- OWNING MODULE: Module 2

**LIT-03**
- CATEGORY: Lighting
- RULE: Specular highlights on skin are acceptable up to the point they clip to pure white with no texture; beyond that, it's an exposure/lighting fault.
- TRIGGER: Hard or modified-hard light, outdoor midday light.
- IMPACT: Clipped specular highlights are unrecoverable and read as "blown out" in print.
- OWNING MODULE: Module 2

---

## 6. Composition

**COMP-01**
- CATEGORY: Composition
- RULE: Headroom and lead space scale with focal length and crop tightness; they are not a fixed margin.
- TRIGGER: Any crop decision during selection or editing.
- IMPACT: Fixed-margin habits produce awkward headroom on tight crops and wasted space on wide ones.
- OWNING MODULE: Module 2

**COMP-02**
- CATEGORY: Composition
- RULE: Joints (elbows, knees, wrists, ankles) must not fall exactly on the frame edge.
- TRIGGER: Any crop or in-camera framing decision.
- IMPACT: Joint-edge cropping is a classic amateur tell and reads as accidental rather than deliberate.
- OWNING MODULE: Module 2

**COMP-03**
- CATEGORY: Composition
- RULE: The strongest compositional element (eyes, or hands if eyes aren't visible) must align with a thirds intersection or the frame's dominant negative-space anchor; dead-centring is valid only as a deliberate symmetry choice.
- TRIGGER: Final crop/composition decision.
- IMPACT: Unintentional centring reads as compositionally unconfident.
- OWNING MODULE: Module 2

---

## 7. Background

**BG-01**
- CATEGORY: Background
- RULE: Background elements brighter than the subject's skin tone within the same tonal zone are a distraction fault unless used as deliberate framing.
- TRIGGER: Background with specular or bright elements within one stop of the subject's key light.
- IMPACT: Pulls the viewer's eye away from the subject, undermining the portrait's purpose.
- OWNING MODULE: Module 2

**BG-02**
- CATEGORY: Background
- RULE: Background blur quality is judged by highlight-shape consistency, not blur amount; irregular ("onion ring") bokeh is a lens/aperture flag, not a post-production fix.
- TRIGGER: Wide-aperture shooting with point-light backgrounds.
- IMPACT: Distracting bokeh shapes compete with the subject even when correctly out of focus.
- OWNING MODULE: Module 2

**BG-03**
- CATEGORY: Background
- RULE: Background colour must sit at least one perceptible step from the subject's skin tone on the colour wheel, or be intentionally complementary; near-identical hues are a separation fault.
- TRIGGER: Colour grading or background selection at capture/edit.
- IMPACT: Subject visually merges with background, weakening separation regardless of focus or exposure.
- OWNING MODULE: Module 2

---

## 8. Colour

**COL-01**
- CATEGORY: Colour
- RULE: Skin-tone hue must stay within the subject's established acceptable range; global mood grades take secondary priority to skin correction.
- TRIGGER: Any global white balance or colour grade adjustment.
- IMPACT: Skin tone accuracy is the attribute clients are most sensitive to, even subconsciously.
- OWNING MODULE: Module 3

**COL-02**
- CATEGORY: Colour
- RULE: Grading direction (warm/cool, desaturated/vibrant) must stay consistent within one delivered set, unless distinct "looks" are explicitly delivered as separate sets.
- TRIGGER: Editing multiple images from the same session for one gallery.
- IMPACT: Inconsistent grading across a gallery reads as unfinished or careless curation.
- OWNING MODULE: Module 7

**COL-03**
- CATEGORY: Colour
- RULE: Saturation adjustments are evaluated against skin first; global pushes that clip skin into an oversaturated orange/red band are a fault even if other colours improve.
- TRIGGER: Any saturation/vibrance adjustment.
- IMPACT: Oversaturated skin is one of the fastest ways to make an edit look unprofessional or artificial.
- OWNING MODULE: Module 3

---

## 9. Lightroom Workflow

**LRW-01**
- CATEGORY: Lightroom Workflow
- RULE: Global adjustments (white balance, exposure, tone curve) must be settled before any local/masked adjustment is applied.
- TRIGGER: Start of any Lightroom edit session.
- IMPACT: Local adjustments made before global correction become invalid and must be redone.
- OWNING MODULE: Module 3

**LRW-02**
- CATEGORY: Lightroom Workflow
- RULE: A single base setting/preset is established per session and applied before per-image refinement, not built from scratch per image.
- TRIGGER: Editing more than one image from the same session.
- IMPACT: Per-image-from-scratch editing is the leading cause of inconsistent tone across a gallery.
- OWNING MODULE: Module 7

**LRW-03**
- CATEGORY: Lightroom Workflow
- RULE: A need for object removal, reshaping, frequency separation, or compositing is itself the signal to escalate to Photoshop — not a reason to push a Lightroom slider past its intended range.
- TRIGGER: Adjustment can't be achieved with global, local, or profile-based Lightroom tools.
- IMPACT: Forcing extreme slider values degrades quality (haloing, banding) where Photoshop would be clean.
- OWNING MODULE: Module 3

---

## 10. Photoshop Escalation

**PSE-01**
- CATEGORY: Photoshop Escalation
- RULE: Escalation is triggered by task type (removal, reshaping, compositing, frequency-based retouching), not by how important the image is.
- TRIGGER: Any edit requiring pixel-level, layer-based, or non-destructive structural change.
- IMPACT: Keeps the escalation decision objective and prevents skipping it under delivery pressure.
- OWNING MODULE: Module 4

**PSE-02**
- CATEGORY: Photoshop Escalation
- RULE: Once an image is escalated, further structural adjustments to that element stay in Photoshop; returning to Lightroom for global tone is fine, but not for the escalated element itself.
- TRIGGER: Mid-edit decision after a Photoshop round-trip.
- IMPACT: Prevents Lightroom global changes from undoing or clashing with precise Photoshop retouching.
- OWNING MODULE: Module 4

**PSE-03**
- CATEGORY: Photoshop Escalation
- RULE: Photoshop work preserves non-destructive layer history (adjustment layers, smart objects, masks) rather than flattening early.
- TRIGGER: Any Photoshop retouching session.
- IMPACT: Allows revision requests without a full re-edit from the original file.
- OWNING MODULE: Module 4

---

## 11. Retouching

**RET-01**
- CATEGORY: Retouching
- RULE: Skin retouching must preserve visible texture appropriate to the subject's age at final viewing size; texture-free skin is an over-retouch fault.
- TRIGGER: Any frequency separation, healing, or smoothing pass.
- IMPACT: Plastic/over-smoothed skin is the most common client complaint and undermines perceived authenticity.
- OWNING MODULE: Module 5

**RET-02**
- CATEGORY: Retouching
- RULE: Permanent or semi-permanent features (moles, scars, asymmetries) are not removed by default; removal requires explicit instruction.
- TRIGGER: Any retouching decision involving a distinguishing facial feature.
- IMPACT: Unrequested removal of identity-defining features is a frequent source of client dissatisfaction.
- OWNING MODULE: Module 5

**RET-03**
- CATEGORY: Retouching
- RULE: Dodge and burn must follow the light direction established at capture; contouring that contradicts the original light is a fault.
- TRIGGER: Any local exposure sculpting on the face.
- IMPACT: Contouring against the original light source creates a visibly uncanny result even to untrained viewers.
- OWNING MODULE: Module 5

---

## 12. Quality Control

**QC-01**
- CATEGORY: Quality Control
- RULE: Final QC requires inspection at both 100% pixel zoom and full-fit zoom; passing at only one is an incomplete check.
- TRIGGER: Before marking any image delivery-ready.
- IMPACT: 100%-only checks miss compositional/colour issues; full-fit-only checks miss retouching artifacts and focus errors.
- OWNING MODULE: Module 6

**QC-02**
- CATEGORY: Quality Control
- RULE: Edge and corner inspection (clone-stamp halos, liquify distortion, sensor dust) is mandatory and independent of subject inspection.
- TRIGGER: Final pass before export.
- IMPACT: Edge artifacts are the most commonly missed defect, since attention naturally centres on the subject.
- OWNING MODULE: Module 6

**QC-03**
- CATEGORY: Quality Control
- RULE: Hero/cover/primary marketing images require a second, independent review; the editor's own review alone is insufficient for that subset.
- TRIGGER: Image is designated as cover, hero, or primary marketing frame.
- IMPACT: Single-reviewer blind spots are costlier on high-visibility images.
- OWNING MODULE: Module 6

---

## 13. Session Consistency

**SC-01**
- CATEGORY: Session Consistency
- RULE: Lighting setup, white balance reference, and camera settings established at session start are the baseline all later edits are measured against — not each frame's individually-judged ideal.
- TRIGGER: Multi-setup or multi-hour sessions.
- IMPACT: Editing each frame to its own local ideal produces a delivery set that doesn't feel cohesive.
- OWNING MODULE: Module 7

**SC-02**
- CATEGORY: Session Consistency
- RULE: A deliberate deviation from session baseline (different background/lighting mood) must be flagged at capture time so it's edited as an intentional variant, not corrected back toward consistency by default.
- TRIGGER: Setup changes mid-session.
- IMPACT: Without flagging, edit time is wasted forcing consistency onto frames never meant to match.
- OWNING MODULE: Module 7

**SC-03**
- CATEGORY: Session Consistency
- RULE: Skin-tone reference is calibrated once per session and reused across all of that session's edits, rather than re-judged per image.
- TRIGGER: Start of editing for a session.
- IMPACT: Per-image colour judgement without a fixed reference is the leading cause of skin-tone drift across a gallery.
- OWNING MODULE: Module 7

---

## 14. Delivery & Archive

**DEL-01**
- CATEGORY: Delivery & Archive
- RULE: Delivered files are evaluated in the colour space/rendering intent of their final use case (web/sRGB vs print/Adobe RGB or CMYK), not solely in the editing colour space.
- TRIGGER: Export step for any final delivery.
- IMPACT: An image correct in ProPhoto/Adobe RGB can shift visibly when viewed in sRGB-only contexts (most client devices).
- OWNING MODULE: Module 8

**DEL-02**
- CATEGORY: Delivery & Archive
- RULE: The original RAW and a layered master file (PSD/TIFF with retouching layers) are both archived; archiving only the flattened export is an incomplete archive.
- TRIGGER: End of any paid or client-facing session.
- IMPACT: Without the layered master, future revisions or reprints require a full re-edit from scratch.
- OWNING MODULE: Module 8

**DEL-03**
- CATEGORY: Delivery & Archive
- RULE: File naming and folder structure encode session date and subject identifier consistently across all outputs, not ad hoc per delivery.
- TRIGGER: Any export, archive, or delivery action.
- IMPACT: Inconsistent naming is the primary cause of lost or misattributed files in long-term archives.
- OWNING MODULE: Module 8

## Candidate Rules

These rules have been identified during module review but have not yet been validated through image analysis

CAND-001

CATEGORY: Culling

RULE:
Images containing the wrong subject should be rejected during culling.

STATUS:
Proposed

DISCOVERED IN:
Module 1 Refactor

CAND-002

CATEGORY: Culling

RULE:
Images with unusable framing should be rejected during culling.

STATUS:
Proposed

DISCOVERED IN:
Module 1 Refactor

## Architecture Rules

Architecture Review Candidate #1

COL-02
LRW-02

Possible owner:
Module 7