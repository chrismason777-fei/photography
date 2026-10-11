"""Canonical state engine for the Portrait Photography Relaunch Tracker.

Python 3.9 standard library only. Every mutation is validated, copied, validated
again, fsynced to a same-directory temporary file, and atomically replaced.
"""
import copy
import datetime
import json
import os
import tempfile
from pathlib import Path, PurePosixPath

SCHEMA_VERSION = 1
STATE_FILE = "tracker.json"
ACTOR = "PHOTOGRAPHER"
MAX_TEXT = 8000
BLACKOUT_START = "2026-12-01"
BLACKOUT_END = "2026-12-31"
SHOOT_STAGES = (
    "PLANNED", "SHOT", "BACKED_UP", "TECHNICAL_CULL_COMPLETE",
    "COMPARISON_CULL_COMPLETE", "STORY_CULL_COMPLETE", "SELECTED",
    "EDITING", "READY_TO_DELIVER", "DELIVERED", "ARCHIVED",
)
SHOOT_TYPES = {"WORKFLOW_TEST", "CLEAN_HEADSHOT", "ENVIRONMENTAL", "EDITORIAL", "CLIENT", "OTHER"}
PERMISSION_STATUSES = {"UNKNOWN", "NOT_REQUIRED", "REQUESTED", "GRANTED", "DECLINED"}
CONSENT_STATUSES = {"UNKNOWN", "NOT_REQUIRED", "REQUESTED", "SIGNED", "DECLINED"}
DELIVERY_STATUSES = {"NOT_STARTED", "PREPARING", "READY", "DELIVERED"}
TESTIMONIAL_STATUSES = {"NOT_REQUESTED", "REQUESTED", "RECEIVED", "DECLINED"}
SOFTWARE_DECISIONS = {"KEEP", "CONTINUE_EVALUATING", "REJECT"}
CLIENT_KINDS = {"ENQUIRY", "INTRODUCTORY_SESSION", "BOOKING", "PAID_SHOOT", "TESTIMONIAL", "REFERRAL", "OFFER_CHANGE"}
ACTION_STATUSES = {"TODO", "DONE", "BLOCKED"}

PHASES = (
    {"id": "restore", "name": "Restore Workflow", "start": "2026-10-10", "end": "2026-10-18",
     "outcome": "Back up the catalogue and originals, complete one old portrait shoot end to end, test Portrait Selection v1, retouch five images, record timings and friction, and confirm the operational stack."},
    {"id": "shoots", "name": "Produce Portfolio Shoots", "start": "2026-10-19", "end": "2026-11-16",
     "outcome": "Produce a clean headshot, an environmental or personal-brand portrait, and a character-led or editorial portrait."},
    {"id": "portfolio", "name": "Finalise Portfolio", "start": "2026-11-17", "end": "2026-11-23",
     "outcome": "Present 12–18 consistent, non-duplicative images, document two lighting approaches, select an initial direction, and record at least two testimonials."},
    {"id": "client_system", "name": "Build Minimum Client System", "start": "2026-11-24", "end": "2026-11-30",
     "outcome": "Complete the minimum offer, booking, payment, release, backup, proofing, delivery, contact and outreach system, then perform one dry run and final backup."},
    {"id": "reactivation", "name": "January Reactivation", "start": "2027-01-02", "end": "2027-01-08",
     "outcome": "Review the portfolio after the break, warm up culling and retouching, check the client processes, reactivate the portfolio and identify five warm contacts."},
    {"id": "client_search", "name": "Client Search", "start": "2027-01-09", "end": None,
     "outcome": "Test whether people enquire, book, pay and recommend without expanding into a general-purpose CRM."},
)

CLIENT_ITEMS = (
    ("positioning", "Concise positioning statement"), ("offer", "One primary portrait offer"),
    ("packages", "Two simple packages"), ("pricing", "Provisional pricing"),
    ("questionnaire", "Enquiry questionnaire"), ("prep_guide", "Preparation guide"),
    ("contract", "Contract process"), ("model_release", "Model-release process"),
    ("payment", "Payment and invoice process"), ("cancellation", "Cancellation/rescheduling policy"),
    ("backup", "Backup procedure"), ("proofing", "Proofing and selection procedure"),
    ("delivery", "Delivery procedure"), ("messages", "Standard client messages"),
    ("shareable_portfolio", "Shareable portfolio"), ("contact_list", "January launch contact list"),
    ("outreach", "January announcement and outreach messages"), ("dry_run", "Complete pretend booking/dry run"),
    ("final_backup", "Final backup recorded"),
)

WORKFLOW_ITEMS = (
    ("catalogue_backup", "Lightroom catalogue backed up"),
    ("originals_backup", "Original photographs backed up"),
    ("old_shoot", "One old portrait shoot completed end to end"),
    ("selection_test", "Portrait Selection v1 tested"),
    ("five_retouched", "Five images developed and retouched in Affinity"),
    ("timings", "Workflow timings and friction recorded"),
    ("stack", "Primary operational stack confirmed"),
)

JANUARY_ITEMS = (
    ("portfolio_review", "Portfolio reviewed after the break"),
    ("culling_warmup", "Old-shoot culling warm-up completed"),
    ("editing_warmup", "One-photograph editing warm-up completed"),
    ("process_check", "Enquiry, payment and delivery processes checked"),
    ("portfolio_reactivated", "Portfolio published or reactivated"),
    ("five_contacts", "First five warm contacts or referral partners identified"),
)

PORTFOLIO_ITEMS = (
    ("consistency_review", "Colour, skin tone and retouching consistency reviewed"),
    ("weak_removed", "Weak and duplicate images removed"),
    ("lighting_one", "First repeatable lighting approach documented"),
    ("lighting_two", "Second repeatable lighting approach documented"),
    ("direction", "Initial portrait direction selected"),
)


class EngineError(Exception):
    pass


class StaleRevision(EngineError):
    pass


def timestamp():
    return datetime.datetime.now(datetime.timezone.utc).replace(microsecond=0).isoformat().replace("+00:00", "Z")


def _text(value, name, required=False, maximum=MAX_TEXT):
    if value is None:
        value = ""
    if not isinstance(value, str):
        raise ValueError(name + " must be text")
    value = value.strip()
    if required and not value:
        raise ValueError(name + " is required")
    if len(value) > maximum:
        raise ValueError(name + " is too long")
    return value


def _date(value, name, required=False):
    value = _text(value, name, required)
    if not value:
        return ""
    try:
        datetime.date.fromisoformat(value)
    except ValueError:
        raise ValueError(name + " must be YYYY-MM-DD")
    return value


def _utc(value):
    value = _text(value, "timestamp", True)
    if not value.endswith("Z"):
        raise ValueError("timestamp must be UTC and end in Z")
    try:
        datetime.datetime.fromisoformat(value[:-1] + "+00:00")
    except ValueError:
        raise ValueError("timestamp must be a valid UTC timestamp")
    return value


def in_blackout(value):
    return bool(value and BLACKOUT_START <= value <= BLACKOUT_END)


def _work_date(value, name, required=False):
    value = _date(value, name, required)
    if in_blackout(value):
        raise ValueError(name + " cannot fall inside the December 2026 blackout")
    return value


def _relative_path(value):
    value = _text(value, "reference path", True, 500)
    path = PurePosixPath(value)
    if path.is_absolute() or ".." in path.parts or str(path) in (".", ""):
        raise ValueError("reference path must be relative and contained")
    return str(path)


def _bool(value, name):
    if not isinstance(value, bool):
        raise ValueError(name + " must be true or false")
    return value


def _count(value, name):
    if isinstance(value, bool) or not isinstance(value, int) or value < 0:
        raise ValueError(name + " must be a non-negative integer")
    return value


def _event(event_type, details=None, at=None):
    event = {"recordedAt": _utc(at or timestamp()), "actor": ACTOR, "eventType": event_type}
    if details:
        event.update(copy.deepcopy(details))
    return event


def _items(definitions):
    return [{"id": item_id, "label": label, "complete": False, "note": "", "completedAt": ""}
            for item_id, label in definitions]


def initial_state():
    return {
        "schemaVersion": SCHEMA_VERSION,
        "revision": 1,
        "programme": {
            "title": "Portrait Photography Relaunch Tracker",
            "preparationDeadline": "2026-11-30",
            "blackout": {"start": BLACKOUT_START, "end": BLACKOUT_END,
                         "reason": "Photography work is unavailable throughout December 2026."},
            "phases": copy.deepcopy(list(PHASES)),
            "portfolioImageCount": 0,
            "testimonialCount": 0,
            "clientSearchActivated": False,
        },
        "actions": [
            {"id": "backup-catalogue", "text": "Back up Lightroom catalogue and original photographs", "due": "2026-10-11", "status": "TODO", "blocker": ""},
            {"id": "choose-old-shoot", "text": "Choose the old portrait shoot for the workflow test", "due": "2026-10-12", "status": "TODO", "blocker": ""},
            {"id": "install-affinity", "text": "Install and test Affinity", "due": "2026-10-13", "status": "TODO", "blocker": ""},
        ],
        "workflowReadiness": _items(WORKFLOW_ITEMS),
        "portfolioReadiness": _items(PORTFOLIO_ITEMS),
        "clientReadiness": _items(CLIENT_ITEMS),
        "januaryReadiness": _items(JANUARY_ITEMS),
        "software": [
            {"application": "Lightroom Classic", "role": "Library, import, organisation and culling", "status": "OPERATIONAL",
             "constraint": "Develop, Map and Edit In are unavailable without the subscription.", "evaluations": []},
            {"application": "Affinity", "role": "RAW development and portrait retouching", "status": "TO_TEST",
             "constraint": "Install and test before making it operational.", "evaluations": []},
            {"application": "darktable", "role": "Candidate long-term replacement for Lightroom library and RAW development", "status": "EVALUATION_ONLY",
             "constraint": "Test only on a duplicate shoot; it must not become a prerequisite for the November plan.", "evaluations": []},
        ],
        "shoots": [],
        "clientSearch": [],
        "history": [_event("TRACKER_INITIALISED", {"summary": "Seeded the fixed October 2026 to January 2027 relaunch plan."})],
    }


def _validate_item_list(values, definitions, name):
    if not isinstance(values, list) or len(values) != len(definitions):
        raise ValueError(name + " has the wrong items")
    expected = [x[0] for x in definitions]
    if [x.get("id") for x in values if isinstance(x, dict)] != expected:
        raise ValueError(name + " item IDs or order changed")
    for item in values:
        _text(item.get("label"), name + " label", True)
        _bool(item.get("complete"), name + " complete")
        _text(item.get("note"), name + " note")
        completed = item.get("completedAt", "")
        if completed:
            _utc(completed)
        if item["complete"] != bool(completed):
            raise ValueError(name + " completedAt must match completion state")


def _validate_culling(culling):
    if not isinstance(culling, dict):
        raise ValueError("culling must be an object")
    keys = ("total", "reject", "pick", "stars2", "stars3", "stars4", "stars5")
    counts = {key: _count(culling.get(key), "culling " + key) for key in keys}
    if counts["reject"] + counts["pick"] > counts["total"]:
        raise ValueError("reject and pick counts cannot exceed total captures")
    if not (counts["stars5"] <= counts["stars4"] <= counts["stars3"] <= counts["stars2"] <= counts["pick"] <= counts["total"]):
        raise ValueError("star counts must descend from picks through 2, 3, 4 and 5 stars")
    for pass_id in ("technical", "comparison", "story"):
        record = culling.get("passes", {}).get(pass_id)
        if not isinstance(record, dict):
            raise ValueError("missing culling pass " + pass_id)
        minutes = _count(record.get("minutes"), pass_id + " minutes")
        completed = record.get("completedAt", "")
        if completed:
            _utc(completed)
        if not completed and minutes:
            raise ValueError(pass_id + " minutes require a completion timestamp")
    _text(culling.get("notes"), "selection notes")
    _text(culling.get("proposedChange"), "selection-system proposed change")


def _validate_shoot(shoot):
    if not isinstance(shoot, dict):
        raise ValueError("shoot must be an object")
    _text(shoot.get("id"), "shoot id", True, 80)
    _text(shoot.get("title"), "shoot title", True, 200)
    if shoot.get("type") not in SHOOT_TYPES:
        raise ValueError("invalid shoot type")
    for key in ("subject", "location", "objective", "brief", "blockers", "notes"):
        _text(shoot.get(key), "shoot " + key)
    _work_date(shoot.get("plannedDate"), "planned shoot date")
    _date(shoot.get("actualDate"), "actual shoot date")
    _work_date(shoot.get("deliveryDeadline"), "delivery deadline")
    _date(shoot.get("actualDeliveryDate"), "actual delivery date")
    if shoot.get("consentStatus") not in CONSENT_STATUSES:
        raise ValueError("invalid consent status")
    if shoot.get("portfolioPermission") not in PERMISSION_STATUSES:
        raise ValueError("invalid portfolio permission")
    if shoot.get("stage") not in SHOOT_STAGES:
        raise ValueError("invalid shoot stage")
    if shoot.get("deliveryStatus") not in DELIVERY_STATUSES:
        raise ValueError("invalid delivery status")
    if shoot.get("testimonialStatus") not in TESTIMONIAL_STATUSES:
        raise ValueError("invalid testimonial status")
    promised = _count(shoot.get("promisedImages"), "promised images")
    finished = _count(shoot.get("finishedImages"), "finished images")
    portfolio = _count(shoot.get("portfolioSelections"), "portfolio selections")
    if portfolio > finished:
        raise ValueError("portfolio selections cannot exceed finished images")
    refs = shoot.get("references")
    if not isinstance(refs, list):
        raise ValueError("references must be a list")
    checked = [_relative_path(value) for value in refs]
    if len(set(checked)) != len(checked):
        raise ValueError("references contain a duplicate")
    _validate_culling(shoot.get("culling"))
    if shoot["stage"] in {"DELIVERED", "ARCHIVED"}:
        problems = delivery_gaps(shoot)
        override = shoot.get("deliveryOverride")
        if problems and not (isinstance(override, dict) and _text(override.get("reason"), "override reason", True)):
            raise ValueError("delivered shoot has unmet prerequisites: " + "; ".join(problems))
    override = shoot.get("deliveryOverride")
    if override is not None:
        if not isinstance(override, dict):
            raise ValueError("delivery override must be an object or null")
        _text(override.get("reason"), "override reason", True)
        _utc(override.get("recordedAt"))


def _validate_history(history):
    if not isinstance(history, list):
        raise ValueError("history must be an array")
    for event in history:
        if not isinstance(event, dict):
            raise ValueError("history event must be an object")
        _utc(event.get("recordedAt"))
        if event.get("actor") != ACTOR:
            raise ValueError("history actor must be PHOTOGRAPHER")
        _text(event.get("eventType"), "history event type", True)
        if "reason" in event:
            _text(event["reason"], "history reason", True)


def validate(state):
    if not isinstance(state, dict):
        raise ValueError("state must be an object")
    if state.get("schemaVersion") != SCHEMA_VERSION:
        raise ValueError("schemaVersion must be 1")
    if isinstance(state.get("revision"), bool) or not isinstance(state.get("revision"), int) or state["revision"] < 1:
        raise ValueError("revision must be a positive integer")
    programme = state.get("programme")
    if not isinstance(programme, dict):
        raise ValueError("programme is required")
    _text(programme.get("title"), "programme title", True)
    if programme.get("preparationDeadline") != "2026-11-30":
        raise ValueError("preparation deadline is fixed at 2026-11-30")
    if programme.get("blackout") != {"start": BLACKOUT_START, "end": BLACKOUT_END, "reason": "Photography work is unavailable throughout December 2026."}:
        raise ValueError("December blackout is fixed")
    if programme.get("phases") != list(PHASES):
        raise ValueError("phase plan is fixed")
    _count(programme.get("portfolioImageCount"), "portfolio image count")
    _count(programme.get("testimonialCount"), "testimonial count")
    _bool(programme.get("clientSearchActivated"), "client search activated")
    _validate_item_list(state.get("workflowReadiness"), WORKFLOW_ITEMS, "workflow readiness")
    _validate_item_list(state.get("portfolioReadiness"), PORTFOLIO_ITEMS, "portfolio readiness")
    _validate_item_list(state.get("clientReadiness"), CLIENT_ITEMS, "client readiness")
    _validate_item_list(state.get("januaryReadiness"), JANUARY_ITEMS, "January readiness")
    actions = state.get("actions")
    if not isinstance(actions, list):
        raise ValueError("actions must be an array")
    action_ids = []
    for action in actions:
        action_ids.append(_text(action.get("id"), "action id", True, 80))
        _text(action.get("text"), "action text", True, 500)
        _work_date(action.get("due"), "action due date", True)
        if action.get("status") not in ACTION_STATUSES:
            raise ValueError("invalid action status")
        _text(action.get("blocker"), "action blocker", False, 1000)
        if action["status"] == "BLOCKED" and not action["blocker"].strip():
            raise ValueError("blocked action requires a blocker")
    if len(action_ids) != len(set(action_ids)):
        raise ValueError("action IDs must be unique")
    shoots = state.get("shoots")
    if not isinstance(shoots, list):
        raise ValueError("shoots must be an array")
    for shoot in shoots:
        _validate_shoot(shoot)
    ids = [shoot["id"] for shoot in shoots]
    if len(ids) != len(set(ids)):
        raise ValueError("shoot IDs must be unique")
    software = state.get("software")
    if not isinstance(software, list) or [x.get("application") for x in software if isinstance(x, dict)] != ["Lightroom Classic", "Affinity", "darktable"]:
        raise ValueError("software seed records are required in fixed order")
    for record in software:
        for key in ("application", "role", "status", "constraint"):
            _text(record.get(key), "software " + key, True)
        if not isinstance(record.get("evaluations"), list):
            raise ValueError("software evaluations must be an array")
        for evaluation in record["evaluations"]:
            _text(evaluation.get("intendedRole"), "evaluation intended role", True)
            _text(evaluation.get("testShoot"), "evaluation test shoot", True)
            _date(evaluation.get("testDate"), "evaluation date", True)
            _text(evaluation.get("result"), "evaluation result", True)
            _text(evaluation.get("friction"), "evaluation friction")
            if evaluation.get("decision") not in SOFTWARE_DECISIONS:
                raise ValueError("invalid software decision")
            _text(evaluation.get("decisionReason"), "software decision reason", True)
    client = state.get("clientSearch")
    if not isinstance(client, list):
        raise ValueError("clientSearch must be an array")
    for record in client:
        _text(record.get("id"), "client record id", True)
        if record.get("kind") not in CLIENT_KINDS:
            raise ValueError("invalid client-search record kind")
        _date(record.get("date"), "client record date", True)
        _text(record.get("contact"), "client contact", True)
        _text(record.get("source"), "referral source")
        _text(record.get("notes"), "client record notes")
        if record["kind"] == "OFFER_CHANGE":
            _text(record.get("evidence"), "offer-change evidence", True)
    _validate_history(state.get("history"))
    return state


def state_path(root):
    root_path = Path(root).expanduser().resolve()
    return root_path / STATE_FILE


def contained_path(root, relative):
    root_path = Path(root).expanduser().resolve()
    destination = (root_path / _relative_path(relative)).resolve()
    if destination == root_path or root_path not in destination.parents:
        raise ValueError("path escapes the configured data root")
    return destination


def read(root):
    path = state_path(root)
    try:
        with path.open(encoding="utf-8") as handle:
            return validate(json.load(handle))
    except Exception as exc:
        if isinstance(exc, EngineError):
            raise
        raise EngineError("read failed for %s: %s" % (path, exc))


def _atomic_write(path, state):
    validate(state)
    descriptor, temporary = tempfile.mkstemp(prefix=".tracker-", suffix=".json", dir=str(path.parent))
    try:
        with os.fdopen(descriptor, "w", encoding="utf-8") as handle:
            json.dump(state, handle, indent=2, sort_keys=True, ensure_ascii=False)
            handle.write("\n")
            handle.flush()
            os.fsync(handle.fileno())
        os.replace(temporary, path)
        try:
            directory_fd = os.open(str(path.parent), os.O_RDONLY)
            try:
                os.fsync(directory_fd)
            finally:
                os.close(directory_fd)
        except OSError:
            pass
    finally:
        if os.path.exists(temporary):
            os.unlink(temporary)


def initialise(root):
    root_path = Path(root).expanduser().resolve()
    path = root_path / STATE_FILE
    try:
        root_path.mkdir(parents=True, exist_ok=True)
        if path.exists():
            raise ValueError("canonical data already exists")
        state = initial_state()
        validate(state)
        _atomic_write(path, state)
        return state
    except Exception as exc:
        if isinstance(exc, EngineError):
            raise
        raise EngineError("initialise failed for %s: %s. Existing data was not overwritten." % (root_path, exc))


def mutate(root, expected_revision, operation, details, change, at=None):
    before = read(root)
    if expected_revision is not None and int(expected_revision) != before["revision"]:
        raise StaleRevision("stale form: expected revision %s but current revision is %s" % (expected_revision, before["revision"]))
    after = copy.deepcopy(before)
    try:
        change(after)
        after["history"].append(_event(operation, details, at))
        after["revision"] += 1
        validate(after)
        _atomic_write(state_path(root), after)
        return after
    except (EngineError, StaleRevision):
        raise
    except Exception as exc:
        raise EngineError("%s failed: %s. Canonical state was not changed." % (operation, exc))


def _shoot(state, shoot_id):
    matches = [shoot for shoot in state["shoots"] if shoot["id"] == shoot_id]
    if len(matches) != 1:
        raise ValueError("unknown shoot: " + shoot_id)
    return matches[0]


def new_shoot(shoot_id, title, shoot_type, subject="", planned_date="", delivery_deadline=""):
    return {
        "id": _text(shoot_id, "shoot id", True, 80), "title": _text(title, "shoot title", True, 200),
        "type": _text(shoot_type, "shoot type", True).upper(), "subject": _text(subject, "subject"),
        "plannedDate": _work_date(planned_date, "planned shoot date"), "actualDate": "",
        "location": "", "objective": "", "brief": "", "consentStatus": "UNKNOWN",
        "portfolioPermission": "UNKNOWN", "promisedImages": 0,
        "deliveryDeadline": _work_date(delivery_deadline, "delivery deadline"), "actualDeliveryDate": "",
        "stage": "PLANNED", "blockers": "", "notes": "", "references": [],
        "culling": {"total": 0, "reject": 0, "pick": 0, "stars2": 0, "stars3": 0, "stars4": 0, "stars5": 0,
                    "passes": {key: {"minutes": 0, "completedAt": ""} for key in ("technical", "comparison", "story")},
                    "notes": "", "proposedChange": ""},
        "finishedImages": 0, "deliveryStatus": "NOT_STARTED", "testimonialStatus": "NOT_REQUESTED",
        "portfolioSelections": 0, "deliveryOverride": None,
    }


def add_shoot(root, expected_revision, shoot_id, title, shoot_type, subject="", planned_date="", delivery_deadline=""):
    try:
        shoot = new_shoot(shoot_id, title, shoot_type, subject, planned_date, delivery_deadline)
        _validate_shoot(shoot)
    except ValueError as exc:
        raise EngineError("SHOOT_ADDED failed: %s. Canonical state was not changed." % exc)
    def change(state):
        if any(value["id"] == shoot["id"] for value in state["shoots"]):
            raise ValueError("shoot ID already exists")
        state["shoots"].append(shoot)
    return mutate(root, expected_revision, "SHOOT_ADDED", {"shootId": shoot["id"], "newState": "PLANNED"}, change)


SHOOT_UPDATE_FIELDS = {
    "title", "type", "subject", "plannedDate", "actualDate", "location", "objective", "brief",
    "consentStatus", "portfolioPermission", "promisedImages", "deliveryDeadline", "actualDeliveryDate",
    "blockers", "notes", "references", "finishedImages", "deliveryStatus", "testimonialStatus", "portfolioSelections",
}


def update_shoot(root, expected_revision, shoot_id, changes):
    if set(changes) - SHOOT_UPDATE_FIELDS:
        raise EngineError("update shoot failed: protected or unknown field")
    def change(state):
        shoot = _shoot(state, shoot_id)
        for key, value in changes.items():
            if key in {"promisedImages", "finishedImages", "portfolioSelections"}:
                value = _count(value, key)
            elif key == "references":
                value = [_relative_path(item) for item in value]
            shoot[key] = value
        _validate_shoot(shoot)
    return mutate(root, expected_revision, "SHOOT_UPDATED", {"shootId": shoot_id, "fields": sorted(changes)}, change)


def delivery_gaps(shoot):
    gaps = []
    if SHOOT_STAGES.index(shoot["stage"]) < SHOOT_STAGES.index("BACKED_UP"):
        gaps.append("shoot is not backed up")
    for pass_id, label in (("technical", "technical"), ("comparison", "comparison"), ("story", "story")):
        if not shoot["culling"]["passes"][pass_id]["completedAt"]:
            gaps.append(label + " culling pass is incomplete")
    if shoot["finishedImages"] < shoot["promisedImages"]:
        gaps.append("promised finished-image count is not satisfied")
    if shoot["portfolioPermission"] == "UNKNOWN":
        gaps.append("portfolio/model usage status is not recorded")
    if not shoot["actualDeliveryDate"]:
        gaps.append("delivery date is not recorded")
    return gaps


def transition_shoot(root, expected_revision, shoot_id, destination, reason="", override_reason=""):
    destination = _text(destination, "destination", True).upper()
    if destination not in SHOOT_STAGES:
        raise EngineError("transition shoot failed: invalid destination")
    details = {"shootId": shoot_id, "newState": destination}
    def change(state):
        shoot = _shoot(state, shoot_id)
        old = shoot["stage"]
        details["previousState"] = old
        old_index, new_index = SHOOT_STAGES.index(old), SHOOT_STAGES.index(destination)
        if new_index == old_index:
            raise ValueError("shoot is already at " + destination)
        if new_index < old_index:
            _text(reason, "corrective transition reason", True)
        elif new_index != old_index + 1:
            raise ValueError("forward transitions must advance one stage at a time")
        if destination in {"DELIVERED", "ARCHIVED"}:
            gaps = delivery_gaps(shoot)
            if gaps:
                if not override_reason:
                    raise ValueError("delivery prerequisites are unmet: " + "; ".join(gaps))
                shoot["deliveryOverride"] = {"reason": _text(override_reason, "override reason", True), "recordedAt": timestamp(), "gaps": gaps}
        shoot["stage"] = destination
        if destination == "DELIVERED":
            shoot["deliveryStatus"] = "DELIVERED"
    if reason:
        details["reason"] = _text(reason, "reason", True)
    if override_reason:
        details["overrideReason"] = _text(override_reason, "override reason", True)
    return mutate(root, expected_revision, "SHOOT_STAGE_CHANGED", details, change)


def record_culling(root, expected_revision, shoot_id, counts, passes, notes="", proposed_change=""):
    def change(state):
        shoot = _shoot(state, shoot_id)
        culling = shoot["culling"]
        for key in ("total", "reject", "pick", "stars2", "stars3", "stars4", "stars5"):
            culling[key] = _count(counts[key], "culling " + key)
        for pass_id in ("technical", "comparison", "story"):
            culling["passes"][pass_id] = {"minutes": _count(passes[pass_id]["minutes"], pass_id + " minutes"),
                                                   "completedAt": passes[pass_id].get("completedAt", "")}
        culling["notes"] = _text(notes, "selection notes")
        culling["proposedChange"] = _text(proposed_change, "selection proposed change")
        _validate_culling(culling)
    details = {"shootId": shoot_id, "summary": "Culling counts and pass timings recorded."}
    if proposed_change:
        details["reason"] = _text(proposed_change, "selection proposed change", True)
        details["decisionRequired"] = True
    return mutate(root, expected_revision, "CULLING_RECORDED", details, change)


def record_activity(root, expected_revision, summary, reason="", at=None):
    summary = _text(summary, "activity", True)
    details = {"summary": summary}
    if reason:
        details["reason"] = _text(reason, "reason", True)
    return mutate(root, expected_revision, "ACTIVITY_RECORDED", details, lambda state: None, at)


def update_action(root, expected_revision, action_id, status, blocker=""):
    status = _text(status, "action status", True).upper()
    def change(state):
        matches = [item for item in state["actions"] if item["id"] == action_id]
        if len(matches) != 1:
            raise ValueError("unknown action")
        matches[0]["status"] = status
        matches[0]["blocker"] = _text(blocker, "blocker")
    return mutate(root, expected_revision, "ACTION_UPDATED", {"actionId": action_id, "newState": status}, change)


def add_action(root, expected_revision, action_id, text, due):
    try:
        action = {"id": _text(action_id, "action id", True, 80),
                  "text": _text(text, "action text", True, 500),
                  "due": _work_date(due, "action due date", True),
                  "status": "TODO", "blocker": ""}
    except ValueError as exc:
        raise EngineError("ACTION_ADDED failed: %s. Canonical state was not changed." % exc)
    def change(state):
        if any(item["id"] == action["id"] for item in state["actions"]):
            raise ValueError("action ID already exists")
        state["actions"].append(action)
    return mutate(root, expected_revision, "ACTION_ADDED", {"actionId": action["id"], "due": action["due"]}, change)


READINESS_SECTIONS = {
    "workflow": "workflowReadiness", "portfolio": "portfolioReadiness",
    "client": "clientReadiness", "january": "januaryReadiness",
}


def update_readiness_item(root, expected_revision, section, item_id, complete, note=""):
    key = READINESS_SECTIONS.get(section)
    if not key:
        raise EngineError("readiness update failed: invalid section")
    complete = bool(complete)
    def change(state):
        matches = [item for item in state[key] if item["id"] == item_id]
        if len(matches) != 1:
            raise ValueError("unknown readiness item")
        item = matches[0]
        item["complete"] = complete
        item["note"] = _text(note, "readiness note")
        item["completedAt"] = timestamp() if complete else ""
    return mutate(root, expected_revision, "READINESS_ITEM_UPDATED",
                  {"section": section, "itemId": item_id, "newState": "COMPLETE" if complete else "INCOMPLETE"}, change)


def update_programme_counts(root, expected_revision, portfolio_images, testimonials, activate_client_search=False):
    def change(state):
        state["programme"]["portfolioImageCount"] = _count(portfolio_images, "portfolio image count")
        state["programme"]["testimonialCount"] = _count(testimonials, "testimonial count")
        state["programme"]["clientSearchActivated"] = bool(activate_client_search)
    return mutate(root, expected_revision, "PROGRAMME_COUNTS_UPDATED",
                  {"portfolioImages": portfolio_images, "testimonials": testimonials, "clientSearchActivated": bool(activate_client_search)}, change)


def record_software_evaluation(root, expected_revision, application, intended_role, test_shoot, test_date,
                               result, friction, decision, decision_reason):
    decision = _text(decision, "software decision", True).upper()
    def change(state):
        matches = [item for item in state["software"] if item["application"] == application]
        if len(matches) != 1:
            raise ValueError("unknown software application")
        evaluation = {"intendedRole": _text(intended_role, "intended role", True),
                      "testShoot": _text(test_shoot, "test shoot", True),
                      "testDate": _date(test_date, "test date", True),
                      "result": _text(result, "test result", True),
                      "friction": _text(friction, "friction"),
                      "decision": decision, "decisionReason": _text(decision_reason, "decision reason", True)}
        matches[0]["evaluations"].append(evaluation)
        if decision == "KEEP":
            matches[0]["status"] = "OPERATIONAL"
        elif decision == "REJECT":
            matches[0]["status"] = "REJECTED"
    return mutate(root, expected_revision, "SOFTWARE_EVALUATION_RECORDED",
                  {"application": application, "decision": decision, "reason": decision_reason}, change)


def record_client_event(root, expected_revision, record_id, kind, date, contact, source="", notes="", evidence=""):
    kind = _text(kind, "client event kind", True).upper()
    def change(state):
        if any(item["id"] == record_id for item in state["clientSearch"]):
            raise ValueError("client record ID already exists")
        state["clientSearch"].append({"id": _text(record_id, "client record id", True), "kind": kind,
                                      "date": _date(date, "client record date", True),
                                      "contact": _text(contact, "contact", True), "source": _text(source, "source"),
                                      "notes": _text(notes, "notes"), "evidence": _text(evidence, "evidence")})
    return mutate(root, expected_revision, "CLIENT_SEARCH_EVENT_RECORDED",
                  {"recordId": record_id, "kind": kind, "contact": contact}, change)


def phase_for(date_value=None):
    value = _date(date_value or datetime.date.today().isoformat(), "current date", True)
    if BLACKOUT_START <= value <= BLACKOUT_END:
        return {"id": "blackout", "name": "December blackout", "start": BLACKOUT_START, "end": BLACKOUT_END,
                "outcome": "No photography work is expected during December."}
    for phase in PHASES:
        if value >= phase["start"] and (phase["end"] is None or value <= phase["end"]):
            return copy.deepcopy(phase)
    if value < PHASES[0]["start"]:
        return {"id": "before", "name": "Before the relaunch plan", "start": "", "end": PHASES[0]["start"], "outcome": "The relaunch begins on 10 October 2026."}
    return {"id": "pause", "name": "Planned pause", "start": "", "end": "", "outcome": "No photography work is scheduled."}


def planning_warnings(state):
    """Return plain-language signs of an obligation being hidden across December."""
    validate(state)
    warnings = []
    for shoot in state["shoots"]:
        planned = shoot["plannedDate"] or shoot["actualDate"]
        deadline = shoot["deliveryDeadline"]
        if planned and planned <= "2026-11-30" and deadline >= "2027-01-01":
            warnings.append("%s is planned before December but has a post-blackout delivery deadline; confirm that no work is expected during December." % shoot["title"])
        if planned and "2026-11-24" <= planned <= "2026-11-30" and shoot["promisedImages"] and not deadline:
            warnings.append("%s is planned in the final November week with promised images but no delivery deadline." % shoot["title"])
    return warnings


def readiness(state, current_date=None):
    validate(state)
    required_types = {"CLEAN_HEADSHOT", "ENVIRONMENTAL", "EDITORIAL"}
    ready_types = {shoot["type"] for shoot in state["shoots"]
                   if shoot["type"] in required_types and SHOOT_STAGES.index(shoot["stage"]) >= SHOOT_STAGES.index("DELIVERED")}
    workflow_missing = [item["label"] for item in state["workflowReadiness"] if not item["complete"]]
    portfolio_missing = [item["label"] for item in state["portfolioReadiness"] if not item["complete"]]
    if not 12 <= state["programme"]["portfolioImageCount"] <= 18:
        portfolio_missing.append("Portfolio must contain 12–18 final images")
    if state["programme"]["testimonialCount"] < 2:
        portfolio_missing.append("At least two testimonials are required")
    client_missing = [item["label"] for item in state["clientReadiness"] if not item["complete"]]
    shoot_missing = [label for shoot_type, label in (("CLEAN_HEADSHOT", "Clean headshot"),
                                                     ("ENVIRONMENTAL", "Environmental or personal-brand portrait"),
                                                     ("EDITORIAL", "Character-led or editorial portrait")) if shoot_type not in ready_types]
    january_missing = [item["label"] for item in state["januaryReadiness"] if not item["complete"]]
    ready_for_january_missing = workflow_missing + shoot_missing + portfolio_missing + client_missing
    today_value = current_date or datetime.date.today().isoformat()
    client_active_missing = list(january_missing)
    if ready_for_january_missing:
        client_active_missing.append("Preparation readiness is incomplete")
    if today_value < "2027-01-09":
        client_active_missing.append("Client search begins on 9 January 2027")
    if not state["programme"]["clientSearchActivated"]:
        client_active_missing.append("Client search has not been explicitly activated")
    return {
        "workflowTestReady": {"ready": not workflow_missing, "missing": workflow_missing},
        "threeShootsReady": {"ready": not shoot_missing, "missing": shoot_missing},
        "portfolioReady": {"ready": not portfolio_missing, "missing": portfolio_missing},
        "clientSystemReady": {"ready": not client_missing, "missing": client_missing},
        "readyForJanuary": {"ready": not ready_for_january_missing, "missing": ready_for_january_missing},
        "clientSearchActive": {"ready": not client_active_missing, "missing": client_active_missing},
    }


def export_markdown(state, current_date="2026-10-10"):
    validate(state)
    status = readiness(state, current_date)
    phase = phase_for(current_date)
    lines = ["# Portrait Photography Relaunch — Status", "", "Date: %s" % current_date,
             "Current plan phase: %s" % phase["name"], "Preparation deadline: 30 November 2026",
             "December blackout: 1–31 December 2026 (no photography work expected)", "",
             "## Readiness", ""]
    labels = (("workflowTestReady", "Workflow test"), ("threeShootsReady", "Three required shoots"),
              ("portfolioReady", "Portfolio"), ("clientSystemReady", "Minimum client system"),
              ("readyForJanuary", "Ready for January"), ("clientSearchActive", "Client search active"))
    for key, label in labels:
        item = status[key]
        lines.append("- %s: %s" % (label, "READY" if item["ready"] else "NOT READY"))
        for missing in item["missing"]:
            lines.append("  - Missing: " + missing)
    lines += ["", "## Next actions", ""]
    pending = sorted((item for item in state["actions"] if item["status"] != "DONE"), key=lambda item: (item["due"], item["id"]))[:3]
    lines += ["- %s — due %s%s" % (item["text"], item["due"], " — BLOCKED: " + item["blocker"] if item["blocker"] else "") for item in pending] or ["- None"]
    lines += ["", "## Shoots", ""]
    for shoot in sorted(state["shoots"], key=lambda item: item["id"]):
        lines.append("- %s — %s — %s — %s/%s finished — %s portfolio selections" %
                     (shoot["title"], shoot["type"], shoot["stage"], shoot["finishedImages"], shoot["promisedImages"], shoot["portfolioSelections"]))
    if not state["shoots"]:
        lines.append("- None recorded")
    lines += ["", "## Counts", "", "- Portfolio images: %s (target 12–18)" % state["programme"]["portfolioImageCount"],
              "- Testimonials: %s (target at least 2)" % state["programme"]["testimonialCount"], "",
              "## Software", ""]
    for record in state["software"]:
        lines.append("- %s: %s — %s" % (record["application"], record["status"], record["role"]))
    lines += ["", "## Recent activity", ""]
    for event in state["history"][-10:][::-1]:
        summary = event.get("summary") or event.get("eventType")
        lines.append("- %s — %s" % (event["recordedAt"], summary))
    return "\n".join(lines).rstrip() + "\n"
