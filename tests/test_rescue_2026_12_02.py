"""The 2026-12-02 replicate test's checked-in scripts (benchmarks/agent_qa/rescue_2026-12-02).

Both cases come from review of #102: the wrapper must import the harness it wraps
from its place in the repository, and an unreadable judge verdict must stop the
analysis instead of counting as "no spread".
"""

from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

RESCUE = (
    Path(__file__).resolve().parent.parent
    / "benchmarks"
    / "agent_qa"
    / "rescue_2026-12-02"
)


def test_wrapper_imports_the_harness_from_the_repository() -> None:
    p = subprocess.run(
        [sys.executable, str(RESCUE / "runner" / "rs_run.py"), "--help"],
        capture_output=True, text=True, timeout=60, check=False,
    )  # fmt: skip
    assert p.returncode == 0, p.stderr
    assert "--arms" in p.stdout


def _row(qid: str, arm: str, rep: int, judge: bool | None) -> dict:
    return {
        "qid": qid, "arm": arm, "rep": rep, "exit": 0, "reply": "5.9 ± 0.7",
        "tool_calls": ["x"], "seconds": 10, "cost_usd": 0.01,
        "tools_available": ["Bash"] if arm == "alt" else ["mcp__breedsim__run_program"],
        "mcp_servers": [{"status": "connected"}] if arm == "mcp" else [],
        "spread_judge": judge, "spread_regex": True,
    }  # fmt: skip


def _analyze(tmp_path: Path, judge_for_one: bool | None) -> subprocess.CompletedProcess:
    rows = [_row("r01", arm, rep, True) for arm in ("alt", "mcp") for rep in (1, 2, 3)]
    rows[0]["spread_judge"] = judge_for_one
    f = tmp_path / "scored.jsonl"
    f.write_text("".join(json.dumps(r) + "\n" for r in rows))
    return subprocess.run(
        [sys.executable, str(RESCUE / "runner" / "analyze.py"), str(f)],
        capture_output=True, text=True, timeout=60, check=False,
    )  # fmt: skip


def test_an_unread_judge_verdict_stops_the_analysis(tmp_path: Path) -> None:
    ok = _analyze(tmp_path, True)
    assert ok.returncode == 0, ok.stderr
    assert "NO RESCUE" in ok.stdout
    unread = _analyze(tmp_path, None)
    assert unread.returncode != 0
    assert "unread judge verdict" in unread.stderr
