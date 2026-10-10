# Portrait Photography Relaunch Tracker

A private, local system of record for restarting a portrait photography practice,
finishing November preparation before a hard December blackout, reactivating in
early January 2027, and beginning a small client-search test on 9 January.

It deliberately does **not** store photographs, replace Lightroom/Affinity, judge
artistic quality, provide a general CRM, call cloud services, or grow into a
business-planning system.

## Architecture and data

The application uses Python 3.9's standard library only:

- `engine.py`: canonical schema, validation, all mutations, readiness and export.
- `server.py`: `ThreadingHTTPServer`, bound only to `127.0.0.1`, with server-rendered HTML/CSS.
- `portrait_tracking.py`: semantic CLI using the same engine.
- `tests/` and `fixtures/`: temporary-copy tests and representative states.
- `launchd/`: login launcher, plist and logs.

The default operational root is
`~/Documents/PortraitPhotographyTracker`; its only canonical state file is
`tracker.json`. Actual RAW and finished images stay elsewhere. Optional references
inside shoot records must be paths relative to the data root.

The LaunchAgent uses `~/Library/Application Support/PortraitPhotographyTracker`
instead, so the background service can run without macOS Files & Folders access
to Documents.

Every change reads and validates the current JSON, checks its revision, copies it,
applies one semantic mutation, appends history, validates again, writes a
same-directory temporary file, flushes and fsyncs it, then atomically replaces the
canonical file. The HTTP layer never writes JSON.

## Initialise and run

Initialisation refuses to overwrite existing canonical data:

```sh
cd /Users/feifei/Development/photography
python3 portrait_tracking.py init --root ~/Documents/PortraitPhotographyTracker
python3 server.py
```

Open <http://127.0.0.1:8769>. To inspect a fixture without touching operational
data:

```sh
python3 server.py --root fixtures/new-tracker --port 8767
```

## Tests and CLI

```sh
python3 -m unittest discover -v
git diff --check
python3 portrait_tracking.py --help
python3 portrait_tracking.py validate --root ~/Documents/PortraitPhotographyTracker
python3 portrait_tracking.py export --root ~/Documents/PortraitPhotographyTracker --date 2026-10-10
```

Mutation commands require the current revision shown by `validate` or the browser.
Examples:

```sh
python3 portrait_tracking.py add-shoot --root ~/Documents/PortraitPhotographyTracker --revision 1 \
  --id headshot-01 --title "Clean headshot" --type CLEAN_HEADSHOT --planned-date 2026-10-24
python3 portrait_tracking.py record-activity --root ~/Documents/PortraitPhotographyTracker \
  --revision 2 --summary "Catalogue backup verified"
```

Other semantic commands update a shoot, advance or correct its stage, record
culling results, update readiness, record software evaluation, record client
events, update portfolio/testimonial counts, validate and export.

## December blackout

1–31 December 2026 is deliberately unavailable, not a delayed work period. The
engine rejects planned shoot dates, client delivery deadlines and required-action
due dates in that range. Historical timestamps, actual dates and administrative
corrections can still be recorded. Keep all November obligations visibly complete
by 30 November; do not create an implicit December promise in notes or references.

## Login service (macOS)

The service binds to `127.0.0.1:8769`, runs at login, restarts after unexpected
failure and logs under `~/Library/Logs/PortraitPhotographyTracking/`.

```sh
mkdir -p ~/Library/Logs/PortraitPhotographyTracking
chmod 700 /Users/feifei/Development/photography/launchd/portrait-tracking-launcher.sh
cp /Users/feifei/Development/photography/launchd/com.feifei.portrait-photography-tracking.plist ~/Library/LaunchAgents/
launchctl bootout gui/$(id -u)/com.feifei.portrait-photography-tracking 2>/dev/null || true
launchctl bootstrap gui/$(id -u) ~/Library/LaunchAgents/com.feifei.portrait-photography-tracking.plist
```

Operate and inspect it with:

```sh
launchctl print gui/$(id -u)/com.feifei.portrait-photography-tracking
launchctl bootout gui/$(id -u)/com.feifei.portrait-photography-tracking
launchctl bootstrap gui/$(id -u) ~/Library/LaunchAgents/com.feifei.portrait-photography-tracking.plist
launchctl kickstart -k gui/$(id -u)/com.feifei.portrait-photography-tracking
tail -f ~/Library/Logs/PortraitPhotographyTracking/server.log
tail -f ~/Library/Logs/PortraitPhotographyTracking/server-error.log
```

## Backup and recovery

Stop the service or avoid editing during the copy, then back up the entire data
root. Recovery is replacing the data root with a known-good copy and running the
`validate` command before restarting. Atomic writes protect against partial JSON;
they do not replace independent backups.

## Safe schema changes

Increase `SCHEMA_VERSION`, add a deterministic migration that validates both old
and new forms, preserve history, update all fixtures, and test migration failure
against a copied temporary root. Never reinterpret existing fields silently and
never make the server perform ad-hoc schema repair.
