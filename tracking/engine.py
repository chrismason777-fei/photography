"""Canonical JSON state and business rules for the portrait tracker."""
import copy, datetime, json, os, tempfile
from pathlib import Path, PurePosixPath

SCHEMA_VERSION=4; STATE_FILE="tracker.json"; ACTOR="PHOTOGRAPHER"; MAX_TEXT=8000
TASK_STATUSES={"NOT_STARTED","IN_PROGRESS","COMPLETED","BLOCKED"}; LEGACY_TASK_STATUSES={"TODO","DONE","BLOCKED"}; PORTFOLIO_STATES={"NOT_DECIDED","READY","NOT_READY"}; PROFICIENCIES={"NEEDS_PRACTICE","PRACTISING","PROFICIENT"}; PROSPECT_STATUSES={"NEW","CONTACTED","DISCUSSING","BOOKED","CLOSED"}
SHOOT_STAGES=("PLANNED","SHOT","BACKED_UP","TECHNICAL_CULL_COMPLETE","COMPARISON_CULL_COMPLETE","STORY_CULL_COMPLETE","SELECTED","EDITING","READY_TO_DELIVER","DELIVERED","ARCHIVED")
SHOOT_PURPOSES={"CLIENT","PERSONAL","PRACTICE"}; PHOTOGRAPHY_STYLES={"HEADSHOT","ENVIRONMENTAL_PORTRAIT","EDITORIAL_PORTRAIT","PERSONAL_BRANDING","OTHER"}; PERMISSION_STATUSES={"UNKNOWN","NOT_REQUIRED","REQUESTED","SIGNED","DECLINED","GRANTED"}; CONSENT_STATUSES={"UNKNOWN","NOT_REQUIRED","REQUESTED","SIGNED","DECLINED"}; DELIVERY_STATUSES={"NOT_STARTED","PREPARING","READY","DELIVERED"}; TESTIMONIAL_STATUSES={"NOT_REQUESTED","REQUESTED","RECEIVED","DECLINED"}
BASE_PHASES=({"id":"workflow","name":"Restore workflow","description":"Establish dependable backup, selection and editing practices."},{"id":"portfolio","name":"Build portfolio","description":"Create and assess portrait work suitable for the intended market."},{"id":"client_system","name":"Prepare client system","description":"Prepare the minimum practical process for enquiries, booking and delivery."},{"id":"operations","name":"Operate shoots","description":"Plan, conduct, select, edit, quality-check, deliver or archive each shoot."})
PHASES=BASE_PHASES+({"id":"software_transition","name":"Software transition","description":"Evaluate practical free replacements before deciding whether Adobe can be cancelled."},)
SEED_TASKS=(("backup-catalogue","Back up Lightroom catalogue","workflow"),("backup-originals","Back up original photographs","workflow"),("choose-old-shoot","Choose an old portrait shoot for a workflow test","workflow"),("selection-test","Test the portrait image-selection process","workflow"),("install-affinity","Install and test Affinity","workflow"),("workflow-timings","Record workflow timings and friction","workflow"),("operational-stack","Confirm the primary operational stack","workflow"),("portfolio-consistency","Review portfolio quality and consistency","portfolio"),("portfolio-variety","Review portfolio variety and market suitability","portfolio"),("positioning","Write a concise positioning statement","client_system"),("offer","Define one primary portrait offer","client_system"),("pricing","Set provisional pricing","client_system"),("backup-procedure","Document the backup procedure","client_system"),("delivery-procedure","Document the delivery procedure","client_system"))
SOFTWARE_TASKS=(("software-evaluate-lightroom-alternatives","Evaluate free Lightroom Classic alternatives"),("software-evaluate-photoshop-alternatives","Evaluate free Photoshop alternatives"),("software-check-catalogue-continuity","Check Lightroom catalogue and editing continuity"),("software-validate-replacement-workflow","Validate the complete replacement workflow"),("software-decide-adobe-cancellation","Decide whether Adobe can be cancelled"))
TASK_GUIDANCE={
"backup-catalogue":"Create a verified independent copy. Record its storage location and perform a practical recovery or restore check.",
"backup-originals":"Create a verified independent copy covering relevant RAW files. Document how the files could be recovered.",
"choose-old-shoot":"Select representative RAW material suitable for an end-to-end workflow test.",
"selection-test":"Use technical assessment, compare similar frames, consider expression/story/suitability, and record time and difficulties.",
"install-affinity":"Confirm practical portrait-editing capabilities and record gaps. Leave broader software decisions to Software Transition.",
"workflow-timings":"Record time for selection, RAW processing, retouching, export and delivery, plus bottlenecks and improvements.",
"operational-stack":"Confirm responsibilities for image import/retrieval, RAW processing, retouching, backup, export and delivery.",
"portfolio-consistency":"Review colour and skin-tone consistency, lighting, natural retouching, weak or repetitive images, and coherent visual direction.",
"portfolio-variety":"Review portrait types, framing, expressions, locations/settings, repeatable lighting, and relevance to intended clients.",
"positioning":"State the intended client, portrait outcome and a clear differentiator.",
"offer":"Define session scope, deliverables, turnaround expectations, boundaries and exclusions.",
"pricing":"Match scope and inclusions; record payment/deposit arrangements, revision expectations and basic commercial viability.",
"backup-procedure":"Cover originals, catalogue, finished exports, verification and recovery steps.",
"delivery-procedure":"Cover final quality control, proofing/selection if applicable, export specifications, file naming, delivery confirmation and archiving.",
"software-evaluate-lightroom-alternatives":"Assess RAW processing, catalogue/metadata management, retrieval, culling and existing catalogue continuity.",
"software-evaluate-photoshop-alternatives":"Assess layers/masks, healing and blemish removal, skin texture preservation, local adjustments and export.",
"software-check-catalogue-continuity":"Preserve access to originals, understand proprietary-edit dependencies and establish an acceptable continuity plan.",
"software-validate-replacement-workflow":"Validate import/retrieval, RAW processing, retouching, export and delivery before cancelling Adobe.",
"software-decide-adobe-cancellation":"Record the decision, unresolved gaps, and continuity and retention arrangements."}
RECOVERED_TASKS=(("workflow","Complete an end-to-end portrait workflow test","Using a representative existing portrait session, complete RAW selection through processing, retouching, quality control and client-ready export. Simulate delivery; record time, difficulties, missing capabilities and improvements. Assess proficiency separately in Skills."),("client_system","Prepare enquiry, booking and session-preparation workflow","Define a simple process for enquiries, availability/suitability, requirements, booking confirmation and session preparation including clothing, location, timing and expectations."),("client_system","Prepare client agreement, consent, payment and cancellation process","Prepare concise terms covering service, deliverables, payment or deposit, rescheduling, cancellation and expectations. Establish publication/portfolio consent when applicable; do not assume blanket promotional consent."),("client_system","Prepare core client communication templates","Prepare short reusable messages for enquiry response, booking confirmation, session preparation, reminder, selection/proofing if offered, and delivery/follow-up."),("client_system","Establish final delivery quality-control check","Define a proportionate final review for exposure, colour/skin tones, retouching, consistency, cropping, export settings, naming/formats, promised deliverables, permissions and delivery confirmation."),("client_system","Run a first-client dry run","Simulate enquiry → booking → agreement/payment arrangements → session preparation → photography workflow → selection → editing → quality control → delivery → backup/archive. Use an existing session where practical; record gaps without requiring an artificial shoot."))
SKILLS=(("image_assessment","Image assessment",("Select strongest images","Identify technical rejects","Compare near-duplicate frames")),("composition_cropping","Composition and cropping",("Cropping and straightening","Refine portrait framing")),("tonal_adjustments","Tonal adjustments",("Exposure and contrast","Highlights shadows whites and blacks")),("colour_correction","Colour correction",("White balance and skin tones","Correct colour casts")),("local_adjustments","Local adjustments",("Masking","Dodging and burning")),("portrait_retouching","Portrait retouching",("Blemish removal","Preserve skin texture")),("image_finishing","Image finishing",("Sharpening","Noise reduction")),("export_delivery","Export and delivery",("Colour spaces","Client-ready export")))
class EngineError(Exception): pass
class StaleRevision(EngineError): pass
def timestamp(): return datetime.datetime.now(datetime.timezone.utc).replace(microsecond=0).isoformat().replace("+00:00","Z")
def _text(v,n,required=False,maximum=MAX_TEXT):
    if v is None:v=""
    if not isinstance(v,str):raise ValueError(n+" must be text")
    v=v.strip()
    if required and not v:raise ValueError(n+" is required")
    if len(v)>maximum:raise ValueError(n+" is too long")
    return v
def _date(v,n,required=False):
    v=_text(v,n,required)
    if v:
        try:datetime.date.fromisoformat(v)
        except ValueError:raise ValueError(n+" must be YYYY-MM-DD")
    return v
def _utc(v):
    v=_text(v,"timestamp",True)
    if not v.endswith("Z"):raise ValueError("timestamp must be UTC and end in Z")
    datetime.datetime.fromisoformat(v[:-1]+"+00:00");return v
def _count(v,n):
    if isinstance(v,bool) or not isinstance(v,int) or v<0:raise ValueError(n+" must be a non-negative integer")
    return v
def _relative_path(v):
    v=_text(v,"reference path",True,500);p=PurePosixPath(v)
    if p.is_absolute() or ".." in p.parts or str(p) in ("","."):raise ValueError("reference path must be relative and contained")
    return str(p)
def _task(i,t,p,due="",notes="",shoot_id="",workflow_step=""):return {"id":i,"title":t,"phase":p,"status":"NOT_STARTED","due":due,"notes":notes,"blocker":"","completedAt":"","shootId":shoot_id,"workflowStep":workflow_step}
def _next(records,prefix):
    used={x.get("id","") for x in records};n=1
    while "%s-%03d"%(prefix,n) in used:n+=1
    return "%s-%03d"%(prefix,n)
def _event(kind,details,event_id):
    r={"id":event_id,"recordedAt":timestamp(),"actor":ACTOR,"eventType":kind};r.update(copy.deepcopy(details));return r
def _skills():
    return {"areas":[{"id":a,"name":n,"competencies":[{"id":"%s-%d"%(a,i+1),"name":x,"proficiency":"NEEDS_PRACTICE","software":"","notes":"","lastPracticeDate":""} for i,x in enumerate(c)]} for a,n,c in SKILLS],"portraitEditing":{"proficiency":"NEEDS_PRACTICE","software":"","notes":"","lastPracticeDate":"","timeTaken":"","difficulties":""}}
def initial_state():
    s={"schemaVersion":SCHEMA_VERSION,"revision":1,"programme":{"title":"Portrait Photography Tracker","phases":copy.deepcopy(list(PHASES))},"tasks":[_task(*x) for x in SEED_TASKS]+[_task(i,t,"software_transition") for i,t in SOFTWARE_TASKS],"shoots":[],"portfolio":{"readiness":{"state":"NOT_DECIDED","rationale":"","updatedAt":""},"storageLocation":""},"skills":_skills(),"prospects":[],"history":[]};s["history"].append(_event("TRACKER_INITIALISED",{"summary":"Created the tracker."},"history-001"));return s
def _task_valid(x,phases,statuses=TASK_STATUSES):
    _text(x.get("id"),"task id",True,80);_text(x.get("title"),"task title",True,500)
    if x.get("phase") not in phases or x.get("status") not in statuses:raise ValueError("invalid task phase or status")
    _date(x.get("due"),"task due date");_text(x.get("notes"),"task notes");_text(x.get("blocker"),"task blocker",False,1000);_text(x.get("shootId"),"task shoot ID",False,80);_text(x.get("workflowStep"),"task workflow step",False,80)
    if x.get("completedAt"):_utc(x["completedAt"])
    completed="DONE" if statuses is LEGACY_TASK_STATUSES else "COMPLETED"
    if (x["status"]==completed)!=bool(x.get("completedAt")):raise ValueError("task completion timestamp must match status")
    if (x["status"]=="BLOCKED")!=bool(x["blocker"]):raise ValueError("blocked state must match blocker")
def _shoot_valid(x):
    _text(x.get("id"),"shoot id",True,80);_text(x.get("title"),"shoot title",True,200)
    if x.get("stage") not in SHOOT_STAGES:raise ValueError("invalid shoot stage")
    if x.get("purpose") not in SHOOT_PURPOSES or x.get("style") not in PHOTOGRAPHY_STYLES:raise ValueError("invalid shoot purpose or style")
    for k in ("subject","location","objective","brief","blockers","notes"):_text(x.get(k),"shoot "+k)
    for k in ("plannedDate","actualDate","deliveryDeadline","actualDeliveryDate"):_date(x.get(k),"shoot date")
    if x.get("consentStatus") not in CONSENT_STATUSES or x.get("portfolioPermission") not in PERMISSION_STATUSES or x.get("deliveryStatus") not in DELIVERY_STATUSES or x.get("testimonialStatus") not in TESTIMONIAL_STATUSES:raise ValueError("invalid shoot status")
    for k in ("promisedImages","finishedImages","portfolioSelections"):_count(x.get(k),k)
    if x["portfolioSelections"]>x["finishedImages"]:raise ValueError("portfolio selections cannot exceed finished images")
    if not isinstance(x.get("references"),list) or len({_relative_path(y) for y in x["references"]})!=len(x["references"]):raise ValueError("invalid references")
    c=x.get("culling");keys=("total","reject","pick","stars2","stars3","stars4","stars5")
    if not isinstance(c,dict):raise ValueError("culling must be an object")
    n={k:_count(c.get(k),"culling "+k) for k in keys}
    if n["reject"]+n["pick"]>n["total"] or not(n["stars5"]<=n["stars4"]<=n["stars3"]<=n["stars2"]<=n["pick"]):raise ValueError("invalid culling counts")
    for k in ("technical","comparison","story"):
        p=c.get("passes",{}).get(k)
        if not isinstance(p,dict):raise ValueError("missing culling pass "+k)
        _count(p.get("minutes"),k+" minutes")
        if p.get("completedAt"):_utc(p["completedAt"])
    _text(c.get("notes"),"selection notes");_text(c.get("proposedChange"),"selection proposed change")
    o=x.get("deliveryOverride")
    if o is not None:
        if not isinstance(o,dict):raise ValueError("delivery override must be an object or null")
        _text(o.get("reason"),"override reason",True);_utc(o.get("recordedAt"))
    if x["stage"] in {"DELIVERED","ARCHIVED"} and delivery_gaps(x) and o is None:raise ValueError("delivered shoot has unmet prerequisites")
def _common(s,phases,history_ids,task_statuses=TASK_STATUSES):
    if not isinstance(s,dict) or isinstance(s.get("revision"),bool) or not isinstance(s.get("revision"),int) or s["revision"]<1:raise ValueError("revision must be positive")
    if not isinstance(s.get("programme"),dict) or s["programme"].get("phases")!=list(phases):raise ValueError("programme phases changed")
    if not isinstance(s.get("tasks"),list) or not isinstance(s.get("shoots"),list):raise ValueError("tasks and shoots must be arrays")
    for x in s["tasks"]:_task_valid(x,[p["id"] for p in phases],task_statuses)
    if len({x["id"] for x in s["tasks"]})!=len(s["tasks"]):raise ValueError("task IDs must be unique")
    for x in s["shoots"]:_shoot_valid(x)
    if len({x["id"] for x in s["shoots"]})!=len(s["shoots"]):raise ValueError("shoot IDs must be unique")
    linked=[x for x in s["tasks"] if x["workflowStep"]=="SELECT_IMAGES"]
    if any(not x["shootId"] or x["shootId"] not in {z["id"] for z in s["shoots"]} for x in linked) or len({x["shootId"] for x in linked})!=len(linked):raise ValueError("invalid selection tasks")
    if not isinstance(s.get("history"),list):raise ValueError("history must be an array")
    ids=[]
    for x in s["history"]:
        if not isinstance(x,dict) or x.get("actor")!=ACTOR:raise ValueError("invalid history event")
        _utc(x.get("recordedAt"));_text(x.get("eventType"),"history event type",True)
        if history_ids:ids.append(_text(x.get("id"),"history ID",True,80))
    if history_ids and len(ids)!=len(set(ids)):raise ValueError("history IDs must be unique")
def _v2(s):
    if s.get("schemaVersion")!=2:raise ValueError("schemaVersion must be 2")
    _common(s,BASE_PHASES,False,LEGACY_TASK_STATUSES);return s
def _assessment(x,extra=()):
    if x.get("proficiency") not in PROFICIENCIES:raise ValueError("invalid proficiency")
    for k in ("software","notes")+extra:_text(x.get(k),k)
    _date(x.get("lastPracticeDate"),"last practice date")
def _v3(s):
    if s.get("schemaVersion")!=3:raise ValueError("schemaVersion must be 3")
    _common(s,PHASES,True,LEGACY_TASK_STATUSES);p=s.get("portfolio",{});r=p.get("readiness",{})
    if r.get("state") not in PORTFOLIO_STATES:raise ValueError("invalid portfolio readiness")
    _text(r.get("rationale"),"portfolio rationale");_text(r.get("updatedAt"),"portfolio timestamp")
    if r.get("updatedAt"):_utc(r["updatedAt"])
    _text(p.get("storageLocation",""),"portfolio storage location",False,1000)
    sk=s.get("skills",{});
    if [x.get("id") for x in sk.get("areas",[]) ]!=[x[0] for x in SKILLS]:raise ValueError("skill areas changed")
    for area,(_,name,cs) in zip(sk["areas"],SKILLS):
        if area.get("name")!=name or len(area.get("competencies",[]))!=len(cs):raise ValueError("skill competencies changed")
        for item,label in zip(area["competencies"],cs):
            _text(item.get("id"),"competency ID",True)
            if item.get("name")!=label:raise ValueError("skill competency changed")
            _assessment(item)
    if not isinstance(sk.get("portraitEditing"),dict):raise ValueError("missing portrait editing competency")
    _assessment(sk["portraitEditing"],("timeTaken","difficulties"))
    if not isinstance(s.get("prospects"),list):raise ValueError("prospects must be an array")
    ids=[]
    for x in s["prospects"]:
        ids.append(_text(x.get("id"),"prospect ID",True));_text(x.get("name"),"prospect name",True);_text(x.get("source"),"prospect source");_text(x.get("notes"),"prospect notes");_text(x.get("outcome"),"prospect outcome");_date(x.get("followUpDate"),"prospect follow-up date")
        if x.get("status") not in PROSPECT_STATUSES:raise ValueError("invalid prospect status")
    if len(ids)!=len(set(ids)):raise ValueError("prospect IDs must be unique")
    return s
def _v4(s):
    if s.get("schemaVersion")!=4:raise ValueError("schemaVersion must be 4")
    _common(s,PHASES,True);p=s.get("portfolio",{});r=p.get("readiness",{})
    if r.get("state") not in PORTFOLIO_STATES:raise ValueError("invalid portfolio readiness")
    _text(r.get("rationale"),"portfolio rationale");_text(r.get("updatedAt"),"portfolio timestamp")
    if r.get("updatedAt"):_utc(r["updatedAt"])
    _text(p.get("storageLocation",""),"portfolio storage location",False,1000)
    sk=s.get("skills",{});
    if [x.get("id") for x in sk.get("areas",[]) ]!=[x[0] for x in SKILLS]:raise ValueError("skill areas changed")
    for area,(_,name,cs) in zip(sk["areas"],SKILLS):
        if area.get("name")!=name or len(area.get("competencies",[]))!=len(cs):raise ValueError("skill competencies changed")
        for item,label in zip(area["competencies"],cs):
            _text(item.get("id"),"competency ID",True)
            if item.get("name")!=label:raise ValueError("skill competency changed")
            _assessment(item)
    if not isinstance(sk.get("portraitEditing"),dict):raise ValueError("missing portrait editing competency")
    _assessment(sk["portraitEditing"],("timeTaken","difficulties"))
    if not isinstance(s.get("prospects"),list):raise ValueError("prospects must be an array")
    ids=[]
    for x in s["prospects"]:
        ids.append(_text(x.get("id"),"prospect ID",True));_text(x.get("name"),"prospect name",True);_text(x.get("source"),"prospect source");_text(x.get("notes"),"prospect notes");_text(x.get("outcome"),"prospect outcome");_date(x.get("followUpDate"),"prospect follow-up date")
        if x.get("status") not in PROSPECT_STATUSES:raise ValueError("invalid prospect status")
    if len(ids)!=len(set(ids)):raise ValueError("prospect IDs must be unique")
    return s
def validate(s):
    if not isinstance(s,dict):return _v4(s)
    return {2:_v2,3:_v3,4:_v4}.get(s.get("schemaVersion"),_v4)(s)
def state_path(root):return Path(root).expanduser().resolve()/STATE_FILE
def contained_path(root,relative):
    base=Path(root).expanduser().resolve();out=(base/_relative_path(relative)).resolve()
    if base not in out.parents:raise ValueError("reference path escapes data root")
    return out
def read(root):
    try:
        with state_path(root).open(encoding="utf-8") as h:return validate(json.load(h))
    except Exception as e:raise EngineError("read failed: "+str(e))
def _atomic_write(path,s):
    path.parent.mkdir(parents=True,exist_ok=True);fd,tmp=tempfile.mkstemp(prefix=".tracker-",dir=str(path.parent))
    try:
        with os.fdopen(fd,"w",encoding="utf-8") as h:json.dump(s,h,indent=2,sort_keys=True);h.write("\n");h.flush();os.fsync(h.fileno())
        os.replace(tmp,path)
    finally:
        if os.path.exists(tmp):os.unlink(tmp)
def initialise(root):
    if state_path(root).exists():raise EngineError("initialise failed: canonical data already exists")
    s=initial_state();_atomic_write(state_path(root),s);return s
def _require(s):
    if s.get("schemaVersion")!=SCHEMA_VERSION:raise EngineError("schema v%s migration required"%SCHEMA_VERSION)
def validate_restore(s):
    try:_require(s);return _v4(s)
    except EngineError:raise
    except Exception as e:raise EngineError("restore validation failed: "+str(e))
def _safety_copy(s,safety_root):
    path=None
    try:
        directory=Path(safety_root).expanduser().resolve();directory.mkdir(parents=True,exist_ok=True)
        fd,path=tempfile.mkstemp(prefix="portrait-photography-pre-restore-",suffix=".json",dir=str(directory));os.close(fd);_atomic_write(Path(path),s);return path
    except Exception as e:
        if path and os.path.exists(path):os.unlink(path)
        raise EngineError("pre-restore safety copy failed: "+str(e))
def restore(root,revision,replacement,safety_root):
    before=read(root);_require(before)
    if int(revision)!=before["revision"]:raise StaleRevision("stale restore: expected revision %s but current revision is %s"%(revision,before["revision"]))
    try:
        after=copy.deepcopy(replacement);validate_restore(after);safety=_safety_copy(before,safety_root)
        current=read(root);_require(current)
        if current["revision"]!=before["revision"]:raise StaleRevision("stale restore: expected revision %s but current revision is %s"%(revision,current["revision"]))
        _atomic_write(state_path(root),after);return after,safety
    except (EngineError,StaleRevision):raise
    except Exception as e:raise EngineError("restore failed: %s. Canonical state was not changed."%e)
def mutate(root,revision,operation,details,fn,history=True):
    before=read(root);_require(before)
    if int(revision)!=before["revision"]:raise StaleRevision("stale form: expected revision %s but current revision is %s"%(revision,before["revision"]))
    after=copy.deepcopy(before)
    try:
        fn(after)
        if history:after["history"].append(_event(operation,details,_next(after["history"],"history")))
        after["revision"]+=1;_v4(after);_atomic_write(state_path(root),after);return after
    except (EngineError,StaleRevision):raise
    except Exception as e:raise EngineError("%s failed: %s. Canonical state was not changed."%(operation,e))
def migrate_v2_to_v3(root):
    before=read(root)
    if before.get("schemaVersion")==3:return before
    try:
        _v2(before);after=copy.deepcopy(before);after["schemaVersion"]=3;after["programme"]["phases"]=copy.deepcopy(list(PHASES));known={x["id"] for x in after["tasks"]};after["tasks"] += [_task(i,t,"software_transition") for i,t in SOFTWARE_TASKS if i not in known]
        for x in after["tasks"]:x["status"]={"NOT_STARTED":"TODO","IN_PROGRESS":"TODO","COMPLETED":"DONE","BLOCKED":"BLOCKED"}.get(x["status"],x["status"])
        for n,x in enumerate(after["history"],1):x["id"]="history-%03d"%n
        after["portfolio"]={"readiness":{"state":"NOT_DECIDED","rationale":"","updatedAt":""},"storageLocation":""};after["skills"]=_skills();after["prospects"]=[];_v3(after);_atomic_write(state_path(root),after);return after
    except Exception as e:raise EngineError("schema migration failed: %s. Canonical state was not changed."%e)
def migrate_v3_to_v4(root):
    before=read(root)
    if before.get("schemaVersion")==4:return before
    try:
        _v3(before);after=copy.deepcopy(before);after["schemaVersion"]=4
        for x in after["tasks"]:x["status"]={"TODO":"NOT_STARTED","DONE":"COMPLETED","BLOCKED":"BLOCKED"}[x["status"]]
        _v4(after);_atomic_write(state_path(root),after);return after
    except Exception as e:raise EngineError("schema migration failed: %s. Canonical state was not changed."%e)
def migrate_to_v4(root):
    current=read(root)
    if current.get("schemaVersion")==2:current=migrate_v2_to_v3(root)
    return migrate_v3_to_v4(root) if current.get("schemaVersion")==3 else current
def _task_by(s,i):
    x=next((x for x in s["tasks"] if x["id"]==i),None)
    if not x:raise ValueError("unknown task")
    return x
def add_task(root,revision,title,phase,due="",notes=""):
    title=_text(title,"task title",True,500);phase=_text(phase,"task phase",True);due=_date(due,"task due date");notes=_text(notes,"task notes")
    def f(s):
        if phase not in [x["id"] for x in PHASES]:raise ValueError("invalid task phase")
        s["tasks"].append(_task(_next(s["tasks"],"task"),title,phase,due,notes))
    return mutate(root,revision,"TASK_ADDED",{"title":title},f)
def update_task(root,revision,task_id,status,due="",notes="",blocker="",title=None):
    def f(s):
        x=_task_by(s,task_id);status2=_text(status,"task status",True).upper();x.update({"title":_text(title,"task title",True,500) if title is not None else x["title"],"status":status2,"due":_date(due,"task due date"),"notes":_text(notes,"task notes"),"blocker":_text(blocker,"task blocker") if status2=="BLOCKED" else "","completedAt":x["completedAt"] or timestamp() if status2=="COMPLETED" else ""});_task_valid(x,[p["id"] for p in PHASES])
    return mutate(root,revision,"TASK_UPDATED",{"taskId":task_id,"newState":status},f)
def delete_task(root,revision,task_id):
    def f(s):
        x=_task_by(s,task_id)
        if x["workflowStep"]=="SELECT_IMAGES" and any(z["id"]==x["shootId"] for z in s["shoots"]):raise ValueError("generated selection task cannot be deleted while its shoot exists")
        s["tasks"].remove(x)
    return mutate(root,revision,"TASK_DELETED",{"taskId":task_id},f)
def seed_relaunch_guidance(root,revision):
    def f(s):
        for task in s["tasks"]:
            if not task["notes"] and task["id"] in TASK_GUIDANCE: task["notes"]=TASK_GUIDANCE[task["id"]]
        titles={task["title"] for task in s["tasks"]}
        for phase,title,notes in RECOVERED_TASKS:
            if title not in titles:
                s["tasks"].append(_task(_next(s["tasks"],"task"),title,phase,notes=notes));titles.add(title)
    return mutate(root,revision,"RELAUNCH_GUIDANCE_SEEDED",{"recoveredTaskCount":len(RECOVERED_TASKS)},f)
def next_tasks(s,limit=3,today=None):
    _require(s);today=today or datetime.date.today().isoformat();xs=[(n,x) for n,x in enumerate(s["tasks"]) if x["status"] in {"NOT_STARTED","IN_PROGRESS"}]
    return [x for _,x in sorted(xs,key=lambda z:(0,z[1]["due"],z[0]) if z[1]["due"] and z[1]["due"]<today else (1,z[1]["due"],z[0]) if z[1]["due"] else (2,"",z[0]))[:limit]]
def task_progress(s):
    _require(s); result={"completed":sum(x["status"]=="COMPLETED" for x in s["tasks"]),"total":len(s["tasks"]),"phases":[]}
    for phase in PHASES:
        tasks=[x for x in s["tasks"] if x["phase"]==phase["id"]]
        result["phases"].append({"id":phase["id"],"completed":sum(x["status"]=="COMPLETED" for x in tasks),"total":len(tasks)})
    return result
def task_is_overdue(task,today=None):
    return bool(task["due"]) and task["due"]<(today or datetime.date.today().isoformat()) and task["status"]!="COMPLETED"
def new_shoot(i,title,purpose,style,subject="",planned_date="",delivery_deadline=""):
    return {"id":_text(i,"shoot id",True,80),"title":_text(title,"shoot title",True,200),"purpose":_text(purpose,"shoot purpose",True).upper(),"style":_text(style,"photography style",True).upper(),"subject":_text(subject,"subject"),"plannedDate":_date(planned_date,"planned shoot date"),"actualDate":"","location":"","objective":"","brief":"","consentStatus":"UNKNOWN","portfolioPermission":"UNKNOWN","promisedImages":0,"deliveryDeadline":_date(delivery_deadline,"delivery deadline"),"actualDeliveryDate":"","stage":"PLANNED","blockers":"","notes":"","references":[],"culling":{"total":0,"reject":0,"pick":0,"stars2":0,"stars3":0,"stars4":0,"stars5":0,"passes":{k:{"minutes":0,"completedAt":""} for k in ("technical","comparison","story")},"notes":"","proposedChange":""},"finishedImages":0,"deliveryStatus":"NOT_STARTED","testimonialStatus":"NOT_REQUESTED","portfolioSelections":0,"deliveryOverride":None}
def _shoot(s,i):
    x=next((x for x in s["shoots"] if x["id"]==i),None)
    if not x:raise ValueError("unknown shoot: "+i)
    return x
def add_shoot(root,revision,i,title,purpose,style,subject="",planned_date="",delivery_deadline=""):
    x=new_shoot(i,title,purpose,style,subject,planned_date,delivery_deadline);_shoot_valid(x)
    def f(s):
        if any(z["id"]==x["id"] for z in s["shoots"]):raise ValueError("shoot ID already exists")
        s["shoots"].append(x)
    return mutate(root,revision,"SHOOT_ADDED",{"shootId":i},f)
def create_shoot(root,revision,title,purpose,style,planned_date="",notes=""):
    def f(s):
        shoot=new_shoot(_next(s["shoots"],"shoot"),title,purpose,style,planned_date=planned_date)
        shoot["notes"]=_text(notes,"shoot notes");_shoot_valid(shoot);s["shoots"].append(shoot)
    return mutate(root,revision,"SHOOT_ADDED",{"title":title},f)
def delete_shoot(root,revision,i):
    before=read(root);x=next((x for x in before["shoots"] if x["id"]==i),None)
    if not x:raise EngineError("SHOOT_DELETED failed: unknown shoot")
    def f(s):
        target=_shoot(s,i)
        s["tasks"][:]=[task for task in s["tasks"] if task["shootId"]!=i]
        s["shoots"].remove(target)
    return mutate(root,revision,"SHOOT_DELETED",{"summary":"Deleted shoot: "+x["title"],"removedTaskCount":sum(task["shootId"]==i for task in before["tasks"])},f)
def update_shoot(root,revision,i,changes):
    allowed={"title","purpose","style","subject","plannedDate","actualDate","location","objective","brief","consentStatus","portfolioPermission","promisedImages","deliveryDeadline","actualDeliveryDate","blockers","notes","references","finishedImages","deliveryStatus","testimonialStatus","portfolioSelections"}
    if set(changes)-allowed:raise EngineError("update shoot failed: protected or unknown field")
    def f(s):
        x=_shoot(s,i)
        for k,v in changes.items():
            if k in {"promisedImages","finishedImages","portfolioSelections"}:v=_count(v,k)
            elif k=="references":v=[_relative_path(y) for y in v]
            elif k.endswith("Date"):v=_date(v,k)
            else:v=_text(v,k)
            x[k]=v
        _shoot_valid(x)
    return mutate(root,revision,"SHOOT_UPDATED",{"shootId":i,"fields":sorted(changes)},f)
def delivery_gaps(x):
    r=[]
    if SHOOT_STAGES.index(x["stage"])<SHOOT_STAGES.index("BACKED_UP"):r.append("shoot is not backed up")
    for k in ("technical","comparison","story"):
        if not x["culling"]["passes"][k]["completedAt"]:r.append(k+" culling pass is incomplete")
    if x["finishedImages"]<x["promisedImages"]:r.append("promised finished-image count is not satisfied")
    if x["portfolioPermission"]=="UNKNOWN":r.append("portfolio permission is not recorded")
    if not x["actualDeliveryDate"]:r.append("delivery date is not recorded")
    return r
def transition_shoot(root,revision,i,destination,reason=""):
    destination=_text(destination,"destination",True).upper()
    if destination not in SHOOT_STAGES:raise EngineError("invalid shoot stage")
    def f(s):
        x=_shoot(s,i);old=x["stage"];a,b=SHOOT_STAGES.index(old),SHOOT_STAGES.index(destination)
        if a==b:raise ValueError("shoot is already at "+destination)
        if b<a:_text(reason,"corrective transition reason",True)
        elif b!=a+1:raise ValueError("forward transitions must advance one stage at a time")
        if destination in {"DELIVERED","ARCHIVED"}:
            gaps=delivery_gaps(x)
            if gaps:
                if not reason:raise ValueError("delivery prerequisites are unmet: "+"; ".join(gaps))
                x["deliveryOverride"]={"reason":_text(reason,"override reason",True),"recordedAt":timestamp(),"gaps":gaps}
        x["stage"]=destination
        if destination=="DELIVERED":x["deliveryStatus"]="DELIVERED"
        if destination=="SHOT" and not any(z["shootId"]==i and z["workflowStep"]=="SELECT_IMAGES" for z in s["tasks"]):s["tasks"].append(_task("select-images-"+i,"Select images: "+x["title"],"operations",shoot_id=i,workflow_step="SELECT_IMAGES"))
    return mutate(root,revision,"SHOOT_STAGE_CHANGED",{"shootId":i,"newState":destination},f)
def record_culling(root,revision,i,counts,passes,notes="",proposed_change=""):
    def f(s):
        c=_shoot(s,i)["culling"]
        for k in ("total","reject","pick","stars2","stars3","stars4","stars5"):c[k]=_count(counts[k],k)
        for k in ("technical","comparison","story"):c["passes"][k]={"minutes":_count(passes[k]["minutes"],k+" minutes"),"completedAt":passes[k].get("completedAt","")}
        c["notes"]=_text(notes,"selection notes");c["proposedChange"]=_text(proposed_change,"selection proposed change");_shoot_valid(_shoot(s,i))
    return mutate(root,revision,"CULLING_RECORDED",{"shootId":i},f)
def update_portfolio_readiness(root,revision,state=None,rationale="",storage_location=None):
    def f(s):
        if state is not None:
            q=_text(state,"portfolio readiness",True).upper()
            if q not in PORTFOLIO_STATES:raise ValueError("invalid portfolio readiness")
            s["portfolio"]["readiness"]={"state":q,"rationale":_text(rationale,"portfolio rationale"),"updatedAt":timestamp()}
        if storage_location is not None:s["portfolio"]["storageLocation"]=_text(storage_location,"portfolio storage location",False,1000)
    return mutate(root,revision,"PORTFOLIO_READINESS_UPDATED",{"state":state} if state is not None else {"storageLocationUpdated":storage_location is not None},f)
def update_skill(root,revision,area_id,competency_id,proficiency,software="",notes="",last_practice_date=""):
    def f(s):
        a=next((x for x in s["skills"]["areas"] if x["id"]==area_id),None);x=next((x for x in (a or {}).get("competencies",[]) if x["id"]==competency_id),None)
        if not x:raise ValueError("unknown competency")
        x.update({"proficiency":_text(proficiency,"proficiency",True).upper(),"software":_text(software,"software"),"notes":_text(notes,"notes"),"lastPracticeDate":_date(last_practice_date,"last practice date")});_assessment(x)
    return mutate(root,revision,"SKILL_UPDATED",{"competencyId":competency_id},f)
def update_portrait_editing(root,revision,proficiency,software="",notes="",last_practice_date="",time_taken="",difficulties=""):
    def f(s):
        x=s["skills"]["portraitEditing"];x.update({"proficiency":_text(proficiency,"proficiency",True).upper(),"software":_text(software,"software"),"notes":_text(notes,"notes"),"lastPracticeDate":_date(last_practice_date,"last practice date"),"timeTaken":_text(time_taken,"time taken"),"difficulties":_text(difficulties,"difficulties")});_assessment(x,("timeTaken","difficulties"))
    return mutate(root,revision,"PORTRAIT_EDITING_UPDATED",{},f)
def add_prospect(root,revision,name,source="",status="NEW",follow_up_date="",notes="",outcome=""):
    def f(s):
        x={"id":_next(s["prospects"],"prospect"),"name":_text(name,"prospect name",True),"source":_text(source,"prospect source"),"status":_text(status,"prospect status",True).upper(),"followUpDate":_date(follow_up_date,"prospect follow-up date"),"notes":_text(notes,"prospect notes"),"outcome":_text(outcome,"prospect outcome")}
        if x["status"] not in PROSPECT_STATUSES:raise ValueError("invalid prospect status")
        s["prospects"].append(x)
    return mutate(root,revision,"PROSPECT_ADDED",{"name":name},f)
def update_prospect(root,revision,i,name,source="",status="NEW",follow_up_date="",notes="",outcome=""):
    def f(s):
        x=next((x for x in s["prospects"] if x["id"]==i),None)
        if not x:raise ValueError("unknown prospect")
        x.update({"name":_text(name,"prospect name",True),"source":_text(source,"prospect source"),"status":_text(status,"prospect status",True).upper(),"followUpDate":_date(follow_up_date,"prospect follow-up date"),"notes":_text(notes,"prospect notes"),"outcome":_text(outcome,"prospect outcome")})
        if x["status"] not in PROSPECT_STATUSES:raise ValueError("invalid prospect status")
    return mutate(root,revision,"PROSPECT_UPDATED",{"prospectId":i},f)
def delete_prospect(root,revision,i):
    before=read(root);x=next((x for x in before["prospects"] if x["id"]==i),None)
    if not x:raise EngineError("PROSPECT_DELETED failed: unknown prospect")
    def f(s):
        target=next((z for z in s["prospects"] if z["id"]==i),None)
        if not target:raise ValueError("unknown prospect")
        s["prospects"].remove(target)
    return mutate(root,revision,"PROSPECT_DELETED",{"prospectId":i,"summary":"Deleted prospect: "+x["name"]},f)
def due_prospects(s,today=None):
    _require(s);today=today or datetime.date.today().isoformat();return [x for _,x in sorted(((n,x) for n,x in enumerate(s["prospects"]) if x["status"]!="CLOSED" and x["followUpDate"] and x["followUpDate"]<=today),key=lambda z:(z[1]["followUpDate"],z[0]))]

def due_items(s,today=None,days_ahead=0):
    """Minimal read-only projection. Delivery completion uses explicit delivery status."""
    from zoneinfo import ZoneInfo
    _require(s)
    day=today or datetime.datetime.now(ZoneInfo("Asia/Singapore")).date()
    if not isinstance(days_ahead,int) or not 0<=days_ahead<=7:raise ValueError("days must be between 0 and 7")
    through=day+datetime.timedelta(days=days_ahead)
    items=[]
    def add(record,kind,title,due):
        try:due_date=datetime.date.fromisoformat(due)
        except (TypeError,ValueError):return
        if due_date<=through:items.append({"id":record["id"],"record_type":kind,"title":title,"due_date":due_date.isoformat()})
    for task in s["tasks"]:
        if task["status"]!="COMPLETED":add(task,"task",task["title"],task["due"])
    for prospect in s.get("prospects",[]):
        if prospect["status"]!="CLOSED":add(prospect,"prospect_follow_up",prospect["name"],prospect["followUpDate"])
    for shoot in s["shoots"]:
        if shoot["deliveryStatus"]!="DELIVERED":add(shoot,"shoot_delivery",shoot["title"],shoot["deliveryDeadline"])
    items.sort(key=lambda item:(item["due_date"],item["record_type"],item["id"]))
    return {"today":day.isoformat(),"items":items}
def delete_history_entry(root,revision,i):
    def f(s):
        x=next((x for x in s["history"] if x["id"]==i),None)
        if not x:raise ValueError("unknown history entry")
        s["history"].remove(x)
    return mutate(root,revision,"HISTORY_DELETED",{"historyId":i},f,False)
def clear_history(root,revision):return mutate(root,revision,"HISTORY_CLEARED",{},lambda s:s["history"].clear(),False)
def backup_json(s):_require(s);_v4(s);return json.dumps(s,indent=2,sort_keys=True)+"\n"
