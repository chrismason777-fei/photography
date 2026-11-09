# Portrait Photography Tracker

`GET /api/due-items` provides NSDmenu a minimal read-only projection of tasks, prospect follow-ups and incomplete shoot deliveries due on or before the Singapore calendar date. Pass `?days=7` to include outstanding items through seven days ahead. Without that parameter, the endpoint retains its today-and-overdue window. It returns only ID, record type, title and due date, with no notes or full-record backup. Completion uses task/prospect status and explicit `deliveryStatus`; an archived shoot is not assumed delivered. No records or revisions change during this query.

A private, local, standard-library-only task and shoot tracker for one portrait photographer. It stores no photographs, credentials, URLs, cloud data, or analytics.

`engine.py` owns the versioned JSON state, validation, revisions, history and atomic writes. `server.py` is a localhost-only rendered interface. `portrait_tracking.py` is the semantic CLI. The only operational state is `data/tracker.json`.

Schema version 4 uses one `tasks` collection and adds manual portfolio readiness, practical skills records and prospects. Plan is the primary task screen; Dashboard derives its next three actions from that same collection. Tasks may be NOT_STARTED, IN_PROGRESS, COMPLETED or BLOCKED. Overdue is a Dashboard presentation derived from an incomplete task's past due date; it does not replace the persisted status. The initial tasks keep separate completion records for Lightroom-catalogue and original-photograph backups.

Shoots retain the culling structure. `SHOT` means that the photography session happened. The first transition to `SHOT` creates one linked `SELECT_IMAGES` task; reversing and repeating the transition does not duplicate it. Completing that task does not advance editing or delivery.

All valid ISO dates are allowed. There is no fixed seasonal schedule or December blackout.

The navigation provides Dashboard, Plan, Shoots, Portfolio, Skills, Clients & Enquiries, History and Backup. History displays the tracker activity log in Singapore time and permits explicit deletion or clearing. Backup downloads the complete canonical JSON state and can restore a schema-v4 backup after preview and explicit confirmation. Restore replaces the complete state, first writing a pre-restore safety copy outside the repository under `~/Library/Application Support/PortraitPhotographyTracker/pre-restore/`; `data/tracker.json` remains Git-tracked and any restored change is synchronized manually. Portfolio readiness is always a manual assessment with a rationale; candidate counts come from existing shoot records, and an optional storage-location reference records where selected portfolio photographs are kept. Skills records manual proficiency, software, notes and practice dates, including an end-to-end portrait-editing assessment. Clients & Enquiries provides lightweight prospects, follow-ups and manual booking handoff to a Client shoot; it does not create shoots automatically.

## Run

```sh
cd ~/Photography/tracking
python3 portrait_tracking.py validate --root data
python3 server.py
python3 -m unittest discover -v
```

## Start automatically on a Mac

After copying or syncing this `tracking` folder to a Mac, install its local
login service from that copy:

```sh
cd /path/to/photography/tracking
./launchd/install-launch-agent.sh
```

The installer resolves the current folder path, validates `data/tracker.json`,
and replaces only this tracker’s LaunchAgent. The tracker is then available at
http://localhost:8769 on that Mac. Its logs are in
`~/Library/Logs/PortraitPhotographyTracking/`.

The server deliberately listens only on localhost. Run one instance per Mac;
do not run two instances against the same synced `tracker.json` at once, since
sync tools do not provide database-style concurrent-write coordination. Keep
backup copies of the data root before manual recovery work.
