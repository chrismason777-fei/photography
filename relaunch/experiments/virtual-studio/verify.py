"""Run the current Phase 0.1 browser validation and comparison captures."""
import runpy
from pathlib import Path

root = Path(__file__).resolve().parent
runpy.run_path(str(root / 'verify-refinement.py'), run_name='__main__')
runpy.run_path(str(root / 'verify-touch.py'), run_name='__main__')
