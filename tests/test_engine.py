import copy
import json
import shutil
import tempfile
import unittest
from pathlib import Path
from unittest import mock

import engine


REPOSITORY = Path(__file__).parents[1]


class EngineTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.root = Path(self.temp.name) / "tracker"
        shutil.copytree(REPOSITORY / "fixtures" / "new-tracker", self.root)

    def tearDown(self):
        self.temp.cleanup()

    def state(self):
        return engine.read(self.root)

    def add_shoot(self, shoot_id="shoot-1", shoot_type="CLEAN_HEADSHOT"):
        return engine.add_shoot(self.root, self.state()["revision"], shoot_id, "Portrait <study>", shoot_type,
                                "Subject", "2026-10-24", "2026-11-05")

    def test_valid_initial_state(self):
        state = self.state()
        self.assertEqual(1, state["schemaVersion"])
        self.assertEqual("2026-11-30", state["programme"]["preparationDeadline"])
        self.assertEqual("2026-12-01", state["programme"]["blackout"]["start"])

    def test_invalid_state_rejected(self):
        state = self.state()
        state["revision"] = 0
        with self.assertRaises(ValueError):
            engine.validate(state)
        with self.assertRaises(engine.EngineError):
            engine.read(REPOSITORY / "fixtures" / "invalid-december-obligation")

    def test_atomic_failure_preserves_previous_file(self):
        before = (self.root / engine.STATE_FILE).read_bytes()
        with mock.patch("engine._atomic_write", side_effect=OSError("simulated disk failure")):
            with self.assertRaises(engine.EngineError):
                engine.record_activity(self.root, 1, "This must not persist")
        self.assertEqual(before, (self.root / engine.STATE_FILE).read_bytes())

    def test_initialisation_refuses_overwrite(self):
        before = (self.root / engine.STATE_FILE).read_bytes()
        with self.assertRaises(engine.EngineError):
            engine.initialise(self.root)
        self.assertEqual(before, (self.root / engine.STATE_FILE).read_bytes())

    def test_path_traversal_rejected(self):
        with self.assertRaises(ValueError):
            engine.contained_path(self.root, "../outside.txt")
        self.add_shoot()
        with self.assertRaises(engine.EngineError):
            engine.update_shoot(self.root, 2, "shoot-1", {"references": ["../../secret.raw"]})

    def test_forward_transitions_are_controlled(self):
        self.add_shoot()
        with self.assertRaises(engine.EngineError):
            engine.transition_shoot(self.root, 2, "shoot-1", "BACKED_UP")
        state = engine.transition_shoot(self.root, 2, "shoot-1", "SHOT")
        self.assertEqual("SHOT", state["shoots"][0]["stage"])
        self.assertEqual("PLANNED", state["history"][-1]["previousState"])

    def test_corrective_transition_requires_reason(self):
        self.add_shoot()
        engine.transition_shoot(self.root, 2, "shoot-1", "SHOT")
        with self.assertRaises(engine.EngineError):
            engine.transition_shoot(self.root, 3, "shoot-1", "PLANNED")
        state = engine.transition_shoot(self.root, 3, "shoot-1", "PLANNED", "Date needs replanning")
        self.assertEqual("PLANNED", state["shoots"][0]["stage"])
        self.assertEqual("Date needs replanning", state["history"][-1]["reason"])

    def test_december_blackout_dates_rejected_without_change(self):
        before = (self.root / engine.STATE_FILE).read_bytes()
        with self.assertRaises(engine.EngineError):
            engine.add_shoot(self.root, 1, "bad", "December shoot", "OTHER", planned_date="2026-12-12")
        self.assertEqual(before, (self.root / engine.STATE_FILE).read_bytes())
        self.add_shoot()
        with self.assertRaises(engine.EngineError):
            engine.update_shoot(self.root, 2, "shoot-1", {"deliveryDeadline": "2026-12-02"})
        with self.assertRaises(engine.EngineError):
            engine.add_action(self.root, 2, "bad-action", "Hidden December task", "2026-12-20")

    def test_hidden_december_obligation_warning(self):
        self.add_shoot()
        state = engine.update_shoot(self.root, 2, "shoot-1", {"promisedImages": 3, "deliveryDeadline": "2027-01-03"})
        warnings = engine.planning_warnings(state)
        self.assertEqual(1, len(warnings))
        self.assertIn("no work is expected during December", warnings[0])

    def test_culling_invariants(self):
        self.add_shoot()
        counts = {"total": 100, "reject": 20, "pick": 30, "stars2": 15, "stars3": 8, "stars4": 3, "stars5": 1}
        passes = {key: {"minutes": 10, "completedAt": "2026-10-25T08:00:00Z"} for key in ("technical", "comparison", "story")}
        state = engine.record_culling(self.root, 2, "shoot-1", counts, passes)
        self.assertEqual(3, state["shoots"][0]["culling"]["stars4"])
        counts["stars4"] = 9
        with self.assertRaises(engine.EngineError):
            engine.record_culling(self.root, 3, "shoot-1", counts, passes)
        counts.update({"stars4": 3, "reject": 90})
        with self.assertRaises(engine.EngineError):
            engine.record_culling(self.root, 3, "shoot-1", counts, passes)

    def test_delivery_prerequisites_and_human_override(self):
        self.add_shoot()
        state = self.state()
        state["shoots"][0]["stage"] = "READY_TO_DELIVER"
        engine._atomic_write(self.root / engine.STATE_FILE, state)
        with self.assertRaises(engine.EngineError):
            engine.transition_shoot(self.root, 2, "shoot-1", "DELIVERED")
        state = engine.transition_shoot(self.root, 2, "shoot-1", "DELIVERED", override_reason="Historical test record; delivery was already confirmed externally")
        self.assertEqual("DELIVERED", state["shoots"][0]["stage"])
        self.assertIn("overrideReason", state["history"][-1])
        self.assertTrue(state["shoots"][0]["deliveryOverride"])

    def test_readiness_derivation(self):
        ready = engine.read(REPOSITORY / "fixtures" / "ready-for-january")
        result = engine.readiness(ready, "2026-11-30")
        self.assertTrue(result["readyForJanuary"]["ready"])
        self.assertFalse(result["clientSearchActive"]["ready"])
        ready["programme"]["clientSearchActivated"] = True
        engine.validate(ready)
        self.assertTrue(engine.readiness(ready, "2027-01-09")["clientSearchActive"]["missing"])
        for item in ready["januaryReadiness"]:
            item.update({"complete": True, "completedAt": "2027-01-08T10:00:00Z"})
        self.assertTrue(engine.readiness(ready, "2027-01-09")["clientSearchActive"]["ready"])

    def test_stale_revision_rejected(self):
        engine.record_activity(self.root, 1, "First update")
        before = (self.root / engine.STATE_FILE).read_bytes()
        with self.assertRaises(engine.StaleRevision):
            engine.record_activity(self.root, 1, "Stale update")
        self.assertEqual(before, (self.root / engine.STATE_FILE).read_bytes())

    def test_history_is_append_only_for_mutations(self):
        original = self.state()["history"]
        state = engine.record_activity(self.root, 1, "Backups verified", "Two independent copies checked", "2026-10-10T09:00:00Z")
        self.assertEqual(original, state["history"][:-1])
        self.assertEqual("ACTIVITY_RECORDED", state["history"][-1]["eventType"])

    def test_software_evaluation(self):
        state = engine.record_software_evaluation(self.root, 1, "Affinity", "Retouching", "workflow-old", "2026-10-14",
                                                  "Export and colour round trip succeeded", "Keyboard shortcuts differ", "KEEP", "Stable enough for November")
        affinity = state["software"][1]
        self.assertEqual("OPERATIONAL", affinity["status"])
        self.assertEqual("KEEP", affinity["evaluations"][0]["decision"])

    def test_offer_change_requires_evidence(self):
        with self.assertRaises(engine.EngineError):
            engine.record_client_event(self.root, 1, "change-1", "OFFER_CHANGE", "2027-01-20", "Offer", evidence="")
        state = engine.record_client_event(self.root, 1, "change-1", "OFFER_CHANGE", "2027-01-20", "Offer",
                                           notes="Shorter session", evidence="Three enquiries asked for a shorter option")
        self.assertEqual(1, len(state["clientSearch"]))

    def test_deterministic_markdown_export(self):
        state = engine.read(REPOSITORY / "fixtures" / "workflow-test-shoot")
        first = engine.export_markdown(state, "2026-10-15")
        second = engine.export_markdown(copy.deepcopy(state), "2026-10-15")
        self.assertEqual(first, second)
        self.assertIn("# Portrait Photography Relaunch — Status", first)
        self.assertIn("December blackout", first)


if __name__ == "__main__":
    unittest.main()
