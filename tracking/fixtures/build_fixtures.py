#!/usr/bin/env python3
"""Rebuild deterministic representative tracker fixtures."""
import copy
import json
from pathlib import Path
import sys

REPOSITORY = Path(__file__).parents[1]
sys.path.insert(0, str(REPOSITORY))
import engine

FIXTURES = Path(__file__).parent
AT = "2026-10-10T08:00:00Z"


def save(name, state, valid=True):
    destination = FIXTURES / name
    destination.mkdir(parents=True, exist_ok=True)
    path = destination / engine.STATE_FILE
    if valid:
        engine.validate(state)
        engine._atomic_write(path, state)
    else:
        path.write_text(json.dumps(state, indent=2, sort_keys=True) + "\n", encoding="utf-8")


def mark_all(items):
    for item in items:
        item.update({"complete": True, "completedAt": AT, "note": "Representative fixture completion."})


def completed_shoot(shoot_id, title, shoot_type):
    shoot = engine.new_shoot(shoot_id, title, shoot_type, "Subject " + shoot_id, "2026-10-24", "2026-11-05")
    shoot.update({"actualDate": "2026-10-24", "location": "Simple indoor location", "objective": "Produce a coherent portrait set.",
                  "brief": "Representative fixture brief.", "consentStatus": "SIGNED", "portfolioPermission": "GRANTED",
                  "promisedImages": 4, "actualDeliveryDate": "2026-11-04", "stage": "DELIVERED", "finishedImages": 5,
                  "deliveryStatus": "DELIVERED", "testimonialStatus": "RECEIVED", "portfolioSelections": 4})
    shoot["culling"].update({"total": 180, "reject": 35, "pick": 50, "stars2": 30, "stars3": 16, "stars4": 5, "stars5": 1,
                              "notes": "Three passes completed without changing the selection system."})
    for index, pass_id in enumerate(("technical", "comparison", "story")):
        shoot["culling"]["passes"][pass_id] = {"minutes": 20 + index * 5, "completedAt": "2026-10-25T%02d:00:00Z" % (8 + index)}
    return shoot


def main():
    new = engine.initial_state()
    save("new-tracker", new)

    workflow = copy.deepcopy(new)
    shoot = engine.new_shoot("workflow-old", "Old portrait workflow test", "WORKFLOW_TEST", "Archive subject", "2026-10-12", "2026-10-18")
    shoot.update({"actualDate": "2026-10-12", "stage": "EDITING", "consentStatus": "NOT_REQUIRED", "portfolioPermission": "NOT_REQUIRED",
                  "promisedImages": 5, "finishedImages": 3, "objective": "Test the complete workflow.", "brief": "Use an existing shoot.",
                  "notes": "Affinity retouching in progress."})
    shoot["culling"].update({"total": 120, "reject": 20, "pick": 35, "stars2": 20, "stars3": 8, "stars4": 3, "stars5": 1})
    for pass_id in ("technical", "comparison", "story"):
        shoot["culling"]["passes"][pass_id] = {"minutes": 18, "completedAt": AT}
    workflow["shoots"].append(shoot)
    workflow["history"].append(engine._event("SHOOT_ADDED", {"shootId": shoot["id"], "newState": "PLANNED"}, AT))
    workflow["revision"] = 2
    save("workflow-test-shoot", workflow)

    partial = copy.deepcopy(new)
    shoot = engine.new_shoot("headshot-partial", "Clean headshot study", "CLEAN_HEADSHOT", "Subject A", "2026-10-25", "2026-11-02")
    shoot.update({"actualDate": "2026-10-25", "stage": "TECHNICAL_CULL_COMPLETE", "consentStatus": "SIGNED", "portfolioPermission": "GRANTED"})
    shoot["culling"].update({"total": 220, "reject": 40, "pick": 65, "stars2": 0, "stars3": 0, "stars4": 0, "stars5": 0})
    shoot["culling"]["passes"]["technical"] = {"minutes": 28, "completedAt": AT}
    partial["shoots"].append(shoot); partial["revision"] = 2
    save("partially-culled-shoot", partial)

    delivered = copy.deepcopy(new)
    delivered["shoots"].append(completed_shoot("editorial-01", "Editorial portrait", "EDITORIAL"))
    delivered["programme"].update({"portfolioImageCount": 4, "testimonialCount": 1})
    delivered["revision"] = 3
    save("delivered-portfolio-shoot", delivered)

    ready = copy.deepcopy(new)
    ready["shoots"] = [completed_shoot("headshot-01", "Clean headshot", "CLEAN_HEADSHOT"),
                       completed_shoot("environment-01", "Environmental portrait", "ENVIRONMENTAL"),
                       completed_shoot("editorial-01", "Editorial portrait", "EDITORIAL")]
    for key in ("workflowReadiness", "portfolioReadiness", "clientReadiness"):
        mark_all(ready[key])
    ready["programme"].update({"portfolioImageCount": 14, "testimonialCount": 3})
    ready["revision"] = 10
    save("ready-for-january", ready)

    invalid = copy.deepcopy(new)
    invalid["actions"][0]["due"] = "2026-12-12"
    save("invalid-december-obligation", invalid, False)


if __name__ == "__main__":
    main()
