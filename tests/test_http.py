import http.client
import shutil
import tempfile
import threading
import unittest
from pathlib import Path
from urllib.error import HTTPError
from urllib.parse import urlencode
from urllib.request import Request, urlopen

import engine
import server


REPOSITORY = Path(__file__).parents[1]


class HTTPTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.root = Path(self.temp.name) / "tracker"
        shutil.copytree(REPOSITORY / "fixtures" / "new-tracker", self.root)
        self.httpd = server.make_server(self.root, 0)
        self.thread = threading.Thread(target=self.httpd.serve_forever, daemon=True)
        self.thread.start()
        self.base = "http://127.0.0.1:%s" % self.httpd.server_port

    def tearDown(self):
        self.httpd.shutdown(); self.thread.join(timeout=3); self.httpd.server_close(); self.temp.cleanup()

    def get(self, path):
        with urlopen(self.base + path) as response:
            return response.status, response.read().decode()

    def post(self, path, values):
        request = Request(self.base + path, data=urlencode(values).encode(), method="POST",
                          headers={"Content-Type": "application/x-www-form-urlencoded"})
        with urlopen(request) as response:
            return response.status, response.geturl(), response.read().decode()

    def test_get_main_pages(self):
        for path, marker in (("/", "Dashboard"), ("/plan", "Hard blackout"), ("/shoots", "Add a shoot"),
                             ("/selection", "Portrait Selection v1"), ("/portfolio", "Portfolio readiness"),
                             ("/client-system", "Minimum client-system readiness"), ("/software", "darktable"),
                             ("/client-search", "not a general CRM"), ("/history", "Append-only")):
            status, body = self.get(path)
            self.assertEqual(200, status)
            self.assertIn(marker, body)

    def test_dashboard_uses_reference_palette_without_top_blackout_banner(self):
        _, body = self.get("/")
        self.assertIn("--accent:#226a43", body)
        self.assertIn("--line:#dce3dd", body)
        self.assertNotIn("<h2>December blackout</h2>", body)
        self.assertIn("Restore workflow tasks", body)
        self.assertIn('type="checkbox"', body)

    def test_action_checkbox_marks_task_done(self):
        _, url, body = self.post("/action/update", {"revision": "1", "actionId": "backup-catalogue", "complete": "1", "blocker": ""})
        self.assertIn("message=Saved", url)
        action = next(item for item in engine.read(self.root)["actions"] if item["id"] == "backup-catalogue")
        self.assertEqual("DONE", action["status"])
        self.assertIn('class="task done"', body)

    def test_culling_passes_render_as_checkboxes(self):
        engine.add_shoot(self.root, 1, "selection-test", "Selection test", "WORKFLOW_TEST")
        _, body = self.get("/shoot?id=selection-test")
        for name in ("technicalDone", "comparisonDone", "storyDone"):
            self.assertIn('name="%s"' % name, body)

    def test_html_escaping(self):
        engine.add_shoot(self.root, 1, "escape", "<script>alert(1)</script>", "OTHER")
        _, body = self.get("/shoots")
        self.assertIn("&lt;script&gt;alert(1)&lt;/script&gt;", body)
        self.assertNotIn("<script>alert(1)</script>", body)

    def test_successful_post_uses_engine(self):
        status, url, body = self.post("/shoot/add", {"revision": "1", "id": "headshot", "title": "Clean headshot", "type": "CLEAN_HEADSHOT", "subject": "A", "plannedDate": "2026-10-22", "deliveryDeadline": "2026-11-02"})
        self.assertEqual(200, status)
        self.assertIn("message=Saved", url)
        self.assertEqual("headshot", engine.read(self.root)["shoots"][0]["id"])
        self.assertIn("Clean headshot", body)

    def test_rejected_post_preserves_state(self):
        before = (self.root / engine.STATE_FILE).read_bytes()
        status, url, body = self.post("/shoot/add", {"revision": "1", "id": "bad", "title": "December", "type": "OTHER", "subject": "", "plannedDate": "2026-12-12", "deliveryDeadline": ""})
        self.assertEqual(200, status)
        self.assertIn("error=", url)
        self.assertIn("blackout", body)
        self.assertEqual(before, (self.root / engine.STATE_FILE).read_bytes())

    def test_stale_post_rejected(self):
        engine.record_activity(self.root, 1, "Update first")
        _, url, body = self.post("/activity", {"revision": "1", "summary": "Stale", "reason": ""})
        self.assertIn("error=", url)
        self.assertIn("stale form", body)

    def test_oversized_and_malformed_requests(self):
        connection = http.client.HTTPConnection("127.0.0.1", self.httpd.server_port)
        connection.request("POST", "/activity", body="x", headers={"Host": "127.0.0.1:%s" % self.httpd.server_port,
                           "Content-Type": "application/x-www-form-urlencoded", "Content-Length": str(server.MAX_BODY + 1)})
        response = connection.getresponse(); response.read()
        self.assertEqual(303, response.status)
        connection.close()
        connection = http.client.HTTPConnection("127.0.0.1", self.httpd.server_port)
        connection.request("POST", "/activity", body="not-form", headers={"Host": "127.0.0.1:%s" % self.httpd.server_port,
                           "Content-Type": "application/json"})
        response = connection.getresponse(); response.read()
        self.assertEqual(303, response.status)
        connection.close()
        self.assertEqual(1, engine.read(self.root)["revision"])

    def test_unexpected_host_and_origin_rejected(self):
        connection = http.client.HTTPConnection("127.0.0.1", self.httpd.server_port)
        connection.request("GET", "/", headers={"Host": "example.com"})
        response = connection.getresponse(); response.read(); self.assertEqual(400, response.status); connection.close()
        connection = http.client.HTTPConnection("127.0.0.1", self.httpd.server_port)
        connection.request("POST", "/activity", body=urlencode({"revision": 1, "summary": "No"}),
                           headers={"Host": "127.0.0.1:%s" % self.httpd.server_port, "Origin": "https://example.com",
                                    "Content-Type": "application/x-www-form-urlencoded"})
        response = connection.getresponse(); response.read(); self.assertEqual(403, response.status); connection.close()

    def test_export_is_markdown(self):
        with urlopen(self.base + "/export?date=2026-10-10") as response:
            self.assertEqual("text/markdown; charset=utf-8", response.headers["Content-Type"])
            self.assertIn("# Portrait Photography Relaunch", response.read().decode())


if __name__ == "__main__":
    unittest.main()
