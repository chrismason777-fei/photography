import copy
import html
import http.client
import json
import re
import shutil
import subprocess
import tempfile
import threading
import time
import unittest
from pathlib import Path
from unittest import mock
from urllib.parse import urlencode
from urllib.request import Request, urlopen

import engine
import server

REPOSITORY = Path(__file__).parents[1]

class EngineFoundationTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory(); self.root = Path(self.temp.name) / "tracker"
        shutil.copytree(REPOSITORY / "fixtures" / "new-tracker", self.root)
        engine.migrate_to_v4(self.root)
    def tearDown(self): self.temp.cleanup()
    def state(self): return engine.read(self.root)
    def test_migration_preserves_v2_and_is_idempotent(self):
        root = Path(self.temp.name) / "v2"; shutil.copytree(REPOSITORY / "fixtures" / "new-tracker", root)
        before = engine.read(root); after = engine.migrate_v2_to_v3(root)
        self.assertEqual(3, after["schemaVersion"]); self.assertEqual(before["revision"], after["revision"])
        self.assertEqual(before["tasks"][:], after["tasks"][:len(before["tasks"])])
        self.assertEqual([x["recordedAt"] for x in before["history"]], [x["recordedAt"] for x in after["history"]])
        self.assertEqual(after, engine.migrate_v2_to_v3(root))
    def test_current_canonical_copy_migrates(self):
        root = Path(self.temp.name) / "canonical"; shutil.copytree(REPOSITORY / "data", root)
        before = json.loads((root / "tracker.json").read_text()); after = engine.migrate_to_v4(root)
        self.assertEqual(4, after["schemaVersion"])
        self.assertEqual(len(before["tasks"]),len(after["tasks"]));self.assertEqual([x["id"] for x in before["tasks"]],[x["id"] for x in after["tasks"]])
        self.assertEqual(after,engine.migrate_to_v4(root))
    def test_v4_migration_maps_statuses_and_preserves_metadata(self):
        root=Path(self.temp.name)/"v3";shutil.copytree(REPOSITORY/"fixtures"/"new-tracker",root);s=engine.migrate_v2_to_v3(root)
        s["tasks"][0].update({"status":"DONE","completedAt":"2026-10-11T00:00:00Z","due":"2026-10-10","notes":"kept"});s["tasks"][1].update({"status":"BLOCKED","blocker":"waiting","due":"2026-10-09"});engine._atomic_write(root/"tracker.json",s)
        after=engine.migrate_v3_to_v4(root)
        self.assertEqual(4,after["schemaVersion"]);self.assertEqual(("COMPLETED","2026-10-11T00:00:00Z","2026-10-10","kept"),tuple(after["tasks"][0][k] for k in ("status","completedAt","due","notes")))
        self.assertEqual(("BLOCKED","waiting","2026-10-09"),tuple(after["tasks"][1][k] for k in ("status","blocker","due")));self.assertTrue(all(x["status"]=="NOT_STARTED" for x in after["tasks"][2:]));self.assertEqual(after,engine.migrate_v3_to_v4(root))
    def test_atomic_failure_conflict_and_initialise_guard(self):
        raw = (self.root / "tracker.json").read_bytes()
        with mock.patch("engine._atomic_write", side_effect=OSError("disk")):
            with self.assertRaises(engine.EngineError): engine.add_task(self.root, 1, "X", "operations")
        self.assertEqual(raw, (self.root / "tracker.json").read_bytes())
        state = engine.add_task(self.root, 1, "X", "operations")
        with self.assertRaises(engine.StaleRevision): engine.add_task(self.root, 1, "Y", "operations")
        with self.assertRaises(engine.EngineError): engine.initialise(self.root)
    def test_task_lifecycle_generated_ids_and_deletion(self):
        state = engine.add_task(self.root, 1, "Book studio", "operations")
        task = state["tasks"][-1]; self.assertEqual("task-001", task["id"])
        state = engine.update_task(self.root, state["revision"], task["id"], "BLOCKED", "2026-10-12", "call first", "quote")
        state = engine.update_task(self.root, state["revision"], task["id"], "IN_PROGRESS", "2026-10-12", "call first")
        self.assertEqual("", next(x for x in state["tasks"] if x["id"] == task["id"])["blocker"])
        self.assertEqual("NOT_STARTED",task["status"])
        state = engine.update_task(self.root, state["revision"], task["id"], "COMPLETED")
        completed_at=next(x for x in state["tasks"] if x["id"]==task["id"])["completedAt"];self.assertTrue(completed_at)
        state=engine.update_task(self.root,state["revision"],task["id"],"COMPLETED","","updated note")
        self.assertEqual(completed_at,next(x for x in state["tasks"] if x["id"]==task["id"])["completedAt"])
        state = engine.update_task(self.root, state["revision"], task["id"], "NOT_STARTED")
        self.assertEqual(("NOT_STARTED", ""), tuple(self.state()["tasks"][-1][k] for k in ("status", "completedAt")))
        with self.assertRaises(engine.EngineError):engine.update_task(self.root,state["revision"],task["id"],"BLOCKED")
        engine.delete_task(self.root, state["revision"], task["id"]); self.assertNotIn(task["id"], [x["id"] for x in self.state()["tasks"]])
    def test_task_rename_validates_and_preserves_identity_and_metadata(self):
        s=engine.update_task(self.root,1,"backup-catalogue","BLOCKED","2026-10-12","kept notes","waiting")
        before=copy.deepcopy(next(x for x in s["tasks"] if x["id"]=="backup-catalogue"))
        s=engine.update_task(self.root,s["revision"],before["id"],before["status"],before["due"],before["notes"],before["blocker"],"  Renamed task  ")
        after=next(x for x in s["tasks"] if x["id"]==before["id"])
        self.assertEqual("Renamed task",after["title"]);self.assertEqual(before["id"],after["id"])
        self.assertEqual({k:v for k,v in before.items() if k!="title"},{k:v for k,v in after.items() if k!="title"})
        self.assertEqual(after,next(x for x in engine.read(self.root)["tasks"] if x["id"]==before["id"]))
        unchanged=engine.read(self.root)
        for title in ("","   "):
            with self.assertRaises(engine.EngineError):engine.update_task(self.root,unchanged["revision"],before["id"],before["status"],before["due"],before["notes"],before["blocker"],title)
            self.assertEqual(unchanged,engine.read(self.root))
    def test_statuses_progress_and_overdue(self):
        s=self.state();task=s["tasks"][0]
        for status in ("IN_PROGRESS","COMPLETED","NOT_STARTED","BLOCKED"):
            s=engine.update_task(self.root,s["revision"],task["id"],status,blocker="waiting" if status=="BLOCKED" else "")
            self.assertEqual(status,next(x for x in s["tasks"] if x["id"]==task["id"])["status"])
        s=engine.update_task(self.root,s["revision"],task["id"],"IN_PROGRESS","2026-10-10")
        self.assertTrue(engine.task_is_overdue(next(x for x in s["tasks"] if x["id"]==task["id"]),"2026-10-11"));self.assertEqual(0,engine.task_progress(s)["completed"])
        s=engine.update_task(self.root,s["revision"],task["id"],"COMPLETED","2026-10-10")
        self.assertFalse(engine.task_is_overdue(next(x for x in s["tasks"] if x["id"]==task["id"]),"2026-10-11"));self.assertEqual(1,engine.task_progress(s)["completed"])
    def test_shoot_rules_selection_and_task_safeguard(self):
        s = engine.add_shoot(self.root, 1, "s1", "Session", "CLIENT", "HEADSHOT")
        with self.assertRaises(engine.EngineError): engine.transition_shoot(self.root, s["revision"], "s1", "BACKED_UP")
        s = engine.transition_shoot(self.root, s["revision"], "s1", "SHOT")
        with self.assertRaises(engine.EngineError): engine.transition_shoot(self.root, s["revision"], "s1", "PLANNED")
        s = engine.transition_shoot(self.root, s["revision"], "s1", "PLANNED", "rescheduled")
        s = engine.transition_shoot(self.root, s["revision"], "s1", "SHOT")
        linked = [x for x in s["tasks"] if x["shootId"] == "s1"]; self.assertEqual(1, len(linked))
        with self.assertRaises(engine.EngineError): engine.delete_task(self.root, s["revision"], linked[0]["id"])
    def test_delete_shoot_cascades_linked_tasks_and_preserves_records(self):
        s=engine.add_shoot(self.root,1,"delete-me","Delete me","CLIENT","HEADSHOT")
        s=engine.add_shoot(self.root,s["revision"],"keep-me","Keep me","PRACTICE","OTHER")
        s=engine.transition_shoot(self.root,s["revision"],"delete-me","SHOT")
        s=engine.update_portfolio_readiness(self.root,s["revision"],"READY","manual assessment")
        s=engine.update_skill(self.root,s["revision"],"image_assessment","image_assessment-1","PRACTISING","Darktable")
        s=engine.add_prospect(self.root,s["revision"],"Ada","Referral","BOOKED")
        raw=self.state();raw["tasks"].append(engine._task("linked-other","Other linked task","operations",shoot_id="delete-me",workflow_step="OTHER"));engine._atomic_write(self.root/"tracker.json",raw)
        before=self.state();history=copy.deepcopy(before["history"]);portfolio=copy.deepcopy(before["portfolio"]);skills=copy.deepcopy(before["skills"]);prospects=copy.deepcopy(before["prospects"])
        after=engine.delete_shoot(self.root,before["revision"],"delete-me")
        self.assertEqual(before["revision"]+1,after["revision"]);self.assertEqual(["keep-me"],[x["id"] for x in after["shoots"]])
        self.assertFalse(any(x["shootId"]=="delete-me" for x in after["tasks"]));self.assertIn("linked-other",[x["id"] for x in before["tasks"]]);self.assertEqual(portfolio,after["portfolio"]);self.assertEqual(skills,after["skills"]);self.assertEqual(prospects,after["prospects"]);self.assertEqual(history,after["history"][:-1])
        event=after["history"][-1];self.assertEqual("SHOOT_DELETED",event["eventType"]);self.assertEqual("Deleted shoot: Delete me",event["summary"]);self.assertEqual(2,event["removedTaskCount"]);self.assertNotIn("shootId",event);self.assertEqual("Deleted shoot: Delete me",server.history_description(event));self.assertEqual(after,engine.validate(after))
    def test_delete_shoot_rejections_do_not_mutate(self):
        s=engine.add_shoot(self.root,1,"s1","Session","CLIENT","HEADSHOT");before=self.state()
        with self.assertRaises(engine.EngineError):engine.delete_shoot(self.root,s["revision"],"missing")
        self.assertEqual(before,self.state())
        with self.assertRaises(engine.StaleRevision):engine.delete_shoot(self.root,1,"s1")
        self.assertEqual(before,self.state())
    def test_culling_delivery_and_override(self):
        s = engine.add_shoot(self.root, 1, "s1", "Session", "CLIENT", "HEADSHOT")
        bad = {"total": 10,"reject": 9,"pick": 2,"stars2": 1,"stars3": 1,"stars4": 1,"stars5": 1}; passes = {k:{"minutes":1,"completedAt":""} for k in ("technical","comparison","story")}
        with self.assertRaises(engine.EngineError): engine.record_culling(self.root, s["revision"], "s1", bad, passes)
        raw = self.state(); raw["shoots"][0]["stage"] = "READY_TO_DELIVER"; engine._atomic_write(self.root / "tracker.json", raw)
        with self.assertRaises(engine.EngineError): engine.transition_shoot(self.root, s["revision"], "s1", "DELIVERED")
        s = engine.transition_shoot(self.root, s["revision"], "s1", "DELIVERED", "confirmed externally")
        self.assertTrue(s["shoots"][0]["deliveryOverride"])
    def test_manual_records_and_backup(self):
        s = engine.update_portfolio_readiness(self.root, 1, "READY", "quality reviewed"); saved = copy.deepcopy(s["portfolio"])
        s = engine.add_task(self.root, s["revision"], "Unrelated", "operations"); self.assertEqual(saved, s["portfolio"])
        s = engine.update_skill(self.root, s["revision"], "image_assessment", "image_assessment-1", "PRACTISING", "Darktable", "practice", "2026-10-11")
        s = engine.update_portrait_editing(self.root, s["revision"], "PRACTISING", "GIMP", "full edit", "2026-10-11", "90 minutes", "masking")
        s = engine.add_prospect(self.root, s["revision"], "A", "Referral", "BOOKED", "2026-10-10")
        self.assertEqual("prospect-001", s["prospects"][0]["id"]); self.assertEqual(["A"], [x["name"] for x in engine.due_prospects(s, "2026-10-11")])
        before = copy.deepcopy(s); payload = engine.backup_json(s); self.assertEqual(before, s); self.assertEqual(s, json.loads(payload))
    def test_checkpoint3_manual_records_validation_and_prospect_deletion(self):
        s=self.state(); s=engine.update_portfolio_readiness(self.root,s["revision"],"NOT_READY","Needs more consistent colour")
        self.assertEqual(("NOT_READY","Needs more consistent colour"),(s["portfolio"]["readiness"]["state"],s["portfolio"]["readiness"]["rationale"]))
        with self.assertRaises(engine.EngineError):engine.update_portfolio_readiness(self.root,s["revision"],"AUTO_READY")
        s=engine.update_skill(self.root,s["revision"],"image_assessment","image_assessment-1","PROFICIENT","Darktable","consistent selections","2026-10-11")
        x=s["skills"]["areas"][0]["competencies"][0];self.assertEqual(("PROFICIENT","Darktable","2026-10-11"),(x["proficiency"],x["software"],x["lastPracticeDate"]))
        with self.assertRaises(engine.EngineError):engine.update_skill(self.root,s["revision"],"image_assessment","image_assessment-1","INVALID")
        with self.assertRaises(engine.EngineError):engine.update_skill(self.root,s["revision"],"image_assessment","image_assessment-1","PRACTISING","","","bad-date")
        s=engine.update_portrait_editing(self.root,s["revision"],"PRACTISING","GIMP","full workflow","2026-10-11","90 minutes","masking")
        self.assertEqual(("90 minutes","masking"),(s["skills"]["portraitEditing"]["timeTaken"],s["skills"]["portraitEditing"]["difficulties"]))
        s=engine.add_prospect(self.root,s["revision"],"Ada","Referral","BOOKED","2026-10-10","Call","Booked")
        with self.assertRaises(engine.StaleRevision):engine.delete_prospect(self.root,1,"prospect-001")
        s=engine.delete_prospect(self.root,s["revision"],"prospect-001")
        self.assertEqual([],s["prospects"]);self.assertEqual("Deleted prospect: Ada",s["history"][-1]["summary"])
        with self.assertRaises(engine.EngineError):engine.delete_prospect(self.root,s["revision"],"prospect-001")
    def test_portfolio_storage_location_is_optional_and_manual(self):
        s=self.state();self.assertEqual("",s["portfolio"]["storageLocation"])
        s=engine.update_portfolio_readiness(self.root,s["revision"],"READY","manual judgement")
        readiness=copy.deepcopy(s["portfolio"]["readiness"]);counts=[x["portfolioSelections"] for x in s["shoots"]]
        s=engine.update_portfolio_readiness(self.root,s["revision"],storage_location="External Drive / Photography / Portfolio")
        s=engine.update_portfolio_readiness(self.root,s["revision"],storage_location="/Users/dev/Pictures/Portrait Portfolio")
        self.assertEqual("/Users/dev/Pictures/Portrait Portfolio",engine.read(self.root)["portfolio"]["storageLocation"]);self.assertEqual(readiness,s["portfolio"]["readiness"]);self.assertEqual(counts,[x["portfolioSelections"] for x in s["shoots"]])
        with self.assertRaises(engine.EngineError):engine.update_portfolio_readiness(self.root,s["revision"],storage_location="x"*1001)
        legacy=self.state();del legacy["portfolio"]["storageLocation"];engine._atomic_write(self.root/"tracker.json",legacy)
        self.assertEqual("",engine.read(self.root)["portfolio"].get("storageLocation",""))
        with self.assertRaises(engine.StaleRevision):engine.update_portfolio_readiness(self.root,1,storage_location="Elsewhere")
    def test_relaunch_guidance_is_idempotent_and_preserves_user_notes(self):
        s=self.state(); task=next(x for x in s["tasks"] if x["id"]=="offer"); task["notes"]="personal wording"; engine._atomic_write(self.root / "tracker.json", s)
        s=engine.seed_relaunch_guidance(self.root,s["revision"]); self.assertEqual(25,len(s["tasks"])); self.assertEqual("personal wording",next(x for x in s["tasks"] if x["id"]=="offer")["notes"])
        s=engine.seed_relaunch_guidance(self.root,s["revision"]); self.assertEqual(25,len(s["tasks"])); self.assertEqual(1,sum(x["title"]=="Run a first-client dry run" for x in s["tasks"]))
    def test_history_deletion_has_no_recursive_event_and_paths_contained(self):
        s = engine.add_task(self.root, 1, "X", "operations"); count = len(s["history"])
        s = engine.delete_history_entry(self.root, s["revision"], s["history"][0]["id"]); self.assertEqual(count - 1, len(s["history"])); self.assertNotEqual("HISTORY_DELETED", s["history"][-1]["eventType"])
        s = engine.clear_history(self.root, s["revision"]); self.assertEqual([], s["history"])
        with self.assertRaises(ValueError): engine.contained_path(self.root, "../outside")
        s = engine.add_shoot(self.root, s["revision"], "reference", "Reference test", "PRACTICE", "OTHER")
        with self.assertRaises(engine.EngineError): engine.update_shoot(self.root, s["revision"], "reference", {"references":["../../secret.raw"]})
    def test_restore_validates_saves_safety_copy_and_is_atomic(self):
        before=self.state();replacement=copy.deepcopy(before);replacement["revision"]=77;replacement["futureCanonicalField"]={"kept":True};safety=Path(self.temp.name)/"safety"
        restored,path=engine.restore(self.root,before["revision"],replacement,safety)
        self.assertEqual(replacement,restored);self.assertEqual(replacement,self.state());self.assertEqual(before,json.loads(Path(path).read_text()));self.assertEqual(safety.resolve(),Path(path).parent.resolve())
        with self.assertRaises(engine.StaleRevision):engine.restore(self.root,before["revision"],replacement,safety)
        invalid=copy.deepcopy(replacement);invalid["schemaVersion"]=2
        with self.assertRaises(engine.EngineError):engine.restore(self.root,replacement["revision"],invalid,safety)
    def test_restore_safety_and_replacement_failures_preserve_canonical_state(self):
        before=self.state();replacement=copy.deepcopy(before);replacement["revision"]=8;safety=Path(self.temp.name)/"safety"
        with mock.patch("engine._atomic_write",side_effect=OSError("disk")):
            with self.assertRaises(engine.EngineError):engine.restore(self.root,before["revision"],replacement,safety)
        self.assertEqual(before,self.state())
        with mock.patch("engine._atomic_write",side_effect=[None,OSError("disk")]):
            with self.assertRaises(engine.EngineError):engine.restore(self.root,before["revision"],replacement,safety)
        self.assertEqual(before,self.state())

class HTTPAndCLITests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory(); self.root = Path(self.temp.name) / "tracker"; shutil.copytree(REPOSITORY / "fixtures" / "new-tracker", self.root); engine.migrate_to_v4(self.root)
        self.httpd = server.make_server(self.root, 0); self.httpd.safety_root=str(Path(self.temp.name)/"safety"); self.thread = threading.Thread(target=self.httpd.serve_forever, daemon=True); self.thread.start(); self.base = "http://127.0.0.1:%s" % self.httpd.server_port
    def tearDown(self): self.httpd.shutdown(); self.thread.join(); self.httpd.server_close(); self.temp.cleanup()
    def test_html_escaping_statuses_and_dashboard(self):
        s = engine.add_task(self.root, 1, "<script>alert(1)</script>", "operations")
        with urlopen(self.base + "/plan") as r: body = r.read().decode()
        self.assertIn("&lt;script&gt;alert(1)&lt;/script&gt;", body); self.assertIn("Not Started", body);self.assertNotIn("checkbox",body)
        task = s["tasks"][-1]; engine.update_task(self.root, s["revision"], task["id"], "COMPLETED")
        with urlopen(self.base + "/") as r: self.assertNotIn("alert(1)", r.read().decode())
    def test_task_status_post_persists(self):
        request = Request(self.base + "/task/save", data=urlencode({"revision":"1", "id":"backup-catalogue", "status":"IN_PROGRESS", "due":"", "notes":"", "blocker":""}).encode(), method="POST", headers={"Content-Type":"application/x-www-form-urlencoded"})
        with urlopen(request): pass
        self.assertEqual("IN_PROGRESS", next(x for x in engine.read(self.root)["tasks"] if x["id"] == "backup-catalogue")["status"])
    def test_task_edit_renames_and_cancel_does_not_mutate(self):
        before=engine.read(self.root);task=next(x for x in before["tasks"] if x["id"]=="backup-catalogue")
        with urlopen(self.base+"/task/edit?id="+task["id"]) as r:edit=r.read().decode()
        self.assertIn("name=title value='Back up Lightroom catalogue' required",edit);self.assertIn("href='/plan#phase-workflow'>Cancel",edit);self.assertEqual(before,engine.read(self.root))
        body=urlencode({"revision":str(before["revision"]),"id":task["id"],"title":"  Renamed catalogue task  ","status":task["status"],"due":task["due"],"notes":task["notes"],"blocker":task["blocker"]}).encode()
        c=http.client.HTTPConnection("127.0.0.1",self.httpd.server_port);c.request("POST","/task/save",body=body,headers={"Host":"127.0.0.1:%s"%self.httpd.server_port,"Content-Type":"application/x-www-form-urlencoded"});response=c.getresponse();self.assertEqual(303,response.status);self.assertEqual("/plan?message=Saved#phase-workflow",response.getheader("Location"));c.close()
        saved=next(x for x in engine.read(self.root)["tasks"] if x["id"]==task["id"]);self.assertEqual("Renamed catalogue task",saved["title"]);self.assertEqual(task["id"],saved["id"])
        with urlopen(self.base+"/plan#phase-workflow") as r:plan=r.read().decode()
        self.assertIn("Renamed catalogue task",plan);self.assertIn("details.open=true",plan)
    def test_task_edit_returns_to_its_persisted_phase(self):
        s=engine.add_task(self.root,1,"Operations task","operations")
        task_phases={"backup-catalogue":"workflow","portfolio-consistency":"portfolio","positioning":"client_system","task-001":"operations","software-evaluate-lightroom-alternatives":"software_transition"}
        for task_id,phase in task_phases.items():
            state=engine.read(self.root);task=next(x for x in state["tasks"] if x["id"]==task_id)
            with urlopen(self.base+"/task/edit?id="+task_id) as r:edit=r.read().decode()
            self.assertIn("href='/plan#phase-%s'"%phase,edit)
            body=urlencode({"revision":str(state["revision"]),"id":task_id,"status":"IN_PROGRESS","due":task["due"],"notes":"saved "+phase,"blocker":""}).encode()
            c=http.client.HTTPConnection("127.0.0.1",self.httpd.server_port);c.request("POST","/task/save",body=body,headers={"Host":"127.0.0.1:%s"%self.httpd.server_port,"Content-Type":"application/x-www-form-urlencoded"});response=c.getresponse();self.assertEqual(303,response.status);self.assertEqual("/plan?message=Saved#phase-"+phase,response.getheader("Location"));c.close()
            saved=next(x for x in engine.read(self.root)["tasks"] if x["id"]==task_id);self.assertEqual(("IN_PROGRESS","saved "+phase),(saved["status"],saved["notes"]))
            with urlopen(self.base+"/plan#phase-"+phase) as r:plan=r.read().decode()
            section=re.search(r"<section id='phase-%s'.*?</section>"%phase,plan,re.S).group(0);self.assertIn(task["title"],section);self.assertIn("details.open=true",plan)
        state=engine.read(self.root);invalid=urlencode({"revision":str(state["revision"]),"id":"backup-catalogue","status":"BLOCKED","due":"","notes":"","blocker":""}).encode()
        c=http.client.HTTPConnection("127.0.0.1",self.httpd.server_port);c.request("POST","/task/save",body=invalid,headers={"Host":"127.0.0.1:%s"%self.httpd.server_port,"Content-Type":"application/x-www-form-urlencoded"});response=c.getresponse();self.assertEqual(303,response.status);self.assertTrue(response.getheader("Location").endswith("#phase-workflow"));c.close();self.assertEqual("IN_PROGRESS",next(x for x in engine.read(self.root)["tasks"] if x["id"]=="backup-catalogue")["status"])
    def test_plan_workflow_add_edit_delete_and_order(self):
        with urlopen(self.base + "/plan") as r: body = r.read().decode()
        self.assertLess(body.index("Restore workflow"), body.index("Build portfolio")); self.assertIn("Software transition", body)
        req = Request(self.base + "/task/add", data=urlencode({"revision":"1","phase":"operations","title":"<b>Book studio</b>","due":"2026-10-12","notes":"call"}).encode(), method="POST", headers={"Content-Type":"application/x-www-form-urlencoded"})
        with urlopen(req): pass
        state=engine.read(self.root); task=state["tasks"][-1]; self.assertEqual("task-001",task["id"])
        req=Request(self.base+"/task/save",data=urlencode({"revision":state["revision"],"id":task["id"],"status":"BLOCKED","due":"2026-10-12","notes":"call","blocker":"quote"}).encode(),method="POST",headers={"Content-Type":"application/x-www-form-urlencoded"})
        with urlopen(req): pass
        state=engine.read(self.root); self.assertEqual("BLOCKED",state["tasks"][-1]["status"])
        with urlopen(self.base+"/task/delete?id="+task["id"]) as r:self.assertIn("Delete task?",r.read().decode())
        req=Request(self.base+"/task/delete",data=urlencode({"revision":state["revision"],"id":task["id"]}).encode(),method="POST",headers={"Content-Type":"application/x-www-form-urlencoded"})
        with urlopen(req):pass
        self.assertNotIn(task["id"],[x["id"] for x in engine.read(self.root)["tasks"]])
    def test_dashboard_order_attention_and_progress(self):
        s=engine.add_task(self.root,1,"Later","operations","2026-10-15")
        s=engine.add_task(self.root,s["revision"],"Earlier","operations","2026-10-01")
        s=engine.update_task(self.root,s["revision"],"backup-catalogue","BLOCKED",blocker="disk")
        s=engine.add_prospect(self.root,s["revision"],"Follow up","Referral","CONTACTED","2026-10-01")
        with urlopen(self.base+"/?date=2026-10-11") as r:body=r.read().decode()
        self.assertLess(body.index("Earlier"),body.index("Later"));self.assertIn("Attention required",body);self.assertIn("Follow up",body);self.assertIn("Relaunch progress",body);self.assertIn("Task status distribution",body)
    def test_checkpoint3_routes_forms_and_manual_booking(self):
        with urlopen(self.base+"/portfolio") as r:body=r.read().decode()
        self.assertIn("Portfolio candidates by shoot",body);self.assertIn("Not yet assessed",body)
        self.assertIn("Portfolio storage location",body)
        req=Request(self.base+"/portfolio/save",data=urlencode({"revision":"1","state":"READY","rationale":"<b>Manual assessment</b>","storageLocation":"<b>External drive</b>"}).encode(),method="POST",headers={"Content-Type":"application/x-www-form-urlencoded"})
        with urlopen(req):pass
        s=engine.read(self.root);self.assertEqual("READY",s["portfolio"]["readiness"]["state"]);self.assertEqual("<b>Manual assessment</b>",s["portfolio"]["readiness"]["rationale"]);self.assertEqual("<b>External drive</b>",s["portfolio"]["storageLocation"])
        with urlopen(self.base+"/portfolio") as r:self.assertIn("&lt;b&gt;External drive&lt;/b&gt;",r.read().decode())
        s=engine.create_shoot(self.root,s["revision"],"Zero candidates","CLIENT","HEADSHOT")
        with urlopen(self.base+"/portfolio") as r:self.assertIn("0 candidates",r.read().decode())
        with urlopen(self.base+"/skills") as r:body=r.read().decode()
        self.assertEqual(8,body.count("class='panel wide skill-area'><details>"));self.assertIn("Image assessment",body);self.assertIn("3 competencies · 3 need practice",body);self.assertIn("<details class=competency><summary class=competency-row>",body);self.assertIn("Select strongest images",body);self.assertNotIn("End-to-end portrait editing",body);self.assertNotIn("portrait-editing",body)
        req=Request(self.base+"/skills/save",data=urlencode({"revision":s["revision"],"areaId":"image_assessment","competencyId":"image_assessment-1","proficiency":"PRACTISING","software":"GIMP","notes":"<i>notes</i>","lastPracticeDate":"2026-10-11"}).encode(),method="POST",headers={"Content-Type":"application/x-www-form-urlencoded"})
        with urlopen(req):pass
        s=engine.read(self.root);self.assertEqual("GIMP",s["skills"]["areas"][0]["competencies"][0]["software"])
        s=engine.update_portrait_editing(self.root,s["revision"],"PROFICIENT","Darktable","done","2026-10-11","1 hour","none");self.assertEqual("1 hour",s["skills"]["portraitEditing"]["timeTaken"])
        with urlopen(self.base+"/skills") as r:body=r.read().decode()
        self.assertIn("1 practising · 2 need practice",body);self.assertNotIn("End-to-end portrait editing",body)
        req=Request(self.base+"/clients/add",data=urlencode({"revision":s["revision"],"name":"<b>Ada</b>","source":"Referral","status":"BOOKED","followUpDate":"2026-10-01","notes":"note","outcome":"Booked"}).encode(),method="POST",headers={"Content-Type":"application/x-www-form-urlencoded"})
        with urlopen(req):pass
        s=engine.read(self.root);self.assertEqual(1,len(s["prospects"]));self.assertEqual(1,len(s["shoots"]))
        with urlopen(self.base+"/clients?prospect=prospect-001") as r:body=r.read().decode()
        self.assertIn("&lt;b&gt;Ada&lt;/b&gt;",body);self.assertIn("Create Client Shoot",body);self.assertIn("class=record open",body);self.assertIn("method=post action=/clients/save",body);self.assertNotIn("<details class=edit><summary>Edit</summary>",body)
        with urlopen(self.base+"/shoots?purpose=CLIENT&title=Ada") as r:self.assertIn("option value='CLIENT' selected",r.read().decode())
        req=Request(self.base+"/shoot/add",data=urlencode({"revision":s["revision"],"title":"Ada portrait","purpose":"CLIENT","style":"HEADSHOT","plannedDate":"","notes":""}).encode(),method="POST",headers={"Content-Type":"application/x-www-form-urlencoded"})
        with urlopen(req):pass
        s=engine.read(self.root);self.assertEqual("CLIENT",s["shoots"][-1]["purpose"]);self.assertNotIn("prospectId",s["shoots"][-1])
        with urlopen(self.base+"/?date=2026-10-11") as r:body=r.read().decode()
        self.assertIn("/clients?prospect=prospect-001#prospect-prospect-001",body)
        with urlopen(self.base+"/clients/delete?id=prospect-001") as r:self.assertIn("Delete prospect?",r.read().decode())
        req=Request(self.base+"/clients/delete",data=urlencode({"revision":s["revision"],"id":"prospect-001"}).encode(),method="POST",headers={"Content-Type":"application/x-www-form-urlencoded"})
        with urlopen(req):pass
        self.assertEqual([],engine.read(self.root)["prospects"])
    def test_closed_prospects_stay_visible_but_do_not_need_attention(self):
        s=engine.add_prospect(self.root,1,"Closed lead","Search","CLOSED","2026-10-01",outcome="Declined")
        with urlopen(self.base+"/clients") as r:self.assertIn("Closed lead",r.read().decode())
        with urlopen(self.base+"/?date=2026-10-11") as r:self.assertNotIn("Closed lead",r.read().decode())
    def test_shoot_forms_detail_culling_and_linked_task(self):
        req=Request(self.base+"/shoot/add",data=urlencode({"revision":"1","title":"Practice <shoot>","purpose":"PRACTICE","style":"EDITORIAL_PORTRAIT","plannedDate":"2026-10-12","notes":"test"}).encode(),method="POST",headers={"Content-Type":"application/x-www-form-urlencoded"})
        with urlopen(req):pass
        s=engine.read(self.root);shoot=s["shoots"][0];self.assertEqual("shoot-001",shoot["id"])
        with urlopen(self.base+"/shoot?id="+shoot["id"]) as r:body=r.read().decode()
        self.assertIn("Practice &lt;shoot&gt;",body);self.assertIn("Image selection",body);self.assertIn("Editing and delivery",body);self.assertIn("Shoot Tasks",body)
        req=Request(self.base+"/shoot/stage",data=urlencode({"revision":s["revision"],"id":shoot["id"],"stage":"SHOT","reason":""}).encode(),method="POST",headers={"Content-Type":"application/x-www-form-urlencoded"})
        with urlopen(req):pass
        s=engine.read(self.root);linked=[x for x in s["tasks"] if x["shootId"]==shoot["id"]];self.assertEqual(1,len(linked));stage=s["shoots"][0]["stage"]
        with urlopen(self.base+"/shoot?id="+shoot["id"]) as r:body=r.read().decode()
        self.assertIn("class='life complete'><span class=life-marker",body);self.assertIn("class='life current'><span class=life-marker",body);self.assertIn(".lifecycle-progress{background:#226a43;transform:scaleX(var(--progress));transform-origin:left center}",body)
        s=engine.update_task(self.root,s["revision"],linked[0]["id"],"COMPLETED");self.assertEqual(stage,engine.read(self.root)["shoots"][0]["stage"])
    def test_shoot_delete_confirmation_and_post(self):
        s=engine.create_shoot(self.root,1,"Practice <shoot>","PRACTICE","HEADSHOT")
        s=engine.transition_shoot(self.root,s["revision"],"shoot-001","SHOT");before=engine.read(self.root)
        with urlopen(self.base+"/shoot?id=shoot-001") as r:self.assertIn("Delete Shoot",r.read().decode())
        with urlopen(self.base+"/shoot/delete?id=shoot-001") as r:body=r.read().decode()
        self.assertIn("Delete shoot?",body);self.assertIn("Practice &lt;shoot&gt;",body);self.assertIn("1 linked task",body);self.assertIn("Photographs and external files are not deleted.",body);self.assertEqual(before,engine.read(self.root))
        missing=Request(self.base+"/shoot/delete",data=urlencode({"id":"shoot-001"}).encode(),method="POST",headers={"Content-Type":"application/x-www-form-urlencoded"})
        with urlopen(missing):pass
        self.assertEqual(before,engine.read(self.root))
        missing=Request(self.base+"/shoot/delete",data=urlencode({"revision":str(before["revision"])}).encode(),method="POST",headers={"Content-Type":"application/x-www-form-urlencoded"})
        with urlopen(missing):pass
        self.assertEqual(before,engine.read(self.root))
        stale=Request(self.base+"/shoot/delete",data=urlencode({"revision":"1","id":"shoot-001"}).encode(),method="POST",headers={"Content-Type":"application/x-www-form-urlencoded"})
        with urlopen(stale):pass
        self.assertEqual(before,engine.read(self.root))
        request=Request(self.base+"/shoot/delete",data=urlencode({"revision":str(before["revision"]),"id":"shoot-001"}).encode(),method="POST",headers={"Content-Type":"application/x-www-form-urlencoded"})
        with urlopen(request) as r:self.assertIn("Shoot deleted.",r.read().decode())
        after=engine.read(self.root);self.assertEqual([],after["shoots"]);self.assertFalse(any(x["shootId"]=="shoot-001" for x in after["tasks"]));self.assertEqual("SHOOT_DELETED",after["history"][-1]["eventType"])
    def test_lifecycle_uses_one_continuous_track_for_all_nine_stages(self):
        expected=("PLANNED","SHOT","BACKED_UP","TECHNICAL_CULL_COMPLETE","COMPARISON_CULL_COMPLETE","STORY_CULL_COMPLETE","SELECTED","EDITING","READY_TO_DELIVER")
        self.assertEqual(expected,server.LIFECYCLE_STAGES)
        for index,stage in enumerate(expected):
            markup=server.lifecycle_markup(stage);progress=index/8
            self.assertEqual(progress,server.lifecycle_progress(stage))
            self.assertIn("style='--progress:%s'"%progress,markup)
            self.assertEqual(9,markup.count("class='life "))
            self.assertEqual(1,markup.count("class=lifecycle-track"));self.assertEqual(1,markup.count("class=lifecycle-progress"))
            self.assertEqual(9,markup.count("class=life-marker"))
            classes=[part.split("'")[0] for part in markup.split("class='life ")[1:]]
            self.assertEqual(["complete"]*index+["current"]+["future"]*(8-index),classes)
            labels=[server.label(value) for value in expected]
            self.assertEqual(sorted(markup.index(value) for value in labels),[markup.index(value) for value in labels])
            self.assertEqual(index,markup.count("class='life complete'"))
        first=server.lifecycle_markup("PLANNED");middle=server.lifecycle_markup("COMPARISON_CULL_COMPLETE");last=server.lifecycle_markup("READY_TO_DELIVER")
        self.assertIn("--progress:0.0",first);self.assertNotIn("class='life complete'",first)
        self.assertIn("--progress:0.5",middle);self.assertEqual(4,middle.count("class='life complete'"))
        self.assertIn("--progress:1.0",last);self.assertEqual(8,last.count("class='life complete'"))
        css=server.page("Test","");self.assertIn(".lifecycle{--marker-size:12px;display:grid;grid-template-columns:repeat(9,minmax(0,1fr));min-width:720px;position:relative}",css);self.assertIn(".lifecycle-track,.lifecycle-progress{position:absolute;top:5px;left:calc(100% / 18);right:calc(100% / 18)",css);self.assertIn(".lifecycle-progress{background:#226a43;transform:scaleX(var(--progress));transform-origin:left center}",css);self.assertNotIn(".life:before",css);self.assertNotIn(".life:after",css);self.assertNotIn(".life.current:not(:first-child):before",css)
    def test_purpose_and_style_validate_edit_and_persist_independently(self):
        s=engine.create_shoot(self.root,1,"Client branding","CLIENT","PERSONAL_BRANDING")
        shoot=s["shoots"][0];self.assertEqual(("CLIENT","PERSONAL_BRANDING"),(shoot["purpose"],shoot["style"]))
        s=engine.update_shoot(self.root,s["revision"],shoot["id"],{"purpose":"PERSONAL"});self.assertEqual(("PERSONAL","PERSONAL_BRANDING"),(s["shoots"][0]["purpose"],s["shoots"][0]["style"]))
        req=Request(self.base+"/shoot/update",data=urlencode({"revision":s["revision"],"id":shoot["id"],"title":"Client branding","purpose":"PERSONAL","style":"HEADSHOT","plannedDate":"","notes":""}).encode(),method="POST",headers={"Content-Type":"application/x-www-form-urlencoded"})
        with urlopen(req):pass
        s=engine.read(self.root);self.assertEqual(("PERSONAL","HEADSHOT"),(s["shoots"][0]["purpose"],s["shoots"][0]["style"]))
        with self.assertRaises(engine.EngineError): engine.create_shoot(self.root,s["revision"],"Bad","INVALID","HEADSHOT")
        with self.assertRaises(engine.EngineError): engine.update_shoot(self.root,s["revision"],shoot["id"],{"style":"INVALID"})
        with urlopen(self.base+"/shoots") as r:self.assertIn("Personal · Headshot",r.read().decode())
        with urlopen(self.base+"/shoot?id="+shoot["id"]) as r:self.assertIn("Photography style",r.read().decode())
    def test_dashboard_progress_links_and_shoot_refinements(self):
        s=engine.seed_relaunch_guidance(self.root,1)
        with urlopen(self.base+"/") as r: body=r.read().decode()
        self.assertIn("Task status distribution",body);self.assertNotIn("remaining ·",body)
        expected={"workflow":"Restore workflow","portfolio":"Build portfolio","client_system":"Prepare client system","operations":"Operate shoots","software_transition":"Software transition"}
        self.assertEqual({phase:"/plan#phase-"+phase for phase in expected},server.PHASE_DESTINATIONS)
        for phase in expected:self.assertIn("href='/plan#phase-%s'"%phase,body)
        with urlopen(self.base+"/plan") as r: plan_body=r.read().decode()
        rendered=dict(re.findall(r"<section id='phase-([^']+)' class='panel wide phase'>.*?<h2>(.*?)</h2>",plan_body,re.S))
        self.assertEqual(expected,rendered);self.assertEqual(len(rendered),plan_body.count("<section id='phase-"));self.assertIn("Complete an end-to-end portrait workflow test",plan_body)
        self.assertNotIn("<details open>",plan_body);self.assertIn("location.hash.slice(1)",plan_body);self.assertIn("details.open=true",plan_body);self.assertIn("phase.scrollIntoView()",plan_body);self.assertIn("window.addEventListener('hashchange',openPhase)",plan_body)
        s=engine.create_shoot(self.root,s["revision"],"Lifecycle","PRACTICE","HEADSHOT")
        with urlopen(self.base+"/shoot?id=shoot-001") as r: body=r.read().decode()
        self.assertIn("Practice",body);self.assertIn("Captured images",body);self.assertIn("2-star images",body);self.assertIn("life current",body)
    def test_dashboard_and_plan_render_status_and_overdue_labels(self):
        s=engine.update_task(self.root,1,"backup-catalogue","IN_PROGRESS","2000-01-01")
        s=engine.update_task(self.root,s["revision"],"backup-originals","COMPLETED","2000-01-01")
        s=engine.update_task(self.root,s["revision"],"choose-old-shoot","BLOCKED","2000-01-01",blocker="waiting")
        with urlopen(self.base+"/") as r:body=r.read().decode()
        with urlopen(self.base+"/plan") as r:plan=r.read().decode()
        self.assertIn("In Progress",body);self.assertIn("Completed",body);self.assertIn("Blocked",body);self.assertIn("Overdue",body);self.assertIn("status-in-progress",body);self.assertIn("status-completed",body);self.assertIn("status-blocked",body)
        self.assertIn("Overdue",plan);self.assertNotIn("Overdue",server.task_row(s,next(x for x in s["tasks"] if x["id"]=="backup-originals")))
    def test_dashboard_segmented_status_distribution(self):
        zero_body=server.dashboard(engine.read(self.root))
        self.assertIn("Not Started: 19",zero_body);self.assertIn("In Progress: 0",zero_body);self.assertIn("Completed: 0",zero_body);self.assertIn("Blocked: 0",zero_body)
        self.assertIn("status-segment status-not-started' style='flex:19'",zero_body);self.assertNotIn("status-segment status-in-progress",zero_body);self.assertNotIn("remaining ·",zero_body);self.assertNotIn("next due",zero_body)
        s=engine.update_task(self.root,1,"backup-catalogue","IN_PROGRESS","2000-01-01")
        s=engine.update_task(self.root,s["revision"],"backup-originals","COMPLETED")
        s=engine.update_task(self.root,s["revision"],"choose-old-shoot","BLOCKED",blocker="waiting")
        body=server.dashboard(s);total=len(s["tasks"]);not_started=total-3
        self.assertIn("%s/%s tasks complete · %s%%"%(1,total,round(100/total)),body)
        for status,count in (("not-started",not_started),("in-progress",1),("completed",1),("blocked",1)):
            self.assertIn("status-segment status-%s' style='flex:%s'"%(status,count),body)
        self.assertIn("Overdue",body);self.assertIn("Task status distribution: Not Started: %s, In Progress: 1, Completed: 1, Blocked: 1"%not_started,body)
        css=server.page("Test","");self.assertIn(".status-bar{display:flex",css);self.assertIn(".status-legend{display:flex",css);self.assertIn(".status-not-started{background:#edf0ee",css);self.assertIn(".status-in-progress{background:#fff4ca",css);self.assertIn(".status-completed{background:#dff0e3",css);self.assertIn(".status-blocked,.overdue-label{background:#fae3e1",css)
        empty=copy.deepcopy(s);empty["tasks"]=[];empty_body=server.dashboard(empty)
        self.assertIn("0/0 tasks complete · 0%",empty_body);self.assertNotIn("status-segment",empty_body);self.assertIn("Not Started: 0",empty_body);self.assertIn("Blocked: 0",empty_body)
    def test_checkpoint4_history_routes_and_mutations(self):
        s=engine.read(self.root);s["history"]=[
            {"id":"history-001","recordedAt":"2026-10-11T03:45:00Z","actor":"PHOTOGRAPHER","eventType":"TASK_ADDED","title":"<b>Older task</b>"},
            {"id":"history-002","recordedAt":"2026-10-12T03:45:00Z","actor":"PHOTOGRAPHER","eventType":"DEVELOPMENT_SHOOT_CLASSIFIED","shootId":"shoot-legacy","purpose":"PRACTICE","style":"HEADSHOT"},
            {"id":"history-003","recordedAt":"2026-10-12T03:45:00Z","actor":"PHOTOGRAPHER","eventType":"FUTURE_EVENT","summary":"<i>Newest note</i>"}]
        engine._atomic_write(self.root/"tracker.json",s)
        with urlopen(self.base+"/history") as r:body=r.read().decode()
        self.assertIn("12 Oct 2026, 11:45 AM SGT",body);self.assertIn("Added task: &lt;b&gt;Older task&lt;/b&gt;",body);self.assertIn("Classified shoot shoot-legacy as Practice / Headshot.",body);self.assertIn("&lt;i&gt;Newest note&lt;/i&gt;",body)
        self.assertIn("class='panel wide activity-panel'",body);self.assertEqual(3,body.count("class=activity-row"));self.assertNotIn("<section class='panel wide'><p><strong>",body);self.assertIn(".activity-row{grid-template-columns",body);self.assertIn(".activity-time{grid-column:1;grid-row:2}",body)
        self.assertLess(body.index("Classified shoot"),body.index("Newest note"));self.assertLess(body.index("Newest note"),body.index("Added task"))
        with urlopen(self.base+"/history/delete?id=history-001") as r:self.assertIn("Delete history entry?",r.read().decode())
        req=Request(self.base+"/history/delete",data=urlencode({"revision":"1","id":"history-001"}).encode(),method="POST",headers={"Content-Type":"application/x-www-form-urlencoded"})
        with urlopen(req):pass
        s=engine.read(self.root);self.assertEqual(["history-002","history-003"],[x["id"] for x in s["history"]]);self.assertNotIn("HISTORY_DELETED",[x["eventType"] for x in s["history"]])
        stale=Request(self.base+"/history/delete",data=urlencode({"revision":"1","id":"history-002"}).encode(),method="POST",headers={"Content-Type":"application/x-www-form-urlencoded"})
        with urlopen(stale):pass
        self.assertEqual(2,len(engine.read(self.root)["history"]))
        unknown=Request(self.base+"/history/delete",data=urlencode({"revision":str(s["revision"]),"id":"history-999"}).encode(),method="POST",headers={"Content-Type":"application/x-www-form-urlencoded"})
        with urlopen(unknown):pass
        self.assertEqual(2,len(engine.read(self.root)["history"]))
        with urlopen(self.base+"/history/clear") as r:self.assertIn("permanently removes all recorded history entries",r.read().decode())
        clear=Request(self.base+"/history/clear",data=urlencode({"revision":str(s["revision"])}).encode(),method="POST",headers={"Content-Type":"application/x-www-form-urlencoded"})
        with urlopen(clear):pass
        self.assertEqual([],engine.read(self.root)["history"])
        with urlopen(self.base+"/history") as r:self.assertIn("No activity recorded yet.",r.read().decode())
    def test_checkpoint4_backup_and_navigation(self):
        s=engine.read(self.root);s["futureCanonicalField"]={"preserve":["all","fields"]};engine._atomic_write(self.root/"tracker.json",s);before=engine.read(self.root)
        destinations=(("/","Dashboard"),("/plan","Plan"),("/shoots","Shoots"),("/portfolio","Portfolio"),("/skills","Skills"),("/clients","Clients & Enquiries"),("/history","History"),("/backup","Backup"))
        for path,name in destinations:
            with urlopen(self.base+path) as r:
                body=r.read().decode();rendered=html.escape(name)
                self.assertIn("<h1>%s</h1>"%rendered,body)
                self.assertIn("<a class=active href='%s'>%s</a>"%(path,rendered),body)
                for other,_ in destinations:
                    if other!=path:self.assertNotIn("<a class=active href='%s'>"%other,body)
        with urlopen(self.base+"/backup") as r:self.assertIn("Download Backup",r.read().decode())
        with urlopen(self.base+"/backup/download") as r:
            payload=json.loads(r.read().decode());self.assertEqual("application/json; charset=utf-8",r.headers["Content-Type"]);self.assertEqual("no-store",r.headers["Cache-Control"]);self.assertRegex(r.headers["Content-Disposition"],r'^attachment; filename="portrait-photography-backup-\d{4}-\d{2}-\d{2}\.json"$')
        self.assertEqual(before,payload);self.assertEqual((before["schemaVersion"],before["revision"]),(payload["schemaVersion"],payload["revision"]));self.assertEqual(before,engine.read(self.root))
    def _restore_upload(self,payload,content_type=True):
        boundary="----portrait-test";body=b"--"+boundary.encode()+b"\r\nContent-Disposition: form-data; name=\"backup\"; filename=\"ignored.json\"\r\nContent-Type: application/json\r\n\r\n"+payload+b"\r\n--"+boundary.encode()+b"--\r\n"
        headers={"Content-Type":"multipart/form-data; boundary="+boundary} if content_type else {"Content-Type":"application/json"}
        return Request(self.base+"/backup/restore-preview",data=body,method="POST",headers=headers)
    def test_restore_preview_confirmation_and_pending_protections(self):
        before=engine.read(self.root);backup=copy.deepcopy(before);backup["revision"]=42;backup["futureCanonicalField"]={"preserved":"yes"}
        with urlopen(self._restore_upload(json.dumps(backup).encode())) as r:body=r.read().decode()
        self.assertIn("Restore preview",body);self.assertIn("Restoring this backup will replace all current tracker data.",body);self.assertIn("Backup revision</dt><dd>42",body);self.assertIn("Tasks</dt><dd>%s"%len(backup["tasks"]),body);self.assertEqual(before,engine.read(self.root))
        token=re.search("name=token value='([^']+)'",body).group(1);confirm=Request(self.base+"/backup/restore-confirm",data=urlencode({"token":token}).encode(),method="POST",headers={"Content-Type":"application/x-www-form-urlencoded"})
        with urlopen(confirm):pass
        self.assertEqual(backup,engine.read(self.root));copies=list(Path(self.httpd.safety_root).glob("*.json"));self.assertEqual(1,len(copies));self.assertEqual(before,json.loads(copies[0].read_text()))
        with urlopen(confirm):pass
        self.assertEqual(backup,engine.read(self.root))
        missing=Request(self.base+"/backup/restore-confirm",data=urlencode({"token":"missing"}).encode(),method="POST",headers={"Content-Type":"application/x-www-form-urlencoded"})
        with urlopen(missing):pass
        self.assertEqual(backup,engine.read(self.root))
        with urlopen(self._restore_upload(json.dumps(before).encode())) as r:stale_token=re.search("name=token value='([^']+)'",r.read().decode()).group(1)
        changed=engine.add_task(self.root,backup["revision"],"Changed after preview","operations")
        stale=Request(self.base+"/backup/restore-confirm",data=urlencode({"token":stale_token}).encode(),method="POST",headers={"Content-Type":"application/x-www-form-urlencoded"})
        with urlopen(stale):pass
        self.assertEqual(changed,engine.read(self.root))
        with urlopen(self._restore_upload(json.dumps(before).encode())) as r:expired_token=re.search("name=token value='([^']+)'",r.read().decode()).group(1)
        self.httpd.pending_restore["created"]=time.monotonic()-server.PENDING_RESTORE_SECONDS-1
        expired=Request(self.base+"/backup/restore-confirm",data=urlencode({"token":expired_token}).encode(),method="POST",headers={"Content-Type":"application/x-www-form-urlencoded"})
        with urlopen(expired):pass
        self.assertEqual(changed,engine.read(self.root))
    def test_restore_upload_rejection(self):
        before=engine.read(self.root)
        for payload in (b"{",b"\xff"):
            with urlopen(self._restore_upload(payload)) as r:self.assertIn("invalid backup upload",r.read().decode())
        v2=copy.deepcopy(before);v2["schemaVersion"]=2
        with urlopen(self._restore_upload(json.dumps(v2).encode())) as r:self.assertIn("schema v4 migration required",r.read().decode())
        missing=copy.deepcopy(before);del missing["prospects"]
        with urlopen(self._restore_upload(json.dumps(missing).encode())) as r:self.assertIn("restore validation failed",r.read().decode())
        duplicate=copy.deepcopy(before);duplicate["history"].append(copy.deepcopy(duplicate["history"][0]))
        with urlopen(self._restore_upload(json.dumps(duplicate).encode())) as r:self.assertIn("restore validation failed",r.read().decode())
        bad_time=copy.deepcopy(before);bad_time["history"][0]["recordedAt"]="not-a-timestamp"
        with urlopen(self._restore_upload(json.dumps(bad_time).encode())) as r:self.assertIn("restore validation failed",r.read().decode())
        c=http.client.HTTPConnection("127.0.0.1",self.httpd.server_port);c.putrequest("POST","/backup/restore-preview");c.putheader("Host","127.0.0.1:%s"%self.httpd.server_port);c.putheader("Content-Type","multipart/form-data; boundary=x");c.putheader("Content-Length",str(server.MAX_UPLOAD+1));c.endheaders();self.assertEqual(303,c.getresponse().status);c.close()
        malformed=Request(self.base+"/backup/restore-preview",data=b"not-a-multipart-body",method="POST",headers={"Content-Type":"multipart/form-data; boundary=x"})
        with urlopen(malformed) as r:self.assertIn("invalid backup upload",r.read().decode())
        self.assertEqual(before,engine.read(self.root))
    def test_host_origin_and_bad_requests_rejected(self):
        c = http.client.HTTPConnection("127.0.0.1", self.httpd.server_port); c.request("GET", "/", headers={"Host":"example.com"}); self.assertEqual(400, c.getresponse().status); c.close()
        c = http.client.HTTPConnection("127.0.0.1", self.httpd.server_port); c.request("POST", "/task/add", body="x", headers={"Host":"127.0.0.1:%s" % self.httpd.server_port,"Origin":"https://bad","Content-Type":"application/x-www-form-urlencoded"}); self.assertEqual(403, c.getresponse().status); c.close()
        c=http.client.HTTPConnection("127.0.0.1",self.httpd.server_port);c.request("GET","/backup/download",headers={"Host":"example.com"});self.assertEqual(400,c.getresponse().status);c.close()
        c=http.client.HTTPConnection("127.0.0.1",self.httpd.server_port);c.request("GET","/backup",headers={"Host":"127.0.0.1:%s"%self.httpd.server_port,"Origin":"https://bad"});self.assertEqual(403,c.getresponse().status);c.close()
        c=http.client.HTTPConnection("127.0.0.1",self.httpd.server_port);c.request("POST","/backup/restore-preview",body="x",headers={"Host":"127.0.0.1:%s"%self.httpd.server_port,"Origin":"https://bad","Content-Type":"multipart/form-data; boundary=x"});self.assertEqual(403,c.getresponse().status);c.close()
        c=http.client.HTTPConnection("127.0.0.1",self.httpd.server_port);c.request("POST","/shoot/delete",body="x",headers={"Host":"127.0.0.1:%s"%self.httpd.server_port,"Origin":"https://bad","Content-Type":"application/x-www-form-urlencoded"});self.assertEqual(403,c.getresponse().status);c.close()
        for headers in ({"Content-Type":"application/json"},{"Content-Type":"application/x-www-form-urlencoded","Content-Length":str(server.MAX_BODY+1)}):
            headers["Host"]="127.0.0.1:%s" % self.httpd.server_port; c=http.client.HTTPConnection("127.0.0.1",self.httpd.server_port); c.request("POST","/task/add",body="x",headers=headers); self.assertEqual(303,c.getresponse().status);c.close()
    def test_cli_validation_and_mutation(self):
        result = subprocess.run(["python3","portrait_tracking.py","validate","--root",str(self.root)], cwd=REPOSITORY, text=True, capture_output=True); self.assertEqual(0,result.returncode,result.stderr)
        result = subprocess.run(["python3","portrait_tracking.py","add-task","--root",str(self.root),"--revision","1","--title","CLI","--phase","operations"], cwd=REPOSITORY,text=True,capture_output=True); self.assertEqual(0,result.returncode,result.stderr)

if __name__ == "__main__": unittest.main()
