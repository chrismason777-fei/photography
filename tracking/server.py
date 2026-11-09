"""Local server-rendered interface for the portrait tracker."""
import argparse, datetime, html, json, os, secrets, threading, time
from email.parser import BytesParser
from email.policy import default
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, quote, urlparse
from zoneinfo import ZoneInfo
import engine

LIFECYCLE_STAGES=engine.SHOOT_STAGES[:9]
PHASE_DESTINATIONS={"workflow":"/plan#phase-workflow","portfolio":"/plan#phase-portfolio","client_system":"/plan#phase-client_system","operations":"/plan#phase-operations","software_transition":"/plan#phase-software_transition"}

DEFAULT_ROOT=Path(__file__).parent/"data"; DEFAULT_PORT=8769; MAX_BODY=100000; MAX_UPLOAD=1024*1024; PENDING_RESTORE_SECONDS=600
SINGAPORE=ZoneInfo("Asia/Singapore")
def esc(v): return html.escape(str(v if v is not None else ""),quote=True)
def label(v): return str(v).replace("_"," ").title()
def purpose_label(value): return label(value)
def style_label(value): return {"HEADSHOT":"Headshot","ENVIRONMENTAL_PORTRAIT":"Environmental Portrait","EDITORIAL_PORTRAIT":"Editorial Portrait","PERSONAL_BRANDING":"Personal Branding","OTHER":"Other"}.get(value,label(value))
def culling_label(value): return {"total":"Captured images","reject":"Rejected images","pick":"Selected images","stars2":"2-star images","stars3":"3-star images","stars4":"4-star images","stars5":"5-star images"}.get(value,label(value))
def readiness_label(value): return {"NOT_DECIDED":"Not yet assessed","READY":"Ready","NOT_READY":"Not ready"}.get(value,label(value))
def history_time(value):
    local=datetime.datetime.fromisoformat(value[:-1]+"+00:00").astimezone(SINGAPORE);hour=local.hour%12 or 12
    return "%s %s %s, %s:%02d %s SGT"%(local.day,local.strftime("%b"),local.year,hour,local.minute,"AM" if local.hour<12 else "PM")
def history_description(x):
    if x.get("summary"):return str(x["summary"])
    kind=x["eventType"]
    if kind=="TASK_ADDED":return "Added task: "+str(x.get("title","task"))
    if kind=="TASK_UPDATED":return "Updated task %s to %s."%(x.get("taskId",""),label(x.get("newState","")))
    if kind=="TASK_DELETED":return "Deleted task "+str(x.get("taskId",""))+"."
    if kind=="SHOOT_ADDED":return "Added shoot: "+str(x.get("title",x.get("shootId","shoot")))
    if kind=="SHOOT_DELETED":return "Deleted shoot."
    if kind=="SHOOT_UPDATED":return "Updated shoot "+str(x.get("shootId",""))+"."
    if kind=="SHOOT_STAGE_CHANGED":return "Moved shoot %s to %s."%(x.get("shootId",""),label(x.get("newState","")))
    if kind=="CULLING_RECORDED":return "Recorded image selection for shoot "+str(x.get("shootId",""))+"."
    if kind=="PORTFOLIO_READINESS_UPDATED":return "Updated portfolio readiness."
    if kind=="SKILL_UPDATED":return "Updated skill "+str(x.get("competencyId",""))+"."
    if kind=="PORTRAIT_EDITING_UPDATED":return "Updated portrait editing assessment."
    if kind=="PROSPECT_ADDED":return "Added prospect: "+str(x.get("name","prospect"))
    if kind=="PROSPECT_UPDATED":return "Updated prospect "+str(x.get("prospectId",""))+"."
    if kind=="PROSPECT_DELETED":return "Deleted prospect "+str(x.get("prospectId",""))+"."
    if kind=="RELAUNCH_GUIDANCE_SEEDED":return "Added relaunch guidance."
    if kind=="DEVELOPMENT_SHOOT_CLASSIFIED":return "Classified shoot %s as %s / %s."%(x.get("shootId",""),label(x.get("purpose","")),style_label(x.get("style","")))
    return "Recorded activity: "+label(kind)+"."
def lifecycle_progress(stage): return min(engine.SHOOT_STAGES.index(stage),len(LIFECYCLE_STAGES)-1)/(len(LIFECYCLE_STAGES)-1)
def lifecycle_markup(stage):
    current=min(engine.SHOOT_STAGES.index(stage),len(LIFECYCLE_STAGES)-1)
    markers="".join("<div class='life %s'><span class=life-marker aria-hidden=true></span><span class=life-label>%s</span></div>"%('complete' if n<current else 'current' if n==current else 'future',esc(label(name))) for n,name in enumerate(LIFECYCLE_STAGES))
    return "<div class=lifecycle-wrap><div class=lifecycle role=list aria-label='Shoot lifecycle' style='--progress:%s'><div class=lifecycle-track aria-hidden=true></div><div class=lifecycle-progress aria-hidden=true></div>%s</div></div>"%(lifecycle_progress(stage),markers)
def revision(s): return "<input type=hidden name=revision value='%s'>"%s["revision"]
def option(value,current): return "<option value='%s'%s>%s</option>"%(esc(value)," selected" if value==current else "",esc(label(value)))
def page(title,body,message="",error=""):
    notice=("<p class=success>%s</p>"%esc(message) if message else "")+("<p class=error>%s</p>"%esc(error) if error else "")
    css=""":root{--ink:#1d2922;--muted:#647269;--line:#dce3dd;--panel:#f7f9f7;--accent:#226a43;--shadow:0 8px 24px #17251a12;--gold:#8a6400;--danger:#a73530}*{box-sizing:border-box}body{margin:0;background:#fbfcfb;color:var(--ink);font:15px/1.5 -apple-system,BlinkMacSystemFont,'Segoe UI',sans-serif}.wrap{max-width:1120px;margin:auto;padding:0 24px}header{background:#fff;border-bottom:1px solid var(--line)}header .wrap{display:flex;gap:24px;align-items:center;min-height:62px}header strong{margin-right:auto;font-size:17px}nav{display:flex;gap:15px;flex-wrap:wrap;font-size:13px}a{color:var(--accent)}header a{font-weight:650;text-decoration:none}header a.active{text-decoration:underline;text-underline-offset:5px}main{padding:28px 24px 60px}h1{margin:0 0 8px;font-size:30px}h2{font-size:18px;margin:0 0 9px}.sub,.muted,.help{color:var(--muted)}.grid{display:grid;grid-template-columns:repeat(12,1fr);gap:16px}.panel{grid-column:span 6;background:#fff;border:1px solid var(--line);border-radius:10px;padding:18px;box-shadow:var(--shadow)}.wide{grid-column:1/-1}.success,.error{padding:12px;border-radius:7px}.success{background:#f2f8f3;color:var(--accent)}.error{background:#f8f2ef;color:#6d2b27}.task{display:flex;gap:10px;align-items:center;padding:9px 0;border-top:1px solid var(--line)}.task:first-child{border-top:0}.task-title{flex:1}.completed .task-title{text-decoration:line-through;color:var(--muted)}.overdue{border-left:4px solid var(--danger);padding-left:8px}.badge{font-size:12px;border-radius:999px;background:var(--panel);padding:2px 8px;color:var(--muted)}.task-status{font-weight:650}.status-not-started{background:#edf0ee;color:#4d5951}.status-in-progress{background:#fff4ca;color:#735400}.status-completed{background:#dff0e3;color:#226a43}.status-blocked,.overdue-label{background:#fae3e1;color:#8b2b27}.bar{height:7px;background:#e4ebe5;border-radius:9px;overflow:hidden}.bar i{display:block;height:100%;background:var(--accent)}.status-distribution{margin-top:12px}.status-bar{display:flex;height:9px;background:#e4ebe5;border-radius:9px;overflow:hidden}.status-segment{min-width:0}.status-legend{display:flex;gap:6px;flex-wrap:wrap;margin-top:8px}.phase{margin:0 0 16px}.phase summary,.record>summary{display:flex;gap:12px;justify-content:space-between;align-items:baseline}.phase .phase-content{padding-top:8px}.phase p{margin:2px 0 8px;color:var(--muted)}details{margin-top:10px}summary{cursor:pointer;color:var(--accent);font-weight:650}label{display:block;font-size:12px;font-weight:650;color:var(--muted)}input,select,textarea{width:100%;padding:8px;border:1px solid #b9c6bb;border-radius:7px;font:inherit}label input,label select,label textarea{margin-top:3px}input[type=file]{padding:7px;background:#fff}label input,label select,label textarea{margin-top:3px}.form-grid label .help{display:block;margin:2px 0 4px}textarea{min-height:78px}button{border:1px solid var(--accent);border-radius:7px;background:var(--accent);color:#fff;padding:8px 13px;font-weight:650}.secondary{background:#fff;color:var(--ink);border-color:var(--line)}.form-grid{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:10px 14px}.full{grid-column:1/-1}.facts{display:grid;grid-template-columns:minmax(130px,1fr) 2fr;gap:5px 14px}.facts dd{margin:0}.facts dt{color:var(--muted)}.shoot{padding:12px 0;border-top:1px solid var(--line);display:flex;gap:12px;align-items:center}.shoot:first-child{border-top:0}.shoot a{font-weight:650;flex:1}.record{margin:0;padding:0}.record+ .record{border-top:1px solid var(--line)}.record>summary{padding:11px 0}.record .phase-content{padding:0 0 12px}.record.due{padding-left:9px}.record-meta{display:flex;gap:8px;align-items:center;flex-wrap:wrap}.skill-area>details>summary{display:list-item}.skill-area>details>summary h2{display:inline;margin:0}.skill-area>details>summary .badge{margin-left:12px}.competency{margin:0;border-top:1px solid var(--line)}.competency:first-child{border-top:0}.competency-row{display:flex;gap:12px;align-items:center;padding:10px 0}.competency-row strong{flex:1}.competency-form{padding:0 0 12px}.edit{margin:0}.edit>summary{font-size:13px}.edit-form{padding:10px 0 2px}.details-copy{margin:0 0 10px}.phase-progress>div{margin:0 0 13px}.lifecycle-wrap{max-width:100%;overflow-x:auto;padding:5px 0 12px}.lifecycle{--marker-size:12px;display:grid;grid-template-columns:repeat(9,minmax(0,1fr));min-width:720px;position:relative}.lifecycle-track,.lifecycle-progress{position:absolute;top:5px;left:calc(100% / 18);right:calc(100% / 18);height:3px;border-radius:3px}.lifecycle-track{background:#dce3dd}.lifecycle-progress{background:#226a43;transform:scaleX(var(--progress));transform-origin:left center}.life{position:relative;z-index:1;text-align:center;font-size:11px;line-height:1.25;color:var(--muted);padding-top:18px}.life-marker{position:absolute;top:0;left:calc(50% - var(--marker-size) / 2);width:var(--marker-size);height:var(--marker-size);border-radius:50%;background:#dce3dd}.life.complete .life-marker,.life.current .life-marker{background:#226a43}.life.current{color:#226a43;font-weight:700}.life.current .life-marker{box-shadow:0 0 0 3px #cfe3d5}.life-label{display:block;padding:0 3px}.activity-head{display:flex;align-items:center;justify-content:space-between;gap:12px;margin-bottom:5px}.activity-head h2{margin:0}.activity-list{border-top:1px solid var(--line)}.activity-row{display:grid;grid-template-columns:minmax(185px,auto) minmax(0,1fr) auto;gap:16px;align-items:center;min-height:48px;padding:7px 0;border-bottom:1px solid var(--line)}.activity-time{color:var(--muted);font-size:13px;white-space:nowrap}.activity-description{overflow-wrap:anywhere}.activity-delete{white-space:nowrap}@media(max-width:780px){.panel{grid-column:1/-1}.wrap,main{padding-left:15px;padding-right:15px}header .wrap{padding-top:14px;padding-bottom:14px;align-items:flex-start;flex-direction:column;gap:9px}.form-grid{grid-template-columns:1fr}.facts{grid-template-columns:1fr}.shoot{align-items:flex-start;flex-direction:column}.record>summary{align-items:flex-start;flex-direction:column;gap:4px}.competency-row{align-items:flex-start;flex-wrap:wrap}.activity-row{grid-template-columns:minmax(0,1fr) auto;gap:2px 12px}.activity-time{grid-column:1;grid-row:2}.activity-description{grid-column:1;grid-row:1}.activity-delete{grid-column:2;grid-row:1/3}}"""
    nav="".join("<a%s href='%s'>%s</a>"%(" class=active" if title==name else "",path,esc(name)) for path,name in (("/","Dashboard"),("/plan","Plan"),("/shoots","Shoots"),("/portfolio","Portfolio"),("/skills","Skills"),("/clients","Clients & Enquiries"),("/history","History"),("/backup","Backup")))
    return "<!doctype html><html><head><meta charset=utf-8><meta name=viewport content='width=device-width,initial-scale=1'><title>%s — Portrait Photography</title><style>%s</style></head><body><header><div class=wrap><strong>Portrait Photography Relaunch</strong><nav>%s</nav></div></header><main class=wrap><h1>%s</h1>%s%s</main></body></html>"%(esc(title),css,nav,esc(title),notice,body)
def task_row(s,t,back="/plan"):
    due=("<span class=muted>Due %s</span>"%esc(t["due"]) if t["due"] else "")
    overdue=engine.task_is_overdue(t)
    status="<span class='badge task-status status-%s'>%s</span>"%(esc(t["status"].lower().replace("_","-")),esc(label(t["status"])))
    overdue_label="<span class='badge overdue-label'>Overdue</span>" if overdue else ""
    return "<div class='task %s%s'><span class=task-title>%s</span>%s%s%s<a class=secondary href='/task/edit?id=%s'>Edit</a></div>"%(" completed" if t["status"]=="COMPLETED" else ""," overdue" if overdue else "",esc(t["title"]),status,due,overdue_label,quote(t["id"]))
def plan(s):
    parts=[]
    for phase in s["programme"]["phases"]:
        tasks=[x for x in s["tasks"] if x["phase"]==phase["id"]];done=sum(x["status"]=="COMPLETED" for x in tasks);pct=0 if not tasks else round(done*100/len(tasks))
        add="<details><summary>Add task</summary><form method=post action=/task/add class=form-grid>%s<input type=hidden name=phase value='%s'><label class=full>Task title<input name=title required></label><label>Due date<input type=date name=due></label><label>Notes<input name=notes></label><div><button>Add task</button></div></form></details>"%(revision(s),esc(phase["id"]))
        parts.append("<section id='phase-%s' class='panel wide phase'><div class=bar><i style='width:%s%%'></i></div><details><summary><h2>%s</h2><span class=badge>%s/%s complete</span></summary><div class=phase-content><p>%s</p><div>%s</div>%s</div></details></section>"%(esc(phase["id"]),pct,esc(phase["name"]),done,len(tasks),esc(phase["description"]),"".join(task_row(s,x) for x in tasks) or "<p class=muted>No tasks yet.</p>",add))
    expand="<script>(function(){function openPhase(){var phase=document.getElementById(location.hash.slice(1));if(!phase||!phase.classList.contains('phase'))return;var details=phase.querySelector('details');if(details)details.open=true;phase.scrollIntoView();}if(document.readyState==='loading')document.addEventListener('DOMContentLoaded',openPhase);else openPhase();window.addEventListener('hashchange',openPhase);})();</script>"
    return "<p class=sub>Use the checklist for the practical work that prepares the business.</p><div class=grid>%s</div>%s"%("".join(parts),expand)
def dashboard(s):
    actions="".join(task_row(s,x,"/") for x in engine.next_tasks(s)) or "<p class=muted>No outstanding actionable tasks.</p>"
    today=datetime.date.today().isoformat(); overdue=[x for x in s["tasks"] if engine.task_is_overdue(x,today)]; blocked=[x for x in s["tasks"] if x["status"]=="BLOCKED"]; prospects=engine.due_prospects(s,today)
    attention=[]
    attention += ["<li><a href='/task/edit?id=%s'>%s</a> — blocked: %s%s</li>"%(quote(x["id"]),esc(x["title"]),esc(x["blocker"])," · overdue "+esc(x["due"]) if engine.task_is_overdue(x,today) else "") for x in blocked]
    attention += ["<li><a href='/task/edit?id=%s'>%s</a> — overdue %s</li>"%(quote(x["id"]),esc(x["title"]),esc(x["due"])) for x in overdue if x["status"]!="BLOCKED"]
    attention += ["<li><a href='/clients?prospect=%s#prospect-%s'>%s</a> — follow-up due %s</li>"%(quote(x["id"]),quote(x["id"]),esc(x["name"]),esc(x["followUpDate"])) for x in prospects]
    progress=engine.task_progress(s);pct=0 if not progress["total"] else round(progress["completed"]*100/progress["total"])
    phases="".join("<div><a href='%s'>%s</a><span class=muted> %s/%s</span><div class=bar><i style='width:%s%%'></i></div></div>"%(esc(PHASE_DESTINATIONS[p["id"]]),esc(next(x["name"] for x in s["programme"]["phases"] if x["id"]==p["id"])),p["completed"],p["total"],0 if not p["total"] else round(100*p["completed"]/p["total"])) for p in progress["phases"])
    status_counts={v:sum(x["status"]==v for x in s["tasks"]) for v in ("NOT_STARTED","IN_PROGRESS","COMPLETED","BLOCKED")}
    status_segments="".join("<span class='status-segment status-%s' style='flex:%s' aria-hidden=true></span>"%(v.lower().replace("_","-"),status_counts[v]) for v in status_counts if status_counts[v])
    status_summary="".join("<span class='badge task-status status-%s'>%s: %s</span>"%(v.lower().replace("_","-"),esc(label(v)),status_counts[v]) for v in status_counts)
    distribution="<div class=status-distribution><div class=status-bar role=img aria-label='%s'>%s</div><div class=status-legend aria-label='Task status legend'>%s</div></div>"%(esc("Task status distribution: "+", ".join("%s: %s"%(label(v),status_counts[v]) for v in status_counts)),status_segments,status_summary)
    return "<p class=sub>What needs attention and how the relaunch is progressing.</p><div class=grid><section class='panel wide'><h2>Next three actions</h2>%s</section>%s<section class=panel><h2>Relaunch progress</h2><p><strong>%s/%s tasks complete · %s%%</strong></p>%s</section><section class='panel phase-progress'><h2>Progress by phase</h2>%s</section></div>"%(actions,"<section class='panel wide'><h2>Attention required</h2><ul>%s</ul></section>"%"".join(attention) if attention else "",progress["completed"],progress["total"],pct,distribution,phases)
def shoots(s,purpose="",title=""):
    rows="".join("<div class=shoot><a href='/shoot?id=%s'>%s</a><span>%s</span><span>%s · %s</span><span class=badge>%s</span></div>"%(quote(x["id"]),esc(x["title"]),esc(x["plannedDate"] or "No date"),esc(purpose_label(x["purpose"])),esc(style_label(x["style"])),esc(label(x["stage"]))) for x in s["shoots"]) or "<p class=muted>No shoots recorded yet.</p>"
    add="<details%s><summary>New shoot</summary><form method=post action=/shoot/add class=form-grid>%s<label class=full>Title or reference<input name=title value='%s' required></label><label>Shoot Purpose<select name=purpose>%s</select></label><label>Photography Style<select name=style>%s</select></label><label>Planned date<input type=date name=plannedDate></label><label class=full>Notes<textarea name=notes></textarea></label><div><button>Add shoot</button></div></form></details>"%(" open" if purpose or title else "",revision(s),esc(title),"".join(option(x,purpose) for x in ("CLIENT","PERSONAL","PRACTICE")),"".join("<option value='%s'>%s</option>"%(x,style_label(x)) for x in ("HEADSHOT","ENVIRONMENTAL_PORTRAIT","EDITORIAL_PORTRAIT","PERSONAL_BRANDING","OTHER")))
    return "<p class=sub>Manage portrait sessions from planning through delivery.</p><section class='panel wide'>%s%s</section>"%(rows,add)
def shoot_detail(s,shoot_id):
    x=next((x for x in s["shoots"] if x["id"]==shoot_id),None)
    if not x:raise ValueError("unknown shoot")
    linked=[t for t in s["tasks"] if t["shootId"]==shoot_id]
    session="<form method=post action=/shoot/update class=form-grid>%s<input type=hidden name=id value='%s'><label class=full>Title/reference<input name=title value='%s' required></label><label>Shoot Purpose<select name=purpose>%s</select></label><label>Photography Style<select name=style>%s</select></label><label>Planned date<input type=date name=plannedDate value='%s'></label><label class=full>Notes<textarea name=notes>%s</textarea></label><div><button>Save session</button></div></form>"%(revision(s),esc(x["id"]),esc(x["title"]),"".join(option(v,x["purpose"]) for v in ("CLIENT","PERSONAL","PRACTICE")),"".join("<option value='%s'%s>%s</option>"%(v," selected" if v==x["style"] else "",style_label(v)) for v in ("HEADSHOT","ENVIRONMENTAL_PORTRAIT","EDITORIAL_PORTRAIT","PERSONAL_BRANDING","OTHER")),esc(x["plannedDate"]),esc(x["notes"]))
    transition="<form method=post action=/shoot/stage class=form-grid>%s<input type=hidden name=id value='%s'><label>Change stage<select name=stage>%s</select></label><label>Reason for correction or override<input name=reason></label><div><button>Save stage</button></div></form>"%(revision(s),esc(x["id"]),"".join(option(v,x["stage"]) for v in engine.SHOOT_STAGES))
    c=x["culling"]; culling="<form method=post action=/shoot/culling class=form-grid>%s<input type=hidden name=id value='%s'>%s%s<label class=full>Selection notes<textarea name=notes>%s</textarea></label><div><button>Save selection</button></div></form>"%(revision(s),esc(x["id"]),"".join("<label>%s<input type=number min=0 name=%s value=%s></label>"%(culling_label(k),k,c[k]) for k in ("total","reject","pick","stars2","stars3","stars4","stars5")),"".join("<label>%s pass minutes<input type=number min=0 name=%sMinutes value=%s></label><label><input type=checkbox name=%sDone value=1 %s>%s complete</label>"%(label(k),k,c["passes"][k]["minutes"],k,"checked" if c["passes"][k]["completedAt"] else "",label(k)) for k in ("technical","comparison","story")),esc(c["notes"]))
    delivery="<form method=post action=/shoot/delivery class=form-grid>%s<input type=hidden name=id value='%s'><label>Finished images<span class=help>Images that have completed editing.</span><input type=number min=0 name=finishedImages value=%s></label><label>Portfolio candidates<span class=help>Images being considered for portfolio use.</span><input type=number min=0 name=portfolioSelections value=%s></label><label>Promised images<span class=help>Images committed for delivery to the client.</span><input type=number min=0 name=promisedImages value=%s></label><label>Actual delivery date<input type=date name=actualDeliveryDate value='%s'></label><label>Portfolio permission<select name=portfolioPermission>%s</select></label><label>Delivery status<select name=deliveryStatus>%s</select></label><div><button>Save delivery</button></div></form>"%(revision(s),esc(x["id"]),x["finishedImages"],x["portfolioSelections"],x["promisedImages"],esc(x["actualDeliveryDate"]),"".join(option(v,x["portfolioPermission"]) for v in sorted(engine.PERMISSION_STATUSES)),"".join(option(v,x["deliveryStatus"]) for v in sorted(engine.DELIVERY_STATUSES)))
    override="<p class=error>Delivery override: %s</p>"%esc(x["deliveryOverride"]["reason"]) if x.get("deliveryOverride") else ""
    life=lifecycle_markup(x["stage"])
    delete="<p><a class=secondary href='/shoot/delete?id=%s'>Delete Shoot</a></p>"%quote(shoot_id)
    return "<p><a href=/shoots>← Back to Shoots</a></p><p class=sub>%s · %s · %s</p>%s<div class=grid><section class=panel><h2>Session information</h2><dl class=facts><dt>Purpose</dt><dd>%s</dd><dt>Photography style</dt><dd>%s</dd><dt>Stage</dt><dd>%s</dd></dl>%s</section><section class=panel><h2>Workflow</h2>%s%s</section><section class='panel wide'><h2>Image selection</h2>%s</section><section class='panel wide'><h2>Editing and delivery</h2>%s</section><section class='panel wide'><h2>Shoot Tasks</h2>%s</section></div>%s"%(esc(purpose_label(x["purpose"])),esc(style_label(x["style"])),esc(label(x["stage"])),life,esc(purpose_label(x["purpose"])),esc(style_label(x["style"])),esc(label(x["stage"])),session,transition,override,culling,delivery,"".join(task_row(s,t,"/shoot?id="+quote(shoot_id)) for t in linked) or "<p class=muted>No linked tasks yet.</p>",delete)
def portfolio(s):
    p=s["portfolio"];r=p["readiness"];location=p.get("storageLocation","")
    assessment="<form method=post action=/portfolio/save class=form-grid>%s<label>Readiness<select name=state>%s</select></label><p class=help>Current status: <strong>%s</strong>%s</p><label class=full>Rationale<textarea name=rationale>%s</textarea></label><label class=full>Portfolio storage location<span class=help>Where your selected portfolio photographs are stored.</span><input name=storageLocation value='%s'></label><div><button>Save assessment</button></div></form>"%(revision(s),"".join("<option value='%s'%s>%s</option>"%(v," selected" if v==r["state"] else "",readiness_label(v)) for v in ("NOT_DECIDED","READY","NOT_READY")),esc(readiness_label(r["state"])),(" · Last assessed "+esc(r["updatedAt"][:10]) if r["updatedAt"] else ""),esc(r["rationale"]),esc(location))
    guidance="<ul class=muted><li>Review overall image quality, exposure and colour consistency.</li><li>Consider skin tones, retouching, lighting and variety of portraits.</li><li>Judge whether the work has a coherent visual direction for intended clients.</li></ul>"
    rows="".join("<div class=shoot><a href='/shoot?id=%s'>%s</a><span>%s · %s</span><span>%s</span><span>%s finished · %s candidates</span></div>"%(quote(x["id"]),esc(x["title"]),esc(purpose_label(x["purpose"])),esc(style_label(x["style"])),esc(label(x["stage"])),x["finishedImages"],x["portfolioSelections"]) for x in s["shoots"]) or "<p class=muted>No shoots recorded yet. Add shoots to see their portfolio-candidate counts.</p>"
    return "<p class=sub>Keep an ongoing manual assessment of whether the portfolio is suitable for intended clients.</p><div class=grid><section class=panel><h2>Portfolio suitability</h2>%s</section><section class=panel><h2>Assessment guidance</h2>%s</section><section class='panel wide'><h2>Portfolio candidates by shoot</h2>%s</section></div>"%(assessment,guidance,rows)
def skills(s):
    areas=[]
    for area in s["skills"]["areas"]:
        items=[]
        for x in area["competencies"]:
            form="<div class=competency-form><form method=post action=/skills/save class=form-grid>%s<input type=hidden name=areaId value='%s'><input type=hidden name=competencyId value='%s'><label>Proficiency<select name=proficiency>%s</select></label><label>Software used<input name=software value='%s'></label><label>Last practice date<input type=date name=lastPracticeDate value='%s'></label><label class=full>Notes<textarea name=notes>%s</textarea></label><div><button>Save competency</button></div></form></div>"%(revision(s),esc(area["id"]),esc(x["id"]),"".join(option(v,x["proficiency"]) for v in ("NEEDS_PRACTICE","PRACTISING","PROFICIENT")),esc(x["software"]),esc(x["lastPracticeDate"]),esc(x["notes"]))
            items.append("<details class=competency><summary class=competency-row><strong>%s</strong><span class=badge>%s</span><span>Edit</span></summary>%s</details>"%(esc(x["name"]),esc(label(x["proficiency"])),form))
        counts={state:sum(x["proficiency"]==state for x in area["competencies"]) for state in ("PROFICIENT","PRACTISING","NEEDS_PRACTICE")}
        summary="%s competencies · %s"%(len(area["competencies"])," · ".join("%s %s"%(counts[state],("needs practice" if counts[state]==1 else "need practice") if state=="NEEDS_PRACTICE" else label(state).lower()) for state in counts if counts[state]))
        areas.append("<section class='panel wide skill-area'><details><summary><h2>%s</h2><span class=badge>%s</span></summary><div class=phase-content>%s</div></details></section>"%(esc(area["name"]),esc(summary),"".join(items)))
    return "<p class=sub>Record practical, manual assessments of portrait photography and editing proficiency.</p><div class=grid>%s</div>"%"".join(areas)
def clients(s,focus=""):
    today=datetime.date.today().isoformat()
    add="<details><summary>Add prospect</summary>%s</details>"%prospect_form(s,"/clients/add",{})
    rows=[]
    for x in s["prospects"]:
        due=x["status"]!="CLOSED" and bool(x["followUpDate"]) and x["followUpDate"]<=today
        meta_values=[]
        if x["followUpDate"]:meta_values.append(("Follow-up due " if due else "Follow-up ")+x["followUpDate"])
        if x["source"]:meta_values.append(x["source"])
        meta="".join("<span class=muted>%s</span>"%esc(value) for value in meta_values)
        details="".join("<p class=details-copy><strong>%s</strong><br>%s</p>"%(name,esc(value)) for name,value in (("Outcome",x["outcome"]),("Notes",x["notes"])) if value)
        booking="<p><a class=secondary href='/shoots?purpose=CLIENT&amp;title=%s'>Create Client Shoot</a></p>"%quote(x["name"]) if x["status"]=="BOOKED" else ""
        delete="<p><a class=secondary href='/clients/delete?id=%s'>Delete prospect</a></p>"%quote(x["id"])
        edit=prospect_form(s,"/clients/save",x)
        rows.append("<section id='prospect-%s' class='panel wide%s'><details class=record%s><summary><h2>%s</h2><span class=record-meta><span class=badge>%s</span>%s</span></summary><div class=phase-content>%s%s%s%s</div></details></section>"%(esc(x["id"])," due" if due else ""," open" if x["id"]==focus else "",esc(x["name"]),esc(label(x["status"])),meta,details,edit,booking,delete))
    return "<p class=sub>Track prospective portrait clients and their enquiries.</p><div class=grid><section class='panel wide'>%s</section>%s</div>"%(add,"".join(rows) or "<section class='panel wide'><p class=muted>No prospects recorded yet.</p></section>")
def prospect_form(s,action,x):
    return "<form method=post action=%s class=form-grid>%s%s<label>Name<input name=name value='%s' required></label><label>Source<input name=source value='%s'></label><label>Status<select name=status>%s</select></label><label>Follow-up date<input type=date name=followUpDate value='%s'></label><label class=full>Outcome<input name=outcome value='%s'></label><label class=full>Notes<textarea name=notes>%s</textarea></label><div><button>%s prospect</button></div></form>"%(action,revision(s),("<input type=hidden name=id value='%s'>"%esc(x["id"]) if x else ""),esc(x.get("name","")),esc(x.get("source","")),"".join(option(v,x.get("status","NEW")) for v in ("NEW","CONTACTED","DISCUSSING","BOOKED","CLOSED")),esc(x.get("followUpDate","")),esc(x.get("outcome","")),esc(x.get("notes","")),"Save" if x else "Add")
def client_delete(s,prospect_id):
    x=next((x for x in s["prospects"] if x["id"]==prospect_id),None)
    if not x:raise ValueError("unknown prospect")
    return "<p><a href=/clients>← Back to Clients &amp; Enquiries</a></p><section class=panel><h2>Delete prospect?</h2><p>%s</p><form method=post action=/clients/delete>%s<input type=hidden name=id value='%s'><button>Delete permanently</button> <a class=secondary href='/clients?prospect=%s#prospect-%s'>Cancel</a></form></section>"%(esc(x["name"]),revision(s),esc(prospect_id),quote(prospect_id),quote(prospect_id))
def shoot_delete(s,shoot_id):
    x=next((x for x in s["shoots"] if x["id"]==shoot_id),None)
    if not x:raise ValueError("unknown shoot")
    count=sum(task["shootId"]==shoot_id for task in s["tasks"])
    return "<p><a href='/shoot?id=%s'>← Back to Shoot</a></p><section class=panel><h2>Delete shoot?</h2><p><strong>%s</strong></p><p>This permanently deletes this shoot and %s linked task%s from the tracker. Photographs and external files are not deleted.</p><form method=post action=/shoot/delete>%s<input type=hidden name=id value='%s'><button>Delete Shoot</button> <a class=secondary href='/shoot?id=%s'>Cancel</a></form></section>"%(quote(shoot_id),esc(x["title"]),count,"" if count==1 else "s",revision(s),esc(shoot_id),quote(shoot_id))
def task_edit(s,task_id):
    t=next((x for x in s["tasks"] if x["id"]==task_id),None)
    if not t:raise ValueError("unknown task")
    delete="<p><a class=secondary href='/task/delete?id=%s'>Delete task</a></p>"%quote(task_id) if not (t["workflowStep"]=="SELECT_IMAGES" and t["shootId"]) else "<p class=muted>This generated selection task is protected while its shoot exists.</p>"
    return "<p><a href='/plan#phase-%s'>← Back to Plan</a></p><section class='panel wide'><h2>%s</h2><form method=post action=/task/save class=form-grid>%s<input type=hidden name=id value='%s'><label class=full>Task name<input name=title value='%s' required></label><label>Due date<input type=date name=due value='%s'></label><label>Status<select name=status>%s</select></label><label class=full>Notes<textarea name=notes>%s</textarea></label><label class=full>Blocker reason<span class=help>Required when status is Blocked.</span><textarea name=blocker>%s</textarea></label><div><button>Save task</button> <a class=secondary href='/plan#phase-%s'>Cancel</a></div></form>%s</section>"%(esc(t["phase"]),esc(t["title"]),revision(s),esc(t["id"]),esc(t["title"]),esc(t["due"]),"".join(option(v,t["status"]) for v in ("NOT_STARTED","IN_PROGRESS","COMPLETED","BLOCKED")),esc(t["notes"]),esc(t["blocker"]),esc(t["phase"]),delete)
def task_delete(s,task_id):
    t=next((x for x in s["tasks"] if x["id"]==task_id),None)
    if not t:raise ValueError("unknown task")
    return "<section class=panel><h2>Delete task?</h2><p>%s</p><form method=post action=/task/delete>%s<input type=hidden name=id value='%s'><button>Delete permanently</button> <a class=secondary href='/task/edit?id=%s'>Cancel</a></form></section>"%(esc(t["title"]),revision(s),esc(task_id),quote(task_id))
def history(s):
    rows=[]
    for x in sorted(s["history"],key=lambda x:x["recordedAt"],reverse=True):rows.append("<div class=activity-row><span class=activity-time>%s</span><strong class=activity-description>%s</strong><a class='secondary activity-delete' href='/history/delete?id=%s'>Delete</a></div>"%(esc(history_time(x["recordedAt"])),esc(history_description(x)),quote(x["id"])))
    clear="<a class=secondary href=/history/clear>Clear History</a>" if rows else ""
    return "<p class=sub>Review recorded activity in your photography tracker.</p><section class='panel wide activity-panel'><div class=activity-head><h2>Activity</h2>%s</div><div class=activity-list>%s</div></section>"%(clear,"".join(rows) or "<p class=muted>No activity recorded yet.</p>")
def history_delete(s,history_id):
    x=next((x for x in s["history"] if x["id"]==history_id),None)
    if not x:raise ValueError("unknown history entry")
    return "<p><a href=/history>← Back to History</a></p><section class=panel><h2>Delete history entry?</h2><p>%s</p><p class=muted>%s</p><form method=post action=/history/delete>%s<input type=hidden name=id value='%s'><button>Delete permanently</button> <a class=secondary href=/history>Cancel</a></form></section>"%(esc(history_description(x)),esc(history_time(x["recordedAt"])),revision(s),esc(history_id))
def history_clear(s):
    return "<p><a href=/history>← Back to History</a></p><section class=panel><h2>Clear all history?</h2><p>This permanently removes all recorded history entries.</p><form method=post action=/history/clear>%s<button>Clear History</button> <a class=secondary href=/history>Cancel</a></form></section>"%revision(s)
def backup():return "<p class=sub>Download a complete copy of your photography tracker data for safekeeping.</p><div class=grid><section class=panel><h2>Download Backup</h2><form method=get action=/backup/download><button>Download Backup</button></form></section><section class=panel><h2>Restore from Backup</h2><p class=help>Choose a schema-v4 tracker backup to preview before replacing current data.</p><form method=post action=/backup/restore-preview enctype=multipart/form-data><label>Backup JSON<input type=file name=backup accept=application/json required></label><p><button>Preview Restore</button></p></form></section></div>"
def restore_preview(s,token):
    counts=(("Tasks",len(s["tasks"])),("Shoots",len(s["shoots"])),("Prospects",len(s["prospects"])),("History entries",len(s["history"])),("Skill areas",len(s["skills"]["areas"])),("Programme phases",len(s["programme"]["phases"])))
    facts="".join("<dt>%s</dt><dd>%s</dd>"%(esc(name),count) for name,count in (("Schema version",s["schemaVersion"]),("Backup revision",s["revision"]))+counts)
    return "<p><a href=/backup>← Back to Backup</a></p><section class='panel wide'><h2>Restore preview</h2><p class=error>Restoring this backup will replace all current tracker data.</p><dl class=facts>%s</dl><form method=post action=/backup/restore-confirm><input type=hidden name=token value='%s'><p><button>Restore and Replace Data</button> <a class=secondary href=/backup>Cancel</a></p></form></section>"%(facts,esc(token))
class App(BaseHTTPRequestHandler):
    def _allowed(self):
        allowed={"127.0.0.1:%s"%self.server.server_port,"localhost:%s"%self.server.server_port}
        if self.headers.get("Host") not in allowed:self.send_error(400,"Unexpected Host");return False
        if self.headers.get("Origin") and self.headers["Origin"] not in {"http://"+x for x in allowed}:self.send_error(403,"Unexpected Origin");return False
        return True
    def _send(self,status,value,content_type="text/html; charset=utf-8",headers=()):
        raw=value.encode();self.send_response(status);self.send_header("Content-Type",content_type);self.send_header("Content-Length",str(len(raw)));self.send_header("Cache-Control","no-store");self.send_header("X-Content-Type-Options","nosniff");self.send_header("Content-Security-Policy","default-src 'none'; style-src 'unsafe-inline'; script-src 'unsafe-inline'; form-action 'self'; base-uri 'none'; frame-ancestors 'none'");[self.send_header(k,v) for k,v in headers];self.end_headers();self.wfile.write(raw)
    def _form(self):
        try:length=int(self.headers.get("Content-Length","-1"))
        except ValueError:raise ValueError("invalid request")
        if length<0 or length>MAX_BODY or self.headers.get("Content-Type","").split(";",1)[0]!="application/x-www-form-urlencoded":raise ValueError("invalid request")
        try:return {k:v[-1] for k,v in parse_qs(self.rfile.read(length).decode(),keep_blank_values=True,strict_parsing=True,max_num_fields=100).items()}
        except (UnicodeDecodeError,ValueError) as e:raise ValueError("malformed request: "+str(e))
    def _upload(self):
        try:length=int(self.headers.get("Content-Length","-1"))
        except ValueError:raise ValueError("invalid backup upload")
        content_type=self.headers.get("Content-Type","")
        if length<0 or length>MAX_UPLOAD or not content_type.startswith("multipart/form-data;"):raise ValueError("invalid backup upload")
        try:
            message=BytesParser(policy=default).parsebytes(("Content-Type: "+content_type+"\r\nMIME-Version: 1.0\r\n\r\n").encode()+self.rfile.read(length));parts=list(message.iter_parts())
            if len(parts)!=1 or parts[0].get_content_disposition()!="form-data" or parts[0].get_param("name",header="content-disposition")!="backup":raise ValueError("invalid backup upload")
            raw=parts[0].get_payload(decode=True)
            if raw is None or len(raw)>MAX_UPLOAD:raise ValueError("invalid backup upload")
            return json.loads(raw.decode("utf-8"))
        except (UnicodeDecodeError,json.JSONDecodeError,ValueError):raise ValueError("invalid backup upload")
    def _store_pending_restore(self,candidate,revision):
        token=secrets.token_urlsafe(24);record={"token":token,"payload":engine.backup_json(candidate).encode(),"revision":revision,"created":time.monotonic()}
        with self.server.pending_restore_lock:self.server.pending_restore=record
        return token
    def _take_pending_restore(self,token):
        with self.server.pending_restore_lock:
            pending=self.server.pending_restore
            if pending and time.monotonic()-pending["created"]>PENDING_RESTORE_SECONDS:self.server.pending_restore=None;pending=None
            if not pending or not secrets.compare_digest(token,pending["token"]):raise ValueError("restore preview is missing or expired")
            self.server.pending_restore=None;return pending
    def _redirect(self,target,key,value):
        base,separator,fragment=target.partition("#");location=base+("&" if "?" in base else "?")+key+"="+quote(str(value))+("#"+fragment if separator else "")
        self.send_response(303);self.send_header("Location",location);self.send_header("Content-Length","0");self.end_headers()
    def do_GET(self):
        if not self._allowed():return
        p=urlparse(self.path);q=parse_qs(p.query)
        try:
            if p.path=="/api/due-items":
                self._send(200,json.dumps(engine.due_items(engine.read(self.server.data_root),days_ahead=int(q.get("days",["0"])[0]))),"application/json; charset=utf-8");return
            if p.path=="/backup/download":
                s=engine.read(self.server.data_root);name="portrait-photography-backup-%s.json"%datetime.datetime.now(SINGAPORE).date().isoformat()
                self._send(200,engine.backup_json(s),"application/json; charset=utf-8",(("Content-Disposition",'attachment; filename="%s"'%name),));return
            s=engine.read(self.server.data_root);views={"/":("Dashboard",lambda:dashboard(s)),"/plan":("Plan",lambda:plan(s)),"/shoots":("Shoots",lambda:shoots(s,q.get("purpose",[""])[0],q.get("title",[""])[0])),"/shoot":("Shoot",lambda:shoot_detail(s,q.get("id",[""])[0])),"/shoot/delete":("Confirm shoot deletion",lambda:shoot_delete(s,q.get("id",[""])[0])),"/portfolio":("Portfolio",lambda:portfolio(s)),"/skills":("Skills",lambda:skills(s)),"/clients":("Clients & Enquiries",lambda:clients(s,q.get("prospect",[""])[0])),"/history":("History",lambda:history(s)),"/history/delete":("Confirm history deletion",lambda:history_delete(s,q.get("id",[""])[0])),"/history/clear":("Clear History",lambda:history_clear(s)),"/backup":("Backup",backup),"/clients/delete":("Confirm prospect deletion",lambda:client_delete(s,q.get("id",[""])[0])),"/task/edit":("Edit task",lambda:task_edit(s,q.get("id",[""])[0])),"/task/delete":("Confirm task deletion",lambda:task_delete(s,q.get("id",[""])[0]))}
            if p.path not in views:self.send_error(404);return
            title,render=views[p.path]
            if p.path=="/shoot": title=next((x["title"] for x in s["shoots"] if x["id"]==q.get("id",[""])[0]),"Shoot")
            self._send(200,page(title,render(),q.get("message",[""])[0],q.get("error",[""])[0]))
        except (engine.EngineError,ValueError) as e:self._send(400,page("Error","<p>The tracker was not changed.</p>",error=str(e)))
    def do_POST(self):
        if not self._allowed():return
        path=urlparse(self.path).path;target={"/task/add":"/plan","/task/save":"/plan","/task/delete":"/plan","/shoot/add":"/shoots","/shoot/delete":"/shoots","/shoot/update":"/shoot","/shoot/stage":"/shoot","/shoot/culling":"/shoot","/shoot/delivery":"/shoot","/portfolio/save":"/portfolio","/skills/save":"/skills","/clients/add":"/clients","/clients/save":"/clients","/clients/delete":"/clients","/history/delete":"/history","/history/clear":"/history","/backup/restore-preview":"/backup","/backup/restore-confirm":"/backup"}.get(path,"/")
        try:
            if path=="/backup/restore-preview":
                candidate=self._upload();engine.validate_restore(candidate);current=engine.read(self.server.data_root);token=self._store_pending_restore(candidate,current["revision"]);self._send(200,page("Restore Preview",restore_preview(candidate,token)));return
            if path=="/backup/restore-confirm":
                pending=self._take_pending_restore(self._form()["token"]);candidate=json.loads(pending["payload"].decode("utf-8"));engine.restore(self.server.data_root,pending["revision"],candidate,self.server.safety_root);self._redirect("/backup","message","Restore complete");return
            if path not in {"/task/add","/task/save","/task/delete","/shoot/add","/shoot/delete","/shoot/update","/shoot/stage","/shoot/culling","/shoot/delivery","/portfolio/save","/skills/save","/clients/add","/clients/save","/clients/delete","/history/delete","/history/clear"}:raise ValueError("unknown mutation route")
            f=self._form();rev=int(f["revision"])
            if path=="/task/add":engine.add_task(self.server.data_root,rev,f["title"],f["phase"],f.get("due",""),f.get("notes",""))
            elif path=="/task/save":
                current=engine.read(self.server.data_root);target="/plan#phase-"+next(x["phase"] for x in current["tasks"] if x["id"]==f["id"]);engine.update_task(self.server.data_root,rev,f["id"],f["status"],f.get("due",""),f.get("notes",""),f.get("blocker",""),f.get("title"))
            elif path=="/task/delete":engine.delete_task(self.server.data_root,rev,f["id"])
            elif path=="/shoot/add":engine.create_shoot(self.server.data_root,rev,f["title"],f["purpose"],f["style"],f.get("plannedDate",""),f.get("notes",""))
            elif path=="/shoot/delete":engine.delete_shoot(self.server.data_root,rev,f["id"])
            elif path=="/shoot/update":engine.update_shoot(self.server.data_root,rev,f["id"],{"title":f["title"],"purpose":f["purpose"],"style":f["style"],"plannedDate":f.get("plannedDate",""),"notes":f.get("notes","")});target+="?id="+quote(f["id"])
            elif path=="/shoot/stage":engine.transition_shoot(self.server.data_root,rev,f["id"],f["stage"],f.get("reason",""));target+="?id="+quote(f["id"])
            elif path=="/shoot/culling":
                counts={k:int(f[k]) for k in ("total","reject","pick","stars2","stars3","stars4","stars5")};passes={k:{"minutes":int(f[k+"Minutes"]),"completedAt":engine.timestamp() if f.get(k+"Done")=="1" else ""} for k in ("technical","comparison","story")};engine.record_culling(self.server.data_root,rev,f["id"],counts,passes,f.get("notes",""));target+="?id="+quote(f["id"])
            elif path=="/shoot/delivery":
                changes={k:int(f[k]) for k in ("finishedImages","portfolioSelections","promisedImages")};changes.update({"actualDeliveryDate":f.get("actualDeliveryDate",""),"portfolioPermission":f["portfolioPermission"],"deliveryStatus":f["deliveryStatus"]});engine.update_shoot(self.server.data_root,rev,f["id"],changes);target+="?id="+quote(f["id"])
            elif path=="/portfolio/save":engine.update_portfolio_readiness(self.server.data_root,rev,f["state"],f.get("rationale",""),f.get("storageLocation",""))
            elif path=="/skills/save":engine.update_skill(self.server.data_root,rev,f["areaId"],f["competencyId"],f["proficiency"],f.get("software",""),f.get("notes",""),f.get("lastPracticeDate",""))
            elif path=="/clients/add":engine.add_prospect(self.server.data_root,rev,f["name"],f.get("source",""),f.get("status","NEW"),f.get("followUpDate",""),f.get("notes",""),f.get("outcome",""))
            elif path=="/clients/save":engine.update_prospect(self.server.data_root,rev,f["id"],f["name"],f.get("source",""),f.get("status","NEW"),f.get("followUpDate",""),f.get("notes",""),f.get("outcome",""));target+="?prospect="+quote(f["id"])+"#prospect-"+quote(f["id"])
            elif path=="/clients/delete":engine.delete_prospect(self.server.data_root,rev,f["id"])
            elif path=="/history/delete":engine.delete_history_entry(self.server.data_root,rev,f["id"])
            else:engine.clear_history(self.server.data_root,rev)
            self._redirect(target,"message","Shoot deleted." if path=="/shoot/delete" else "Saved")
        except (KeyError,ValueError,engine.EngineError) as e:self._redirect(target,"error",str(e))
    def log_message(self,fmt,*args):super().log_message(fmt,*args)
def make_server(data_root,port=DEFAULT_PORT):
    s=ThreadingHTTPServer(("127.0.0.1",port),App);s.data_root=str(Path(data_root).expanduser().resolve());s.pending_restore=None;s.pending_restore_lock=threading.Lock();s.safety_root=str(Path.home()/"Library"/"Application Support"/"PortraitPhotographyTracker"/"pre-restore");return s
def main():
    p=argparse.ArgumentParser();p.add_argument("--root",default=os.environ.get("PORTRAIT_TRACKER_ROOT",str(DEFAULT_ROOT)));p.add_argument("--port",type=int,default=DEFAULT_PORT);a=p.parse_args();engine.read(a.root);make_server(a.root,a.port).serve_forever()
if __name__=="__main__":main()
