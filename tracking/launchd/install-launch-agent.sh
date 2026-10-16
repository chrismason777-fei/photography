#!/bin/sh
# Install or refresh this tracker’s per-user LaunchAgent on the current Mac.
set -eu

LABEL="com.feifei.portrait-photography-tracking"
REPOSITORY_DIR="$(CDPATH= cd -- "$(dirname -- "$0")/.." && pwd)"
PLIST="$HOME/Library/LaunchAgents/$LABEL.plist"
LOG_DIR="$HOME/Library/Logs/PortraitPhotographyTracking"
USER_DOMAIN="gui/$(id -u)"

test -x "$REPOSITORY_DIR/launchd/portrait-tracking-launcher.sh"
/usr/bin/python3 "$REPOSITORY_DIR/portrait_tracking.py" validate --root "$REPOSITORY_DIR/data" >/dev/null
mkdir -p "$(dirname -- "$PLIST")" "$LOG_DIR"

/usr/bin/python3 - "$PLIST" "$REPOSITORY_DIR" "$LOG_DIR" <<'PY'
import html
import sys
from pathlib import Path

plist, repository, log_dir = map(Path, sys.argv[1:])
escape = lambda value: html.escape(str(value), quote=False)
plist.write_text("""<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE plist PUBLIC "-//Apple//DTD PLIST 1.0//EN" "http://www.apple.com/DTDs/PropertyList-1.0.dtd">
<plist version="1.0"><dict>
  <key>Label</key><string>com.feifei.portrait-photography-tracking</string>
  <key>ProgramArguments</key><array><string>{launcher}</string></array>
  <key>RunAtLoad</key><true/>
  <key>KeepAlive</key><dict><key>SuccessfulExit</key><false/></dict>
  <key>ProcessType</key><string>Interactive</string>
  <key>StandardOutPath</key><string>{log_dir}/server.log</string>
  <key>StandardErrorPath</key><string>{log_dir}/server-error.log</string>
</dict></plist>
""".format(launcher=escape(repository / "launchd" / "portrait-tracking-launcher.sh"), log_dir=escape(log_dir)), encoding="utf-8")
PY

plutil -lint "$PLIST" >/dev/null
launchctl bootout "$USER_DOMAIN/$LABEL" 2>/dev/null || true
launchctl bootstrap "$USER_DOMAIN" "$PLIST"
launchctl kickstart -k "$USER_DOMAIN/$LABEL"
printf 'Portrait Photography Tracker started at http://localhost:8769\n'
