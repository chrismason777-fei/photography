# Current approved visual redesign

The current local implementation follows the approved v2 visual package: six main workspaces, consolidated Studio, manual Image Review under Practice, and read-only legacy Portfolio preservation. See [APPROVED-REDESIGN.md](APPROVED-REDESIGN.md) for the current navigation, data safeguards, test entry points, visual adaptations and acceptance limitations. Older release notes below describe historical checkpoints. The versioned production release is documented in RELEASE-1.6.0.md.

# Current release: 1.4.0 — integrated Virtual Portrait Studio

See [Integration review](INTEGRATION-REVIEW.md) for functionality, data safety, asset/rendering limitations and the iPad acceptance procedure. [Deployment instructions](DEPLOYMENT.md) use the existing Pages branch and URL. The complete main-app package is `portrait-relaunch-static.zip`; output is `dist/`. No public deployment was performed.

Virtual Studio, My Lighting Recipes and Shoot are directly accessible. The latest Phase 0.2 scene is retained, lazily initialized and paused off-screen. Recipes/photos share the main `portrait-relaunch` state and complete backups (data schema 2); older backups and prototype recipe transfers are supported explicitly. The prototype remains a historical artefact. Its independent worker/database are not used in the integrated app.

# Portrait Relaunch app 1.4.0

A static ES module application with locally vendored Three.js for the optional Virtual Portrait Studio. Open via HTTPS or a localhost web server; opening index.html directly is unsupported. IndexedDB stores one transactional versioned state including image data URLs. The service worker caches only app assets. No analytics, requests to third-party services, repository documents or tracker data are included.

## Build and validate in Codex Cloud

Run `npm test` and `npm run build` in this directory. The build uses installed Python and Pillow for icons; the browser application has no dependencies. `dist/` is the complete deployment artifact. `portrait-relaunch-static.zip` contains its contents at the archive root. The source curriculum remains untouched; `src/seed.json` is the publication-safe curriculum snapshot.

Run `python3 -m http.server 3000 --bind 127.0.0.1 --directory dist` then `python3 tests/browser.py` using installed Playwright and Chromium. Tests use disposable browser storage. The screenshot is `tests/ipad-landscape.png`, outside the deployed artifact.

## GitHub Pages from an iPad

Nothing has been committed, pushed, published or enabled. These are instructions for a later explicitly approved deployment.

1. Have Codex Cloud commit the reviewed app files and production build after approval. Alternatively download the ZIP, extract in iPad Files and upload only the static contents to a dedicated deployment repository using GitHub's web upload interface. Do not upload the whole photography repository. A dedicated repository is the simplest route if an existing Pages application must remain available.
2. For deployment from this repository, copy `pages-workflow.yml` to `.github/workflows/portrait-pages.yml` after approval. In GitHub Settings → Pages choose GitHub Actions, then run “Deploy Portrait Relaunch” from Actions. This workflow publishes **only** `relaunch/app/dist` at the Pages site root. Check for an existing Pages deployment first: replacing that deployment would replace its site.
3. For a dedicated repository containing the ZIP contents, enable Pages from that repository's deployment branch/root in the GitHub web interface instead. Choose repository visibility deliberately; this task changes none.
4. Open the resulting HTTPS URL on iPad Safari. Wait for the first complete load, then use Share → Add to Home Screen. Reopen once and test airplane-mode access. All asset, manifest, scope and service-worker paths are relative, supporting repository URL subdirectories.

User records stay in the current browser origin. A different domain, repository path/browser profile or Home Screen context may need an explicit backup restore. Export before moving deployments. Test Safari and Home Screen storage behaviour on the actual iPad.

## Use and recovery

My Plan starts in January 2027, with optional December preparation. Move controls accept YYYY-MM or blank for unscheduled; moving retains assessments and attempt history. Develop contains all modules and activities; custom content is edited locally. Array fields use one entry per line; IDs shown in details can link prerequisites, attempts and next poses. New modules use a programme ID such as P01.

Practice attempts are separate records and do not set activity competence or confidence. Portfolio and commercial readiness require a manual rationale and decision date. The Lighting Lab keeps home single flash, natural light and rented studio distinct. Economics use a consistent user-selected currency and direct costs only.

Backup → Export saves complete JSON, including user-supplied local image data. Restore validates format, version, relationships, assessment states and image types, previews counts, requires a new safety export and an explicit confirmation, then replaces state in one IndexedDB transaction. Keep these private exports on external storage regularly; browser data can be evicted. Individual image uploads are limited to 8 MB; use compressed reference images, not RAW files. Large backups may exceed browser storage quota; failed writes display an error.

Schema 1 is the initial data schema. The migration boundary rejects unknown future schema versions, preserving existing stored data; future releases must add explicit conversion before raising the version. Curriculum updates merge missing stable IDs and modules, preserving local edits, custom records and progress. Existing source text is not forcibly replaced by a seed update.

## Limitations

Desktop Chromium emulation is not physical iPad testing. No cloud synchronisation, account recovery, automatic cross-device transfer or private access control is supplied. The app code and bundled curriculum can be public, while records stay local. Scheduling uses explicit touch-friendly move controls rather than drag-and-drop. Editing is provided by structured field forms; images are optional local references. HEIC reference files should be converted to JPEG/PNG before upload. The future-schema boundary exists, but no historical conversion is needed for this first release.

## Release 1.1 — Lighting Masterclass and safe updates

Lighting Lab now opens eight style guides directly: Rembrandt, loop, butterfly, split, short, broad, soft frontal and low-key. Each has independently usable home and single-strobe studio setups, paired top-down/side SVG diagrams, shared target, troubleshooting and five practice stages. Nine added curriculum activities (eight style sessions plus transfer rehearsal) remain unscheduled for existing users. The curriculum now contains 48 activities and 19 modules. Numerical geometry is illustrative, not a simulator. Short/broad face orientation is separate from nose-shadow pattern; low-key is tonal treatment.

Personal lighting records add style IDs, equipment, measured geometry, setup diagrams, multiple local setup/result photographs, status and linked home/studio IDs. Saved records can be duplicated; plan a studio equivalent to clear home power assumptions, then compare linked actual results. Rehearsal references can be assembled from selected home records; their selections are retained in backups. Do not equate any record status with competence.

No photographic stock assets were added: source/licence endpoints were inaccessible. See ASSET-LICENCES.md for every specific pose and lighting-reference gap. All 17 photographic replacements, male/female Asian representation, and the eight photographic lighting targets remain outstanding. Local uploads and enlarged viewing remain available. No generated portraits, private mentorship images or unrelated filler photos are bundled.

### Future release procedure

1. Update approved source content in src/seed.json (and the curriculum sources where appropriate), app code and package.json semantic version. Keep stable IDs. Do not run extend_curriculum.py as a release step: it records initial authorship, not a synchronisation command.
2. Run tests and `npm run build`. Every build creates a new deployment build identifier, version.json, versioned release directory and service worker. Review dist and the ZIP allowlist.
3. After explicit publication approval, copy **only dist contents** to the existing portrait-pages branch root and push. Keep the existing GitHub Pages URL and portrait-relaunch IndexedDB name. Do not add a different deployment repository or change the Pages source.
4. Open Backup and recovery → Check for Updates, then Update Now when offered. Routine releases need no reinstall, site-data deletion or backup reimport.

Version checks run at launch, foreground return, online recovery, manual request and every 15 active minutes. They bypass the browser cache and are network-only in the worker. A banner appears only after the new worker has downloaded its resource list. Later defers that build for the current session; manual Check for Updates can show it again. Installation waits for pending writes and requires all dialogs closed, verifies resources with the waiting worker, then activates and reloads once. All application modules and seed content use an immutable build directory, preventing mixed-version imports. Offline or failed checks leave the working release intact. Older release caches are intentionally retained for other tabs; browser quota may eventually require a future bounded-cache housekeeping policy.

The original 1.0 worker had no update prompt and activated automatically. For the first transition to 1.1, close all old app tabs/Home Screen windows and reopen online if the new version is still waiting. This is a one-time compatibility limitation; do not clear website data or reinstall. Subsequent 1.1+ updates use the banner. Physical iPad lifecycle behaviour needs verification.

Storage schema and backup envelope remain version 1: the migration adds optional lighting styles, seed baselines, conflicts and rehearsal records without resetting any existing collections. A three-way stable-ID merge updates untouched bundled entries, adds new entries and retains retired entries. Local modifications are retained and incoming alternatives appear under Backup → Review curriculum conflicts. Explicitly choosing a bundled revision resolves that item; custom modules are preserved. Legacy data without a baseline is treated conservatively as potentially edited. Curriculum updates never reschedule existing activities or set assessments.

## Release 1.2.0 — approved AI photographic references

This release supersedes the earlier missing-stock-reference notices. It bundles 14 lossless WebP crops from the Product Owner-approved 1536 × 1024 ChatGPT-generated sheet: eight shared lighting illustrations and six base-pose family references. No external images or generation services were used. ASSET-LICENCES.md and reference-assets.json record provenance, dimensions, sizes and exact crops. The extraction script reads the original attachment without modifying it.

Lighting photographs appear on the style catalogue and with each home/studio/comparison guide. Each has a visible pattern caveat; instructions remain the standard for evaluating real shadows. Posing photographs are explicitly base-family illustrations, not 17 specific-variation demonstrations. All 17 variations, transitions and written cues remain accessible. Existing user photographs display separately. Tap any reference for a full-viewport viewer and Return to instructions to close it. Native Escape also closes the viewer. Source resolution is limited; enlargement cannot restore missing feet, furniture or shadow detail.

Bundled reference mapping is separate from local curriculum objects. This lets images appear even when a user has preserved personal curriculum edits; no stored personal image is replaced. Storage database, schema, deployment URL and app identity are unchanged. Existing three-way curriculum reconciliation and the same update mechanism remain in use. The production worker precaches all assets recursively, including WebP crops and public provenance metadata, before offering installation. Build output and ZIP include the complete release. No push or publication is part of this package.

## Release 1.2.1 — recovery from a missing offline page

Navigation always returns an actual Response. If the cached shell is absent, the worker tries the network and then offers a readable offline recovery page. It uses absolute URLs based on the existing scope. When a predecessor's shell has been evicted, a fully precached replacement can activate to repair navigation; it never clears IndexedDB or reloads active pages. With intact caches, the existing explicit Update Now flow is preserved. If the old Safari error page is already showing, reconnect, close the app/site windows and reopen the same URL to let the browser refresh the worker. Never clear website data to apply this fix.

## Release 1.2.2 — distinguish family photos from variations

The posing catalogue shows each of the six supplied base-family photographs once above its variation cards. Cards show their individual body/hand instructions and a personal reference if provided; absent variation-specific images are explicitly identified. In a variation detail view the shared base photograph is collapsed behind a clearly labelled reference section. The 17 variations and transitions are unchanged. This corrects misleading repeated imagery; it does not create new photographic variations from the six-image source.

## Release 1.3.0 — 17 individual pose images

The supplied Portrait-Relaunch-17-Poses.zip manifest is mapped by exact pose name to all 17 existing stable pose IDs. src/pose-assets.js is the generated lookup; src/assets/pose-variations/manifest.json preserves the source manifest and associations. Every pose uses its own distinct PNG in the catalogue and detail view. Look-down reveal retains both frames as a single unchanged image. Source notes are visible; pose descriptions, cues and transitions are unchanged. Personal images remain additional local references. No schema, database identity or deployment URL change is required.

Use the existing build and release process. The worker precaches all 17 PNGs recursively before an update can be installed. The ZIP is packaged for review, without a commit or publication. Tests: tests/individual-poses.py and tests/upgrade.py (with the prior 1.2.2 branch snapshot as BASELINE_BUILD). The originals are not resized or recompressed. All asset IDs, hashes, dimensions and source caveats are in the asset manifest and ASSET-LICENCES.md.
