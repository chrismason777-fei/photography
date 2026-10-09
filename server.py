#!/usr/bin/env python3
"""Local, server-rendered UI. Browser writes always go through engine.py."""
import argparse
import datetime
import html
import os
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, quote, urlparse

import engine

DEFAULT_ROOT = Path.home() / "Documents" / "PortraitPhotographyTracker"
DEFAULT_PORT = 8769
MAX_BODY = 64 * 1024


def esc(value):
    return html.escape(str(value if value is not None else ""), quote=True)


def pct(done, total):
    return "%s of %s" % (done, total)


def checked(value):
    return " checked" if value else ""


def option(value, current, label=None):
    return '<option value="%s"%s>%s</option>' % (esc(value), " selected" if value == current else "", esc(label or value.replace("_", " ").title()))


CSS = """
:root{--ink:#1d2922;--muted:#647269;--line:#dce3dd;--panel:#f7f9f7;--accent:#226a43;--shadow:0 8px 24px #17251a12;--red:#8a3e36;--gold:#b88427}
*{box-sizing:border-box}body{margin:0;background:#fbfcfb;color:var(--ink);font:15px/1.5 -apple-system,BlinkMacSystemFont,"Segoe UI",sans-serif}
header{background:#fff;border-bottom:1px solid var(--line)}header .wrap{display:flex;gap:24px;align-items:center;min-height:62px}header a{color:var(--accent);font-weight:650;text-decoration:none}header strong{font-size:17px;margin-right:auto;color:var(--ink)}
.wrap{max-width:1120px;margin:auto;padding:0 24px}nav{display:flex;gap:15px;flex-wrap:wrap;font-size:13px}main{padding:28px 24px 60px}h1{font-size:30px;line-height:1.2;margin:0 0 8px}h2{font-size:18px;margin:0 0 12px}h3{font-size:14px;letter-spacing:.06em;text-transform:uppercase;color:var(--muted);margin:18px 0 8px}.sub{color:var(--muted);margin:0 0 22px}.grid{display:grid;grid-template-columns:repeat(12,1fr);gap:16px}.panel{grid-column:span 6;background:#fff;border:1px solid var(--line);border-radius:10px;padding:20px;box-shadow:var(--shadow)}.wide{grid-column:1/-1}.third{grid-column:span 4}.blackout{background:var(--panel);color:var(--ink);border-left:5px solid var(--gold)}.blackout p{color:var(--muted)}.status{display:inline-block;padding:2px 8px;border-radius:999px;background:var(--panel);font-size:12px;font-weight:700;color:var(--muted)}.ready{background:#f2f8f3;color:var(--accent)}.not-ready{background:#f8f2ef;color:#74322d}.warning{border-left:5px solid var(--gold)}.error{background:#f8f2ef;color:#6d2b27;padding:12px;border-radius:7px;margin-bottom:16px}.success{background:#f2f8f3;color:var(--accent);padding:12px;border-radius:7px;margin-bottom:16px}
ul{padding-left:20px;margin:8px 0}.clean{list-style:none;padding:0}.clean li{border-top:1px solid var(--line);padding:9px 0}.clean li:first-child{border-top:0}.facts{display:grid;grid-template-columns:minmax(130px,1fr) 2fr;gap:5px 14px}.facts dt{color:var(--muted)}.facts dd{margin:0}.muted{color:var(--muted)}.blocker{color:var(--red)}a{color:var(--accent)}table{width:100%;border-collapse:collapse}th,td{text-align:left;vertical-align:top;border-bottom:1px solid var(--line);padding:8px 6px}th{font-size:12px;color:var(--muted)}
form{margin:10px 0}.form-grid{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:10px 14px}.full{grid-column:1/-1}label{display:block;font-size:12px;font-weight:650;color:var(--muted)}input,select,textarea{width:100%;padding:8px;border:1px solid #b9c6bb;border-radius:7px;background:#fff;color:var(--ink);font:inherit}input[type=checkbox]{width:auto;accent-color:var(--accent)}textarea{min-height:76px;resize:vertical}button{border:1px solid var(--accent);border-radius:7px;background:var(--accent);color:#fff;padding:8px 13px;font-weight:650;cursor:pointer}.secondary{background:#fff;color:var(--ink);border-color:var(--line)}.inline{display:flex;gap:8px;align-items:end}.inline>*{flex:1}.task{display:flex;align-items:flex-start;gap:10px;color:var(--ink);font-size:15px}.task input{margin-top:4px;flex:0 0 auto}.task.done span{text-decoration:line-through;color:var(--muted)}.task-form{margin:0}.compact{font-size:13px}.metric{font-size:26px;font-weight:700;margin:3px 0}.phase{border-left:3px solid #d7dfd8;padding-left:12px;margin:16px 0}.activity{font-size:13px}.footer{color:var(--muted);font-size:12px;margin-top:30px}
@media(max-width:780px){.panel,.third{grid-column:1/-1}.wrap{padding:0 15px}header .wrap{align-items:flex-start;padding-top:14px;padding-bottom:14px;flex-direction:column;gap:9px}main{padding:22px 15px}.form-grid{grid-template-columns:1fr}.facts{grid-template-columns:1fr}.facts dd{margin-bottom:7px}}
"""


def page(title, body, message="", error=""):
    notice = '<div class="success">%s</div>' % esc(message) if message else ""
    if error:
        notice += '<div class="error">%s</div>' % esc(error)
    nav = (("/", "Dashboard"), ("/plan", "Plan"), ("/shoots", "Shoots"), ("/selection", "Selection"),
           ("/portfolio", "Portfolio"), ("/client-system", "Client system"), ("/software", "Software"),
           ("/client-search", "Client search"), ("/history", "History"), ("/export", "Export"))
    return """<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>%s — Portrait Photography Relaunch</title><style>%s</style></head><body><header><div class="wrap"><strong>Portrait Photography Relaunch</strong><nav>%s</nav></div></header><main class="wrap">%s%s<div class="footer">Private local tracker · canonical JSON · no cloud services</div></main></body></html>""" % (
        esc(title), CSS, "".join('<a href="%s">%s</a>' % item for item in nav), notice, body)


def revision(state):
    return '<input type="hidden" name="revision" value="%s">' % state["revision"]


def readiness_box(label, result):
    state = "ready" if result["ready"] else "not-ready"
    missing = "" if result["ready"] else "<ul>%s</ul>" % "".join("<li>%s</li>" % esc(item) for item in result["missing"][:6])
    return '<div class="panel third"><h2>%s</h2><span class="status %s">%s</span>%s</div>' % (esc(label), state, "Ready" if result["ready"] else "Not ready", missing)


def action_task_form(state, item, include_blocker=False):
    blocker = ('<label>Blocker<input name="blocker" placeholder="Why is this blocked?" value="%s"></label>' % esc(item["blocker"])) if include_blocker else '<input type="hidden" name="blocker" value="%s">' % esc(item["blocker"])
    return """<form class="task-form" method="post" action="/action/update">%s<input type="hidden" name="actionId" value="%s"><input type="hidden" name="complete" value="0"><label class="task%s"><input type="checkbox" name="complete" value="1"%s><span>%s</span></label>%s<button class="secondary">Save</button></form>""" % (
        revision(state), esc(item["id"]), " done" if item["status"] == "DONE" else "", checked(item["status"] == "DONE"), esc(item["text"]), blocker)


def readiness_task_forms(state, section, key):
    rows = []
    for item in state[key]:
        rows.append("""<form method="post" action="/readiness"><input type="hidden" name="section" value="%s"><input type="hidden" name="itemId" value="%s">%s<input type="hidden" name="complete" value="0"><div class="inline"><label class="task%s"><input type="checkbox" name="complete" value="1"%s><span>%s</span></label><label>Note<input name="note" value="%s"></label><button class="secondary">Save</button></div></form>""" %
                    (esc(section), esc(item["id"]), revision(state), " done" if item["complete"] else "", checked(item["complete"]), esc(item["label"]), esc(item["note"])))
    return "".join(rows)


def dashboard(state, today):
    phase = engine.phase_for(today)
    ready = engine.readiness(state, today)
    pending = sorted((item for item in state["actions"] if item["status"] != "DONE"), key=lambda item: (item["due"], item["id"]))[:3]
    blockers = [item for item in state["actions"] if item["status"] == "BLOCKED"]
    blockers += [{"text": shoot["title"], "blocker": shoot["blockers"]} for shoot in state["shoots"] if shoot["blockers"]]
    completed = sum(1 for shoot in state["shoots"] if shoot["stage"] in {"DELIVERED", "ARCHIVED"})
    required = [(kind, label) for kind, label in (("CLEAN_HEADSHOT", "Clean headshot"), ("ENVIRONMENTAL", "Environmental / personal brand"), ("EDITORIAL", "Character-led / editorial"))]
    shoot_rows = []
    for kind, label in required:
        matches = [shoot for shoot in state["shoots"] if shoot["type"] == kind]
        value = matches[0]["stage"] if matches else "Not added"
        shoot_rows.append("<tr><td>%s</td><td>%s</td></tr>" % (esc(label), esc(value.replace("_", " ").title())))
    client_done = sum(item["complete"] for item in state["clientReadiness"])
    warnings = engine.planning_warnings(state)
    body = """<h1>Dashboard</h1><p class="sub">%s · Revision %s</p>
<div class="grid"><section class="panel"><h2>Current phase</h2><div class="metric">%s</div><p>%s</p><dl class="facts"><dt>Preparation deadline</dt><dd>30 November 2026</dd><dt>January reactivation</dt><dd>2–8 January 2027</dd><dt>Client search</dt><dd>Starts 9 January 2027</dd></dl></section>
<section class="panel"><h2>Next three actions</h2><ul class="clean">%s</ul></section>
<section class="panel wide"><h2>Restore workflow tasks</h2>%s</section>
%s%s%s%s%s%s
<section class="panel"><h2>Required portfolio shoots</h2><table><tr><th>Shoot</th><th>Status</th></tr>%s</table><p class="muted">Completed shoots: %s</p></section>
<section class="panel"><h2>Preparation facts</h2><dl class="facts"><dt>Portfolio images</dt><dd>%s of target 12–18</dd><dt>Testimonials</dt><dd>%s of target 2+</dd><dt>Client system</dt><dd>%s</dd></dl></section>
<section class="panel"><h2>Active blockers</h2>%s</section>
<section class="panel"><h2>Software workflow</h2><ul class="clean">%s</ul></section>
%s<section class="panel wide"><h2>Recent activity</h2><ul class="clean activity">%s</ul></section></div>""" % (
        esc(today), state["revision"], esc(phase["name"]), esc(phase["outcome"]),
        "".join("<li>%s<span class='muted'>Due %s%s</span></li>" % (action_task_form(state, x), esc(x["due"]), " · " + esc(x["status"].title()) if x["status"] == "BLOCKED" else "") for x in pending) or "<li>None</li>",
        readiness_task_forms(state, "workflow", "workflowReadiness"),
        readiness_box("Workflow test", ready["workflowTestReady"]), readiness_box("Three required shoots", ready["threeShootsReady"]),
        readiness_box("Portfolio", ready["portfolioReady"]), readiness_box("Minimum client system", ready["clientSystemReady"]),
        readiness_box("Ready for January", ready["readyForJanuary"]), readiness_box("Client search", ready["clientSearchActive"]),
        "".join(shoot_rows), completed, state["programme"]["portfolioImageCount"], state["programme"]["testimonialCount"], pct(client_done, len(state["clientReadiness"])),
        "<ul>%s</ul>" % "".join("<li><span class='blocker'>%s</span>: %s</li>" % (esc(x["text"]), esc(x["blocker"])) for x in blockers) if blockers else "<p>None recorded.</p>",
        "".join("<li><strong>%s</strong> · %s<br><span class='muted'>%s</span></li>" % (esc(x["application"]), esc(x["status"].replace("_", " ").title()), esc(x["role"])) for x in state["software"]),
        "<section class='panel wide warning'><h2>Planning warnings</h2><ul>%s</ul></section>" % "".join("<li>%s</li>" % esc(x) for x in warnings) if warnings else "",
        "".join("<li><time>%s</time> · %s</li>" % (esc(x["recordedAt"]), esc(x.get("summary") or x["eventType"].replace("_", " ").title())) for x in state["history"][-8:][::-1]))
    return body


def plan_page(state):
    phases = "".join('<div class="phase"><h2>%s</h2><div class="muted">%s%s</div><p>%s</p></div>' %
                     (esc(item["name"]), esc(item["start"]), esc(" onward" if item["end"] is None else " to " + item["end"]), esc(item["outcome"]))
                     for item in state["programme"]["phases"])
    action_rows = "".join("<tr><td>%s</td><td>%s</td><td>%s</td></tr>" %
                          (action_task_form(state, x, True), esc(x["due"]), esc(x["status"].replace("_", " ").title())) for x in state["actions"])
    add_action = """<form method="post" action="/action/add"><div class="form-grid">%s<label>Action ID<input name="id" required placeholder="confirm-backup"></label><label>Due date<input type="date" name="due" required></label><label class="full">Concrete required action<input name="text" required></label><div class="full"><button>Add required action</button></div></div></form>""" % revision(state)
    return "<h1>Plan and phases</h1><p class='sub'>The fixed preparation plan ends before the December blackout.</p><div class='grid'><section class='panel wide blackout'><h2>Hard blackout: 1–31 December 2026</h2><p>No shoots, delivery deadlines, or required-action due dates may be scheduled inside it.</p></section><section class='panel wide'>%s</section><section class='panel wide'><h2>Required actions</h2><table><tr><th>Task</th><th>Due</th><th>Status</th></tr>%s</table><h3>Add a required action</h3>%s</section></div>" % (phases, action_rows, add_action)


def shoots_page(state):
    rows = "".join("<tr><td><a href='/shoot?id=%s'>%s</a></td><td>%s</td><td>%s</td><td>%s</td><td>%s</td></tr>" %
                   (quote(x["id"]), esc(x["title"]), esc(x["type"].replace("_", " ").title()), esc(x["plannedDate"] or "—"), esc(x["stage"].replace("_", " ").title()), esc(x["blockers"] or "—")) for x in state["shoots"])
    add = """<form method="post" action="/shoot/add"><div class="form-grid">%s<label>ID<input name="id" required placeholder="headshot-01"></label><label>Working title<input name="title" required></label><label>Type<select name="type">%s</select></label><label>Subject / alias<input name="subject"></label><label>Planned date<input type="date" name="plannedDate"></label><label>Delivery deadline<input type="date" name="deliveryDeadline"></label><div class="full"><button>Add shoot</button></div></div></form>""" % (revision(state), "".join(option(value, "") for value in sorted(engine.SHOOT_TYPES)))
    return "<h1>Shoots</h1><p class='sub'>Workflow state, counts and delivery facts—not image files.</p><div class='grid'><section class='panel wide'><table><tr><th>Shoot</th><th>Type</th><th>Planned</th><th>Stage</th><th>Blocker</th></tr>%s</table></section><section class='panel wide'><h2>Add a shoot</h2>%s</section></div>" % (rows or "<tr><td colspan='5'>No shoots recorded.</td></tr>", add)


def shoot_page(state, shoot_id):
    shoot = next((item for item in state["shoots"] if item["id"] == shoot_id), None)
    if not shoot:
        raise ValueError("unknown shoot")
    facts = "".join("<dt>%s</dt><dd>%s</dd>" % (esc(label), esc(value or "—")) for label, value in (
        ("Type", shoot["type"].replace("_", " ").title()), ("Stage", shoot["stage"].replace("_", " ").title()),
        ("Subject", shoot["subject"]), ("Planned / actual", "%s / %s" % (shoot["plannedDate"] or "—", shoot["actualDate"] or "—")),
        ("Delivery deadline / actual", "%s / %s" % (shoot["deliveryDeadline"] or "—", shoot["actualDeliveryDate"] or "—")),
        ("Consent", shoot["consentStatus"]), ("Portfolio permission", shoot["portfolioPermission"]),
        ("Finished / promised", "%s / %s" % (shoot["finishedImages"], shoot["promisedImages"])),
        ("Portfolio selections", shoot["portfolioSelections"]), ("Delivery", shoot["deliveryStatus"]), ("Testimonial", shoot["testimonialStatus"])))
    update = """<form method="post" action="/shoot/update"><div class="form-grid">%s<input type="hidden" name="id" value="%s">
<label>Working title<input name="title" value="%s" required></label><label>Subject / alias<input name="subject" value="%s"></label>
<label>Planned date<input type="date" name="plannedDate" value="%s"></label><label>Actual date<input type="date" name="actualDate" value="%s"></label>
<label>Location<input name="location" value="%s"></label><label>Promised images<input type="number" min="0" name="promisedImages" value="%s"></label>
<label>Delivery deadline<input type="date" name="deliveryDeadline" value="%s"></label><label>Actual delivery date<input type="date" name="actualDeliveryDate" value="%s"></label>
<label>Consent / release<select name="consentStatus">%s</select></label><label>Portfolio usage<select name="portfolioPermission">%s</select></label>
<label>Finished images<input type="number" min="0" name="finishedImages" value="%s"></label><label>Portfolio selections<input type="number" min="0" name="portfolioSelections" value="%s"></label>
<label>Delivery status<select name="deliveryStatus">%s</select></label><label>Testimonial status<select name="testimonialStatus">%s</select></label>
<label class="full">Objective<textarea name="objective">%s</textarea></label><label class="full">Brief<textarea name="brief">%s</textarea></label>
<label class="full">Blockers<textarea name="blockers">%s</textarea></label><label class="full">Notes<textarea name="notes">%s</textarea></label>
<label class="full">Supporting references (one relative path per line)<textarea name="references">%s</textarea></label><div class="full"><button>Save shoot details</button></div></div></form>""" % (
        revision(state), esc(shoot["id"]), esc(shoot["title"]), esc(shoot["subject"]), esc(shoot["plannedDate"]), esc(shoot["actualDate"]), esc(shoot["location"]), shoot["promisedImages"],
        esc(shoot["deliveryDeadline"]), esc(shoot["actualDeliveryDate"]), "".join(option(x, shoot["consentStatus"]) for x in sorted(engine.CONSENT_STATUSES)),
        "".join(option(x, shoot["portfolioPermission"]) for x in sorted(engine.PERMISSION_STATUSES)), shoot["finishedImages"], shoot["portfolioSelections"],
        "".join(option(x, shoot["deliveryStatus"]) for x in sorted(engine.DELIVERY_STATUSES)), "".join(option(x, shoot["testimonialStatus"]) for x in sorted(engine.TESTIMONIAL_STATUSES)),
        esc(shoot["objective"]), esc(shoot["brief"]), esc(shoot["blockers"]), esc(shoot["notes"]), esc("\n".join(shoot["references"])))
    transition = """<form method="post" action="/shoot/stage"><div class="form-grid">%s<input type="hidden" name="id" value="%s"><label>New stage<select name="stage">%s</select></label><label>Corrective reason<input name="reason"></label><label class="full">Human override reason (delivery gates only)<input name="overrideReason"></label><div class="full"><button>Change workflow stage</button></div></div></form>""" % (
        revision(state), esc(shoot["id"]), "".join(option(x, shoot["stage"]) for x in engine.SHOOT_STAGES))
    c = shoot["culling"]
    culling = """<form method="post" action="/shoot/culling"><div class="form-grid">%s<input type="hidden" name="id" value="%s">%s%s
<label class="full">Selection notes<textarea name="notes">%s</textarea></label><label class="full">Ambiguity or proposed selection-system change<textarea name="proposedChange">%s</textarea></label><div class="full"><button>Record culling results</button></div></div></form>""" % (
        revision(state), esc(shoot["id"]),
        "".join('<label>%s<input type="number" min="0" name="%s" value="%s"></label>' % (esc(label), key, c[key]) for key, label in (("total", "Total captures"), ("reject", "Rejects"), ("pick", "Picks"), ("stars2", "2 stars"), ("stars3", "3 stars"), ("stars4", "4 stars"), ("stars5", "5 stars"))),
        "".join('<label>%s pass minutes<input type="number" min="0" name="%sMinutes" value="%s"></label><label class="task%s"><input type="checkbox" name="%sDone" value="1"%s><span>%s pass complete</span></label><input type="hidden" name="%sCompletedExisting" value="%s">' % (label, key, c["passes"][key]["minutes"], " done" if c["passes"][key]["completedAt"] else "", key, checked(bool(c["passes"][key]["completedAt"])), label, key, esc(c["passes"][key]["completedAt"])) for key, label in (("technical", "Technical"), ("comparison", "Comparison"), ("story", "Story"))),
        esc(c["notes"]), esc(c["proposedChange"]))
    return "<h1>%s</h1><p class='sub'>%s</p><div class='grid'><section class='panel'><h2>Current record</h2><dl class='facts'>%s</dl></section><section class='panel'><h2>Workflow stage</h2>%s</section><section class='panel wide'><h2>Shoot details</h2>%s</section><section class='panel wide'><h2>Portrait Selection v1 results</h2>%s</section></div>" % (esc(shoot["title"]), esc(shoot["id"]), facts, transition, update, culling)


def selection_page(state):
    rows = "".join("<tr><td><a href='/shoot?id=%s'>%s</a></td><td>%s</td><td>%s / %s / %s</td><td>%s → %s → %s → %s → %s</td></tr>" %
                   (quote(x["id"]), esc(x["title"]), x["culling"]["total"], x["culling"]["passes"]["technical"]["minutes"], x["culling"]["passes"]["comparison"]["minutes"], x["culling"]["passes"]["story"]["minutes"], x["culling"]["pick"], x["culling"]["stars2"], x["culling"]["stars3"], x["culling"]["stars4"], x["culling"]["stars5"]) for x in state["shoots"])
    return """<h1>Portrait Selection v1</h1><p class="sub">The fixed selection reference. Proposed changes are recorded as explicit decisions; meanings are never silently rewritten.</p><div class="grid">
<section class="panel"><h2>Flags</h2><dl class="facts"><dt>Pick</dt><dd>Survives initial examination.</dd><dt>Reject</dt><dd>Genuinely unusable.</dd><dt>Unflagged</dt><dd>Not yet judged, or acceptable but unremarkable.</dd></dl></section>
<section class="panel"><h2>Stars</h2><dl class="facts"><dt>2 stars</dt><dd>Contender within a sequence.</dd><dt>3 stars</dt><dd>Selected for editing or delivery.</dd><dt>4 stars</dt><dd>Portfolio candidate.</dd><dt>5 stars</dt><dd>Exceptional signature image.</dd></dl></section>
<section class="panel"><h2>Colour labels</h2><dl class="facts"><dt>Yellow</dt><dd>Waiting for editing.</dd><dt>Green</dt><dd>Editing completed.</dd><dt>Blue</dt><dd>Delivered.</dd><dt>Red</dt><dd>Problem or decision required.</dd></dl></section>
<section class="panel"><h2>Culling passes</h2><ol><li><strong>Technical:</strong> focus, blinks, accidents, unintended movement and irreparable expressions.</li><li><strong>Comparison:</strong> eyes, expression, mouth, posture, hands, clothing and hair.</li><li><strong>Story:</strong> varied framing, expression, pose, setting and mood; remove near-duplicates.</li></ol></section>
<section class="panel wide"><h2>Shoot test results</h2><table><tr><th>Shoot</th><th>Captures</th><th>Pass minutes T / C / S</th><th>Pick → 2★ → 3★ → 4★ → 5★</th></tr>%s</table></section></div>""" % (rows or "<tr><td colspan='4'>No shoot results yet.</td></tr>")


def checklist(state, section, key, title, intro):
    return "<h1>%s</h1><p class='sub'>%s</p><div class='grid'><section class='panel wide'>%s</section></div>" % (esc(title), esc(intro), readiness_task_forms(state, section, key))


def portfolio_page(state):
    base = checklist(state, "portfolio", "portfolioReadiness", "Portfolio readiness", "Readiness is factual; artistic quality remains the photographer's judgement.")
    form = """<section class="panel wide"><h2>Counts</h2><form method="post" action="/programme/counts"><div class="form-grid">%s<label>Final portfolio images<input type="number" min="0" name="portfolioImages" value="%s"></label><label>Testimonials<input type="number" min="0" name="testimonials" value="%s"></label><label><input style="width:auto" type="checkbox" name="clientSearchActivated" value="1"%s> Explicitly activate client search</label><div><button>Save counts</button></div></div></form></section>""" % (revision(state), state["programme"]["portfolioImageCount"], state["programme"]["testimonialCount"], checked(state["programme"]["clientSearchActivated"]))
    beginning, ending = base.rsplit("</div>", 1)
    return beginning + form + "</div>" + ending


def software_page(state):
    records = "".join("<section class='panel'><h2>%s</h2><p><span class='status'>%s</span></p><p>%s</p><p class='muted'>%s</p><h3>Evaluations</h3><ul class='clean'>%s</ul></section>" %
                      (esc(x["application"]), esc(x["status"].replace("_", " ").title()), esc(x["role"]), esc(x["constraint"]),
                       "".join("<li>%s · %s<br>%s<br><span class='muted'>%s — %s</span></li>" % (esc(e["testDate"]), esc(e["decision"].replace("_", " ").title()), esc(e["result"]), esc(e["friction"]), esc(e["decisionReason"])) for e in x["evaluations"]) or "<li>None recorded.</li>") for x in state["software"])
    form = ("""<section class="panel wide"><h2>Record a software evaluation</h2><form method="post" action="/software/evaluation"><div class="form-grid">%s<label>Application<select name="application">%s</select></label><label>Intended role<input name="intendedRole" required></label><label>Test shoot<input name="testShoot" required></label><label>Test date<input type="date" name="testDate" required></label><label class="full">Result<textarea name="result" required></textarea></label><label class="full">Friction<textarea name="friction"></textarea></label><label>Decision<select name="decision">%s</select></label><label>Decision reason<input name="decisionReason" required></label><div class="full"><button>Record evaluation</button></div></div></form></section>""" %
            (revision(state), "".join(option(x["application"], "", x["application"]) for x in state["software"]), "".join(option(x, "") for x in sorted(engine.SOFTWARE_DECISIONS))))
    return "<h1>Software evaluations</h1><p class='sub'>darktable remains an evaluation, never a November prerequisite.</p><div class='grid'>%s%s</div>" % (records, form)


def client_search_page(state):
    counts = {kind: sum(1 for x in state["clientSearch"] if x["kind"] == kind) for kind in engine.CLIENT_KINDS}
    rows = "".join("<tr><td>%s</td><td>%s</td><td>%s</td><td>%s</td><td>%s</td></tr>" % (esc(x["date"]), esc(x["kind"].replace("_", " ").title()), esc(x["contact"]), esc(x["source"]), esc(x["notes"])) for x in state["clientSearch"])
    form = """<form method="post" action="/client-search/add"><div class="form-grid">%s<label>Record ID<input name="id" required placeholder="lead-001"></label><label>Kind<select name="kind">%s</select></label><label>Date<input type="date" name="date" required></label><label>Contact / alias<input name="contact" required></label><label>Referral source<input name="source"></label><label>Evidence for offer/pricing change<input name="evidence"></label><label class="full">Notes<textarea name="notes"></textarea></label><div class="full"><button>Add client-search event</button></div></div></form>""" % (revision(state), "".join(option(x, "") for x in sorted(engine.CLIENT_KINDS)))
    summary = "".join("<dt>%s</dt><dd>%s</dd>" % (esc(key.replace("_", " ").title()), value) for key, value in sorted(counts.items()))
    return "<h1>January client search</h1><p class='sub'>A narrow evidence log for enquiries, bookings, paid work and recommendations—not a general CRM.</p><div class='grid'><section class='panel'><h2>Counts</h2><dl class='facts'>%s</dl></section><section class='panel'><h2>Timing</h2><p>Reactivation: 2–8 January 2027<br>Client search starts: 9 January 2027</p></section><section class='panel wide'><h2>January reactivation tasks</h2>%s</section><section class='panel wide'><table><tr><th>Date</th><th>Kind</th><th>Contact</th><th>Source</th><th>Notes</th></tr>%s</table></section><section class='panel wide'><h2>Add event</h2>%s</section></div>" % (summary, readiness_task_forms(state, "january", "januaryReadiness"), rows or "<tr><td colspan='5'>No client-search events.</td></tr>", form)


def history_page(state):
    rows = "".join("<tr><td>%s</td><td>%s</td><td>%s</td></tr>" % (esc(x["recordedAt"]), esc(x["eventType"].replace("_", " ").title()), esc(x.get("summary") or x.get("reason") or "")) for x in state["history"][::-1])
    form = """<form method="post" action="/activity"><div class="form-grid">%s<label class="full">Meaningful activity or decision<textarea name="summary" required></textarea></label><label class="full">Reason (optional)<input name="reason"></label><div class="full"><button>Record activity</button></div></div></form>""" % revision(state)
    return "<h1>Activity and history</h1><p class='sub'>Append-only meaningful activity, decisions, corrections and overrides.</p><div class='grid'><section class='panel wide'><h2>Record activity</h2>%s</section><section class='panel wide'><table><tr><th>UTC timestamp</th><th>Event</th><th>Summary</th></tr>%s</table></section></div>" % (form, rows)


class App(BaseHTTPRequestHandler):
    server_version = "PortraitTracker/1"

    def _allowed_request(self):
        host = self.headers.get("Host", "")
        allowed = {"127.0.0.1:%s" % self.server.server_port, "localhost:%s" % self.server.server_port}
        if host not in allowed:
            self.send_error(400, "Unexpected Host")
            return False
        origin = self.headers.get("Origin")
        if origin and origin not in {"http://" + item for item in allowed}:
            self.send_error(403, "Unexpected Origin")
            return False
        return True

    def _send(self, status, body, content_type="text/html; charset=utf-8"):
        encoded = body.encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(encoded)))
        self.send_header("Cache-Control", "no-store")
        self.send_header("X-Content-Type-Options", "nosniff")
        self.send_header("Content-Security-Policy", "default-src 'none'; style-src 'unsafe-inline'; form-action 'self'; base-uri 'none'; frame-ancestors 'none'")
        self.end_headers()
        self.wfile.write(encoded)

    def _state(self):
        return engine.read(self.server.data_root)

    def do_GET(self):
        if not self._allowed_request():
            return
        parsed = urlparse(self.path)
        try:
            state = self._state()
            query = parse_qs(parsed.query)
            message = query.get("message", [""])[0]
            error = query.get("error", [""])[0]
            today = query.get("date", [datetime.date.today().isoformat()])[0]
            routes = {
                "/": lambda: dashboard(state, today), "/plan": lambda: plan_page(state), "/shoots": lambda: shoots_page(state),
                "/selection": lambda: selection_page(state), "/portfolio": lambda: portfolio_page(state),
                "/client-system": lambda: checklist(state, "client", "clientReadiness", "Minimum client-system readiness", "Only the minimum needed to accept, serve and learn from initial clients."),
                "/software": lambda: software_page(state), "/client-search": lambda: client_search_page(state),
                "/history": lambda: history_page(state),
                "/shoot": lambda: shoot_page(state, query.get("id", [""])[0]),
            }
            if parsed.path == "/export":
                self._send(200, engine.export_markdown(state, today), "text/markdown; charset=utf-8")
                return
            if parsed.path not in routes:
                self.send_error(404)
                return
            self._send(200, page(parsed.path.strip("/").title() or "Dashboard", routes[parsed.path](), message, error))
        except (engine.EngineError, ValueError) as exc:
            self._send(400, page("Error", "<h1>Request rejected</h1><p>The tracker was not changed.</p>", error=str(exc)))

    def _form(self):
        raw_length = self.headers.get("Content-Length")
        if raw_length is None:
            raise ValueError("missing request length")
        try:
            length = int(raw_length)
        except ValueError:
            raise ValueError("invalid request length")
        if length < 0 or length > MAX_BODY:
            raise ValueError("request body is too large")
        content_type = self.headers.get("Content-Type", "").split(";", 1)[0]
        if content_type != "application/x-www-form-urlencoded":
            raise ValueError("unsupported request format")
        try:
            body = self.rfile.read(length).decode("utf-8")
            values = parse_qs(body, keep_blank_values=True, strict_parsing=True, max_num_fields=100)
        except (UnicodeDecodeError, ValueError) as exc:
            raise ValueError("malformed form body: %s" % exc)
        return {key: value[-1] for key, value in values.items()}

    def _redirect(self, location, key, value):
        separator = "&" if "?" in location else "?"
        self.send_response(303)
        self.send_header("Location", location + separator + key + "=" + quote(str(value)))
        self.send_header("Content-Length", "0")
        self.end_headers()

    def do_POST(self):
        if not self._allowed_request():
            return
        parsed = urlparse(self.path)
        destinations = {"/shoot/add": "/shoots", "/shoot/update": "/shoot", "/shoot/stage": "/shoot", "/shoot/culling": "/shoot",
                        "/action/add": "/plan", "/action/update": "/plan", "/readiness": "/", "/programme/counts": "/portfolio", "/software/evaluation": "/software",
                        "/client-search/add": "/client-search", "/activity": "/history"}
        destination = destinations.get(parsed.path, "/")
        try:
            if parsed.path not in destinations:
                raise ValueError("unknown mutation route")
            form = self._form()
            rev = int(form["revision"])
            if parsed.path == "/shoot/add":
                engine.add_shoot(self.server.data_root, rev, form["id"], form["title"], form["type"], form.get("subject", ""), form.get("plannedDate", ""), form.get("deliveryDeadline", ""))
            elif parsed.path == "/shoot/update":
                changes = {key: form.get(key, "") for key in ("title", "subject", "plannedDate", "actualDate", "location", "objective", "brief", "consentStatus", "portfolioPermission", "deliveryDeadline", "actualDeliveryDate", "blockers", "notes", "deliveryStatus", "testimonialStatus")}
                for key in ("promisedImages", "finishedImages", "portfolioSelections"):
                    changes[key] = int(form[key])
                changes["references"] = [line.strip() for line in form.get("references", "").splitlines() if line.strip()]
                engine.update_shoot(self.server.data_root, rev, form["id"], changes)
                destination += "?id=" + quote(form["id"])
            elif parsed.path == "/shoot/stage":
                engine.transition_shoot(self.server.data_root, rev, form["id"], form["stage"], form.get("reason", ""), form.get("overrideReason", ""))
                destination += "?id=" + quote(form["id"])
            elif parsed.path == "/shoot/culling":
                counts = {key: int(form[key]) for key in ("total", "reject", "pick", "stars2", "stars3", "stars4", "stars5")}
                passes = {key: {"minutes": int(form[key + "Minutes"]),
                                "completedAt": (form.get(key + "CompletedExisting") or engine.timestamp()) if form.get(key + "Done") == "1" else ""}
                          for key in ("technical", "comparison", "story")}
                engine.record_culling(self.server.data_root, rev, form["id"], counts, passes, form.get("notes", ""), form.get("proposedChange", ""))
                destination += "?id=" + quote(form["id"])
            elif parsed.path == "/action/add":
                engine.add_action(self.server.data_root, rev, form["id"], form["text"], form["due"])
            elif parsed.path == "/action/update":
                blocker = form.get("blocker", "").strip()
                status = "DONE" if form.get("complete") == "1" else ("BLOCKED" if blocker else "TODO")
                engine.update_action(self.server.data_root, rev, form["actionId"], status, blocker)
            elif parsed.path == "/readiness":
                engine.update_readiness_item(self.server.data_root, rev, form["section"], form["itemId"], form.get("complete") == "1", form.get("note", ""))
                destination = {"client": "/client-system", "portfolio": "/portfolio", "workflow": "/", "january": "/client-search"}.get(form["section"], "/")
            elif parsed.path == "/programme/counts":
                engine.update_programme_counts(self.server.data_root, rev, int(form["portfolioImages"]), int(form["testimonials"]), form.get("clientSearchActivated") == "1")
            elif parsed.path == "/software/evaluation":
                engine.record_software_evaluation(self.server.data_root, rev, form["application"], form["intendedRole"], form["testShoot"], form["testDate"], form["result"], form.get("friction", ""), form["decision"], form["decisionReason"])
            elif parsed.path == "/client-search/add":
                engine.record_client_event(self.server.data_root, rev, form["id"], form["kind"], form["date"], form["contact"], form.get("source", ""), form.get("notes", ""), form.get("evidence", ""))
            elif parsed.path == "/activity":
                engine.record_activity(self.server.data_root, rev, form["summary"], form.get("reason", ""))
            self._redirect(destination, "message", "Saved")
        except (KeyError, ValueError, engine.EngineError) as exc:
            self._redirect(destination, "error", str(exc))

    def log_message(self, format_string, *args):
        super().log_message(format_string, *args)


def make_server(data_root, port=DEFAULT_PORT):
    server = ThreadingHTTPServer(("127.0.0.1", port), App)
    server.data_root = str(Path(data_root).expanduser().resolve())
    return server


def main():
    parser = argparse.ArgumentParser(description="Run the local Portrait Photography Relaunch Tracker")
    parser.add_argument("--root", default=os.environ.get("PORTRAIT_TRACKER_ROOT", str(DEFAULT_ROOT)))
    parser.add_argument("--port", type=int, default=DEFAULT_PORT)
    arguments = parser.parse_args()
    engine.read(arguments.root)
    server = make_server(arguments.root, arguments.port)
    print("Portrait Photography Relaunch Tracker: http://127.0.0.1:%s" % server.server_port)
    print("Data root: %s" % server.data_root)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        server.server_close()


if __name__ == "__main__":
    main()
