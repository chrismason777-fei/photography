# Release Portrait Relaunch 1.6.0

The deliverable is the **integrated main application** in `dist/` and `portrait-relaunch-static.zip`. It is not the standalone prototype. No local Mac build or server is required on the iPad.

1. Before deployment, export a complete backup from the currently installed Portrait Relaunch. Separately export prototype recipes if you want to transfer them.
2. After explicit publication approval, use the existing release process: publish **only `relaunch/app/dist` contents** to the existing `portrait-pages` branch root. GitHub's web upload interface can upload the extracted ZIP contents from iPad Files, or Codex Cloud can perform the existing branch deployment after approval. Keep the current Pages URL and source; do not upload the whole Photography repository, change repository visibility or enable a different site. Retaining prior immutable release folders during rollout helps old open tabs.
3. Allow GitHub Pages to complete. Open the existing app and choose **Check for Updates**. Wait for the complete download, close/save open forms, then **Update Now**. Confirm **Version 1.6.0** and the release build identifier. Close older Portrait Relaunch windows/tabs during the update to avoid concurrent editing. Use one active application window for editing. Do not clear Safari storage, delete the PWA or reinstall it for a routine update.
4. Open Virtual Studio and wait for **Studio assets cached for offline use** before disconnecting. Follow the iPad acceptance test in `INTEGRATION-REVIEW.md`.
5. To migrate prototype recipes, use **My Lighting Recipes → Manage recipes in Studio → Import backup** with the prototype's recipe export. Review duplicate handling and confirm; do not delete the original export/data until checked. All future routine backups are the main application's complete backup.

For subsequent releases, edit the integrated source under `src/virtual-studio/`, bump `package.json`, run `npm test`, appropriate browser checks and `python3 build.py`. The build automatically includes vendored Three.js, approved images, model/textures, version manifest, licences and the main worker resource list. Keep the historical prototype unchanged. No independent simulator build/service worker is deployed.

Local data is browser/origin-specific. Keep deployment identity stable and export before changing host/browser. Public deployment assets contain no personal recipes or practice photographs.

## Version and build discipline

Increment the application version for every published release. Use a minor version for approved features or substantial workspace changes and a patch version for corrections. Version 1.6.0 publishes the approved visual redesign and manual Image Review. Every build also receives a unique build identifier and immutable release directory; this complements the user-visible version rather than replacing it.

The existing update detector compares build identifiers. Never clear IndexedDB, change the Pages URL/database identity, or require reinstallation for an update. Publish only the generated dist contents; retain prior immutable release folders during rollout. Source archives, Git bundles, tests and validation evidence remain outside the deployment.
