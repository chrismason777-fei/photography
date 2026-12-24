# Current release: 0.2.0

Use the existing private Cloud browser preview; no local server is required on the iPad. The completion reply includes the version-specific launch link. Choose Learn, Experiment or Shoot without resetting the scene. Recipes and optional photographs remain local to the browser. Export them regularly from Library.

See [Phase 0.2 report](reports/PHASE-0.2.md) for functionality, actual validation, rendering limits, release instructions and the practical iPad test. Build output is `dist/`; the deployment archive is `virtual-studio-static.zip`. Keep the existing experiment deployment origin and path to retain local browser data. No public deployment was performed.

# Virtual Portrait Studio · Phase 0.2

This standalone experiment renders a MakeHuman bust with a single movable virtual softbox. The model tests facial geometry and shadows. Phase 0.1 adds procedural skin micro-surface response and a core iris texture, while anatomy and highlights remain approximate.

- Open `dist/index.html` through an HTTP server. From this directory use `python3 -m http.server 8765 --directory dist` and open `http://localhost:8765/`.
- Choose a lighting target from the selector. Use the four photographic sliders, touch pads, or optional Advanced coordinates and gizmo. Automatic face aiming follows position changes while preserving feathering. Disable it in Light direction to retain a fixed orientation. **Aim at face** resets the target and feathering.
- Switch among Portrait, Combined and the inspection viewpoints. The lighting is shared. In Studio, drag to orbit, pinch or wheel to zoom, and use two fingers or right drag to pan. Use the large top/side pad markers to move the source. The optional technical translation gizmo is in Advanced. Try changing only width or distance before changing intensity.
- Use the diagnostics and the three-second movement test for each quality and view setting. Record iPadOS version, Safari or Home Screen mode, sample count, view and result. Repeat for 60 seconds by moving the light manually to check sustained responsiveness.
- Offline use starts after the isolated worker finishes its first precache. On HTTPS or localhost, reload offline to check the cache. An arbitrary `file:` launch does not support this module and worker setup.

## Build and independent deployment

`npm ci` then `python3 build.py` reproduces the package from the checked-in GLB and source. No Blender is required for a routine build. `verify.py` uses installed Chromium and Python Playwright/Pillow, serves under a nested project path and creates the report captures and movement measurements.

The ZIP contains the static site at its root. If publication is later approved, create a **separate GitHub repository**, upload the extracted ZIP contents to that repository, then set **Settings → Pages → Deploy from a branch** to its branch and root. Use the resulting project URL in Safari. The Product Owner can do this through the GitHub web interface or authorize Codex to do it. Keep the experiment in an independent project path outside the production `/photography/` worker scope. The experiment has its own scope-specific cache and IndexedDB recipe database. Public distribution is a separate decision.

For optional Home Screen testing, use **Share → Add to Home Screen** on the experiment's independent HTTPS URL and reopen it once online before testing without connectivity. The standalone experiment has no bespoke install manifest or icon. Its browser experience can be tested without adding it to the Home Screen.

Read the feasibility report and asset provenance before treating any render as a lighting reference.

## Phase 0.1 controls and update

The experiment opens in Combined view. The primary sliders use photographic terms. Face-following aim is enabled initially and preserves feathering. Open the Light direction section for upper-body or adjustable-target aim. Touch pads provide separate top and side positioning. Advanced retains XYZ, polar position, manual rotation and the optional 3D gizmo. Inspection transparency affects its equipment mesh only. Portrait camera, face direction, render exposure, ambient and diagnostics have collapsible controls.

`python3 build.py` refreshes dist and virtual-studio-static.zip. Replace only the files on the experiment's independent hosting location after publication approval. The existing private Cloud preview serves this dist directory on port 3000. Close and reopen experiment tabs after an update if its waiting worker is still showing an older build. No production Pages deployment or integration is part of this phase. Read reports/PHASE-0.1.md for results, limits and a practical iPad test.

## Preview version 0.1.1

The header shows the installed version, content-derived build identifier and a Check for Updates control. Builds place modules, vendor files and model assets in immutable release directories. version.json identifies the current launch filename. A version-specific launch entry bypasses the previous worker's cached root page. Navigation checks the network before its offline fallback, while cached release assets remain available. Fully precached workers activate without automatically reloading an open experiment. Update links let the user choose when to reopen the new build.

verify-release.py reproduces a legacy cached interface and checks the new entry, visible version, collapsed technical controls, primary sliders, manual version check and offline reload. It uses advancing deployment timestamps to avoid false HTTP 304 responses when copying older-built files over a newly created test fixture.
