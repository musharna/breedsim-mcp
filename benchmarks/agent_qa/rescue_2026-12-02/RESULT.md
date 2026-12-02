# Result: NO RESCUE (2026-12-02)

Per-run verdicts, cost and time for both models: `runs.tsv`. The runner wraps
`../run.py` at commit dad11d7; replies and transcripts are not in the repository.
The runner here was fixed after review of #102: it now imports `../run.py` from this
folder (the sweep ran from a copy with `run.py` beside it), and `analyze.py` stops on an
unread judge verdict. Re-run on both sweeps' scored rows, it gives the same verdicts.

Rule as pre-registered (PREREG.md, hashes in SHA256SUMS before the sweep). 60 runs, all
valid, Claude Opus 5.5 served in all 60, $3.04 total.

| arm | runs reporting run-to-run spread (judge) | regex | median cost | median s |
|---|---|---|---|---|
| alt (Bash + R + AlphaSimR) | 30/30 | 30/30 | $0.050 | 23 |
| mcp (breedsim-mcp 0.7.0) | 30/30 | 30/30 | $0.050 | 17 |

Every question reports spread in both arms (10 vs 10, 0 discordant, sign p = 1). Plain
Claude already does what the server enforces: unprompted, it ran 200-500 replicates and
gave SD, SE or a range. Judge and regex agree on all 60.

Seen in spot checks, not scored: plain Claude often replicated over new founders and QTL
(a wider interval than the server's same-founder one), and some replies led with the
user's own seed's single run before the spread.

## Haiku 5.5 (amendment): also NO RESCUE

60 runs, Haiku served in all 60, $0.12 total. Spread reported (judge): alt 29/30, mcp 30/30;
by question 10 vs 10, 0 discordant, p = 1. Median cost $0.002 both; mcp 13 s vs alt 21 s.
alt's one miss (r10 rep 3) is a 1800 s timeout whose partial reply gave one run's numbers:
invalid, scored as no spread. One judge/regex disagreement (alt r07 rep 1, "middle 90% of
replicates fall between 3.9 and 7.5"): the judge's YES is right; the regex misses that wording.
