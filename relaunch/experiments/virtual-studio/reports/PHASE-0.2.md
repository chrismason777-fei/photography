# Phase 0.2 — Photographer's Companion

Version 0.2.0. All changes remain in the standalone experiment. The production Portrait Relaunch application, curriculum, photographs and deployment configuration were not changed. No commit, push or public publication was performed.

## Delivered functionality

Learn, Experiment and Shoot share one scene and configuration. Changing modes moves existing controls into appropriate collapsed groups without applying presets or resetting the light. Learn is the initial mode and Combined the initial view. All modes retain four primary sliders: position around subject, height relative to eyes, distance from face and relative power. Negative X is camera-left and positive X camera-right, as seen from behind the photographic camera looking toward the subject. Numerical XYZ and manual orientation remain in Advanced. Primary slider ranges expand to represent positions entered through Advanced rather than clipping the displayed value.

Learn prioritises guidance and lighting targets. Experiment exposes the existing secondary groups, with technical details collapsed. Shoot puts personal recipes, shortlist filtering and previous/next recall ahead of secondary settings. Face direction and feathering remain one expandable section away. Equipment, camera, background, exposure and diagnostics remain available. The independently scrolling controls keep the preview visible in landscape; lower controls can require scrolling on smaller landscape screens.

The inspection camera starts closer. An approximate torso, stool and stand provide scale. These are inspection-layer geometry, with no shadow casting or portrait illumination contribution. Existing normal/translucent/outline equipment modes remain. Top and side pads now show the subject, camera, background, source, direction, floor or eye reference and a half-metre grid. Pads and rendered source share the same position; there is no second configuration.

Background presets provide black, dark grey, mid grey, light grey and white, plus a custom colour. They change the actual plane material. Distance moves the background plane behind the face in scene units, from 0.3 to 3 metres. Fixed exposure remains independent of power and ambient. Four background exercises describe controlled material, separation, spill and shadow experiments, including limitations.

## Personal recipes and Shoot reference

Recipes save the complete photographic configuration, lighting-style association, source position and manual/automatic aiming, feathering, modifier, head orientation, camera position/framing, exposure, ambient, background and relevant quality settings. Records have stable UUIDs, schema version, names, notes and dates. Inspection viewpoint and operating mode are excluded. Rendered thumbnails are captured from the actual portrait framebuffer; no generated portrait reference is used.

Recall, explicit update, reset, save as new, rename, duplicate and confirmed delete are implemented. Temporary slider changes do not write to saved recipes. Built-in targets remain separate. Favourites and upcoming-shoot flags drive a flexible shortlist, with previous/next controls; when none are marked, Shoot initially displays all recipes.

The expandable Shoot reference shows current measurements, top/side arrangement, direction and feathering, background, physical equipment notes and independent home/studio practice status. Saved virtual previews and local actual photographs can be viewed alongside one another. Home/studio checkboxes, dates, equipment, physical power, measurements, camera settings, observations, differences, confidence and adjustments are manually recorded. Saving does not establish physical validation or competence. Simulated power is never converted to an actual flash setting.

Local photographs can be added and removed. Imports are decoded, reduced to at most 1600 pixels on the longest edge and stored as JPEG at quality 0.85, without EXIF metadata. This is a reference tool, not archival image storage or editing. Originals are not modified. Keep original photographs separately.

## Persistence, backups and updates

The experiment uses IndexedDB `virtual-portrait-studio`, database version 1, with its own recipe store. It does not open the production database. Configuration and backup schemas are versioned independently of application version. No existing experiment recipe database existed before this phase, so no migration of prior records is required. The validator accepts the earlier optional inspection-equipment field but new recipes omit it. No data-clearing update step exists.

Complete JSON export includes rendered previews, practice records and local photographs. Import is limited to 75 MB and validates record IDs, metadata, configuration fields/ranges, image formats and decoded image content before writes. The preview reports duplicate IDs and requires explicit confirmation. Duplicates may be skipped or copied with new IDs; neither option silently overwrites existing records. Appends use an atomic IndexedDB transaction. A safety export is available before import. Invalid imports leave the library unchanged. Browser storage can be evicted or cleared: regularly export to independent storage, especially before changing host or deployment path. An export from one origin can be imported on another; browser-local records do not automatically follow a new origin.

The version 0.1.1 release mechanism is retained: installed version/build display, launch and manual checks, immutable release assets, deployment manifest and fully precached replacement worker. An update does not force a reload. Open the offered new version deliberately after saving current work. Old release caches are retained for open pages; cache pruning is deferred, so repeated releases can increase storage use. No second update mechanism or production deployment identity was introduced.

## Actual validation

`verify-companion.py` uses Chromium/SwiftShader at 1180 × 820 with touch emulation and a nested `/studio/` path. It verifies:

- Mode changes leave the full configuration identical; exactly four primary sliders, hidden technical controls and no horizontal document overflow.
- Black/grey/white and near/distant backgrounds at fixed exposure, with actual rendered captures and recorded configuration states.
- Full-state recipe save/recall, nonblank rendered thumbnail and pixel-identical before-save/after-recall portrait captures.
- Temporary edits remain unsaved; explicit update, rename, duplicate, confirmed deletion and shortlist navigation.
- Independent manual home/studio status, local photograph inclusion, complete export, invalid import rejection and skip/copy duplicate restore.
- Persistence after reload and offline startup under the nested path.
- An actual second production build deployed at the same origin and path. Manual update detection offers the new build; after opening it, every existing recipe and photograph record is byte-for-byte unchanged.

`check-companion-extra.py` targets the running private preview for photograph removal, emulated touch positioning, inspection-camera independence, an actual Rembrandt target capture and the built-in movement diagnostic. These are browser tests, not physical iPad or Safari tests. See `phase-0.2/measurements.json`, `performance.txt` and captures. The update fixture uses isolated synthetic test records; no personal user data was used or added to the deployment package.

## Rendering observations and limits

The existing Three.js sampled-light architecture, skin material, automatic aim, feathering, camera independence and limited head orientation remain. This phase did not add a renderer, additional active photographic lights or new human assets. A narrower, lower Rembrandt starting target was tried, but a convincing illuminated cheek triangle is not photographically validated. Presets remain labelled illustrative lighting targets.

Actual near/far captures show the lit white plane becoming darker farther away and changing cast-shadow placement at fixed exposure. Background material changes affect the plane without changing subject illumination. The renderer has direct light and cast shadows, but no physically simulated background bounce onto the subject. Ambient is a separate user control and is not modified to imitate reflected light. Four sampled lights can produce visibly stepped or overlapping background shadow edges. That artefact is educationally significant: it is not the penumbra of a real continuous softbox. More samples improve approximation at a GPU cost. This phase does not establish calibrated flash exposure, faithful skin scattering or a physically accurate softbox.

The mannequin-like bald MakeHuman bust remains useful for geometric investigation but lacks photographic skin, hair, eyebrows and eyelashes. Future appropriately licensed assets must supply those features without baked directional shading. No custom hair work or new accessory acquisition was undertaken.

The movement benchmark reported **1.1–1.5 FPS (5 frames per short run)** in Combined view at 812 × 536 CSS pixels, DPR 1, four 512² shadow maps and 37,160 bust triangles. This CPU/software-rendered run does not meet the interaction target. The earlier Phase 0.1 software result was approximately 1.3 FPS; differing host load and very short samples do not establish a meaningful regression. Performance results are software-rendered Cloud Chromium observations, not evidence of iPad Air performance or attainment of 30 FPS. The existing adaptive resolution and sample-quality controls remain. Recipe reference maps/photos are refreshed only while their detail panel is open to avoid unnecessary image work during manipulation. Actual iPad Safari and sustained on-device interaction still need Product Owner testing.

## Decisions made

- Use a fixed 4:5 portrait viewport in all workspace layouts so layout changes do not alter photographic framing or recipe thumbnails. Camera FOV and distance remain distinct controls.
- Default to Learn, retain Combined, and expose advanced functionality through collapsible groups.
- Store local reference photos as resized JPEG, and restore additively with explicit duplicate policies.
- Keep approximate inspection body/stool separate from photographic rendering.
- Retain the renderer and label its limitations rather than imply validated photographic accuracy.

## Release and deployment

Run `python3 build.py` from this experiment (pinned local Three.js dependency required). It writes `dist/`, version/build manifest, service worker precache and `virtual-studio-static.zip`. All runtime modules, model, textures and licences are local. ZIP contents belong at the root of the existing **experiment** host/path; never replace the production Portrait Relaunch deployment. Preserve that experiment origin/path for local-data continuity. Future releases increment `package.json` version and run the same build; content also changes the build identifier automatically.

No GitHub publication is included. The existing owner-only Cloud preview on port 3000 serves `dist/`. Open the version-specific launch link provided in the completion reply to identify the new build and bypass a cached older root page. GitHub Pages deployment remains a separate approved action. Required licence details are in `ASSET-LICENCES.md`.

## Practical iPad test

1. Open the version-specific browser link and confirm **0.2.0**. Switch Learn → Experiment → Shoot and confirm light position and portrait stay unchanged.
2. In Learn, use the four primary controls. Open top/side pads and check that dragging follows the source. Try portrait-only and Combined.
3. In Experiment, keep exposure fixed and compare black/white backgrounds, then near/far separation. Observe direct spill/shadow differences; do not expect reflected fill on the face.
4. Save a named recipe. Change power temporarily, then Reset saved. Add a favourite/shortlist flag, actual practice notes and an optional local photograph.
5. In Shoot, recall and step through shortlisted recipes. Open the compact reference. Save a modified recipe as new, then explicitly update a different saved recipe.
6. Export a backup; test import with duplicate skipping. Reload, and then reopen offline after precaching. Confirm recipes and photographs remain.
7. Run the movement diagnostic at 1/4/9 samples, recording device/iPadOS, selected view, resolution and responsiveness. Test several minutes during real use.

## Next step

Continue targeted rendering refinement and physical comparison before production integration. Background and recipe workflows are usable experimental features; realistic facial materials, credible Rembrandt geometry, continuous-source shadow quality and measured iPad performance remain unresolved. No Product Owner approval is needed for routine private testing; production integration and public deployment require a subsequent explicit instruction.
