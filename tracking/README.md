# Portrait Photography Tracker

A private, local, standard-library-only task and shoot tracker for one portrait photographer. It stores no photographs, credentials, URLs, cloud data, or analytics.

`engine.py` owns the versioned JSON state, validation, revisions, history and atomic writes. `server.py` is a localhost-only rendered interface. `portrait_tracking.py` is the semantic CLI. The only operational state is `data/tracker.json`.

Schema version 2 uses one `tasks` collection. Plan is the primary task screen; Dashboard derives its next three actions from that same collection. Tasks may be TODO, DONE or BLOCKED. The initial tasks keep separate completion records for Lightroom-catalogue and original-photograph backups.

Shoots retain the culling structure. `SHOT` means that the photography session happened. The first transition to `SHOT` creates one linked `SELECT_IMAGES` task; reversing and repeating the transition does not duplicate it. Completing that task does not advance editing or delivery.

All valid ISO dates are allowed. There is no fixed seasonal schedule or December blackout.

## Run

```sh
cd ~/Photography/tracking
python3 portrait_tracking.py validate --root data
python3 server.py
python3 -m unittest discover -v
```

The macOS LaunchAgent runs the same directory and data root on port 8769. Keep backup copies of the data root before manual recovery work.
