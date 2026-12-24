# Portrait Relaunch 1.4.0 — Virtual Portrait Studio integration

## Scope and implementation

The latest completed Phase 0.2 implementation is integrated into the main application. There was no new Phase 0 investigation, renderer replacement, curriculum rewrite, tracker migration, commit, push or publication. The historical prototype in `relaunch/experiments/virtual-studio/` is unchanged. Future maintained rendering source is `relaunch/app/src/virtual-studio/`; it is copied once from that completed baseline and adapted for the main shell, storage and updates. There is one integrated renderer implementation and one main application deployment, not two running simulators.

Main navigation adds **Virtual Studio**, **My Lighting Recipes** and **Shoot**, next to My Plan, Develop, Posing and Lighting Lab. My Plan remains the default. The studio opens independently of activities. Lighting Lab's eight style cards and guides open the corresponding preset; masterclass and relevant flash/rehearsal activities have the same action. Natural-light activities do not imply that this single-flash simulator can simulate window or outdoor illumination. The original activity can be reopened from the studio. Recipes can link to activity IDs and appear in activity details and relevant lighting guides. Links do not complete activities or change assessments.

## Retained operating modes and controls

Learn, Experiment and Shoot use the same scene state. Learn includes the approved lighting photograph, explicitly labelled as an AI-generated illustrative target, next to concise recognition guidance; the live scene is separate. Expand the guide for the original home/single-strobe studio instructions and physical practice stages. The reference enlarges using the existing viewer. All eight targets map to live presets, including soft frontal → the renderer's `frontal` ID.

Experiment retains precise position, modifier dimensions, automatic face/body/custom-target aiming, feathering, head direction, camera distance/FOV, background, exposure, ambient, advanced XYZ/manual orientation/gizmo, diagnostics and adaptive quality. Four primary controls remain visible: around the subject, relative eye height, face distance and relative power. They are arranged in a compact two-by-two group. Recipe administration and reset actions collapse in Shoot. Light direction and face direction remain readily expandable. Advanced capability has not been removed.

Shoot opens directly from the main navigation. Recipes, favourites and upcoming-shoot shortlist, previous/next recall and the large portrait/combined views remain. Its expandable reference provides current top/side arrangement, measurements, modifier/background, aiming and feathering, actual physical equipment notes, manually recorded experience and virtual/practice-photo comparison. It is a flexible shortlist, not a required shooting sequence. Opening Posing does not reset or discard the current lighting configuration.

## Rendering architecture and resource lifecycle

The tested Three.js 0.183.2 WebGL 2 architecture is retained. The renderer runs in one same-origin embedded document to isolate its established controls, DOM and CSS from the main application; it is not an independent installation or storage system. Main-app navigation, persistence and updates remain outside that document. There is no simulator service worker, separate update mechanism, external runtime API or CDN.

No Three.js engine, model or WebGL context is initialized until the studio is opened. The main worker precaches all release assets, including those files, to support reliable offline use; caching bytes is distinct from executing the engine. A single rendering context is retained across app navigation so returning from Posing is immediate. Hidden scenes stop scheduling renders and cancel a movement benchmark. Four repeated navigation cycles are checked for a single iframe/canvas and identical configuration. Scene geometry/materials/textures, controls, shadow lights and renderer have page-exit cleanup. Keeping one bounded context in memory is a deliberate choice rather than rebuilding the model on every navigation. Application restarts recover the last configuration from local state.

## Asian female model and assets

The adult Asian female MakeHuman morph bust from Phase 0.2 is preserved byte-for-byte, with 37,160 triangles. It is the only compatible human GLB in the existing relaunch source; no higher-quality fitted hair, brows, lashes or scanned skin assets exist there. The procedural roughness/micro-bump material, neutral shirt colour region, neck/shoulder geometry, eye inserts and pinned brown-eye texture are retained. The overly red iris response is reduced through a restrained material tint; the source texture bytes are unchanged. Programmatic preset selection was corrected to update the visible selector and saved style ID as well as the actual scene.

This remains a bald, visibly synthetic model. It is not photorealistic. Skin microstructure is procedural, not a scanned skin/normal texture set; shirt appearance is a colour region, not a fitted garment. Eyes and head/neck movement remain approximate. Hair, realistic brows/lashes and convincing scanned skin are absent, not silently omitted working features.

The immediate asset blocker is absence of compatible, individually licensed assets in the project. This integration did not attempt fresh acquisition and does not assert a newly tested network restriction. Useful supplied assets would be:

- A glTF 2.0/GLB adult Asian female bust with natural facial anatomy, or hair/brows/lashes fitted to the exact pinned MakeHuman adult morph and cropped bust. Accessory OBJ plus documented fitting coordinates is acceptable for later conversion.
- Skin base colour without baked directional shadows/highlights, normal and roughness maps, preferably 1K–2K initially, with matching UVs and documented colour-space conventions. The current converted bust has no photographic skin UV/material set; a texture cannot simply be pasted onto it without fitting/UV validation.
- Eye assets fitted to the current eye centres and head motion, natural brown iris detail and appropriate corneal geometry; hair should clear the face and fit the transformed head/neck convention.
- Matching metre scale, glTF Y-up orientation and existing head/neck pivot convention (approximately Y=1.30 m), or a documented transform. A replacement rig/accessory must follow the existing limited head movement without intersecting the face/shoulders. The current bust is a surface, not a full production character rig.
- Explicit redistribution permission for the actual mesh, textures and accessories in a publicly downloadable web app. CC0 or equivalent permissive asset rights are preferred; a personal-use/render-only purchase is insufficient. Supply asset-level licence evidence.

No model-generation project or new accessory acquisition was undertaken. These limitations did not block integration. All asset rights and pinned source references are in `ASSET-LICENCES.md`, included in the production release.

## Approved photographs

The existing eight lighting WebPs, all seventeen individual pose PNGs, exact associations, manifests and provenance are unchanged. Each pose has a distinct file and distinct decoded pixels; Look-down reveal remains its complete two-frame PNG. Personal pose photographs remain additional local data. Existing full-screen enlargement and all reference images offline are retained. Six historical family crops remain in assets for compatibility but are not substituted for the seventeen variations.

AI-generated photographs are educational targets, never evidence of simulator accuracy or actual physical lighting experiments. Actual saved recipe thumbnails are captured from the live renderer. User photographs remain private IndexedDB records and explicit exports, not deployable assets.

## Recipes, schema extension and migration

The main database identity remains **`portrait-relaunch`**, database version **1**, object store **`state`**, key **`main`**. No new recipe database/object store is opened. The state/backup schema is extended from 1 to **2**, with a version-1 `studio` collection containing recipes and a last-session snapshot. The existing transactional write queue owns main and simulator writes. A studio mutation is validated and persisted before it replaces the in-memory studio collection. Main data collections, custom content, progress, assessments, attempts, lighting records, portfolio, business and preferences are preserved.

Recipes preserve IDs, full configuration schema 1, rendered preview, creation/modification dates, name/description, favourite/shortlist, optional activity links, separate home/studio practical experience and photographs. Recall, explicit update, save as new, duplicate, rename and confirmed deletion remain. Temporary changes save the current session without overwriting the recipe. A scene snapshot and selected recipe are restored after restart; transient inspection viewpoint remains local to the current session, matching the prototype's recipe definition. Mode changes never apply a new photographic setup.

Home/studio dates, equipment, physical power, measurements, camera settings, observations, differences, confidence and adjustments stay separate from simulated values. Virtual exploration never establishes physical validation, competence, confidence or portfolio/commercial readiness. JPEG/PNG/WebP practice photographs are decoded and reduced to a 1600-pixel maximum edge, stored as JPEG at quality 0.85 without EXIF; originals are untouched. Image processing and database operations prevent premature form closure or update installation.

### Prototype transfer

Browser storage is not shared across origins or database names. No automatic prototype migration or deletion occurs.

1. In the unchanged prototype, open Library → Export complete backup.
2. In integrated Portrait Relaunch, open My Lighting Recipes → Import backup.
3. Select that `virtual-studio-recipes`, schemaVersion 1 export. Review counts and duplicate IDs, optionally export a safety transfer file, select skip or import-as-new-copy, then explicitly confirm.
4. Check configurations, previews, observations and photographs. Keep the original export and prototype data until accepted.

Non-duplicate IDs, photographs and notes are retained exactly. Duplicate IDs are skipped or assigned new IDs only when the user explicitly selects copy; existing records are never silently overwritten. The complete input validates and image payloads decode before the atomic main-state append. Recipe-only export remains an optional transfer facility, not a second mandatory backup system.

## Complete backup and restore

The main Backup → Export complete backup now includes the studio collection, shortlists, practical observations, local photographs and relevant schemas in envelope version 2. Export flushes pending scene/session writes first. Restore validates relationships, configuration geometry/ranges, metadata and image payloads, then previews counts. A safety export and explicit confirmation remain required before the transactional replacement.

Valid version-1 main backups remain accepted. If an older backup contains no studio collection, the preview explicitly says current studio records will be retained; the current recipes/session are carried forward. Version-2 backups replace studio data only through the existing explicit restore flow. Future unsupported schemas and invalid recipes reject before replacement. The inherited whole-state architecture does not provide multi-window conflict resolution. Close older app windows during this schema upgrade and use one active editing window; a stale pre-upgrade tab must not write an older snapshot over the current state. Browser storage may be evicted or cleared: use regular complete backups to independent storage. A different host/browser profile needs explicit transfer.

## Updates, offline use and packaging

The main application's existing version manifest, immutable release paths, waiting-worker readiness handshake, update banner, defer/install flow and lifecycle checks remain. The main version is **1.4.0**. There is no simulator worker or version checker. Main update protection now also covers open simulator dialogs/operations and flushes the current session. Closing a simulator form lets a deferred-ready banner become visible. IndexedDB is never cleared by an update.

The root worker precaches the engine, model, textures, references, integrated document, modules and licences. It serves the embedded studio document itself on navigation rather than returning the main shell. The studio asks that same worker to verify cached resources, shows confirmed readiness only after its positive response, and displays an unconfirmed/incomplete message otherwise. A timeout does not block the studio when online. Offline rendering needs a successful first asset download; it is not promised before that.

`python3 build.py` produces the complete main `dist/` and `portrait-relaunch-static.zip`, with local vendored rendering modules and relative Pages paths. Only this allowlisted app output is packaged. Neither repository documents, tracker records, prototype data nor test records are included. Keep the existing Pages URL, branch source, manifest identity and database. See `DEPLOYMENT.md`; no publication has been performed.

## Photographic limitations retained

- Rembrandt remains a target: the cheek triangle has not been photographically validated. No angle guarantees it.
- A single virtual softbox is approximated by 1/4/9 shadow-casting samples. Overlapping or stepped shadow edges can appear, particularly on the background; modifier size affects illumination/shadow sampling but is not a continuous finite source.
- Distance/intensity respond dynamically, but no calibrated ISO/aperture/flash-power equivalence or exact close-range inverse-square claim is made.
- Skin, eyes, catchlights and limited head movement are approximate, with no verified skin subsurface scattering.
- Background colour and distance alter the actual plane and direct shadows/spill. Reflected/indirect background illumination is unsupported; ambient is not secretly adjusted to fake bounce.
- Physical iPad Air/Safari/Home Screen performance and sustained interaction have not been tested here. Previous Cloud software rendering was slow; the built-in diagnostic remains available. No claim of 30 FPS or photorealism is made. The integrated Cloud Chromium/SwiftShader diagnostic measured **1.8 FPS (7 frames)** in Combined view at 588 × 519 CSS pixels, DPR 1 and four 512² shadow maps. That software-rendered result does not meet the interaction target and is not an iPad measurement; the smaller viewport and host load also prevent a strict comparison with Phase 0.2.

## Validation evidence and remaining limits

The tests are actual Chromium browser executions at 1180 × 820 with emulated touch and local static hosting, not physical iPad testing. `tests/studio-integration.py` exercises a nested `/photography/` Pages path and disposable data. It verifies lazy initialization, curriculum launch, mode state, full save/recall, rendered thumbnail, temporary changes, photos, Posing return, Shoot, session restart, main backup, prototype transfer, legacy restore and offline loading. It also deploys a second temporary build (1.4.1 test fixture) at the same origin/path and uses the existing main Update Now flow: recipes/photos remain identical and new bundled curriculum arrives. The actual deliverable remains 1.4.0.

`tests/upgrade.py` with the saved pre-integration 1.3.0 build verifies the older production app upgrades through its waiting-worker mechanism, retaining custom edits/conflicts, action-plan progress, attempts and images. `tests/regression.py` runs the existing core app, all 17 exact image associations/cues/two-frame viewer, approved reference/offline and paired Lighting Lab browser checks. `npm test` includes schema-extension and invalid-restore cases. `tests/studio-controls.py` checks actual rendered response, all eight live/reference associations, automatic aim/feathering, emulated touch, independent cameras, portrait-neutral equipment visibility and single-context navigation. Captures and results are in `tests/studio-results/`; the final validation summary is in `VALIDATION.md`.

These demonstrate integration and data handling. They do not establish physical softbox accuracy, photographic validation of all eight styles, real subject feedback, iPad GPU speed, native Safari lifecycle behaviour or storage durability. Repeated navigation checks establish a bounded scene/context count, not a comprehensive GPU-memory leak measurement. No unavailable Phase 0.2 cosmetic or rendering feature is represented as completed.

## Decisions made without further guidance

Retain the tested scene in a same-origin embedded document; centralize persistence in the existing main state; use a versioned state extension without changing database identity; keep one suspended context for fast Posing return; add three direct navigation entries; use compact four-control grouping and collapsible recipe actions in Shoot; preserve the fixed 4:5 portrait framing; retain the prototype as a frozen historical artefact; correct style-selector synchronization and reduce red iris chroma. No new equipment, active photographic light, cloud service or curriculum sequence is assumed.

## iPad acceptance test

1. Open a Lighting Masterclass activity from Lighting Lab or Develop.
2. Tap **Open in Virtual Studio** and confirm the matching target, approved reference and separately labelled live portrait.
3. Adjust the four light controls; in Experiment change the actual background colour and distance. Try a touch pad.
4. Save a named personal recipe. Record actual equipment/practice details only if physically tested; optionally add a local photograph.
5. Open **Posing**, inspect a pose and the two-frame Look-down reveal.
6. Return to **Virtual Studio** and confirm the setup is unchanged. Change power temporarily, then Reset saved.
7. Favourite/shortlist a recipe and open **Shoot**. Recall it, inspect physical measurements and top/side reference, then try portrait-only view.
8. Restart the app and reopen Shoot; verify the saved configuration, recipe and photograph.
9. After confirmed offline readiness, disconnect and repeat recipe/pose/studio access. Reconnect afterwards.
10. Export the main complete backup. Preview and restore it only after the required safety export; verify recipes/photos and existing progress. Test a prototype transfer with duplicate skipping if needed.

Record iPadOS version, Safari versus Home Screen, quality and view, frame diagnostic and sustained responsiveness. The integrated package is ready for acceptance testing; the remaining rendering limitations should guide its educational use.

## Private browser preview

The existing owner-only port-3000 server also exposes the integrated build at `/portrait-relaunch/`. A preview-only directory link points to the main `dist/`; the prototype source, its existing files and root address remain unchanged. No public Pages deployment is made. Both routes use their own existing worker scopes; the integrated app has its one main worker at its preview path. This preview link is not part of the production ZIP. Future prototype rebuilds may remove the preview-only link, so use the main deployment after acceptance.
