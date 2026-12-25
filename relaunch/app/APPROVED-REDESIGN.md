# Approved visual redesign — implementation review

Version remains **1.5.0**. This is a local development checkpoint for Product Owner visual acceptance, not a published release. The accepted Batch 6A and subsequent release history remain ancestors of this work. No remote operation or deployment was performed.

## Implemented work

- Six main destinations: My Plan, Develop, Posing, Studio, Practice and Business. Settings & Backup is a separate utility. One collapsible sidebar and one authoritative Studio destination replace the previous competing navigation entries.
- Warm ivory surfaces, forest-green selections, serif editorial headings, readable system sans-serif controls, compact forms, photographic lead panels and consistent icons. Dark surfaces remain within photographic/live rendering areas.
- My Plan combines the selected-month activity focus, actual completion data, upcoming planned activities and the complete existing action plan. Scheduling retains month precision, programme/status filters and unscheduled activities.
- Develop has a six-programme overview with real modules and progress, followed by the retained focused exercise workspace. All 48 activities, identifiers, validation statuses, instructions, assessments and practice links remain. One instruction in P05-A08 now directs the existing manual readiness decision to Business rather than the retired Portfolio screen; no educational validation claim was changed.
- Posing has visual category selection, the existing 17 individual images, source-based direction cues and sequential/related-pose navigation. Study keeps detailed guidance; Quick Reference makes the image and spoken cues prominent. Original image proportions and the two-frame Look-down reveal remain.
- Studio consolidates Learn, Experiment, Shoot and Recipes. Learn retains physical Home/Studio/Compare guidance. Experiment/Shoot reuse the same lazy, retained iframe, renderer, assets, light mathematics and persistent configuration. The surrounding interface is light. All three view priorities, divider, controls, drawers, presets and recipe actions remain. A Shoot-only Physical setup action opens the existing physical notes/diagrams without duplicating configuration.
- Practice Journal has photographic history and selected-session evidence alongside observations and independent assessments. Image Review is a separate Practice tab: selected local JPEG, manual six-area observations, optional activity/practice associations, history, editing and an optional original/revised comparison. It is not a portfolio, editor or AI critique service.
- Business retains only its four supported working areas, actual record counts, existing commercial records, cost calculation and learning links. Manual website portfolio readiness is separate from commercial readiness.
- Active Portfolio management is retired. Obsolete navigation redirects safely. Existing candidate photographs, permissions, references, notes, unknown metadata and readiness remain unchanged in storage and backup. A read-only archive is offered in Settings & Backup when relevant legacy information exists. Readiness forms no longer offer photographic imports.

## Data and privacy

The existing IndexedDB database (`portrait-relaunch`, database version 1, `state/main`) and application state/backup schema 2 remain. `image_reviews` is an optional, backward-compatible collection. Existing states receive an empty collection; legacy candidates are never converted or duplicated. Each review stores its own ID, title, date, optional source/activity/practice references, JPEG, optional revised JPEG and manually entered notes. No ratings or inferred competence were added.

JPEGs are decoded locally, limited to 20 MB input, proportionally reduced to at most 1,800 pixels on the long edge, and stored locally. There are no new runtime dependencies, external calls, upload services or API credentials. Browser storage can still be cleared or evicted; complete private backups remain important.

Restore validates the incoming model and review photographs before preview. Confirmation still requires a safety export. An older backup lacking Image Review retains the existing collection. The final merged state is validated before assignment; an association to a record missing from a replacement backup prevents an invalid restore rather than silently discarding the association. Export a current backup and unlink that association before attempting such an older restore. Backups explicitly containing reviews restore their supplied collection after confirmation. Existing recipe-only prototype transfers remain supported.

## Approved visual targets and adaptations

All seven supplied mockups were inspected. Side-by-side comparisons and actual 1,180 × 820 browser screenshots accompany the evidence package.

| Target | Implemented composition | Necessary adaptation |
|---|---|---|
| My Plan | Photographic featured activity, progress panel, next steps and upcoming activities | Actual month-level plan and full editable list retained below; no fabricated dates or completion |
| Develop | Featured lesson, progress, visual programme navigation and module cards | Six real programmes, 19 modules and 48 real activities replace illustrative mockup content |
| Posing | Visual family rail, prominent individual photograph, spoken direction and cue panels | No unsupported audio/favourites/session functions; source photographs and detailed methods retained |
| Studio | Four tabs, large live portrait/inspection surfaces and right-side primary controls | Existing MakeHuman model remains visibly approximate; no static photographic stand-in or new renderer |
| Practice | Historical selection with photograph and observation narrative | Actual practice evidence may be unfinished; sessions without photographs receive a note-led layout |
| Image Review | History / photograph / manually edited observations | No Progress analytics; simple optional two-image comparison, not version management or editing |
| Business | Photographic commercial focus, actual summary, next learning focus and four working-area cards | No invented clients, sessions, revenues or CRM pipeline; existing commercial and website readiness decisions retained |

Existing approved reference portraits substitute for illustrative camera/studio/desk photography in some cards. No photographs were cropped out of mockups, generated, acquired or claimed as new photographic evidence. Decorative mountains, bespoke font files and richer new photo assets were not introduced. System fonts keep offline rendering self-contained. These are explicit visual adaptations, not claims of pixel-identical reproduction. Product Owner visual acceptance is still required before deployment.

## Validation and recovery

Use installed Python, Pillow, Node, Playwright and Chromium. No dependency installation is required in this environment. From this directory:

```
npm test
npm run build
python3 tests/regression.py
python3 tests/batch4-curriculum.py
python3 tests/batch3-references.py
python3 tests/batch5-operations.py
python3 tests/studio-integration.py
python3 tests/approved-redesign.py
BASELINE_BUILD=/path/to/previous/static/build python3 tests/upgrade.py
```

The current regression runner covers scheduling, all six programmes/48 activities, pose/reference asset integrity and decoding, personal reference preservation, paired physical lighting records, linked comparisons, local persistence and offline use. The additional scripts cover learning/practice return navigation, photographic tools, Business, legacy Portfolio, Image Review, complete/prototype backups, genuine Studio rendering, mode/layout/divider independence and real service-worker updates. Test helpers use user-facing navigation and disclosure controls, and wait for completed saves. Tests run in isolated browser contexts. Synthetic fixtures are generated from approved bundled portraits into temporary directories; they are never seeded into the application or build output. Historical batch evidence scripts outside this documented suite remain historical artefacts rather than release entry points.

Recovery archives include tracked development source and required assets; generated output, caches, browser profiles, private records and evidence are excluded from source archives. The Git bundle preserves the complete reachable development history and must be verified before delivery. Previous recovery archives are not overwritten. The production build ZIP is retained locally for eventual review, not publication.

## Remaining limitations and deferred work

- Physical iPad Air 5 Safari/Home Screen PWA acceptance and sustained GPU performance need Product Owner testing. Chromium touch/viewport emulation is not physical-device evidence.
- Cropped feet/ground contact, Look-down reveal shoulder movement and Quiet profile orientation are unchanged. See `ASSET-REPLACEMENT-BRIEFS.md` and `POSE-REVIEW.md`.
- Lighting references are AI-generated illustrative targets with unverified physical shadow accuracy. Simulation retains its existing skin/eye, Rembrandt triangle, finite-source shadow, falloff and background indirect-light limitations. Relative power is not a calibrated flash fraction.
- No interactive lifelike subject, voice direction, AI assessment, GPT integration, CRM, Lightroom/website integration or new progress analytics was implemented.
- The optional comparison is a local viewing aid. Its test fixture deliberately uses the same approved photograph for both slots to test storage/layout; it is not evidence of an actual editing improvement.

## Physical iPad acceptance checklist

After visual approval and a separately authorised release: export a current backup; update the existing installed app without resetting it; verify existing records; inspect all six destinations in landscape and portrait; collapse/reopen navigation; read a learning exercise and record practice; check all posing categories and Quick Reference; inspect Studio Home/Studio/Compare; manipulate live lights, layout divider and backgrounds; save/recall a recipe and return from Posing; create/edit a manual JPEG review and optional comparison; verify legacy archive and manual Business readiness; restart and check photographs/recipes/reviews; restart offline after assets finish caching; export a complete backup and verify restore using a disposable test copy, not the only copy of personal data.
