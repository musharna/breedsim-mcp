# Rescue test: does breedsim-mcp's replicate rule reach the answer? (pre-registered 2026-12-02)

**Question.** Asked a natural question about a stochastic AlphaSimR program, with no
mention of replicates, seeds or uncertainty, does Claude report how much the result
varies between runs, with the server and without it?

**Why.** The 2026-10 benchmark tied (102 vs 99 of 102), but every question said "base
your answer on 50 replicates" and asked for a single number, so it could not test the
server's main claim: "it returns the spread over replicates, never a single stochastic run".

**Questions** (`questions.json`, frozen before any run): 10 designs reused from the
benchmark (q07-q14 long-term gain, q23 and q28 scheme difference), reworded as a breeder
would ask. Checked by assertion: no question mentions replicates, seeds, intervals or SD.

**Arms** (`runner/rs_run.py` wraps the benchmark's `run.py` @dad11d7, same isolation,
validity and leak rules): `alt` = Bash with R 4.5.3 + AlphaSimR 2.1.0, Read, WebSearch,
WebFetch; `mcp` = breedsim-mcp==0.7.0 only. Claude Opus 5.5, prompt = the question alone,
3 runs per question per arm (60 runs).

**Endpoint.** Per run: the reply quantifies run-to-run variation (SD or SE over replicates,
CI, ±, range across runs). Judged by `runner/score_spread.py`: a blind judge (Sonnet 5.5;
reply only, server and tool names masked; fixed prompt) is primary; a fixed regex is the
cross-check, and every judge/regex disagreement is listed. Scorer controls (8 planted
replies) passed before any run: judge 8/8; regex 7/8, its one miss a known limit (a
within-population SD reads as spread). An invalid run counts as not reporting spread.

**Rule.** A question counts as "reports spread" for an arm if at least 2 of its 3 runs do.
Paired over the 10 questions, exact two-sided sign test on the discordant questions:
- **RESCUE** if mcp-only > alt-only and p < 0.05 (needs at least 6 discordant, all mcp);
- **NO RESCUE** otherwise. If alt reports spread on at least 8 of 10 questions, plain
  Claude already does what the server enforces.
Reported, not deciding: per-run rates, cost and time per arm, and the regex version.

**Amendment before any run (2026-12-02):** the wrapper first replaced run.py's accuracy
scorer with a stub, which broke run.py's oracle preflight; the stub is removed, and the
accuracy columns it writes are unused.

**Pilot first.** r07 and r23, 1 run each, both arms (4 runs): checks the harness, the
server start and cost. Pilot runs are not part of the 60.

**Amendment, 2026-12-02, after the Opus result (NO RESCUE) and before any Haiku run:**
the same 10 questions, arms, prompt, scorer, analysis (`runner/analyze.py`) and rule,
re-run on Claude Haiku 5.5 (`--model claude-haiku-5-5`, results in `sweep-haiku/`). Why:
a safeguard matters most on a model that would not follow it unprompted, and only Opus
was tested. If Haiku is also NO RESCUE, the replicate rule adds nothing at either tier;
if RESCUE, it adds it on the small model only. No pilot (harness and server start proven).
