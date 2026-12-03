# DevProjex benchmark results: against Repomix and Claude Code's own tools

<!-- generated:summary -->
An AI coding agent used **40.9% and 28.8% fewer context tokens** with DevProjex than with Repomix in two blind runs of 18 code-understanding tasks. In the run that also measured Claude Code's own `Read`, `Grep` and `Glob` tools, the agent with DevProjex used 16.5% fewer context tokens than with those tools, made 27% fewer tool calls, and named 78 of the 84 required files against 64. Task by task, the agent used fewer tokens with DevProjex than with Repomix in 32 of 36 sessions.
<!-- /generated:summary -->

*Measured on 12 November 2026 with Claude Haiku 4.5 in Claude Code, on DevProjex builds `059f95af` and `1f90ac4b` (both are part of release 5.2.5) and Repomix 1.19.0.*

<!-- generated:chart-three-sides -->
<picture>
  <source media="(prefers-color-scheme: dark)" srcset="charts/three-sides-dark.svg">
  <img src="charts/three-sides-light.svg" width="880" alt="Run 2, 18 tasks. Context tokens: DevProjex 8.9M, Repomix 12.5M, Claude Code’s own tools 10.6M. Required files named, of 84: DevProjex 78, Repomix 66, Claude Code’s own tools 64. Tool calls: DevProjex 331, Repomix 374, Claude Code’s own tools 454.">
</picture>
<!-- /generated:chart-three-sides -->

<!-- generated:headline -->
| Context tokens, 18 tasks | DevProjex | Repomix | Claude Code's own tools | DevProjex against Repomix |
|---|---:|---:|---:|---:|
| Run 1 | **8.7M** | 14.8M | not measured | 40.9% fewer |
| Run 2 | **8.9M** | 12.5M | 10.6M | 28.8% fewer |
<!-- /generated:headline -->

**On this page:** [What was measured](#what-was-measured) · [Three sides](#three-sides-devprojex-repomix-claude-codes-own-tools) · [Two runs against Repomix](#two-runs-against-repomix) · [Which tasks gain the most](#which-tasks-gain-the-most) · [Quality of the answers](#quality-of-the-answers) · [Where the tokens go](#where-the-tokens-go) · [Scope](#scope-of-these-runs) · [Run it yourself](#run-it-yourself) · [Data](#data)

**Next to this page:** [how the benchmark is run](Methodology.md) · [the 18 tasks](Tasks.md) · [engineering log](engineering-log/README.md)

## What was measured

Each task is a question a developer asks about a repository they do not know: where a bug comes from, what a planned change touches, where a new feature belongs, what a commit changed. The agent explores the repository and answers with an explanation, the files to read or change, and the tests that cover them. It does not edit code.

The same agent answered every task three ways, one way per session:

| Side | What the agent can use |
|---|---|
| **DevProjex** | Only the DevProjex MCP server, with its default settings |
| **Repomix** | Only the Repomix 1.19.0 MCP server (`repomix --mcp`) |
| **Claude Code's own tools** | Only `Read`, `Grep` and `Glob`, with no MCP server |

Everything else is the same on every side: the model, the prompt, the limit of 40 turns, and the clone of the repository. A side is registered under a neutral name, so the agent does not know which product it is using. Every answer is scored against a key written from the repository code, and a blind judge compares answers in pairs as `Answer A` and `Answer B`.

There are 18 tasks on eight open-source repositories in six languages. Every task is in [Tasks.md](Tasks.md), with a link to its key.

<!-- generated:repositories -->
| Repository | Language | Version | Tracked files | Tasks |
|---|---|---|---:|---|
| [encode/httpx](https://github.com/encode/httpx) | Python | `0.28.1` | 125 | T1, T2, T3, N1 |
| [honojs/hono](https://github.com/honojs/hono) | TypeScript | `v4.13.7` | 486 | T4, T5, T6, N2, D1 |
| [serilog/serilog](https://github.com/serilog/serilog) | C# | `v4.3.0` | 282 | T7, T8 |
| [gin-gonic/gin](https://github.com/gin-gonic/gin) | Go | `v1.12.0` | 130 | G1 |
| [google/gson](https://github.com/google/gson) | Java | `gson-parent-2.14.0` | 311 | J1 |
| [tokio-rs/axum](https://github.com/tokio-rs/axum) | Rust | `axum-v0.8.9` | 490 | R1 |
| [Textualize/rich](https://github.com/Textualize/rich) | Python | `v14.3.4` | 553 | P1, P2 |
| [FluentValidation/FluentValidation](https://github.com/FluentValidation/FluentValidation) | C# | `12.2.0` | 296 | C1, C2 |
<!-- /generated:repositories -->

**Context tokens** are every input token the model processed during a session, cached input included. Each tool call sends the whole conversation to the model again, so this is the number that the cost of a session follows.

## Three sides: DevProjex, Repomix, Claude Code's own tools

Run 2 is the run with all three sides. The best value of each row is in bold.

<!-- generated:run-2 -->
| 18 sessions per side, run 2 | DevProjex | Repomix | Claude Code's own tools |
|---|---:|---:|---:|
| Context tokens | **8,868,513** | 12,456,603 | 10,625,527 |
| Tool calls | **331** | 374 | 454 |
| Required files named, of 84 | **78** | 66 | 64 |
| Required tests named, of 42 | **32** | 28 | 31 |
| Sessions that ran out of turns | **0** | **0** | 2 |
| Cost of the 18 sessions | **$2.41** | $3.34 | $2.67 |
| Session time, total | **1,057 s** | 1,231 s | 1,149 s |
| Tool output, characters | 1,154,039 | 1,751,250 | **1,105,865** |
| Tool errors | 2 | **0** | 5 |
| Named files that the key lists as unrelated | 11 | **10** | 11 |
| Named paths that do not exist | 5 | **1** | 5 |
<!-- /generated:run-2 -->

- **Against Repomix:** 28.8% fewer context tokens, 43 fewer tool calls, and 12 more of the required files.
- **Against Claude Code's own tools:** 16.5% fewer context tokens, 123 fewer tool calls, and 14 more of the required files.
- **Two sessions with Claude Code's own tools gave no answer.** In tasks T3 and C1 the agent reached the limit of 40 turns while it was still searching.

## Two runs against Repomix

Run 1 was made earlier the same day on DevProjex `059f95af`. Run 2 used `1f90ac4b`, the same server with a smaller default tool list. Repomix 1.19.0, the model, the tasks and the prompt did not change between the runs.

<!-- generated:run-1 -->
| 18 sessions per side, run 1 | DevProjex | Repomix |
|---|---:|---:|
| Context tokens | **8,729,849** | 14,780,675 |
| Tool calls | **311** | 434 |
| Required files named, of 84 | **72** | 67 |
| Required tests named, of 42 | **33** | 25 |
| Sessions that ran out of turns | 0 | 0 |
| Cost of the 18 sessions | **$2.37** | $3.62 |
| Session time, total | **957 s** | 1,299 s |
| Tool output, characters | **1,158,634** | 1,721,435 |
| Tool errors | 1 | **0** |
| Named files that the key lists as unrelated | **11** | 14 |
| Named paths that do not exist | 4 | **1** |
<!-- /generated:run-1 -->

Every dot below is one session. The blue dot is to the left of the grey one where the agent used fewer context tokens with DevProjex than with Repomix on that task.

<!-- generated:chart-per-task -->
<picture>
  <source media="(prefers-color-scheme: dark)" srcset="charts/per-task-dark.svg">
  <img src="charts/per-task-light.svg" width="880" alt="Context tokens of each of the 18 tasks with DevProjex and with Repomix. Run 1: fewer context tokens with DevProjex than with Repomix in 17 of 18 tasks. Run 2: fewer context tokens with DevProjex than with Repomix in 15 of 18 tasks.">
</picture>
<!-- /generated:chart-per-task -->

Each run has one session per task and side, and two runs of the same tool differ. With no change at all, the 18 Repomix sessions used 14.8M context tokens in run 1 and 12.5M in run 2. That is why this page gives both runs: the saving against Repomix was 40.9% in one and 28.8% in the other, and DevProjex used fewer tokens in 32 of the 36 sessions.

<details>
<summary>Run 1, task by task</summary>

<!-- generated:per-task-run-1 -->
| Task | Type | DevProjex | Repomix | Required files named, same order |
|---|---|---:|---:|---:|
| T1 httpx | bug localization | 0.34M, 15 calls | 0.27M, 17 calls | 1 / 1 of 1 |
| T2 httpx | change impact | 0.55M, 22 calls | 0.57M, 25 calls | 7 / 4 of 7 |
| T3 httpx | feature orientation | 0.83M, 27 calls | 1.01M, 22 calls | 2 / 3 of 4 |
| T4 hono | bug localization | 0.71M, 19 calls | 0.90M, 19 calls | 3 / 2 of 3 |
| T5 hono | change impact | 1.18M, 33 calls | 1.27M, 33 calls | 2 / 2 of 3 |
| T6 hono | feature orientation | 0.21M, 9 calls | 0.55M, 21 calls | 2 / 2 of 2 |
| T7 serilog | bug localization | 0.52M, 17 calls | 0.60M, 17 calls | 4 / 4 of 4 |
| T8 serilog | change impact | 0.79M, 23 calls | 1.03M, 24 calls | 10 / 10 of 10 |
| G1 gin | bug localization | 0.32M, 15 calls | 0.50M, 20 calls | 3 / 2 of 3 |
| J1 gson | dependency impact | 0.76M, 22 calls | 0.92M, 27 calls | 4 / 4 of 5 |
| R1 axum | change impact | 0.36M, 13 calls | 0.57M, 17 calls | 4 / 3 of 4 |
| N1 httpx | uncommitted change review | 0.20M, 11 calls | 0.91M, 27 calls | 3 / 3 of 3 |
| N2 hono | one-folder contract | 0.17M, 16 calls | 0.99M, 30 calls | 9 / 7 of 9 |
| D1 hono | commit review | 0.23M, 11 calls | 0.82M, 22 calls | 2 / 5 of 8 |
| P1 rich | change impact | 0.21M, 9 calls | 1.08M, 34 calls | 3 / 3 of 4 |
| P2 rich | where to change | 0.42M, 16 calls | 0.83M, 25 calls | 2 / 2 of 2 |
| C1 fluentvalidation | change impact | 0.47M, 15 calls | 1.21M, 33 calls | 8 / 8 of 9 |
| C2 fluentvalidation | where to change | 0.44M, 18 calls | 0.75M, 21 calls | 3 / 2 of 3 |
<!-- /generated:per-task-run-1 -->

</details>

<details>
<summary>Run 2, task by task</summary>

<!-- generated:per-task-run-2 -->
| Task | Type | DevProjex | Repomix | Claude Code's own tools | Required files named, same order |
|---|---|---:|---:|---:|---:|
| T1 httpx | bug localization | 0.17M, 10 calls | 0.45M, 19 calls | 0.40M, 13 calls | 1 / 1 / 1 of 1 |
| T2 httpx | change impact | 0.50M, 18 calls | 0.76M, 29 calls | 0.46M, 21 calls | 7 / 5 / 7 of 7 |
| T3 httpx | feature orientation | 0.80M, 29 calls | 0.93M, 26 calls | 1.03M, 42 calls | 2 / 3 / 0 of 4 |
| T4 hono | bug localization | 1.33M, 32 calls | 1.10M, 18 calls | 0.66M, 25 calls | 3 / 2 / 3 of 3 |
| T5 hono | change impact | 0.49M, 21 calls | 1.00M, 32 calls | 0.83M, 23 calls | 1 / 3 / 3 of 3 |
| T6 hono | feature orientation | 0.27M, 16 calls | 0.53M, 22 calls | 0.26M, 17 calls | 2 / 1 / 2 of 2 |
| T7 serilog | bug localization | 0.41M, 16 calls | 0.47M, 15 calls | 0.33M, 16 calls | 4 / 3 / 4 of 4 |
| T8 serilog | change impact | 0.56M, 19 calls | 0.64M, 17 calls | 0.81M, 30 calls | 10 / 10 / 10 of 10 |
| G1 gin | bug localization | 0.46M, 17 calls | 0.39M, 11 calls | 0.78M, 18 calls | 3 / 2 / 2 of 3 |
| J1 gson | dependency impact | 0.71M, 21 calls | 0.94M, 26 calls | 0.37M, 16 calls | 4 / 5 / 4 of 5 |
| R1 axum | change impact | 0.45M, 14 calls | 0.96M, 21 calls | 0.71M, 24 calls | 4 / 3 / 4 of 4 |
| N1 httpx | uncommitted change review | 0.28M, 15 calls | 0.56M, 21 calls | 0.52M, 38 calls | 3 / 3 / 2 of 3 |
| N2 hono | one-folder contract | 0.34M, 16 calls | 0.19M, 7 calls | 0.56M, 33 calls | 9 / 7 / 7 of 9 |
| D1 hono | commit review | 0.25M, 15 calls | 0.46M, 13 calls | 0.61M, 25 calls | 8 / 4 / 6 of 8 |
| P1 rich | change impact | 0.12M, 12 calls | 0.46M, 25 calls | 0.33M, 26 calls | 3 / 4 / 4 of 4 |
| P2 rich | where to change | 0.44M, 18 calls | 0.55M, 17 calls | 0.41M, 21 calls | 2 / 1 / 2 of 2 |
| C1 fluentvalidation | change impact | 0.96M, 28 calls | 1.12M, 32 calls | 1.00M, 40 calls | 9 / 6 / 0 of 9 |
| C2 fluentvalidation | where to change | 0.32M, 14 calls | 0.93M, 23 calls | 0.56M, 26 calls | 3 / 3 / 3 of 3 |
<!-- /generated:per-task-run-2 -->

</details>

## Which tasks gain the most

The 18 tasks fall into five types. The first table adds up both runs, so every task has two sessions per side.

**Against Repomix, both runs:**

<!-- generated:task-types-repomix -->
| Task type | Tasks | DevProjex, tokens | Repomix, tokens | Difference | DevProjex, files | Repomix, files |
|---|---|---:|---:|---:|---:|---:|
| Everything a change touches | T2, T5, T8, J1, R1, P1, C1 | 8.13M | 12.54M | −35% | 76 of 84 | 70 of 84 |
| Where to add a feature | T3, T6, P2, C2 | 3.73M | 6.09M | −39% | 18 of 22 | 17 of 22 |
| Review of a change | N1, D1 | 0.96M | 2.75M | −65% | 16 of 22 | 15 of 22 |
| Cause of a bug | T1, T4, T7, G1 | 4.26M | 4.68M | −9% | 22 of 22 | 17 of 22 |
| Contract of one folder | N2 | 0.51M | 1.18M | −57% | 18 of 18 | 14 of 18 |
<!-- /generated:task-types-repomix -->

**Against Claude Code's own tools, run 2:**

<!-- generated:task-types-builtin -->
| Task type | Tasks | DevProjex, tokens | Claude Code's own tools, tokens | Difference | DevProjex, files | Claude Code's own tools, files |
|---|---|---:|---:|---:|---:|---:|
| Everything a change touches | T2, T5, T8, J1, R1, P1, C1 | 3.80M | 4.50M | −16% | 38 of 42 | 32 of 42 |
| Where to add a feature | T3, T6, P2, C2 | 1.83M | 2.26M | −19% | 9 of 11 | 7 of 11 |
| Review of a change | N1, D1 | 0.53M | 1.13M | −53% | 11 of 11 | 8 of 11 |
| Cause of a bug | T1, T4, T7, G1 | 2.37M | 2.17M | +9% | 11 of 11 | 10 of 11 |
| Contract of one folder | N2 | 0.34M | 0.56M | −39% | 9 of 9 | 7 of 9 |
<!-- /generated:task-types-builtin -->

- **Review of a change is where DevProjex gains the most:** 65% fewer tokens than Repomix and 53% fewer than Claude Code's own tools. DevProjex shows the agent the diff itself. With only `Read`, `Grep` and `Glob` the agent cannot see what changed: in the commit review task it worked the changed files out from the current code and named 6 of the 8 required files, and DevProjex named 8 of 8.
- **Change impact and feature placement:** 35% and 39% fewer tokens than Repomix, 16% and 19% fewer than Claude Code's own tools, and more of the required files named in every comparison.
- **Bug localization is the closest type.** DevProjex named all 22 required files in the two runs. In tokens it was 9% below Repomix over two runs and 9% above Claude Code's own tools in one run.
- **A type with one or two tasks is a small sample.** The folder contract type is a single task, and its two sessions went opposite ways.

## Quality of the answers

**Against the key.** In run 2 the agent with DevProjex named 78 of the 84 required files and 32 of the 42 required tests. With Repomix it named 66 and 28, with Claude Code's own tools 64 and 31. In run 1 it named 72 of 84 files with DevProjex and 67 with Repomix.

**The blind judge.** The judge reads the task, the key and two answers with every product and tool name removed. It reads each pair twice, with the answers in both orders, and a verdict counts only when both readings agree.

<!-- generated:judge -->
| Blind judge, 18 pairs of answers | Prefers DevProjex | Prefers the other side | Tie | Changes with the order |
|---|---:|---:|---:|---:|
| Against Repomix, run 1 | 11 | 1 | 0 | 6 |
| Against Repomix, run 2 | 15 | 2 | 0 | 1 |
| Against Claude Code's own tools, run 2 | 12 | 4 | 0 | 2 |
<!-- /generated:judge -->

Two of the twelve pairs won against Claude Code's own tools are the two sessions that gave no answer.

<details>
<summary>All five criteria of the judge</summary>

<!-- generated:judge-criteria -->
| Criterion | Pair | DevProjex | Other side | Tie | Changes with the order |
|---|---|---:|---:|---:|---:|
| Correctness | Against Repomix, run 1 | 10 | 1 | 0 | 7 |
| Correctness | Against Repomix, run 2 | 13 | 2 | 0 | 3 |
| Correctness | Against Claude Code's own tools, run 2 | 8 | 2 | 1 | 7 |
| Completeness | Against Repomix, run 1 | 10 | 2 | 1 | 5 |
| Completeness | Against Repomix, run 2 | 11 | 2 | 2 | 3 |
| Completeness | Against Claude Code's own tools, run 2 | 10 | 2 | 4 | 2 |
| Trust | Against Repomix, run 1 | 11 | 1 | 0 | 6 |
| Trust | Against Repomix, run 2 | 14 | 2 | 0 | 2 |
| Trust | Against Claude Code's own tools, run 2 | 10 | 3 | 1 | 4 |
| Actionability | Against Repomix, run 1 | 12 | 1 | 0 | 5 |
| Actionability | Against Repomix, run 2 | 16 | 1 | 0 | 1 |
| Actionability | Against Claude Code's own tools, run 2 | 8 | 6 | 0 | 4 |
| Preference | Against Repomix, run 1 | 11 | 1 | 0 | 6 |
| Preference | Against Repomix, run 2 | 15 | 2 | 0 | 1 |
| Preference | Against Claude Code's own tools, run 2 | 12 | 4 | 0 | 2 |
<!-- /generated:judge-criteria -->

</details>

## Where the tokens go

- **Calls cost more than characters.** Every tool call sends the whole conversation again, so a session with fewer calls is cheaper even when single responses are larger. In run 2 the 18 sessions made 331 calls with DevProjex, 374 with Repomix and 454 with Claude Code's own tools.
- **Repomix packs the repository once, then the agent searches the pack.** In run 1 its 18 sessions made 18 `pack_codebase`, 205 `grep_repomix_output` and 211 `read_repomix_output` calls. With DevProjex the agent reads the files and line ranges it needs straight from the repository.
- **The saving is not in the fixed part of a request.** The first request of a session, which holds the system prompt, the tool list and the task, was about 11.3 thousand tokens with DevProjex, 11.0 thousand with Repomix and 9.8 thousand with Claude Code's own tools. The difference is in tool output that later requests read again: 5.16M tokens with DevProjex, 8.50M with Repomix and 6.50M with Claude Code's own tools.
- **Code compression was off.** The server ran with its default settings and no session selected a profile, so the agent read the source text as it is in the repository, with secrets masked.

## Scope of these runs

- **Repositories:** libraries and frameworks of 125 to 553 tracked files.
- **Model and client:** Claude Haiku 4.5 in headless Claude Code. A series with Codex CLI on the same 18 tasks is in the log entry of [10 November](engineering-log/2026-11-10.md): 7.26M context tokens with DevProjex against 11.71M with Repomix, and 223 of 255 required files against 155.
- **Sessions:** one per task and side in each run, 126 sessions and 90 judged pairs in total. The two runs cost $19.71 in sessions and $7.15 in judge calls.
- **Tasks:** questions about code. Whether the agent then makes a correct edit was not measured.
- **Builds:** `059f95af` and `1f90ac4b` are commits of the branch that was released as 5.2.5 on 19 November 2026.

### Against DevProjex 5.2

Both runs also measured the previous release, 5.2, on the same tasks.

<!-- generated:previous-release -->
| Run | DevProjex, tokens | DevProjex 5.2, tokens | Difference | DevProjex, files of 84 | DevProjex 5.2, files of 84 |
|---|---:|---:|---:|---:|---:|
| 1 | 8,729,849 | 10,305,412 | 15.3% fewer | 72 | 69 |
| 2 | 8,868,513 | 9,793,490 | 9.4% fewer | 78 | 76 |
<!-- /generated:previous-release -->

## Run it yourself

The stand is in [tools/AgentBenchmark](../../tools/AgentBenchmark/README.md): the tasks, the keys, the prompt, the runner, the scoring script and the judge. It needs Node.js, Python, git, the .NET SDK and a signed-in `claude` CLI.

```
cd tools/AgentBenchmark
python prepare_corpora.py --tasks-file tasks/fourteen.json --tasks-file tasks/rich-fluentvalidation.json
python build_hosts.py --host current=<commit> --repomix 1.19.0
node run.mjs --tasks-file tasks/fourteen.json --arms-file my-arms.json --repeats 1
node run.mjs --tasks-file tasks/rich-fluentvalidation.json --arms-file my-arms.json --repeats 1
python keyscore.py --tasks-file tasks/fourteen.json --by-task
python judge.py --tasks-file tasks/fourteen.json --ours server_a --theirs server_b --name a-vs-b --answers-only
```

`my-arms.json` names the three sides:

```json
{
 "server_a": { "product": "DevProjex", "host": "current" },
 "server_b": { "product": "Repomix 1.19.0", "repomix": "1.19.0" },
 "server_c": { "product": "Claude Code built-in tools", "builtin": ["Read", "Grep", "Glob"] }
}
```

The repositories are cloned at pinned tags, so the agent sees the same files on any machine. A session costs about $0.10 to $0.30 on Claude Haiku 4.5.

## Data

| File | Contents |
|---|---|
| [data/sessions.csv](data/sessions.csv) | One row per session: run, task, side, calls, context tokens, cost, time, and the files and tests named against the key |
| [data/judge.csv](data/judge.csv) | One row per judged pair: the verdict on each of the five criteria |
| [data/runs.json](data/runs.json) | The sides of each run: commits, versions, model and client |

Every table and chart on this page is generated from these files by `tools/AgentBenchmark/publish.py`. The columns are described in [Methodology.md](Methodology.md#data-files).

## Other measurements

- **[Engineering log](engineering-log/README.md).** Every benchmark day since August 2026: what was tried, what was kept, what was rolled back and why.
- **[Benchmark history](../Benchmark-History.md).** The September 2026 series on DevProjex 5.2, with the words of the agents and of the judge, and the test with seven planted credentials.
- **[Scan and pipeline timings](../Benchmarks.md).** Time and memory of a scan, measured without a model.
- **[Ranking](../Ranking.md).** The protocol that checks related-file ranking and every result measured with it.
