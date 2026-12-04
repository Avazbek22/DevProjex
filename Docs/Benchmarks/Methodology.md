# How the benchmark is run

This page describes how the [benchmark results](README.md) were measured: what a session is, how the sides are set up, how answers are checked, and what each number means. The benchmark scripts are in [tools/AgentBenchmark](../../tools/AgentBenchmark/README.md), and you can run them from a clone of this repository.

## A session

One session is one agent that answers one task with one side.

- **Client.** Headless Claude Code (`claude -p`) with `--strict-mcp-config`. Its built-in tools are switched off, and the agent can use only the tools of the one MCP server that is tested. On the side with Claude Code's own tools it is the opposite: `Read`, `Grep` and `Glob` are the only tools, and no MCP server is connected.
- **Model.** Claude Haiku 4.5 (`claude-haiku-4-5-20251001`) for every session and for the judge.
- **Limits.** 40 turns and 15 minutes per session.
- **Prompt.** The same [prompt](../../tools/AgentBenchmark/prompt.txt) on every side. It says that the repository is new to the agent, that the agent can reach it only through the given server, and that every tool call and every token counts. The answer has fixed sections: the explanation, the files, the tests, how sure the agent is, and its comments on the tool it used.
- **Independence.** A session has only one server. Each side has its own data folder, which is emptied before the side starts, so no side uses the index or cache of another side.

## The sides

| Side | How it is started |
|---|---|
| DevProjex | The server built from the tested commit, started as `mcp --root <clone>` with default settings and no profile |
| Repomix | The npm release at an exact version, started with `--mcp` |
| Claude Code's own tools | No server; `Read`, `Grep` and `Glob`, with the clone as the working directory |

Every server gets a neutral name such as `server_ua`. The agent sees only that name.

## Repositories and tasks

The repositories are cloned at fixed version tags. Before every session the runner checks the commit of the clone and the number of files in it. It does this because an emptied clone once gave a whole series of sessions on an empty project, with no error.

Two tasks need a prepared state, and the runner builds it in the same way on every machine: one clone with uncommitted edits, and one clone with a single new commit that has a fixed author and date.

The tasks and repositories are listed in [Tasks.md](Tasks.md).

## Keys

Every task has an answer key. The key was written from the code of the repository, not from the answer of any tool.

| Part of the key | Meaning |
|---|---|
| `core`, `supporting` | Files that a complete answer must include. Together they are the **required files** |
| `tests` | Test files that a complete answer must include: the **required tests** |
| `acceptable` | Files that are fine to include but are not required |
| `unrelated` | Files that have nothing to do with the question |

When a key turns out to be wrong against the code, it is corrected in the task file. The old key stays in the file under its version number, and the results recorded with it are not changed.

## What each number means

| Number | Meaning |
|---|---|
| **Context tokens** | All the input tokens that the model processed during a session, including cached input: input, cache reads and cache writes together. Each tool call sends the whole conversation again, so this number depends more on the number of calls than on the size of each response |
| **Tool calls** | Calls that the agent made to the tools of its side |
| **Required files found** | Required files that the answers include, added up over all sessions of a side. The keys of the 18 tasks hold 84 required files in total, so "78 of 84" means that the answers included 78 of them |
| **Required tests found** | The same for required tests |
| **Sessions that ran out of turns** | Sessions that reached the limit of 40 turns before the agent gave an answer |
| **Cost** | The cost of the sessions as Claude Code reported it |
| **Session time** | The time of the sessions as the client reported it, added up |
| **Tool output** | Characters returned by all tool calls |
| **Tool errors** | Tool calls that returned an error |
| **Unrelated files in the answers** | Files in the answers that the key lists as `unrelated` |
| **Paths in the answers that do not exist** | Paths in the answers that are not in the repository |
| **First request** | Context tokens of the first model request of a session: the system prompt, the tool list and the task. Every later request carries it again |

### Three kinds of "tokens" in these documents

The benchmark documents were written over three months, and the way tokens are counted changed twice.

| Kind | Used in | What it counts |
|---|---|---|
| Context tokens | [Benchmark results](README.md) and the log from 7 November 2026 | All model input of a session, including cached input |
| New input tokens | [Benchmark-History.md](../Benchmark-History.md) and the log from 13 to 30 September 2026 | Model input without cache reads, as the client reported it |
| Estimated tokens | The log before 13 September 2026, [Benchmarks.md](../Benchmarks.md) and [Comparison.md](../Comparison.md) | Characters of tool output divided by four, or an estimate from a local tokenizer. This is the size of responses, not model input |

A percentage from one kind cannot be compared with a percentage from another.

## The blind judge

The key decides the main numbers. The judge gives a second opinion on each answer as a whole.

- **What it sees.** The task, the key and two answers labelled `Answer A` and `Answer B`. Product names, server names and tool names are replaced with neutral words. The agent's comments on its tool are removed before the answer is judged.
- **What it cannot see.** The repository. So it follows one rule: when the key says nothing about a file, line or detail, that detail is not an error. An answer loses only for something that disagrees with the key, for a file from the `unrelated` list, or for disagreeing with itself.
- **Criteria.** Correctness (fewer wrong claims), completeness (more of the required files, tests and facts), trust (the answer a developer could act on without checking it again), actionability (the answer a developer could act on faster), and overall preference.
- **Both orders.** Every pair is read twice, with the answers swapped. A result counts only when both readings agree. If they do not, the pair is reported as "changes with the order".

## How much two runs differ

One session per task is a small sample, and the same build measured twice gives different totals.

| Same side, two runs on 12 November 2026 | Run 1 | Run 2 |
|---|---:|---:|
| Repomix 1.19.0, context tokens | 14,780,675 | 12,456,603 |
| Repomix 1.19.0, tool calls | 434 | 374 |
| DevProjex 5.2, context tokens | 10,305,412 | 9,793,490 |
| DevProjex 5.2, tool calls | 323 | 309 |

Other differences measured in the [engineering log](engineering-log/README.md):

- On the same code, the judge preferred one side 6 times and the other side once in 12 pairs.
- On the same code, the tokens of one task have differed by a factor of two.
- Two series of ten sessions per task on one build differed by 18 calls in one task and by 20 calls of 230 in total.

A difference smaller than these is not a result.

## Data files

The published runs are kept as data in [data/](data), and the tables and charts of the results page are generated from it.

`sessions.csv` has one row per session:

| Column | Meaning |
|---|---|
| `run`, `task`, `repo`, `kind`, `side` | Which session this is. `kind` is the task type as it is written in the task file. The sides are described in `runs.json` |
| `tool_calls`, `tool_errors`, `tool_output_chars` | Calls, calls that returned an error, and characters returned |
| `context_tokens`, `first_request_tokens` | As defined above |
| `cost_usd`, `seconds` | Cost and time as the client reported them |
| `turn_limit` | 1 when the session reached the limit of turns |
| `files_found`, `files_required` | Required files found, and required files in the key |
| `tests_found`, `tests_required` | The same for required tests |
| `known_wrong`, `invented_paths` | Files from the `unrelated` list in the answer, and paths in the answer that do not exist |

`judge.csv` has one row per judged pair. `first` and `second` are the two sides. Each criterion column holds the side that won, `tie`, or `order-dependent`.

To build the files again from recorded sessions, and to update the pages:

```
python tools/AgentBenchmark/publish.py export --work <work folder>
python tools/AgentBenchmark/publish.py render
python tools/AgentBenchmark/publish.py render --check
```

`export` reads the recorded sessions and makes no model call. `render --check` changes nothing and fails when a page or chart differs from the data.

## Reading the tables of the log

The [engineering log](engineering-log/README.md) uses a few more words and columns.

- **The stand.** The log's word for the benchmark scripts together with their work folder: the clones, the builds and the recorded sessions.
- **One column per build.** The column header gives the version and commit of the build, for example `v5.2.2 029270bd`. `v5.2.2` is the name of the branch that was released as 5.2.5. A build marked *local merge* was compiled from a temporary merge of the listed pull requests, because they were not merged yet.
- **Judge tables** have four columns: pairs won by the first build, pairs won by the second, ties, and order-dependent pairs.
- **Missed paths** (from 10 November): for a required path that is missing from an answer, whether the server never showed it, listed it, or showed its content.
- **Fixed part of a request** (12 November): what the system prompt, the tool list and the task cost on every model request. For Claude Code it is read from the first request of a session. Codex CLI reports usage for a whole session, so there it is estimated per tool call.
- **Model requests** (from 12 November): the model responses of a session. One response can hold several tool calls, so this number is lower than the number of calls.
- **Codex CLI series** (10 and 12 November) ran on Codex CLI with `gpt-6-luna` at low reasoning effort and without a judge. Their costs are calculated from published API prices.
- **September sessions** were rebuilt on 7 October 2026 from the session log, after a cleanup of the temporary folder emptied the first stand. The printed tables survived; the transcripts of single sessions did not.
