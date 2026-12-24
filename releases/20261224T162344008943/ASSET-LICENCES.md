# Individual pose asset provenance — release 1.3.0

The Product Owner supplied Portrait-Relaunch-17-Poses.zip for integration. Its manifest identifies ChatGPT-generated fictional model images cropped from a 17-panel reference sheet. These are AI-generated educational illustrations, not experimentally verified photographs. No external stock, regeneration, image transformation or inferred stock licence was used. All 17 original PNGs are preserved byte-for-byte, including number markers and the complete two-frame Look-down reveal sequence.

Associations use an exact manifest pose-name match to the existing stable pose ID. All 17 names match uniquely; no unresolved associations. Bundled pose mappings remain separate from IndexedDB records so personal images and custom curriculum edits are not replaced. The previous six family images are no longer displayed as individual pose references. Eight lighting images remain unchanged.

| Stable pose ID | Manifest pose | PNG file | Dimensions | Bytes | Source caveat |
|---|---|---|---:|---:|---|
| POSE-ST-01 | Angled standing base | 01-angled-standing-base.png | 255 × 312 | 84,902 | Feet not visible; weight shift is illustrative. |
| POSE-ST-02 | Soft folded arms | 02-soft-folded-arms.png | 253 × 312 | 85,149 | Illustrative AI-generated reference. |
| POSE-ST-03 | Hands at pockets | 03-hands-at-pockets.png | 252 × 312 | 88,321 | Illustrative AI-generated reference. |
| POSE-SL-01 | Angled stool lean | 04-angled-stool-lean.png | 252 × 312 | 97,601 | Feet not visible. |
| POSE-SL-02 | Stool chin rest | 05-stool-chin-rest.png | 252 × 312 | 94,985 | Illustrative AI-generated reference. |
| POSE-SL-03 | Stool side turn | 06-stool-side-turn.png | 245 × 312 | 90,593 | Feet not visible. |
| POSE-CH-01 | Angled chair base | 07-angled-chair-base.png | 255 × 293 | 95,031 | Feet not visible. |
| POSE-CH-02 | Chair forward engagement | 08-chair-forward-engagement.png | 253 × 293 | 96,849 | Hands are loosely joined rather than resting separately on thighs. |
| POSE-WA-01 | Wall lean | 09-wall-lean.png | 252 × 293 | 91,401 | Feet not visible; wall distance cannot be assessed. |
| POSE-WA-02 | Wall shoulder turn | 10-wall-shoulder-turn.png | 252 × 293 | 97,426 | Illustrative AI-generated reference. |
| POSE-TB-01 | Table hands | 11-table-hands.png | 252 × 293 | 93,829 | Hands overlap rather than being separated. |
| POSE-TB-02 | Table thoughtful lean | 12-table-thoughtful-lean.png | 245 × 293 | 89,818 | Illustrative AI-generated reference. |
| POSE-CU-01 | Angled close portrait | 13-angled-close-portrait.png | 278 × 279 | 106,335 | Illustrative AI-generated reference. |
| POSE-CU-02 | Lean-in close portrait | 14-lean-in-close-portrait.png | 277 × 279 | 110,112 | Illustrative AI-generated reference. |
| POSE-CU-03 | Over-shoulder return | 15-over-shoulder-return.png | 276 × 279 | 107,384 | Illustrative AI-generated reference. |
| POSE-CU-04 | Look-down reveal | 16-look-down-reveal.png | 395 × 279 | 156,870 | Two-frame expression sequence; shoulder orientation also changes. |
| POSE-CU-05 | Quiet profile | 17-quiet-profile.png | 283 × 279 | 105,581 | Illustrative AI-generated reference. |

The image notes appear beside the references. In particular, feet are absent in several poses, chair-forward hands are joined, table-hands overlap, and shoulder orientation changes between the two Look-down reveal frames. The written instructions remain unchanged. The source PNGs are small; enlargement preserves aspect ratio but adds no photographic detail.

## Earlier base-family and lighting-sheet provenance (historical)

The register below describes the earlier six-family-image release; its absence of 17 individual references is superseded by this release. Lighting provenance remains applicable.

# Asset provenance — approved AI references (release 1.2.0)

Source: Product Owner-supplied AI-generated photographic reference sheet.
Generation source: ChatGPT image generation, as supplied by the Product Owner.
Subject: fictional adult Asian female model. Product Owner approval: granted.
Intended use: educational visual references in this application, including public static deployment.
Technical validation: illustrative only. These are not stock photography, actual people photographed during a lesson, or experimentally verified lighting results. No stock licence or third-party photographer attribution is asserted.

The original PNG is 1536 × 1024. `reference-assets.json` records its SHA-256, exact crop rectangles, final dimensions and sizes. Fourteen crops exclude captions, semi-transparent caption bands and divider lines. They use the original pixels, without scaling, distortion, retouching or generation. WebP encoding is lossless. The composite's caption bands cover parts of bodies/furniture: cropping cannot recover those hidden pixels. Some hair and limbs were already clipped in the source. Enlarging cannot reveal detail absent from the source.

## Lighting targets

The eight images map by stable lighting ID to rembrandt, loop, butterfly, split, short, broad, soft-frontal and low-key. Each is the shared illustrative objective for its home and studio guides, not evidence that either configuration produced the image. Visible cautions are displayed with the target:

- Rembrandt: cheek triangle is not cleanly isolated.
- Loop: nose-to-cheek shadow separation is soft.
- Butterfly: under-nose shadow is faint.
- Split: contrast suggests the style but division is not strictly half-face.
- Short/broad: face/cheek relationships are approximate; use the written geometry and inspect actual cheeks.
- Soft frontal: gentle illumination retains slight asymmetry.
- Low-key: demonstrates tonal intent, not a distinct nose-shadow pattern.

The technically correct written criteria and equipment instructions are retained.

## Base-pose references

Standing, stool, chair, wall, table and close-up each have one family-level image. The 17 named variations retain their instructions and transitions; no claim is made that the six family photos demonstrate every variation. Standing feet, seated lower legs and some furniture are absent or obscured in the composite. The chair example uses the chair back; wall contact/foot placement are not fully established. Family limitations appear in the detail view. There are no separate male examples or 17 specific-variation photographs in this supplied sheet.

User-uploaded references stay local and remain distinct from these bundled base illustrations. The original mentorship photographs are not included. No external stock images were requested, downloaded or generated for this release. Abstract app icons and instructional SVG diagrams remain original application assets.

## Extracted asset dimensions and sizes

| Asset | Pixels | Bytes |
|---|---:|---:|
| assets/lighting/rembrandt.webp | 380 × 279 | 88,826 |
| assets/lighting/loop.webp | 379 × 279 | 89,260 |
| assets/lighting/butterfly.webp | 378 × 279 | 84,878 |
| assets/lighting/split.webp | 376 × 279 | 85,880 |
| assets/lighting/short.webp | 380 × 266 | 83,658 |
| assets/lighting/broad.webp | 379 × 266 | 84,428 |
| assets/lighting/soft-frontal.webp | 378 × 266 | 85,698 |
| assets/lighting/low-key.webp | 376 × 266 | 77,698 |
| assets/posing/standing.webp | 252 × 250 | 48,128 |
| assets/posing/stool.webp | 251 × 250 | 52,990 |
| assets/posing/chair.webp | 246 × 250 | 52,630 |
| assets/posing/wall.webp | 249 × 250 | 57,128 |
| assets/posing/table.webp | 248 × 250 | 54,530 |
| assets/posing/close-up.webp | 246 × 250 | 55,112 |

# Virtual Portrait Studio integration — release 1.4.0

The integrated source in `src/virtual-studio/` is the maintained successor to the frozen Phase 0.2 prototype. No new human geometry or outside accessory was acquired during integration. The following assets are copied byte-for-byte from that completed implementation.

| Asset | Provenance and redistribution rights | Treatment |
|---|---|---|
| `virtual-studio/assets/bust.glb` | MakeHuman core `base.obj` and `asian-female-young.target`, revision `a8bc2d54ff0ac92e78ff71431b1023eda42bf482`; separately licensed graphical assets under CC0 1.0, upstream licence sections C and D. The "young" macro is the adult preset, distinct from baby/child presets. | Adult Asian female morph, cropped/smoothed head-and-shoulders surface; 37,160 triangles. Source geometry unchanged from Phase 0.2. SHA-256 `5102968ed54b2516b6be6315ebcfc0daff8a923e4401a890f1bb074cacf1b9bf`. CC0 text bundled. |
| `virtual-studio/assets/brown-eye.png` | MakeHuman core `makehuman/data/eyes/materials/brown_eye.png` at the same pinned revision, covered by the same graphical-asset CC0 declaration. | Original texture bytes retained (SHA-256 `4659691c7295ad6206c78b003e5fd0e5f91dcd53032fa914a229bb48cabe424b`). A renderer material tint reduces red chroma; no fixed highlights or directional shadows added. |
| `virtual-studio/vendor/` | Three.js 0.183.2, MIT. The full MIT notice accompanies the local modules. | Pinned renderer, loader, controls and required utility modules copied from the tested prototype release. No external runtime CDN. |
| Skin material, roughness/micro-bump numerical texture, approximate ocular inserts, neutral shirt colour region | Authored in the experiment | Preserved physical material response and procedural surface variation. Not a photographic skin scan. |
| Studio floor, background, modifier, stand, stool/torso inspection geometry, pad diagrams and interface | Authored in the experiment/integration | No proprietary simulator source, stock imagery or additional model assets. |
| Saved recipe previews and user-supplied photographs | Rendered or supplied locally by the user | Private IndexedDB records and explicit backups only. Never bundled in source or deployment assets. |

Pinned upstream evidence: [licence](https://github.com/makehumancommunity/makehuman/blob/a8bc2d54ff0ac92e78ff71431b1023eda42bf482/LICENSE.md), [base mesh](https://github.com/makehumancommunity/makehuman/blob/a8bc2d54ff0ac92e78ff71431b1023eda42bf482/makehuman/data/3dobjs/base.obj), [adult morph](https://github.com/makehumancommunity/makehuman/blob/a8bc2d54ff0ac92e78ff71431b1023eda42bf482/makehuman/data/targets/macrodetails/asian-female-young.target), [eye texture](https://github.com/makehumancommunity/makehuman/blob/a8bc2d54ff0ac92e78ff71431b1023eda42bf482/makehuman/data/eyes/materials/brown_eye.png).

MakeHuman application code is AGPL; only its separately CC0-licensed graphical derivatives are included. Neither MakeHuman nor Blender program code is distributed. No hair, brow, lash, scanned skin, fitted clothing or additional third-party accessory has been acquired, so there is no licence claim for those absent assets. Future accessories require their own asset-level redistribution evidence. The existing approved AI-generated lighting and individual pose references above remain unchanged and separate from live 3D rendering.
