#!/bin/sh
set -eu
REPOSITORY_DIR="$(CDPATH= cd -- "$(dirname -- "$0")/.." && pwd)"
DATA_ROOT="${PORTRAIT_TRACKER_ROOT:-$REPOSITORY_DIR/data}"
exec /usr/bin/python3 "$REPOSITORY_DIR/server.py" --root "$DATA_ROOT" --port 8769
