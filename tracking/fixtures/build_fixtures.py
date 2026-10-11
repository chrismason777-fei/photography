#!/usr/bin/env python3
"""Rebuild clean schema-v3 fixtures through the canonical engine."""
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).parents[1]))
import engine

ROOT = Path(__file__).parent
NAMES = ("new-tracker", "workflow-test-shoot", "partially-culled-shoot", "delivered-portfolio-shoot", "ready-for-january", "invalid-december-obligation")

def main():
    for name in NAMES:
        root = ROOT / name
        path = root / engine.STATE_FILE
        state = engine.initial_state()
        engine.validate(state)
        engine._atomic_write(path, state)
    root = ROOT / "workflow-test-shoot"
    state = engine.add_shoot(root, 1, "fixture-shoot", "Fixture session", "OTHER", planned_date="2026-12-15")
    engine.transition_shoot(root, state["revision"], "fixture-shoot", "SHOT")

if __name__ == "__main__": main()
