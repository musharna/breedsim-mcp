"""Rescue test wrapper around breedsim-mcp's agent_qa harness (run.py @dad11d7).

Same arms, isolation, validity and leak handling; three changes: questions come
from this directory, the prompt is the question alone (no answer format). run.py's accuracy columns are still written (its preflight needs the scorer)
but are not used: score_spread.py scores replies after the sweep.
"""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import run  # noqa: E402

run.HERE = HERE.parent
run.PROMPT = "{question}"
run.SERVER = "breedsim-mcp==0.7.0"  # latest on PyPI, checked 2026-12-02

if __name__ == "__main__":
    run.main()
