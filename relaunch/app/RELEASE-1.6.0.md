# Portrait Relaunch 1.6.0

Approved visual redesign release, built from the preserved b8e669e redesign checkpoint plus the 1.6.0 release metadata. Build: `20261225T083110420330`.

Version 1.6.0 introduces the six-workspace design, consolidated Studio, manual local Image Review and read-only legacy Portfolio archive. The rendering engine, curriculum, photographic references and existing database identity remain unchanged.

Release validation passed: model tests; established browser regressions (48 activities, 17 pose references, eight lighting styles); actual Studio rendering, modes/layouts/divider, recipes and photographs; manual Image Review creation/editing/comparison/associations; old/current backup restore; offline operation; same-origin upgrade from the previous deployed build with custom records, photographs, progress and legacy Portfolio data retained. Isolated synthetic browser storage only. Physical iPad Safari acceptance remains outstanding.

Production ZIP CRC and file inventory verified. All 71 precache entries exist. Deployment contains runtime code and approved assets only, without tests, evidence, fixtures, private records or credentials.

The existing release process publishes dist contents to portrait-pages while retaining prior immutable release directories. No force-push, repository identity change, storage reset or separate Studio service worker is used. Increment the application version for every published release; build identifiers remain additional release identifiers.

After deployment, use Check for Updates, save/close forms, then Update Now. Confirm Version 1.6.0. Do not clear site storage or reinstall the app. Existing photographic and renderer limitations are unchanged.

Direct public-site verification is restricted by the environment's domain allowlist. Record GitHub Pages deployment status separately; do not treat source push alone as deployment confirmation.
