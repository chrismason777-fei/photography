#!/usr/bin/env python3
"""Semantic command-line interface backed by the same canonical engine."""
import argparse
import json
import sys

import engine


def output(value):
    print(json.dumps(value, indent=2, sort_keys=True, ensure_ascii=False))


def add_common(parser, revision=True):
    parser.add_argument("--root", required=True)
    if revision:
        parser.add_argument("--revision", required=True, type=int)


def main(argv=None):
    parser = argparse.ArgumentParser(description="Portrait Photography Relaunch Tracker CLI")
    commands = parser.add_subparsers(dest="command", required=True)

    command = commands.add_parser("init", help="initialise a new operational data root without overwriting")
    add_common(command, False)
    command = commands.add_parser("validate", help="validate all canonical state")
    add_common(command, False)
    command = commands.add_parser("export", help="export deterministic Markdown")
    add_common(command, False); command.add_argument("--date", default="2026-10-10")

    command = commands.add_parser("add-shoot")
    add_common(command); command.add_argument("--id", required=True); command.add_argument("--title", required=True)
    command.add_argument("--type", required=True); command.add_argument("--subject", default="")
    command.add_argument("--planned-date", default=""); command.add_argument("--delivery-deadline", default="")

    command = commands.add_parser("update-shoot")
    add_common(command); command.add_argument("--id", required=True); command.add_argument("--json", required=True, help="JSON object of allowed fields")

    command = commands.add_parser("transition-shoot")
    add_common(command); command.add_argument("--id", required=True); command.add_argument("--stage", required=True)
    command.add_argument("--reason", default=""); command.add_argument("--override-reason", default="")

    command = commands.add_parser("record-culling")
    add_common(command); command.add_argument("--id", required=True); command.add_argument("--json", required=True, help="JSON object with counts, passes, notes and proposedChange")

    command = commands.add_parser("record-activity")
    add_common(command); command.add_argument("--summary", required=True); command.add_argument("--reason", default="")

    command = commands.add_parser("add-action")
    add_common(command); command.add_argument("--id", required=True); command.add_argument("--text", required=True); command.add_argument("--due", required=True)

    command = commands.add_parser("update-readiness")
    add_common(command); command.add_argument("--section", required=True, choices=sorted(engine.READINESS_SECTIONS))
    command.add_argument("--item", required=True); command.add_argument("--complete", required=True, choices=("yes", "no")); command.add_argument("--note", default="")

    command = commands.add_parser("record-software-evaluation")
    add_common(command); command.add_argument("--application", required=True); command.add_argument("--intended-role", required=True)
    command.add_argument("--test-shoot", required=True); command.add_argument("--test-date", required=True); command.add_argument("--result", required=True)
    command.add_argument("--friction", default=""); command.add_argument("--decision", required=True); command.add_argument("--decision-reason", required=True)

    command = commands.add_parser("record-client-event")
    add_common(command); command.add_argument("--id", required=True); command.add_argument("--kind", required=True); command.add_argument("--date", required=True)
    command.add_argument("--contact", required=True); command.add_argument("--source", default=""); command.add_argument("--notes", default=""); command.add_argument("--evidence", default="")

    command = commands.add_parser("update-counts")
    add_common(command); command.add_argument("--portfolio-images", type=int, required=True); command.add_argument("--testimonials", type=int, required=True)
    command.add_argument("--activate-client-search", action="store_true")

    arguments = parser.parse_args(argv)
    try:
        if arguments.command == "init":
            result = engine.initialise(arguments.root)
        elif arguments.command == "validate":
            result = engine.read(arguments.root)
        elif arguments.command == "export":
            sys.stdout.write(engine.export_markdown(engine.read(arguments.root), arguments.date)); return 0
        elif arguments.command == "add-shoot":
            result = engine.add_shoot(arguments.root, arguments.revision, arguments.id, arguments.title, arguments.type,
                                      arguments.subject, arguments.planned_date, arguments.delivery_deadline)
        elif arguments.command == "update-shoot":
            result = engine.update_shoot(arguments.root, arguments.revision, arguments.id, json.loads(arguments.json))
        elif arguments.command == "transition-shoot":
            result = engine.transition_shoot(arguments.root, arguments.revision, arguments.id, arguments.stage, arguments.reason, arguments.override_reason)
        elif arguments.command == "record-culling":
            values = json.loads(arguments.json)
            result = engine.record_culling(arguments.root, arguments.revision, arguments.id, values["counts"], values["passes"], values.get("notes", ""), values.get("proposedChange", ""))
        elif arguments.command == "record-activity":
            result = engine.record_activity(arguments.root, arguments.revision, arguments.summary, arguments.reason)
        elif arguments.command == "add-action":
            result = engine.add_action(arguments.root, arguments.revision, arguments.id, arguments.text, arguments.due)
        elif arguments.command == "update-readiness":
            result = engine.update_readiness_item(arguments.root, arguments.revision, arguments.section, arguments.item, arguments.complete == "yes", arguments.note)
        elif arguments.command == "record-software-evaluation":
            result = engine.record_software_evaluation(arguments.root, arguments.revision, arguments.application, arguments.intended_role,
                                                       arguments.test_shoot, arguments.test_date, arguments.result, arguments.friction,
                                                       arguments.decision, arguments.decision_reason)
        elif arguments.command == "record-client-event":
            result = engine.record_client_event(arguments.root, arguments.revision, arguments.id, arguments.kind, arguments.date,
                                                arguments.contact, arguments.source, arguments.notes, arguments.evidence)
        else:
            result = engine.update_programme_counts(arguments.root, arguments.revision, arguments.portfolio_images,
                                                    arguments.testimonials, arguments.activate_client_search)
        output(result)
        return 0
    except (engine.EngineError, ValueError, json.JSONDecodeError) as exc:
        parser.error(str(exc))


if __name__ == "__main__":
    main()
