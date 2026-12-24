# Virtual Portrait Studio Phase 0.1

The isolated experiment now opens in combined portrait and studio view with photographer-oriented controls. Continue rendering refinement before production integration. The interaction can support practical light-placement learning, while model fidelity and finite-source shadow accuracy still need validation.

## Interaction and cameras

The main sliders move the light around the subject, change floor height, change face distance, alter relative power and set modifier width/height. Readouts report floor height, eye-relative height, face distance, horizontal angle and dimensions from the actual scene. Full X/Y/Z, angular distance and manual source rotation remain under Advanced.

Automatic aim defaults to the face. Upper body and an adjustable target are available. The adjustable target has horizontal/height controls and a visible marker in inspection views. Horizontal and vertical feathering offsets survive changes of position. Disabling automatic aim preserves the absolute selected source direction. An explicit Aim at face action resets offsets.

Top and side positioning pads provide a large light handle. The top pad changes horizontal position and depth. The side pad changes depth and floor height. Pointer capture keeps a drag attached to the pad, and its events are independent of inspection-camera controls. Precise sliders provide the alternative for ambiguous spatial movement. The technical translation gizmo remains opt-in under Advanced.

Perspective, Top, Side, Front, Portrait and Combined buttons share one scene. Reset view returns the inspection camera to perspective. Orbit, pan and zoom apply in perspective inspection. The portrait camera has separate position and field-of-view controls, aims toward the face, and can reset its composition. Distance changes perspective while field of view changes framing. Expand portrait enlarges its workspace while keeping lighting controls accessible. Return to combined restores inspection.

Normal, translucent and outline equipment modes affect the modifier's inspection-only mesh. The emission samples are separate scene lights. The shadow-casting human mesh and light geometry are unaffected. Browser comparisons found pixel-identical portrait output across the three equipment modes and across inspection viewpoint changes.

## Model and material work

The existing MakeHuman adult Asian female morph and 37,160-triangle bust remain the foundation. A MeshPhysicalMaterial now uses restrained dielectric specular response, procedural roughness variation and subtle micro bump. The numerical texture contains no directional shading. The skin still lacks anatomical albedo detail, authored normal maps and measured roughness. The lower torso uses a neutral material region with a softened colour transition. It is an appearance approximation without garment geometry.

The CC0 MakeHuman core brown-eye atlas was acquired from the same pinned revision used for the base mesh. Only the iris region is sampled with UV coordinates. The shallow curved iris surfaces were placed just in front of the ocular surface and combined with restrained clearcoat. Texture detail improves the previous flat irises, but the inserts remain anatomically simplified. Reflections follow the sampled scene lights and can produce several small highlights. A convincing rectangular softbox catchlight remains unresolved.

Head turn, chin raise/lower and slight tilt deform the actual bust vertices around a neck pivot with smooth transition weights. Eye components follow that rotation. Ranges are limited to ±25° turn, ±10° chin and ±8° tilt. The approach approximates neck deformation and lacks a fitted facial/neck rig. It supports exploring short/broad relationships, but needs visual review at the extremes. The automatic face aim uses the fixed neutral face-centre reference, so extreme head changes can require a small manual target adjustment.

The official MakeHuman asset website returned HTTP 403. The core repository supplies no brows or hair meshes in the inspected tree, only clear placeholders and deformation targets. Hair, brows, eyelashes, detailed lips and a realistic skin texture set remain gaps. Supply a redistribution-cleared adult head-and-shoulders GLB with its albedo/normal/roughness textures, fitted eyes and hair away from the face, or specific MakeHuman-compatible accessories with their per-asset licence files. No such accessory is bundled without verified rights.

The existing Three.js SubsurfaceScatteringShader was inspected. It expects a thickness map and uses a custom approximate translucency shader. No validated thickness map was acquired. The current material therefore has no subsurface-scattering term. Adding uncalibrated translucency would obscure whether shadow changes are correct.

## Lighting and controlled comparisons

The sampled rectangular emitter architecture is retained. Four shadow-casting spots approximate visibility across the modifier. One and nine samples remain available for diagnosis and detail. Physical width and height change sample positions, total power is shared across samples, source rotation changes emission direction, and distance changes per-sample falloff. This produces finite-source effects at a modest pass count. It also produces discrete shadow edges and multiple specular points. Source cone weighting, PCF filtering, shadow bias and unmodelled room bounce limit photographic accuracy.

The controls expose render exposure, source power and ambient separately. Exposure defaults to 1 with constant ACES tone mapping and sRGB output. The distance, power and size comparison series use the same material, head, camera, ambient and exposure within each series. Short and broad use the same head turn with different source sides. Presets can be edited and reset. Low-key additionally changes background and ambient as a deliberate tonal configuration.

| Actual capture series | Variables changed | What the comparison can establish |
|---|---|---|
| frontal / rembrandt / split | Source geometry and modifier preset | Different directional facial illumination. Rembrandt's triangle remains an unvalidated target. |
| short / broad | Source side, identical turned head | The camera-visible cheek relationship changes through actual 3D geometry. Fine pattern classification remains unvalidated. |
| distance-0.75 / distance-1.5 | Distance with same small modifier and fixed relative output | Face brightness increases when closer. A large finite source need not obey an exact inverse-square ratio at all distances. |
| power-0.3 / power-1.2 | Relative power at fixed source geometry | Face brightness increases independently of exposure. |
| size-0.18 / size-0.55 / size-1.1 | Width and proportional height with fixed centre and power | Sampled shadow transitions change. Total face brightness also changes slightly. |
| size-0.18 / matched-0.55 / matched-1.1 | Dimensions plus relative output adjusted to similar mean face brightness | Better isolates shadow-edge differences from overall brightness. Mean matching uses a fixed face crop, not calibrated radiometry. |

Measurements and exact scene states are retained in phase-0.1/measurements.json. The comparison images are browser screenshots of the rendered scene. They are never substituted into the renderer. The size comparisons demonstrate changed visibility, but no objective penumbra width or accuracy against a photographed reference has been established. Eye-socket shadows, nose occlusion, jaw/neck shading and backdrop shadows respond dynamically. Bias artefacts and stepped boundaries remain visible and should not be taught as real softbox behaviour.

All eight curriculum styles are available as editable 3D lighting targets with contextual guidance. Short and broad describe the illuminated side of a turned face and can combine with nose-shadow patterns. Low-key describes tonal treatment. The target labels avoid claims that a preset angle guarantees the intended pattern. Loop and butterfly remain particularly dependent on the actual nose and eyelid geometry.

## Performance and validation

The renderer remains event-driven when static. During slider movement, optional adaptive resolution reduces the pixel ratio to 0.75, restoring the device-capped ratio after 300 ms of inactivity. Shadow sample quality is manually selected. Automatic shadow sample switching is deferred because shader recompilation can introduce stalls. The diagnostics show rendering resolution, shadow sample count, WebGL API, CPU command-submission time, recent interaction cadence and the repeatable movement-test throughput. CPU submission time is not GPU execution time.

Automated Chromium runs use Linux SwiftShader software WebGL. Performance numbers in phase-0.1/performance.txt cannot predict M1 iPad performance. Physical Safari and Home Screen measurements remain the Product Owner's device test. The browser test verifies automatic aim mathematics, preserved feather offsets, disabled automatic aim, all camera viewpoints, portrait invariance across equipment modes, drag-pad positioning, camera-distance changes, expanded portrait access, brightness response, size comparisons, and offline startup at a nested project path.

### Result classification

| Area | Status |
|---|---|
| Simplified controls, automatic aiming, persistent feathering | Demonstrated in browser tests |
| Direct pad manipulation and camera independence | Demonstrated with automated browser pointer input; physical iPad touch still needs review |
| Inspection-only equipment visibility | Demonstrated with identical portrait pixels |
| Distance, relative output and modifier size response | Demonstrated directionally; quantitative photographic equivalence remains unvalidated |
| Limited head movement | Implemented on 3D geometry and exercised by short/broad presets; natural anatomy partly demonstrated |
| Skin, iris and neutral torso appearance | Partially demonstrated; finished portrait realism remains incomplete |
| Eight photographic patterns | Editable targets implemented; photographic classification remains unvalidated |
| Static build and nested-path offline loading | Demonstrated |
| Sustained 30 fps on the intended iPad | Unvalidated |
| Hair, brow/lash, realistic skin acquisition | Blocked at the asset website; specific required files described above |

## iPad test procedure

1. Open the private preview online and verify Phase 0.1 appears. Close other experiment windows and reopen if the previous worker is still active.
2. Start in Combined. Move left/right, height and distance. Confirm the face stays lit while the modifier follows it. Add feathering and move again.
3. Open the touch pads and drag their large markers. Check that the inspection camera remains still.
4. Change inspection viewpoint and equipment visibility. Confirm the portrait remains unchanged. Expand portrait and continue adjusting the light.
5. Compare the three main lighting targets, then Short and Broad. Try small/large modifier and near/far at fixed power and exposure. Watch actual shadow edges.
6. Run the movement test, record its diagnostics, then move the light for one minute. Compare four and nine samples, and adaptive resolution on/off. Record iPadOS version and Safari versus Home Screen mode.
7. Reload offline after the first complete load to check local assets. Report artefacts, touch failures or context loss after backgrounding.

Continue with **A, rendering refinement**. Priorities are realistic skin and eye integration, dependable finite-source shadow softness, head/neck visual review and physical iPad frame measurements. Investigate an alternative shadow technique only if those measurements expose a consequential limitation. Production integration should follow photographic and device validation.

Choices made during refinement include the restricted head ranges, translucent equipment default, four shadow samples, procedural micro-surface response and a neutral torso colour region. These are reviewable prototype defaults. This phase packages the standalone experiment and does not commit or publish it.

### Measured comparisons

In the final controlled run, mean display-space luminance in the fixed face crop rose from 88.25 at 1.5 m to 139.65 at 0.75 m. Increasing relative output from 0.3 to 1.2 raised the same statistic from 63.44 to 128.30. At fixed centre and output, widths 0.18, 0.55 and 1.1 m yielded 114.58, 113.65 and 108.55. The brightness-matched medium and large versions reached 116.83 and 111.92, within roughly 2.4% of the small source's crop mean. These are tone-mapped image measurements, not radiometric exposure calibration or proof of a shadow-softness law.

The final three-second four-sample Combined test measured 1.3 fps with CPU SwiftShader at 1180 × 820, DPR 1 and an 812 × 536 CSS pixel render area. This is a software-renderer observation. No physical iPad performance claim is made.

Rendered comparison files are phase-0.1/portrait-comparison.png, modifier-comparison.png, brightness-matched-modifiers.png, distance-comparison.png and short-broad-comparison.png. All are assembled from the actual browser captures without altering the underlying rendered lighting.

The additional browser pass used Chromium touch emulation for a pad tap and confirmed that it changed source position without moving the portrait camera. It exercised the remaining three lighting selectors and chin/tilt controls. These checks complement the mouse-pointer drag test, and do not establish physical iPad touch behaviour.
