# Module 2 — Diagnostic Scan: Refactor Output

**Aligned to:** Portrait Photography Knowledge Base v1.1
**Module identity (per KB Module Structure):** Module 2 — Diagnostic Scan

---

## SECTION A — Refactoring Summary

> Note: this prompt's "Additional Guidance" section still references Module 1 (it wasn't updated for this module). The equivalent logic for Module 2 is the inverse of Module 1's restriction: Module 2 *is* the image-analysis module, so fully exercising Focus, Eyes, Lighting, Composition, and Background content here is correct — that's its job, per KB v1.1's Module Structure.

**Changed:**
- Reorganised into Layer A / B / C using the same numbering convention established for Module 1 (A.x interface mechanics, B.0 session setup + B.1–B.8 process steps, C-x decision rules) — establishing this as the shared template going forward.
- Pulled the procedure's actual decision logic — the "exact order, no skipping" instruction, the three Non-Negotiable Operational Rules, the severity tier definitions, and the edit-readiness criteria — out of narrative prose and into Layer C as discrete, named rules. In the original, these were stated as standalone blocks interleaved with the step-by-step instructions; they're now clearly separated from the steps that feed them.
- Separated each step's specific worked example (the descriptive passages referencing particular reference images — the blazer, the ribbed top, etc.) from the generic, repeatable instruction. Examples are now explicitly labelled "Example," so a future session isn't read as needing to literally find a dark brown blazer.
- Tagged each Layer B step with the KB category it corresponds to (e.g. "Focus, Eyes" on Step 3), satisfying the terminology-alignment requirement.
- Added explicit KB cross-references wherever the existing logic already matched a KB rule (see Section B).

**Preserved:**
- All six diagnostic steps, their fixed order, and every interface mechanic (`D`, `Tab`, `F8`, `L L`, `I`, `J`, `Spacebar`/click, `R`, `C`, `N`).
- All three Non-Negotiable Operational Rules, the LOW/MEDIUM/HIGH severity tiers with their original examples, and the three edit-readiness state tags with their criteria.
- Every worked example from the source document — relocated, not deleted.

**Why this is an improvement:** the decision logic (severity thresholds, readiness tags, the no-edit/isolation/zoom constraints) was previously load-bearing prose sitting inside the same paragraphs as the steps that produce its inputs. A future change to, say, the severity definitions no longer requires touching the six-step sequence, and the sequence can be revised without redefining what counts as LOW vs. HIGH.

---

## SECTION B — Knowledge Base Alignment Review

**Relevant KB categories (all owned by Module 2 per KB v1.1's Module Structure):** Focus, Eyes, Expression, Pose, Lighting, Composition, Background.

**Rules actually exercised by the current procedure:**
- **FOC-01, FOC-03** — Step 3 (Focus Integrity).
- **LIT-01, LIT-03** — Step 1 (Global Exposure).
- **COMP-01, COMP-03** — Step 6 (Composition).

**Forward-pointing references (owned by later modules, cited here only because this module's output feeds that decision):**
- **LRW-03, PSE-01** (owned by Module 3 / Module 4) — back the Lightroom-vs-Photoshop call inside Step 6, when frame-perimeter cleanup is flagged.
- **Colour category** (owned by Module 3) — Step 5 *detects* localised colour issues; the correction itself happens in Module 3, not here.

**No alignment required:** Lightroom Workflow and Photoshop Escalation beyond the one pointer above, Retouching, Quality Control, Session Consistency, Delivery & Archive — none of these govern a diagnostic-scan-only module.

**Significant gap (see Section C):** Module 2 owns the *entire* Focus, Eyes, Expression, Pose, Lighting, Composition, and Background categories under KB v1.1, but the current procedure exercises only a subset of that ownership.

---

## SECTION C — Potential Rule Conflicts

**No direct contradictions found** between the module and Knowledge Base v1.1.

**Coverage gap — the main finding.** A meaningful share of what KB v1.1 assigns to Module 2's ownership has no corresponding step in the current procedure:

| KB Category | Rules | Coverage |
|---|---|---|
| Focus | FOC-01, FOC-03 | Covered — Step 3 |
| Focus | FOC-02 (aperture-dependent eye-sharpness threshold) | Not addressed |
| Eyes | — | Not addressed — Step 3 checks sharpness only |
| &nbsp;&nbsp;↳ | EYE-01 (catchlight position) | Not addressed |
| &nbsp;&nbsp;↳ | EYE-02 (sclera colour) | Not addressed |
| &nbsp;&nbsp;↳ | EYE-03 (eye asymmetry threshold) | Not addressed |
| Expression | EXP-01, EXP-02, EXP-03 | No corresponding step exists anywhere in this module |
| Pose | POS-01, POS-02, POS-03 | No corresponding step exists anywhere in this module |
| Lighting | LIT-01, LIT-03 | Covered — Step 1 |
| Lighting | LIT-02 (nose-shadow direction) | Not addressed |
| Composition | COMP-01, COMP-03 | Covered — Step 6 |
| Composition | COMP-02 (joint-on-frame-edge) | Not addressed |
| Background | BG-01, BG-02, BG-03 | Not addressed directly — Step 4 (Tonal Structure) is adjacent in spirit but tests subject/background tonal merging, not brightness distraction, bokeh shape, or colour-wheel separation |

I haven't added steps to close this gap — doing so would mean redesigning the workflow, which is outside this refactor's scope. This is flagged as a decision for you: either (a) extend the procedure in a future revision to cover Expression, Pose, and the missing Eye/Lighting/Composition/Background rules, or (b) reassign those rules' OWNING MODULE, since right now the Knowledge Base assigns Module 2 ownership for checks this module doesn't actually perform.

**Assumptions requiring future validation (judgment calls with no exact KB rule backing):**
- Step 2's "is this background colour shift intentional or a white-balance discrepancy between setups" call is close in spirit to COL-01 but not a precise match (COL-01 is owned by Module 3 and concerns post-correction hue range, not pre-edit WB discrepancy detection).
- Step 4's "subject/background tonal merging" call is close in spirit to BG-01/BG-03 but not a precise match (those rules concern brightness and colour-wheel separation, not luminance/value merging).

Both are left as module-local judgment calls rather than force-fit to a KB citation that doesn't quite apply — same treatment as Module 1's unbacked "wrong subject/framing" condition.

---

## SECTION D — Refactored Module

### LAYER A — Interface Layer

**A.1 — Workspace setup**
- Enter Develop module: `D` (or Window → Module → Develop)
- Hide both panel groups: `Tab`
- Reveal/hide right-hand technical panels: `F8`
- Lights Out mode (blacks out the UI wrapper): `L L`

**A.2 — Metadata logging mechanics**
- Reveal panels temporarily: `Tab`
- Navigate to the right-hand Metadata panel
- Set the panel's field dropdown to **Large Caption** or **Default**
- Type the structured defect list directly into the Caption field for the active image

**A.3 — Exposure overlay mechanics**
- Cycle the screen overlay until camera metadata and filename display in the top-left: `I`
- Activate Clipping Indicators / view the Histogram: `J`
- Highlight clipping displays as a red overlay; shadow clipping displays as a blue overlay

**A.4 — Zoom mechanics**
- Toggle 1:1 zoom at the clicked point: `Spacebar` / click
- Return to Fit View: `Spacebar`

**A.5 — Crop overlay mechanics**
- Display the Crop Overlay grid (view only, does not commit a crop): `R`

**A.6 — Multi-image view mechanics (restricted — see C-4)**
- Compare View: `C`
- Survey View: `N`

---

### LAYER B — Process Layer

**B.0 — Session Setup**
1. Enter Develop module (A.1: `D`).
2. Hide panels for a clean diagnostic canvas (A.1: `Tab`); optionally engage Lights Out (A.1: `L L`) for a neutral viewing field.
3. Reveal technical panels as needed during assessment (A.1: `F8`).
4. Configure metadata logging for the session (A.2).

**B.1 — Step 1: Global Exposure Check** *(KB category: Lighting)*
1. Cycle the overlay to display metadata/filename (A.3: `I`).
2. Activate clipping indicators / check the histogram (A.3: `J`).
3. Identify highlight clipping (red overlay) — see C-7.
4. Identify shadow clipping (blue overlay) and judge whether it's intentional low-key or a defect — see C-7.

*Example: a soft key light produced a red highlight flag at the bridge of the nose and cheeks — the call was whether skin retained texture, not whether the flag appeared at all. A dark blazer against a dark backdrop triggered a large blue shadow flag — the call was whether that represented an intentional low-key choice or a defect needing exposure recovery.*

**B.2 — Step 2: White Balance Assessment** *(KB category: Colour — detection only; correction is owned by Module 3)*
1. View the Temp/Tint values in the Basic panel. Observe only — do not adjust (constraint: C-3).
2. Identify in-frame elements that should read as neutral.
3. Scan those elements for unwanted colour casts (e.g. green/magenta shift from ambient bounce).
4. On multi-setup sessions, judge whether a background colour shift between setups is intentional or a WB discrepancy — see C-9.

*Example: a pale blue/white garment was checked for green/magenta contamination from studio bounce light; a grey backdrop was checked across three frames for an unexplained shift from cool slate to warm charcoal.*

**B.3 — Step 3: Focus Integrity Check** *(KB category: Focus, Eyes)*
1. Toggle to 1:1 zoom by clicking directly on the subject's leading eye (A.4) — do not scroll to other areas of the frame (constraint: C-5).
2. Inspect the iris, eyelashes, and catchlights of that eye for pixel-level sharpness — see C-8.
3. Compare the leading eye's sharpness against the natural falloff across hair and shoulders.
4. Flag any drift of the focal plane away from the eye (e.g. to the nose tip or ear).

*Example: on a tight, shallow-depth-of-field crop, the leading eye was confirmed pin-sharp and free of micro-motion blur, with no drift toward the nose or ear.*

**B.4 — Step 4: Tonal Structure Scan** *(adjacent to KB category: Background — no exact rule, see Section C)*
1. Return to Fit View (A.4).
2. Squint slightly to read broad light/dark structure rather than fine detail.
3. Evaluate whether the subject separates cleanly from the background in tonal value.
4. If subject and background merge tonally, flag for local dodge/burn or background masking in Module 3.

*Example: a dark hairline against a lighter grey wall showed strong separation; a dark blazer risked merging into shadowed background areas in the lower-left of frame.*

**B.5 — Step 5: Colour Behaviour Scan** *(KB category: Colour — detection only)*
1. Stay in Fit View.
2. Scan skin from highlights through midtones into shadow zones.
3. Identify localised colour inconsistencies — flush/redness, sallow undertones, casts at garment-skin boundaries.
4. Note any colour channel reading over-saturated or unbalanced, to inform whether the eventual Module 3 fix will be global or localised.

*Example: increased redness around cheeks/nose, cooler tones under the eyes, and a colour cast where a dark blazer met the neckline were the kinds of localised variation flagged.*

**B.6 — Step 6: Composition Re-evaluation** *(KB category: Composition)*
1. Display the Crop Overlay grid (A.5) — view only, do not adjust crop boundaries.
2. Check left/right negative space balance — see C-10.
3. Evaluate eye placement against the grid's structural lines — see C-10.
4. Scan the frame perimeter for clutter (e.g. flyaway hair).
5. Decide whether perimeter cleanup is achievable in Lightroom or requires Photoshop escalation — see C-11.

*Example: a wider frame was checked for negative-space balance; a tighter crop was checked for where the eyes crossed the upper-third line; all reference frames were scanned for flyaway hair near the eyes or mouth line that would need precision Photoshop cleanup rather than a Lightroom fix.*

**B.7 — Issue Logging**
1. After completing all 6 steps for an image, reveal panels (A.2: `Tab`).
2. Navigate to the Metadata Caption field (A.2).
3. Type a structured defect list, tagging each defect's severity (criteria: C-1).

**B.8 — Edit Readiness Determination**
1. Based on the highest severity level logged for the image, append the corresponding state tag to the metadata log (criteria: C-2).
2. Do not proceed to any slider adjustment until the state tag is written (constraint: C-3).

---

### LAYER C — Decision Rules Layer

**C-1 — Severity Classification Thresholds**
- **LOW:** minor variances correctable with global sliders (Basic / Tone Curve). *Example: a slightly dark overall exposure correctable with a global lift.*
- **MEDIUM:** localised anomalies requiring brush, linear gradient, or radial masking — not correctable globally without damaging the rest of the frame. *Example: a one-sided shadow lift needed to preserve skin detail on the shadowed side of a face.*
- **HIGH:** major structural or texture defects threatening usability, or requiring advanced pixel reconstruction. *Example: fine flyaway hair looping across the eyes or mouth, needing precision cleanup.*

**C-2 — Edit Readiness State Criteria**
- **[READY FOR GLOBAL EDIT]** — LOW severity only; focus accurate, exposure balanced, skin colour uniform.
- **[REQUIRES STRATEGIC ATTENTION]** — MEDIUM severity present; requires local masking before any global slider work.
- **[REQUIRES PS]** — HIGH severity present; mandatory Photoshop round-trip for advanced cleanup, hair work, or frequency separation.
- No image proceeds to slider adjustment until one of these three tags has been written to the metadata log.

**C-3 — No-Edit Constraint (Strict)**
No slider adjustments — exposure, white balance, or otherwise — during the diagnostic phase. Adjusting while scanning destroys the evaluator's baseline reference, making it impossible to separate original capture defects from self-introduced changes.

**C-4 — Absolute Isolation Constraint**
Each image is evaluated as an independent asset against an absolute standard. Compare View and Survey View (A.6) are not used during the diagnostic scan — side-by-side comparison introduces relative bias, grading images against each other rather than against a fixed standard.

**C-5 — 1:1 Zoom Restriction**
Pixel-level zoom is reserved for focus verification (the eyes) and skin-texture analysis only. Do not use 1:1 zoom to inspect background or empty space.

**C-6 — Inspection Sequence Order Constraint**
The six diagnostic steps run in fixed order: Exposure → White Balance → Focus → Tonal Structure → Colour → Composition. Skipping or reordering is not permitted — exposure and white-balance perception distort how sharpness, contrast, and skin tone read in every step that follows.

**C-7 — Highlight/Shadow Clipping Judgment**
Highlight clipping (red overlay) is evaluated against **KB LIT-03**. Shadow clipping (blue overlay) is evaluated against **KB LIT-01** — a large blocked-shadow area is acceptable only if it's a deliberate low-key choice; otherwise it's a defect requiring exposure recovery.

**C-8 — Focus Defect Threshold**
The leading eye must be pin-sharp at the pixel level (iris, eyelashes, catchlights) — **KB FOC-01, FOC-03**. Drift of the focal plane to a feature other than the eye (nose, ear) is a flagged defect.

**C-9 — White Balance Neutral-Reference Judgment**
In-frame elements expected to read neutral are checked for colour cast. Across a multi-setup session, a background colour shift between setups must be judged as either an intentional choice or a discrepancy before logging it as a defect. *(No KB rule currently covers this directly — see Section C above.)*

**C-10 — Composition Reference**
Negative-space balance and eye-to-grid placement are evaluated against **KB COMP-01** and **COMP-03**.

**C-11 — Photoshop Escalation Trigger (Composition)**
If frame-perimeter cleanup (e.g. flyaway hair) cannot be achieved with Lightroom's global or local tools, that is itself the signal to flag the image for Photoshop — **KB LRW-03, PSE-01**. The task type alone is the trigger; the image does not need to already carry a HIGH severity tag from elsewhere for this to apply.

**Knowledge Base references used in this module:** FOC-01, FOC-03, LIT-01, LIT-03, COMP-01, COMP-03 (owned by Module 2); LRW-03, PSE-01 (owned by Module 3/4, referenced as a forward pointer only).

