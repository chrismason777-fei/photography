import copy
import datetime
import json
from pathlib import Path
import tempfile
import threading
import unittest
from urllib.request import urlopen
from unittest import mock

import engine
import server


class DueItemTests(unittest.TestCase):
    def test_due_projection_excludes_completed_invalid_future_and_delivered(self):
        state = engine.initial_state()
        state["schemaVersion"] = 4
        state["tasks"] = [dict(engine._task(str(i), "Synthetic task", "operations", due), status=status)
            for i, due, status in ((0, "2026-10-27", "NOT_STARTED"), (1, "2026-10-28", "IN_PROGRESS"),
                (2, "2026-10-29", "NOT_STARTED"), (3, "2026-10-28", "COMPLETED"), (4, "", "BLOCKED"), (5, "bad", "BLOCKED"))]
        state["prospects"] = [dict(id="p1", name="Synthetic prospect", followUpDate="2026-10-28", status="NEW"),
                              dict(id="p2", name="Closed", followUpDate="2026-10-27", status="CLOSED")]
        state["shoots"] = [dict(engine.new_shoot("s" + str(i), "Synthetic delivery", "CLIENT", "HEADSHOT", delivery_deadline="2026-10-28"), stage=stage, deliveryStatus=status)
                          for i, stage, status in ((0, "ARCHIVED", "PREPARING"), (1, "DELIVERED", "DELIVERED"), (2, "EDITING", "DELIVERED"))]
        before = copy.deepcopy(state)
        # The projection tolerates malformed dates; persisted reads validate the full schema first.
        with mock.patch.object(engine, "_require"):
            result = engine.due_items(state, datetime.date(2026, 10, 28))
        self.assertEqual({"0", "1", "p1", "s0"}, {item["id"] for item in result["items"]})
        self.assertEqual(before, state)
        self.assertEqual({"id", "record_type", "title", "due_date"}, set(result["items"][0]))

    def test_readonly_http_summary_never_writes_or_exposes_full_records(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            engine.initialise(root)
            engine.migrate_to_v4(root)
            state = engine.read(root)
            engine.add_task(root, state["revision"], "Synthetic due task", "operations", "2026-01-01", "PRIVATE NOTES NOT IN API")
            before = (root / "tracker.json").read_bytes()
            httpd = server.make_server(root, 0)
            thread = threading.Thread(target=httpd.serve_forever, daemon=True); thread.start()
            try:
                result = json.loads(urlopen("http://127.0.0.1:%d/api/due-items" % httpd.server_port).read())
                self.assertTrue(any(item["title"] == "Synthetic due task" for item in result["items"]))
                self.assertNotIn("PRIVATE NOTES", json.dumps(result))
                self.assertEqual(before, (root / "tracker.json").read_bytes())
            finally:
                httpd.shutdown(); thread.join(); httpd.server_close()
