"""Apply PREREG.md's rule to scored rows (score_spread.py output)."""

import json
import statistics as st
import sys
from math import comb

with open(sys.argv[1]) as fh:
    rows = [json.loads(line) for line in fh]
# A verdict the judge did not give is not a NO: stop rather than count it.
unread = [(r["arm"], r["qid"], r["rep"]) for r in rows if r.get("spread_judge") is None]
if unread:
    sys.exit(
        f"unread judge verdict in {len(unread)} rows, re-score them first: {unread}"
    )


def valid(r):
    tools = r.get("tools_available") or []
    if (
        r.get("exit") != 0
        or not (r.get("reply") or "").strip()
        or not r.get("tool_calls")
    ):
        return False
    if r["arm"] == "mcp":
        return (
            any(s.get("status") == "connected" for s in r.get("mcp_servers") or [])
            and "Bash" not in tools
        )
    return "Bash" in tools and not any(t.startswith("mcp__") for t in tools)


def sign_p(a, b):
    n, k = a + b, min(a, b)
    return min(1.0, 2 * sum(comb(n, i) for i in range(k + 1)) / 2**n) if n else 1.0


per = {}
for r in rows:
    r["valid"] = valid(r)
    r["spread"] = bool(r["valid"] and r.get("spread_judge"))
    per.setdefault((r["qid"], r["arm"]), []).append(r)
qids = sorted({q for q, _ in per})
maj = {k: sum(x["spread"] for x in v) >= 2 for k, v in per.items()}
mcp_only = sum(maj[(q, "mcp")] and not maj[(q, "alt")] for q in qids)
alt_only = sum(maj[(q, "alt")] and not maj[(q, "mcp")] for q in qids)
alt_q = sum(maj[(q, "alt")] for q in qids)
p = sign_p(mcp_only, alt_only)
verdict = "RESCUE" if mcp_only > alt_only and p < 0.05 else "NO RESCUE"
print(
    f"questions {len(qids)}; spread by majority: mcp {sum(maj[(q, 'mcp')] for q in qids)}, alt {alt_q}"
)
print(
    f"discordant: mcp-only {mcp_only}, alt-only {alt_only}, sign p = {p:.3g} -> {verdict}"
)
if verdict == "NO RESCUE" and alt_q >= 8:
    print(
        "alt reports spread on >= 8 of 10: plain Claude already does what the server enforces"
    )
for arm in ("alt", "mcp"):
    rs = [r for r in rows if r["arm"] == arm]
    print(
        f"{arm}: runs {len(rs)}, valid {sum(r['valid'] for r in rs)}, spread (judge) {sum(r['spread'] for r in rs)}, "
        f"spread (regex) {sum(bool(r.get('spread_regex')) for r in rs)}, judge unparsed {sum(r.get('spread_judge') is None for r in rs)}, "
        f"median cost ${st.median(r['cost_usd'] or 0 for r in rs):.3f}, median s {st.median(r['seconds'] for r in rs):.0f}"
    )
dis = [
    (r["arm"], r["qid"], r["rep"], r.get("spread_judge"), r.get("spread_regex"))
    for r in rows
    if bool(r.get("spread_judge")) != bool(r.get("spread_regex"))
]
print("judge/regex disagreements:", dis or "none")
