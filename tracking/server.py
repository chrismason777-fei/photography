"""Local server-rendered interface for the portrait tracker."""
import argparse, datetime, html, os
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, quote, urlparse
import engine

DEFAULT_ROOT=Path(__file__).parent/"data"; DEFAULT_PORT=8769; MAX_BODY=100000
def esc(v): return html.escape(str(v if v is not None else ""),quote=True)
def label(v): return str(v).replace("_"," ").title()
def purpose_label(value): return label(value)
def style_label(value): return {"HEADSHOT":"Headshot","ENVIRONMENTAL_PORTRAIT":"Environmental Portrait","EDITORIAL_PORTRAIT":"Editorial Portrait","PERSONAL_BRANDING":"Personal Branding","OTHER":"Other"}.get(value,label(value))
def culling_label(value): return {"total":"Captured images","reject":"Rejected images","pick":"Selected images","stars2":"2-star images","stars3":"3-star images","stars4":"4-star images","stars5":"5-star images"}.get(value,label(value))
def revision(s): return "<input type=hidden name=revision value='%s'>"%s["revision"]
def option(value,current): return "<option value='%s'%s>%s</option>"%(esc(value)," selected" if value==current else "",esc(label(value)))
def page(title,body,message="",error=""):
    notice=("<p class=success>%s</p>"%esc(message) if message else "")+("<p class=error>%s</p>"%esc(error) if error else "")
    css=""":root{--ink:#1d2922;--muted:#647269;--line:#dce3dd;--panel:#f7f9f7;--accent:#226a43;--shadow:0 8px 24px #17251a12;--gold:#b88427}*{box-sizing:border-box}body{margin:0;background:#fbfcfb;color:var(--ink);font:15px/1.5 -apple-system,BlinkMacSystemFont,'Segoe UI',sans-serif}.wrap{max-width:1120px;margin:auto;padding:0 24px}header{background:#fff;border-bottom:1px solid var(--line)}header .wrap{display:flex;gap:24px;align-items:center;min-height:62px}header strong{margin-right:auto;font-size:17px}nav{display:flex;gap:15px;flex-wrap:wrap;font-size:13px}a{color:var(--accent)}header a{font-weight:650;text-decoration:none}main{padding:28px 24px 60px}h1{margin:0 0 8px;font-size:30px}h2{font-size:18px;margin:0 0 9px}.sub,.muted,.help{color:var(--muted)}.grid{display:grid;grid-template-columns:repeat(12,1fr);gap:16px}.panel{grid-column:span 6;background:#fff;border:1px solid var(--line);border-radius:10px;padding:18px;box-shadow:var(--shadow)}.wide{grid-column:1/-1}.success,.error{padding:12px;border-radius:7px}.success{background:#f2f8f3;color:var(--accent)}.error{background:#f8f2ef;color:#6d2b27}.task{display:flex;gap:10px;align-items:center;padding:9px 0;border-top:1px solid var(--line)}.task:first-child{border-top:0}.task input{width:auto}.task-title{flex:1}.done .task-title{text-decoration:line-through;color:var(--muted)}.blocked{border-left:4px solid var(--gold);padding-left:8px}.badge{font-size:12px;border-radius:999px;background:var(--panel);padding:2px 8px;color:var(--muted)}.bar{height:7px;background:#e4ebe5;border-radius:9px;overflow:hidden}.bar i{display:block;height:100%;background:var(--accent)}.phase{margin:0 0 16px}.phase summary{display:flex;gap:12px;justify-content:space-between;align-items:baseline}.phase .phase-content{padding-top:8px}.phase p{margin:2px 0 8px;color:var(--muted)}details{margin-top:10px}summary{cursor:pointer;color:var(--accent);font-weight:650}label{display:block;font-size:12px;font-weight:650;color:var(--muted)}input,select,textarea{width:100%;padding:8px;border:1px solid #b9c6bb;border-radius:7px;font:inherit}input[type=checkbox]{width:auto;accent-color:var(--accent)}textarea{min-height:78px}button{border:1px solid var(--accent);border-radius:7px;background:var(--accent);color:#fff;padding:8px 13px;font-weight:650}.secondary{background:#fff;color:var(--ink);border-color:var(--line)}.form-grid{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:10px 14px}.full{grid-column:1/-1}.facts{display:grid;grid-template-columns:minmax(130px,1fr) 2fr;gap:5px 14px}.facts dd{margin:0}.facts dt{color:var(--muted)}.shoot{padding:12px 0;border-top:1px solid var(--line);display:flex;gap:12px;align-items:center}.shoot:first-child{border-top:0}.shoot a{font-weight:650;flex:1}.phase-progress>div{margin:0 0 13px}.lifecycle{display:flex;overflow-x:auto;padding:5px 0 12px}.life{min-width:116px;text-align:center;font-size:11px;color:var(--muted);position:relative;padding-top:18px}.life:before{content:'';position:absolute;top:5px;left:0;right:0;height:3px;background:#dce3dd}.life:first-child:before{left:50%}.life:last-child:before{right:50%}.life:after{content:'';position:absolute;top:0;left:calc(50% - 6px);width:12px;height:12px;border-radius:50%;background:#dce3dd}.life.complete:before,.life.complete:after{background:#226a43}.life.current{color:#226a43;font-weight:700}.life.current:after{background:#226a43;box-shadow:0 0 0 3px #cfe3d5}@media(max-width:780px){.panel{grid-column:1/-1}.wrap,main{padding-left:15px;padding-right:15px}header .wrap{padding-top:14px;padding-bottom:14px;align-items:flex-start;flex-direction:column;gap:9px}.form-grid{grid-template-columns:1fr}.facts{grid-template-columns:1fr}.shoot{align-items:flex-start;flex-direction:column}}"""
    nav="".join("<a href='%s'>%s</a>"%x for x in (("/","Dashboard"),("/plan","Plan"),("/shoots","Shoots")))
    return "<!doctype html><html><head><meta charset=utf-8><meta name=viewport content='width=device-width,initial-scale=1'><title>%s — Portrait Photography</title><style>%s</style></head><body><header><div class=wrap><strong>Portrait Photography Relaunch</strong><nav>%s</nav></div></header><main class=wrap><h1>%s</h1>%s%s</main></body></html>"%(esc(title),css,nav,esc(title),notice,body)
def task_row(s,t,back="/plan"):
    due=("<span class=muted>Due %s</span>"%esc(t["due"]) if t["due"] else "")
    block=("<span class=badge>Blocked</span>" if t["status"]=="BLOCKED" else "")
    return "<form class='task %s' method=post action=/task/toggle>%s<input type=hidden name=id value='%s'><input type=hidden name=back value='%s'><input type=checkbox name=done value=1 %s onchange='this.form.submit()'><span class=task-title>%s</span>%s%s<a class=secondary href='/task/edit?id=%s'>Edit</a></form>"%("done" if t["status"]=="DONE" else "blocked" if t["status"]=="BLOCKED" else "",revision(s),esc(t["id"]),esc(back),"checked" if t["status"]=="DONE" else "",esc(t["title"]),due,block,quote(t["id"]))
def plan(s):
    parts=[]
    for phase in s["programme"]["phases"]:
        tasks=[x for x in s["tasks"] if x["phase"]==phase["id"]];done=sum(x["status"]=="DONE" for x in tasks);pct=0 if not tasks else round(done*100/len(tasks))
        add="<details><summary>Add task</summary><form method=post action=/task/add class=form-grid>%s<input type=hidden name=phase value='%s'><label class=full>Task title<input name=title required></label><label>Due date<input type=date name=due></label><label>Notes<input name=notes></label><div><button>Add task</button></div></form></details>"%(revision(s),esc(phase["id"]))
        parts.append("<section id='phase-%s' class='panel wide phase'><div class=bar><i style='width:%s%%'></i></div><details><summary><h2>%s</h2><span class=badge>%s/%s complete</span></summary><div class=phase-content><p>%s</p><div>%s</div>%s</div></details></section>"%(esc(phase["id"]),pct,esc(phase["name"]),done,len(tasks),esc(phase["description"]),"".join(task_row(s,x) for x in tasks) or "<p class=muted>No tasks yet.</p>",add))
    return "<p class=sub>Use the checklist for the practical work that prepares the business.</p><div class=grid>%s</div>"%"".join(parts)
def dashboard(s):
    actions="".join(task_row(s,x,"/") for x in engine.next_tasks(s)) or "<p class=muted>No outstanding actionable tasks.</p>"
    today=datetime.date.today().isoformat(); overdue=[x for x in s["tasks"] if x["status"]=="TODO" and x["due"] and x["due"]<today]; blocked=[x for x in s["tasks"] if x["status"]=="BLOCKED"]; prospects=engine.due_prospects(s,today)
    attention=[]
    attention += ["<li><a href='/task/edit?id=%s'>%s</a> — blocked: %s</li>"%(quote(x["id"]),esc(x["title"]),esc(x["blocker"])) for x in blocked]
    attention += ["<li><a href='/plan#%s'>%s</a> — overdue %s</li>"%(quote(x["id"]),esc(x["title"]),esc(x["due"])) for x in overdue]
    attention += ["<li>%s — follow-up due %s</li>"%(esc(x["name"]),esc(x["followUpDate"])) for x in prospects]
    progress=engine.task_progress(s);pct=0 if not progress["total"] else round(progress["completed"]*100/progress["total"])
    dated=sorted(x["due"] for x in s["tasks"] if x["status"]=="TODO" and x["due"] and x["due"]>=today)
    phases="".join("<div><a href='/plan#phase-%s'>%s</a><span class=muted> %s/%s</span><div class=bar><i style='width:%s%%'></i></div></div>"%(esc(p["id"]),esc(next(x["name"] for x in s["programme"]["phases"] if x["id"]==p["id"])),p["completed"],p["total"],0 if not p["total"] else round(100*p["completed"]/p["total"])) for p in progress["phases"])
    return "<p class=sub>What needs attention and how the relaunch is progressing.</p><div class=grid><section class='panel wide'><h2>Next three actions</h2>%s</section>%s<section class=panel><h2>Relaunch progress</h2><p><strong>%s/%s tasks complete · %s%%</strong></p><p class=muted>%s remaining · %s blocked%s</p><div class=bar><i style='width:%s%%'></i></div></section><section class='panel phase-progress'><h2>Progress by phase</h2>%s</section></div>"%(actions,"<section class='panel wide'><h2>Attention required</h2><ul>%s</ul></section>"%"".join(attention) if attention else "",progress["completed"],progress["total"],pct,progress["total"]-progress["completed"],len(blocked),(" · next due "+dated[0]) if dated else "",pct,phases)
def shoots(s):
    rows="".join("<div class=shoot><a href='/shoot?id=%s'>%s</a><span>%s</span><span>%s · %s</span><span class=badge>%s</span></div>"%(quote(x["id"]),esc(x["title"]),esc(x["plannedDate"] or "No date"),esc(purpose_label(x["purpose"])),esc(style_label(x["style"])),esc(label(x["stage"]))) for x in s["shoots"]) or "<p class=muted>No shoots recorded yet.</p>"
    add="<details><summary>New shoot</summary><form method=post action=/shoot/add class=form-grid>%s<label class=full>Title or reference<input name=title required></label><label>Shoot Purpose<select name=purpose>%s</select></label><label>Photography Style<select name=style>%s</select></label><label>Planned date<input type=date name=plannedDate></label><label class=full>Notes<textarea name=notes></textarea></label><div><button>Add shoot</button></div></form></details>"%(revision(s),"".join(option(x,"") for x in ("CLIENT","PERSONAL","PRACTICE")),"".join("<option value='%s'>%s</option>"%(x,style_label(x)) for x in ("HEADSHOT","ENVIRONMENTAL_PORTRAIT","EDITORIAL_PORTRAIT","PERSONAL_BRANDING","OTHER")))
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
    current=engine.SHOOT_STAGES.index(x["stage"]);life="".join("<div class='life %s'>%s</div>"%("complete" if n<current else "current" if n==current else "future",esc(label(stage))) for n,stage in enumerate(engine.SHOOT_STAGES))
    return "<p><a href=/shoots>← Back to Shoots</a></p><p class=sub>%s · %s · %s</p><div class=lifecycle>%s</div><div class=grid><section class=panel><h2>Session information</h2><dl class=facts><dt>Purpose</dt><dd>%s</dd><dt>Photography style</dt><dd>%s</dd><dt>Stage</dt><dd>%s</dd></dl>%s</section><section class=panel><h2>Workflow</h2>%s%s</section><section class='panel wide'><h2>Image selection</h2>%s</section><section class='panel wide'><h2>Editing and delivery</h2>%s</section><section class='panel wide'><h2>Linked tasks</h2>%s</section></div>"%(esc(purpose_label(x["purpose"])),esc(style_label(x["style"])),esc(label(x["stage"])),life,esc(purpose_label(x["purpose"])),esc(style_label(x["style"])),esc(label(x["stage"])),session,transition,override,culling,delivery,"".join(task_row(s,t,"/shoot?id="+quote(shoot_id)) for t in linked) or "<p class=muted>No linked tasks yet.</p>")
def task_edit(s,task_id):
    t=next((x for x in s["tasks"] if x["id"]==task_id),None)
    if not t:raise ValueError("unknown task")
    delete="<p><a class=secondary href='/task/delete?id=%s'>Delete task</a></p>"%quote(task_id) if not (t["workflowStep"]=="SELECT_IMAGES" and t["shootId"]) else "<p class=muted>This generated selection task is protected while its shoot exists.</p>"
    return "<p><a href=/plan>← Back to Plan</a></p><section class='panel wide'><h2>%s</h2><form method=post action=/task/save class=form-grid>%s<input type=hidden name=id value='%s'><label>Due date<input type=date name=due value='%s'></label><label>Status<select name=status>%s</select></label><label class=full>Notes<textarea name=notes>%s</textarea></label><label class=full>Blocker reason<textarea name=blocker>%s</textarea></label><div><button>Save task</button></div></form>%s</section>"%(esc(t["title"]),revision(s),esc(t["id"]),esc(t["due"]),"".join(option(v,t["status"]) for v in ("TODO","DONE","BLOCKED")),esc(t["notes"]),esc(t["blocker"]),delete)
def task_delete(s,task_id):
    t=next((x for x in s["tasks"] if x["id"]==task_id),None)
    if not t:raise ValueError("unknown task")
    return "<section class=panel><h2>Delete task?</h2><p>%s</p><form method=post action=/task/delete>%s<input type=hidden name=id value='%s'><button>Delete permanently</button> <a class=secondary href='/task/edit?id=%s'>Cancel</a></form></section>"%(esc(t["title"]),revision(s),esc(task_id),quote(task_id))
class App(BaseHTTPRequestHandler):
    def _allowed(self):
        allowed={"127.0.0.1:%s"%self.server.server_port,"localhost:%s"%self.server.server_port}
        if self.headers.get("Host") not in allowed:self.send_error(400,"Unexpected Host");return False
        if self.headers.get("Origin") and self.headers["Origin"] not in {"http://"+x for x in allowed}:self.send_error(403,"Unexpected Origin");return False
        return True
    def _send(self,status,value,content_type="text/html; charset=utf-8"):
        raw=value.encode();self.send_response(status);self.send_header("Content-Type",content_type);self.send_header("Content-Length",str(len(raw)));self.send_header("Cache-Control","no-store");self.send_header("X-Content-Type-Options","nosniff");self.send_header("Content-Security-Policy","default-src 'none'; style-src 'unsafe-inline'; script-src 'unsafe-inline'; form-action 'self'; base-uri 'none'; frame-ancestors 'none'");self.end_headers();self.wfile.write(raw)
    def _form(self):
        try:length=int(self.headers.get("Content-Length","-1"))
        except ValueError:raise ValueError("invalid request")
        if length<0 or length>MAX_BODY or self.headers.get("Content-Type","").split(";",1)[0]!="application/x-www-form-urlencoded":raise ValueError("invalid request")
        try:return {k:v[-1] for k,v in parse_qs(self.rfile.read(length).decode(),keep_blank_values=True,strict_parsing=True,max_num_fields=100).items()}
        except (UnicodeDecodeError,ValueError) as e:raise ValueError("malformed request: "+str(e))
    def _redirect(self,target,key,value):self.send_response(303);self.send_header("Location",target+("&" if "?" in target else "?")+key+"="+quote(str(value)));self.send_header("Content-Length","0");self.end_headers()
    def do_GET(self):
        if not self._allowed():return
        p=urlparse(self.path);q=parse_qs(p.query)
        try:
            s=engine.read(self.server.data_root);views={"/":("Dashboard",lambda:dashboard(s)),"/plan":("Plan",lambda:plan(s)),"/shoots":("Shoots",lambda:shoots(s)),"/shoot":("Shoot",lambda:shoot_detail(s,q.get("id",[""])[0])),"/task/edit":("Edit task",lambda:task_edit(s,q.get("id",[""])[0])),"/task/delete":("Confirm task deletion",lambda:task_delete(s,q.get("id",[""])[0]))}
            if p.path not in views:self.send_error(404);return
            title,render=views[p.path]
            if p.path=="/shoot": title=next((x["title"] for x in s["shoots"] if x["id"]==q.get("id",[""])[0]),"Shoot")
            self._send(200,page(title,render(),q.get("message",[""])[0],q.get("error",[""])[0]))
        except (engine.EngineError,ValueError) as e:self._send(400,page("Error","<p>The tracker was not changed.</p>",error=str(e)))
    def do_POST(self):
        if not self._allowed():return
        path=urlparse(self.path).path;target={"/task/add":"/plan","/task/toggle":"/plan","/task/save":"/plan","/task/delete":"/plan","/shoot/add":"/shoots","/shoot/update":"/shoot","/shoot/stage":"/shoot","/shoot/culling":"/shoot","/shoot/delivery":"/shoot"}.get(path,"/")
        try:
            if path not in {"/task/add","/task/toggle","/task/save","/task/delete","/shoot/add","/shoot/update","/shoot/stage","/shoot/culling","/shoot/delivery"}:raise ValueError("unknown mutation route")
            f=self._form();rev=int(f["revision"])
            if path=="/task/add":engine.add_task(self.server.data_root,rev,f["title"],f["phase"],f.get("due",""),f.get("notes",""))
            elif path=="/task/toggle":engine.update_task(self.server.data_root,rev,f["id"],"DONE" if f.get("done")=="1" else "TODO");target=f.get("back","/plan")
            elif path=="/task/save":engine.update_task(self.server.data_root,rev,f["id"],f["status"],f.get("due",""),f.get("notes",""),f.get("blocker",""))
            elif path=="/task/delete":engine.delete_task(self.server.data_root,rev,f["id"])
            elif path=="/shoot/add":engine.create_shoot(self.server.data_root,rev,f["title"],f["purpose"],f["style"],f.get("plannedDate",""),f.get("notes",""))
            elif path=="/shoot/update":engine.update_shoot(self.server.data_root,rev,f["id"],{"title":f["title"],"purpose":f["purpose"],"style":f["style"],"plannedDate":f.get("plannedDate",""),"notes":f.get("notes","")});target+="?id="+quote(f["id"])
            elif path=="/shoot/stage":engine.transition_shoot(self.server.data_root,rev,f["id"],f["stage"],f.get("reason",""));target+="?id="+quote(f["id"])
            elif path=="/shoot/culling":
                counts={k:int(f[k]) for k in ("total","reject","pick","stars2","stars3","stars4","stars5")};passes={k:{"minutes":int(f[k+"Minutes"]),"completedAt":engine.timestamp() if f.get(k+"Done")=="1" else ""} for k in ("technical","comparison","story")};engine.record_culling(self.server.data_root,rev,f["id"],counts,passes,f.get("notes",""));target+="?id="+quote(f["id"])
            else:
                changes={k:int(f[k]) for k in ("finishedImages","portfolioSelections","promisedImages")};changes.update({"actualDeliveryDate":f.get("actualDeliveryDate",""),"portfolioPermission":f["portfolioPermission"],"deliveryStatus":f["deliveryStatus"]});engine.update_shoot(self.server.data_root,rev,f["id"],changes);target+="?id="+quote(f["id"])
            self._redirect(target,"message","Saved")
        except (KeyError,ValueError,engine.EngineError) as e:self._redirect(target,"error",str(e))
    def log_message(self,fmt,*args):super().log_message(fmt,*args)
def make_server(data_root,port=DEFAULT_PORT):
    s=ThreadingHTTPServer(("127.0.0.1",port),App);s.data_root=str(Path(data_root).expanduser().resolve());return s
def main():
    p=argparse.ArgumentParser();p.add_argument("--root",default=os.environ.get("PORTRAIT_TRACKER_ROOT",str(DEFAULT_ROOT)));p.add_argument("--port",type=int,default=DEFAULT_PORT);a=p.parse_args();engine.read(a.root);make_server(a.root,a.port).serve_forever()
if __name__=="__main__":main()
