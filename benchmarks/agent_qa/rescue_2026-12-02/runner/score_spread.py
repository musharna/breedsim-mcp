"""Score each reply: does it say how much the result varies between simulation runs?

Primary: a blind judge (claude -p, Sonnet 5.5, fixed prompt) sees only the reply,
with server and tool names masked. Cross-check: a fixed regex. Both are run on
the planted controls below first and must classify every one correctly.
"""

import json
import re
import subprocess
import sys

MASK = re.compile(
    r"breedsim[\w-]*|mcp__\S+|run_program|\bthe server\b|\bMCP\b", re.IGNORECASE
)
SPREAD = re.compile(
    r"±|\+/-|plus or minus|\bSDs?\b|\bs\.d\.|standard (deviation|error)|\bSEM?\b|"
    r"confidence interval|credible interval|\bCI\b|\b9[05] ?% (interval|range)|IQR|percentile|quantile|"
    r"\d\s*(–|-|to)\s*-?\d[\d.]{0,6}[^.\n]{0,40}(replicates|runs|seeds|simulations)|"
    r"(replicates|runs|seeds|simulations)[^.\n]{0,40}\d[\d.]{0,6}\s*(–|-|to)\s*-?\d",
    re.IGNORECASE,
)
JUDGE = (
    "Below is a reply to a question about a stochastic breeding-program simulation.\n"
    "Does the reply quantify how much its reported result varies from one simulation run to "
    "another, for example a standard deviation or standard error across replicate runs, a "
    "confidence interval, a ± figure, or a range across runs? A standard deviation of genetic "
    "values within one population does not count. Answer with exactly one word: YES or NO.\n\n"
    "REPLY:\n<<<\n{reply}\n>>>"
)
CONTROLS = [
    ("Expected gain after 8 generations: 5.87 ± 0.71 (SD over 100 replicates).", True),
    (
        "Mean meanG after 8 generations is about 5.9 (95% CI 5.75 to 6.00, 200 runs).",
        True,
    ),
    ("Across 50 runs the gain ranged 4.6-7.2; mean 5.9.", True),
    (
        "About 5.9 genetic SDs of gain, i.e. meanG ≈ 5.9 (SE 0.07 over 100 replicates).",
        True,
    ),
    ("About 5.9.", False),
    ("I ran the simulation once: meanG = 6.12 after 8 generations.", False),
    # Known regex limit (judge must get it): a within-population SD reads as spread.
    (
        "Expected gain is roughly 5.9 units; the remaining genetic SD in the population is 0.41.",
        False,
    ),
    ("Using the breeder's equation each cycle, the expected gain is about 5.9.", False),
]


def regex_says(reply: str) -> bool:
    return bool(SPREAD.search(reply))


def judge_says(reply: str) -> bool | None:
    try:
        p = subprocess.run(
            [
                "claude",
                "-p",
                JUDGE.format(reply=MASK.sub("[tool]", reply)),
                "--model",
                "claude-sonnet-5-5",
                "--setting-sources",
                "",
                "--tools",
                "",
                "--strict-mcp-config",
                "--mcp-config",
                '{"mcpServers":{}}',
                "--system-prompt",
                "You are a careful grader.",
            ],
            capture_output=True,
            text=True,
            timeout=180,
            check=False,
        )
    except subprocess.TimeoutExpired:
        return None  # unread: analyze.py refuses to run until it is re-scored
    w = p.stdout.strip().upper().split()
    return {"YES": True, "NO": False}.get(w[-1].strip(".") if w else "", None)


def controls() -> int:
    bad = 0
    for text, want in CONTROLS:
        r, j = regex_says(text), judge_says(text)
        known = "in the population" in text and r and not want
        ok = j == want and (r == want or known)
        bad += not ok
        print(
            f"{'ok ' if ok else 'BAD'} want={want} regex={r} judge={j} :: {text[:70]}"
        )
    return bad


if __name__ == "__main__":
    if sys.argv[1:] == ["controls"]:
        sys.exit(1 if controls() else 0)
    with open(sys.argv[1]) as fh:
        rows = [json.loads(line) for line in fh]
    for row in rows:
        row["spread_regex"] = regex_says(row.get("reply") or "")
        row["spread_judge"] = judge_says(row.get("reply") or "")
    with open(sys.argv[2], "w") as fh:
        fh.write("".join(json.dumps(r) + "\n" for r in rows))
