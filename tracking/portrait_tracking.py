#!/usr/bin/env python3
"""Semantic command-line interface backed by the canonical engine."""
import argparse
import json
import sys
import engine
def output(value): print(json.dumps(value, indent=2, sort_keys=True))
def common(parser): parser.add_argument("--root", required=True); parser.add_argument("--revision", required=True, type=int)
def main(argv=None):
    parser = argparse.ArgumentParser(description="Portrait Photography Tracker CLI"); commands = parser.add_subparsers(dest="command", required=True)
    init = commands.add_parser("init"); init.add_argument("--root", required=True)
    validate = commands.add_parser("validate"); validate.add_argument("--root", required=True)
    backup = commands.add_parser("backup"); backup.add_argument("--root", required=True)
    migrate = commands.add_parser("migrate-v3"); migrate.add_argument("--root", required=True)
    migrate4 = commands.add_parser("migrate-v4"); migrate4.add_argument("--root", required=True)
    add = commands.add_parser("add-task"); common(add); add.add_argument("--title", required=True); add.add_argument("--phase", required=True); add.add_argument("--due", default=""); add.add_argument("--notes", default="")
    update = commands.add_parser("update-task"); common(update); update.add_argument("--id", required=True); update.add_argument("--status", required=True, choices=("NOT_STARTED", "IN_PROGRESS", "COMPLETED", "BLOCKED")); update.add_argument("--due", default=""); update.add_argument("--notes", default=""); update.add_argument("--blocker", default="")
    shoot = commands.add_parser("add-shoot"); common(shoot); shoot.add_argument("--id", required=True); shoot.add_argument("--title", required=True); shoot.add_argument("--purpose", required=True); shoot.add_argument("--style", required=True); shoot.add_argument("--subject", default=""); shoot.add_argument("--planned-date", default="")
    stage = commands.add_parser("transition-shoot"); common(stage); stage.add_argument("--id", required=True); stage.add_argument("--stage", required=True); stage.add_argument("--reason", default="")
    args = parser.parse_args(argv)
    try:
        if args.command == "init": result = engine.initialise(args.root)
        elif args.command == "validate": result = engine.read(args.root)
        elif args.command == "backup": sys.stdout.write(engine.backup_json(engine.read(args.root))); return 0
        elif args.command == "migrate-v3": result = engine.migrate_v2_to_v3(args.root)
        elif args.command == "migrate-v4": result = engine.migrate_to_v4(args.root)
        elif args.command == "add-task": result = engine.add_task(args.root, args.revision, args.title, args.phase, args.due, args.notes)
        elif args.command == "update-task": result = engine.update_task(args.root, args.revision, args.id, args.status, args.due, args.notes, args.blocker)
        elif args.command == "add-shoot": result = engine.add_shoot(args.root, args.revision, args.id, args.title, args.purpose, args.style, args.subject, args.planned_date)
        else: result = engine.transition_shoot(args.root, args.revision, args.id, args.stage, args.reason)
        output(result); return 0
    except (engine.EngineError, ValueError) as exc: parser.error(str(exc))
if __name__ == "__main__": sys.exit(main())
