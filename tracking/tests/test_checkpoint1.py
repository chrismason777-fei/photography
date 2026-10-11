import copy
import http.client
import json
import shutil
import subprocess
import tempfile
import threading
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
        engine.migrate_v2_to_v3(self.root)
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
        before = json.loads((root / "tracker.json").read_text()); after = engine.migrate_v2_to_v3(root)
        self.assertEqual(3, after["schemaVersion"])
        self.assertEqual(before, after)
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
        state = engine.update_task(self.root, state["revision"], task["id"], "TODO", "2026-10-12", "call first")
        self.assertEqual("", next(x for x in state["tasks"] if x["id"] == task["id"])["blocker"])
        state = engine.update_task(self.root, state["revision"], task["id"], "DONE")
        state = engine.update_task(self.root, state["revision"], task["id"], "TODO")
        self.assertEqual(("TODO", ""), tuple(self.state()["tasks"][-1][k] for k in ("status", "completedAt")))
        engine.delete_task(self.root, state["revision"], task["id"]); self.assertNotIn(task["id"], [x["id"] for x in self.state()["tasks"]])
    def test_shoot_rules_selection_and_task_safeguard(self):
        s = engine.add_shoot(self.root, 1, "s1", "Session", "CLIENT", "HEADSHOT")
        with self.assertRaises(engine.EngineError): engine.transition_shoot(self.root, s["revision"], "s1", "BACKED_UP")
        s = engine.transition_shoot(self.root, s["revision"], "s1", "SHOT")
        with self.assertRaises(engine.EngineError): engine.transition_shoot(self.root, s["revision"], "s1", "PLANNED")
        s = engine.transition_shoot(self.root, s["revision"], "s1", "PLANNED", "rescheduled")
        s = engine.transition_shoot(self.root, s["revision"], "s1", "SHOT")
        linked = [x for x in s["tasks"] if x["shootId"] == "s1"]; self.assertEqual(1, len(linked))
        with self.assertRaises(engine.EngineError): engine.delete_task(self.root, s["revision"], linked[0]["id"])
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

class HTTPAndCLITests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory(); self.root = Path(self.temp.name) / "tracker"; shutil.copytree(REPOSITORY / "fixtures" / "new-tracker", self.root); engine.migrate_v2_to_v3(self.root)
        self.httpd = server.make_server(self.root, 0); self.thread = threading.Thread(target=self.httpd.serve_forever, daemon=True); self.thread.start(); self.base = "http://127.0.0.1:%s" % self.httpd.server_port
    def tearDown(self): self.httpd.shutdown(); self.thread.join(); self.httpd.server_close(); self.temp.cleanup()
    def test_html_escaping_checkbox_and_dashboard(self):
        s = engine.add_task(self.root, 1, "<script>alert(1)</script>", "operations")
        with urlopen(self.base + "/plan") as r: body = r.read().decode()
        self.assertIn("&lt;script&gt;alert(1)&lt;/script&gt;", body); self.assertIn("checkbox", body)
        task = s["tasks"][-1]; engine.update_task(self.root, s["revision"], task["id"], "DONE")
        with urlopen(self.base + "/") as r: self.assertNotIn("alert(1)", r.read().decode())
    def test_immediate_completion_post_persists(self):
        request = Request(self.base + "/task/toggle", data=urlencode({"revision":"1", "id":"backup-catalogue", "done":"1", "back":"/"}).encode(), method="POST", headers={"Content-Type":"application/x-www-form-urlencoded"})
        with urlopen(request): pass
        self.assertEqual("DONE", next(x for x in engine.read(self.root)["tasks"] if x["id"] == "backup-catalogue")["status"])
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
        self.assertLess(body.index("Earlier"),body.index("Later"));self.assertIn("Attention required",body);self.assertIn("Follow up",body);self.assertIn("Relaunch progress",body)
    def test_shoot_forms_detail_culling_and_linked_task(self):
        req=Request(self.base+"/shoot/add",data=urlencode({"revision":"1","title":"Practice <shoot>","purpose":"PRACTICE","style":"EDITORIAL_PORTRAIT","plannedDate":"2026-10-12","notes":"test"}).encode(),method="POST",headers={"Content-Type":"application/x-www-form-urlencoded"})
        with urlopen(req):pass
        s=engine.read(self.root);shoot=s["shoots"][0];self.assertEqual("shoot-001",shoot["id"])
        with urlopen(self.base+"/shoot?id="+shoot["id"]) as r:body=r.read().decode()
        self.assertIn("Practice &lt;shoot&gt;",body);self.assertIn("Image selection",body)
        req=Request(self.base+"/shoot/stage",data=urlencode({"revision":s["revision"],"id":shoot["id"],"stage":"SHOT","reason":""}).encode(),method="POST",headers={"Content-Type":"application/x-www-form-urlencoded"})
        with urlopen(req):pass
        s=engine.read(self.root);linked=[x for x in s["tasks"] if x["shootId"]==shoot["id"]];self.assertEqual(1,len(linked));stage=s["shoots"][0]["stage"]
        s=engine.update_task(self.root,s["revision"],linked[0]["id"],"DONE");self.assertEqual(stage,engine.read(self.root)["shoots"][0]["stage"])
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
        self.assertIn("remaining",body);self.assertIn("blocked",body);self.assertIn("/plan#phase-workflow",body)
        with urlopen(self.base+"/plan") as r: body=r.read().decode()
        self.assertIn("<details>",body);self.assertIn("Complete an end-to-end portrait workflow test",body)
        s=engine.create_shoot(self.root,s["revision"],"Lifecycle","PRACTICE","HEADSHOT")
        with urlopen(self.base+"/shoot?id=shoot-001") as r: body=r.read().decode()
        self.assertIn("Practice",body);self.assertIn("Captured images",body);self.assertIn("2-star images",body);self.assertIn("life current",body)
    def test_host_origin_and_bad_requests_rejected(self):
        c = http.client.HTTPConnection("127.0.0.1", self.httpd.server_port); c.request("GET", "/", headers={"Host":"example.com"}); self.assertEqual(400, c.getresponse().status); c.close()
        c = http.client.HTTPConnection("127.0.0.1", self.httpd.server_port); c.request("POST", "/task/add", body="x", headers={"Host":"127.0.0.1:%s" % self.httpd.server_port,"Origin":"https://bad","Content-Type":"application/x-www-form-urlencoded"}); self.assertEqual(403, c.getresponse().status); c.close()
        for headers in ({"Content-Type":"application/json"},{"Content-Type":"application/x-www-form-urlencoded","Content-Length":str(server.MAX_BODY+1)}):
            headers["Host"]="127.0.0.1:%s" % self.httpd.server_port; c=http.client.HTTPConnection("127.0.0.1",self.httpd.server_port); c.request("POST","/task/add",body="x",headers=headers); self.assertEqual(303,c.getresponse().status);c.close()
    def test_cli_validation_and_mutation(self):
        result = subprocess.run(["python3","portrait_tracking.py","validate","--root",str(self.root)], cwd=REPOSITORY, text=True, capture_output=True); self.assertEqual(0,result.returncode,result.stderr)
        result = subprocess.run(["python3","portrait_tracking.py","add-task","--root",str(self.root),"--revision","1","--title","CLI","--phase","operations"], cwd=REPOSITORY,text=True,capture_output=True); self.assertEqual(0,result.returncode,result.stderr)

if __name__ == "__main__": unittest.main()
