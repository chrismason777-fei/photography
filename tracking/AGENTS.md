# Repository Guidelines

## Structure

This is a Python 3.9 standard-library-only local application. `engine.py` owns the
versioned JSON schema, all validation, derived readiness, append-only history and
all writes. `server.py` provides the localhost-only server-rendered interface.
`portrait_tracking.py` is the semantic CLI and must call the same engine.
Representative canonical records live under `fixtures/`; tests live under
`tests/`; the macOS login service is under `launchd/`.

## Invariants

- Never write `tracker.json` outside `engine.py`.
- Every mutation reads and validates, deep-copies, mutates, validates, fsyncs a
  same-directory temporary file and atomically replaces the canonical file.
- Preserve append-only history. Administrative corrections must be explicit
  engine operations and history events.
- Preserve revision checks on browser and CLI mutations.
- Accept ordinary valid ISO work dates throughout the year.
- Store no photographs, credentials, external URLs, analytics or cloud calls.
- Keep file references relative and contained within the configured data root.
- Escape all user content in HTML and use POST for mutations.

## Commands

```sh
python3 -m unittest discover -v
python3 portrait_tracking.py validate --root fixtures/new-tracker
python3 server.py --root fixtures/new-tracker --port 8767
git diff --check
```

Keep code compact and explicit. Add engine tests for state rules and mutation
failures, HTTP tests for rendering and request rejection, and CLI tests proving
the CLI uses the same engine.
