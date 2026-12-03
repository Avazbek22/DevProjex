# Engineering log of the agent benchmarks

This is the working record behind the [benchmark results](../README.md): one file per day on which
a measurement decided something about the DevProjex MCP server. Each file says what was measured,
on which commits, what the numbers were, which changes were kept, which were rolled back, and why.

The purpose is practical. An idea that already failed should not be tried again without new
evidence, and a change that worked should not be undone by accident.

**Looking for the results of the current release?** They are on the
[results page](../README.md). The entries here describe development builds on the day they were
measured, and many of them describe a problem that a later entry fixed.

Related pages:

- [Methodology.md](../Methodology.md): how a session is run, what each number means, and how to
  read the tables of this log.
- [Benchmark-History.md](../../Benchmark-History.md): the September 2026 series told as a narrative,
  with the agents' and the judge's words quoted verbatim.
- [Ranking.md](../../Ranking.md): the frozen ranking protocol and every result measured with it.
- [Benchmarks.md](../../Benchmarks.md): scan and pipeline timings, measured without a model.
- [tools/AgentBenchmark](../../../tools/AgentBenchmark/README.md): the stand that reproduces the
  November series from a checkout.

## By topic

What was tried, what became of it, and the entry that holds the numbers.

### Measuring

| What was tried | Result | Entry |
|---|---|---|
| Characters divided by four as the token estimate | Kept: within about 5% of two tokenizers | [2026-08-29](2026-08-29.md) |
| A ranking protocol frozen before its first run | Kept as the gate for every change to dependency facts | [2026-09-07](2026-09-07.md) |
| Two servers in one session, tokens estimated from characters | Replaced by one server per session, the client's own token counts and a judge that reads both orders | [2026-09-12](2026-09-12.md), [2026-09-13](2026-09-13.md) |
| A timing gate for ranking changes | Replaced: it changed its verdict on identical code | [2026-09-11](2026-09-11.md) |
| The first keys and the first judge | Corrected: keys checked against the code, a judge that counts only contradictions with the key | [2026-11-08](2026-11-08.md) |
| Codex CLI as a second client, replay of recorded calls without a model, evidence for missed paths | Kept in the stand | [2026-11-10](2026-11-10.md) |
| The same build measured twice | Spread recorded; thresholds smaller than it were dropped | [2026-11-12](2026-11-12.md) |
| Claude Code's own file tools as a side | Kept in the stand | [2026-11-14](2026-11-14.md) |

### Tool list and descriptions

| What was tried | Result | Entry |
|---|---|---|
| Tool schemas without the keyword that made the client drop `get_file` (#342) | Kept | [2026-09-10](2026-09-10.md) |
| A smaller tool catalog and instructions that depend on the number of roots (#399, #401) | Kept | [2026-09-13](2026-09-13.md) |
| `related_files` described by the questions it answers (#505) | Merged without a measured effect | [2026-11-08](2026-11-08.md) |
| Renaming `related_files` (#507) | Closed: no gain, and it breaks clients that allow the tool by name | [2026-11-08](2026-11-08.md) |
| `list_projects` not needed with one root (#544) | Kept | [2026-11-10](2026-11-10.md) |
| Parameters published only on the tools where they apply (#546) | Kept | [2026-11-12](2026-11-12.md) |
| The reduced tool set as the default (#550) | Kept | [2026-11-14](2026-11-14.md) |

### Search

| What was tried | Result | Entry |
|---|---|---|
| The path written once per file in search output (#366) | Kept | [2026-09-11](2026-09-11.md) |
| Notices once per session and a cap on search output (#347) | Kept for the cap | [2026-09-11](2026-09-11.md) |
| Declaration headers per file and stored results (#387) | Kept | [2026-09-11](2026-09-11.md) |
| The first declaration body inside a search result (#403) | Kept | [2026-09-13](2026-09-13.md) |
| A body limit of 3,000 characters | Rolled back; 1,800 characters kept (#415) | [2026-09-15](2026-09-15.md) |
| Declaration search over MCP with name parsing (#457) | Kept | [2026-09-29](2026-09-29.md) |
| Comment hits and members of large declarations (#547) | Kept | [2026-11-12](2026-11-12.md) |
| Several declaration bodies in one response; never the same lines twice | Dropped on counts, not built | [2026-11-14](2026-11-14.md) |

### Reading files and trees

| What was tried | Result | Entry |
|---|---|---|
| Batched reads of several files and ranges (#331) | Kept | [2026-09-08](2026-09-08.md) |
| A ready batched call printed after a search (#502) | Merged; the printed call was not used | [2026-11-08](2026-11-08.md) |
| A `Tests for this file:` line in `get_file` (#503) | Kept: agents follow it | [2026-11-08](2026-11-08.md) |
| The structure of a long file in place of its text (#516, #518) | Kept | [2026-11-09](2026-11-09.md) |
| Small folders expanded in `get_tree` (#519) | Closed: the listing turned into extra reads | [2026-11-09](2026-11-09.md) |
| Tree depth counted from the requested path (#533) | Kept | [2026-11-10](2026-11-10.md) |
| Batch reads that return structure for what does not fit (#545) | Kept after a repeat run | [2026-11-12](2026-11-12.md) |

### Dependencies and ranking

| What was tried | Result | Entry |
|---|---|---|
| Ranking by global importance | Stays experimental; `focus-v1` passes its gates | [2026-09-07](2026-09-07.md) |
| C# generic-call evidence and the entry-point role (#367) | Kept | [2026-09-10](2026-09-10.md), [2026-09-11](2026-09-11.md) |
| Python module constants in the dependency engine | Rolled back: ranking regressed | [2026-09-11](2026-09-11.md) |
| Dependency facts for twelve languages (#392) | Kept | [2026-09-12](2026-09-12.md) |
| Dependency configuration read from the project in narrowed views (#488, #491) | Kept | [2026-11-07](2026-11-07.md) |
| A change focus in `related_files` (#508) | Closed | [2026-11-08](2026-11-08.md) |
| Faster dependency indexing (#517, #520) | Kept; four other candidates rejected | [2026-11-09](2026-11-09.md) |
| The `Exported by:` line for package manifests (#534) | Kept | [2026-11-10](2026-11-10.md) |

### Runtime

| What was tried | Result | Entry |
|---|---|---|
| .NET 11 in place of .NET 10 | Not done: no gain that would pay for a larger executable and a slower search | [2026-11-14](2026-11-14.md) |

## By date

| Day | Subject |
|---|---|
| [2026-08-29](2026-08-29.md) | Token estimate calibrated against cl100k and o200k; divisor 4 kept |
| [2026-09-07](2026-09-07.md) | Scan speed against Repomix; frozen ranking protocol: importance ranking stays experimental, `focus-v1` passes its gates |
| [2026-09-08](2026-09-08.md) | First hands-on comparison with Repomix; the defect list fixed in #308 and #331 |
| [2026-09-09](2026-09-09.md) | Ranking and dependency facts checked against the code; three defects confirmed (#338) |
| [2026-09-10](2026-09-10.md) | First blind runs; `get_file` hidden by its schema and the redactor breaking code, both fixed in #342 |
| [2026-09-11](2026-09-11.md) | The task profile decides which tool is cheaper; whole-file reads explained; Python constants rolled back; the ranking timing gate replaced |
| [2026-09-12](2026-09-12.md) | Unused capabilities, silent truncation and "tokens" that were characters divided by four; #391 and #392 |
| [2026-09-13](2026-09-13.md) | One server per session; lighter tool catalog; first declaration body in search results |
| [2026-09-15](2026-09-15.md) | Declaration body limit set to 1,800 characters |
| [2026-09-29](2026-09-29.md) | Release QA runs on four task sets; #457 |
| [2026-09-30](2026-09-30.md) | Final 5.2 series: eleven tasks, eight repositories |
| [2026-11-07](2026-11-07.md) | #488 and #491 for narrowed views; check before release; v5.2.2 against master and Repomix on fourteen tasks |
| [2026-11-08](2026-11-08.md) | #502, #503 and #505 measured; #507 and #508 closed; keys and judge corrected; #509 to #513 measured |
| [2026-11-09](2026-11-09.md) | #516 and #518 kept, #519 closed; blind run on rich and FluentValidation; #517 and #520 |
| [2026-11-10](2026-11-10.md) | `get_tree` depth from the requested path (#533) and the `Exported by:` line (#534) measured and kept; new ranking baseline; first Codex CLI series on the 5.2 release, v5.2.2 and Repomix 1.19.0; keys checked, missed paths classified, `list_projects` made optional (#544) |
| [2026-11-12](2026-11-12.md) | Batch reads that return structure (#545), measured twice with Codex CLI; a lighter catalog (#546) and comment hits with structure members (#547), measured without a model and in one series of three builds; the same build measured twice; all eighteen tasks with Claude Haiku on the 5.2 release, v5.2.2 and Repomix 1.19.0 |
| [2026-11-14](2026-11-14.md) | The tools and parameters agents use, counted over 965 recorded sessions; the reduced tool set as the default (#550); four sides with Claude Haiku on 12 November: `1f90ac4b`, the 5.2 release, Repomix 1.19.0 and the client's built-in tools; the same code on .NET 10 and .NET 11 |

## How the days connect

1. **Measure without a model first** (29 August, 7 September). The token estimate and the ranking
   protocol were fixed before any agent ran, so later changes to dependency facts had a gate.
2. **Watch an agent** (8 September). The pilot produced the first defect list; its fix, batched
   reads, caused the first blocker two days later.
3. **Blind runs and their blockers** (10 September). A schema keyword hid `get_file`; the redactor
   broke code. Both were fixed the same day, and the paired run showed DevProjex needed more calls.
4. **Where the calls go** (11 September). Cost depends on the task profile; whole-file reads are
   decided right after a result, so changes moved into result text.
5. **The measuring tools were wrong** (12 September). "Tokens" were characters divided by four and
   paired sessions were not independent; from 13 September every series uses one server per
   session and the client's own token counts.
6. **Levers that remove whole turns** (13 to 15 September). A lighter catalog and the declaration
   body in search; the body size was set by sessions, not by size statistics.
7. **Release checks** (29 and 30 September). Each run fixed what the previous one found; the final
   series gave the published 5.2 numbers. The stand was then lost to a `%TEMP%` cleanup and
   rebuilt from the session log on 7 October.
8. **Honest answers in narrowed views** (7 November). #488 and #491, then a check before release
   that turned agent complaints into #494 to #500, then the fourteen-task baseline.
9. **More facts and lists do not help** (8 November). Hints were not followed, lists were copied;
   the keys and the judge were corrected, and the real complaints led to #509 to #513.
10. **Replace content, test on unseen code** (9 November). The large-file structure kept, the
    expanded tree dropped, and the gains confirmed on two repositories never used before.
11. **Fixes from the analysis, measured** (10 November). The tree depth and package manifest
    fixes removed empty subtrees and found the manifest in every session, without adding reads;
    the first series run from `tools/AgentBenchmark`.
12. **A second client** (10 November). The stand gained Codex CLI arms. On the same tasks Codex
    makes fewer than half of the calls Claude Haiku makes. Its first series placed v5.2.2 ahead
    of the 5.2 release in named files and far ahead of Repomix in calls and context. Most
    required paths that an answer missed had been shown by the server.
13. **A difference measured twice** (12 November). Batch reads that return structure removed
    repeated requests and most tool errors. The first series also showed fewer named files; ten
    new sessions per task, judged against thresholds set beforehand, did not.
14. **The same build measured twice** (12 November). A lighter catalog and member lists were
    checked on recorded calls first, then in one series of three builds. Two thresholds were
    crossed by less than the difference between two runs of one build.
15. **Three sides with Claude** (12 November). All eighteen tasks on the 5.2 release, v5.2.2 and
    Repomix 1.19.0, with the judge. Haiku asks for one file per call, so the batch changes
    measured with Codex hardly appear, and most answers ask for the places that use a name.
16. **Publish what agents use** (12 to 14 November). Over 965 recorded sessions three tools and
    five filters were hardly ever called, so the reduced tool set became the default and the
    first request of a session lost 3,505 tokens. Four sides with Claude followed: `1f90ac4b`
    named the most required files and used the fewest context tokens, 28.8% fewer than
    Repomix and 9.4% fewer than the 5.2 release, short of the bar of 50% and 25% set for the
    run. The client's own file tools needed more calls and left two tasks unanswered.
17. **A runtime measured before a decision** (14 November). The same code on .NET 10 and
    .NET 11: a little less processor time, no less memory, a larger executable and a slower
    interface search. The move was not made.

## Rules established by these runs

1. **Put the fact into the response the agent already reads.** A ready batched `get_file` call was
   offered 54 times and used 0 times; `symbols=true` appears in 11 of 263 searches. Facts placed in
   a response are used: the `Tests for this file:` line led to a read of a listed test 10 times
   in 33, and the `Imports:` line was followed 10 times in one task.
2. **Every list in a response becomes a to-do list.** Affected-file sections, dependent lists and
   expanded folder listings were copied into answers or read file by file (2026-11-08,
   2026-11-09). Add a list only if every entry is something the agent should act on.
3. **Calls cost more than characters.** One call resends 28 to 34 thousand tokens of accumulated
   context on average. A change that shortens responses but adds calls loses.
4. **Compare against the exact base commit and count the mechanism.** Count how often the change
   actually fired (maps shown, hints followed, tree calls in a row), so that a total that moved
   for other reasons is not credited to the change.
5. **Check the measuring tools first.** Keys, judge rules and scoring scripts were wrong several
   times (2026-09-29, 2026-11-08). Every surprising result in this log was checked against the
   code before a decision was taken.
6. **Repeat a surprising difference before acting on it.** On 2026-11-12 one build named 139 of
   150 required files against 147 over five sessions per task. Ten new sessions per task, with
   thresholds fixed before the run, gave 121 of 130 against 119. Decide on the new sessions
   only; numbers pooled with the first run repeat the difference that prompted the second.
7. **Measure the same build twice before choosing a threshold.** On 2026-11-12 two series of ten
   sessions per task on one build differed by 18 calls in one task and by 20 in total. A
   threshold of 10 calls per task was crossed by spread alone.
8. **Measure a change with the client it is for.** Codex CLI sends several files in one
   `get_file` call and makes about six calls per session; Claude Haiku asks for one file per call
   and makes about seventeen. A catalog 5,259 characters shorter gave about 400 tokens per call
   with Codex; with Claude the first request of a session was 3,766 tokens larger for a tool
   list 8,701 characters longer.
9. **A saving per request is not a saving per run.** On 2026-11-12 the default catalog made
   every request 3,505 tokens lighter, and its 18 sessions made 328 requests where those of `059f95af` had
   made 296; the total did not fall. Read the request and the run separately.
10. **Set a percentage bar against a measured spread.** The same two builds, run twice in one
    day with one session per task, moved by 5.0% and by 15.7% in context tokens. A bar closer
    than that cannot be read from one session per task.
