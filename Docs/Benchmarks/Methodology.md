# How the benchmark is run

This page describes the stand behind the [benchmark results](README.md): what a session is, how the sides are set up, how answers are scored, and what each number means. The stand itself is in [tools/AgentBenchmark](../../tools/AgentBenchmark/README.md) and can be run from a checkout.

## A session

One session is one agent answering one task with one side.

- **Client.** Headless Claude Code (`claude -p`) with `--strict-mcp-config`. The built-in tools are switched off and only the tools of the one MCP server under test are allowed. On the side with Claude Code's own tools it is the other way round: `Read`, `Grep` and `Glob` are the only tools and no MCP server is connected.
- **Model.** Claude Haiku 4.5 (`claude-haiku-4-5-20251001`) for every session and for the judge.
- **Limits.** 40 turns and 15 minutes per session.
- **Prompt.** The same [prompt](../../tools/AgentBenchmark/prompt.txt) on every side. It says that the repository is new to the agent, that it is reachable only through the given server, and that every tool call and every token counts. The answer has fixed sections: the explanation, the files, the tests, the agent's confidence, and its own remarks on the tool it used.
- **Independence.** A session has one server only. Each side has its own data folder, emptied before the side starts, so no side uses another side's index or cache.

## The sides

| Side | How it is started |
|---|---|
| DevProjex | The server built from the commit under test, started as `mcp --root <clone>` with default settings and no profile |
| Repomix | The npm release at an exact version, started with `--mcp` |
| Claude Code's own tools | No server; `Read`, `Grep` and `Glob`, with the clone as the working directory |

Every server is registered under a neutral name such as `server_ua`. The agent sees only that name.

## Repositories and tasks

The repositories are cloned at pinned tags. Before every session the stand checks the commit of the clone and its file count, because an emptied clone once produced a whole series on an empty project without an error.

Two tasks need a prepared state, and the stand builds it the same way on every machine: one clone with uncommitted edits, and one clone with a single new commit that has a fixed author and date.

The tasks and repositories are listed in [Tasks.md](Tasks.md).

## Keys

Every task has a key written against the code of the repository, not against any tool's answer.

| Part of the key | Meaning |
|---|---|
| `core`, `supporting` | Files a complete answer must name. Together they are the **required files** |
| `tests` | Test files a complete answer must name: the **required tests** |
| `acceptable` | Files that are reasonable to name but not required |
| `unrelated` | Files that do not belong to the question |

A key that turns out to contradict the code is corrected in the task file. The old key stays in the file under its version number, and results recorded with it are not rewritten.

## What each number means

| Number | Meaning |
|---|---|
| **Context tokens** | Every input token the model processed during a session, cached input included: input, cache reads and cache writes together. Each tool call sends the whole conversation again, so this number follows the number of calls more than the size of single responses |
| **Tool calls** | Calls the agent made to the tools of its side |
| **Required files named** | Required files that the answer names, over all sessions of a side. "78 of 84" is 78 of 84 required file mentions |
| **Required tests named** | The same for required tests |
| **Sessions that ran out of turns** | Sessions that reached the limit of 40 turns before an answer |
| **Cost** | The cost of the sessions as Claude Code reported it |
| **Session time** | Time of the sessions as the client reported it, added up |
| **Tool output** | Characters returned by all tool calls |
| **Tool errors** | Tool calls that returned an error |
| **Named files that the key lists as unrelated** | Mentions of files from the `unrelated` list of the key |
| **Named paths that do not exist** | Paths in an answer that are not in the repository |
| **First request** | Context tokens of the first model request of a session: the system prompt, the tool list and the task. Every later request carries it again |

### Three kinds of "tokens" in these documents

The benchmark documents were written over three months, and the way tokens are counted changed twice.

| Kind | Used in | What it counts |
|---|---|---|
| Context tokens | [Benchmark results](README.md) and the log from 7 November 2026 | All model input of a session, cached input included |
| New input tokens | [Benchmark-History.md](../Benchmark-History.md) and the log from 13 to 30 September 2026 | Model input without cache reads, as the client reported it |
| Estimated tokens | The log before 13 September 2026, [Benchmarks.md](../Benchmarks.md) and [Comparison.md](../Comparison.md) | Characters of tool output divided by four, or a local tokenizer estimate. This is the size of responses, not model input |

A percentage from one kind cannot be compared with a percentage from another.

## The blind judge

The key decides the main numbers. The judge is a second opinion on the answers as a whole.

- **What it sees.** The task, the key and two answers labelled `Answer A` and `Answer B`. Product names, server names and tool names are replaced with neutral words. The agent's remarks on its tool are cut off before the answer is judged.
- **What it cannot see.** The repository. Its rule follows from that: a file, line or detail that the key neither confirms nor contradicts is not an error. Only a contradiction with the key, a file from the `unrelated` list, or a contradiction inside the answer counts against it.
- **Criteria.** Correctness, completeness, trust, actionability, and overall preference.
- **Both orders.** Every pair is read twice with the answers swapped. A verdict counts only when both readings agree. Otherwise the pair is reported as "changes with the order".

## How much two runs differ

One session per task is a small sample, and the same build measured twice gives different totals.

| Same side, two runs on 12 November 2026 | Run 1 | Run 2 |
|---|---:|---:|
| Repomix 1.19.0, context tokens | 14,780,675 | 12,456,603 |
| Repomix 1.19.0, tool calls | 434 | 374 |
| DevProjex 5.2, context tokens | 10,305,412 | 9,793,490 |
| DevProjex 5.2, tool calls | 323 | 309 |

Other measured spreads, from the [engineering log](engineering-log/README.md):

- On identical code the judge has split 6 to 1 over 12 pairs.
- One build on one task has varied by a factor of two in tokens.
- Ten sessions per task on one build have differed by 18 calls in one task and by 20 of 230 in total.

A difference smaller than these is not a result.

## Data files

The published runs are kept as data in [data/](data), and the tables and charts of the results page are generated from it.

`sessions.csv` has one row per session:

| Column | Meaning |
|---|---|
| `run`, `task`, `repo`, `kind`, `side` | Which session this is. The sides are described in `runs.json` |
| `tool_calls`, `tool_errors`, `tool_output_chars` | Calls, calls that returned an error, and characters returned |
| `context_tokens`, `first_request_tokens` | As defined above |
| `cost_usd`, `seconds` | Cost and time as the client reported them |
| `turn_limit` | 1 when the session reached the limit of turns |
| `files_found`, `files_required` | Required files named, and required files in the key |
| `tests_found`, `tests_required` | The same for required tests |
| `known_wrong`, `invented_paths` | Named files from the `unrelated` list, and named paths that do not exist |

`judge.csv` has one row per judged pair. `first` and `second` are the two sides. Each criterion column holds the side that won, `tie`, or `order-dependent`.

To build the files again from recorded sessions, and to refresh the pages:

```
python tools/AgentBenchmark/publish.py export --work <work folder>
python tools/AgentBenchmark/publish.py render
python tools/AgentBenchmark/publish.py render --check
```

`export` reads the recorded sessions and makes no model call. `render --check` changes nothing and fails when a page or chart differs from the data.

## Reading the tables of the log

The [engineering log](engineering-log/README.md) uses a few more columns.

- **One column per build.** The column header names the build by version and commit, for example `v5.2.2 029270bd`. `v5.2.2` is the name of the branch that was released as 5.2.5. A build marked *local merge* was compiled from a temporary merge of the named pull requests, because they were not merged yet.
- **Judge tables** have four columns: pairs won by the first build, pairs won by the second, ties, and order-dependent pairs.
- **Missed paths** (from 10 November): for a required path that an answer did not name, whether the server never showed it, listed it, or showed its content.
- **Fixed part of a request** (12 November): what the system prompt, the tool list and the task cost on every model request. For Claude Code it is read from the first request of a session. Codex CLI reports usage for a whole session, so there it is fitted per tool call.
- **Model requests** (from 12 November): the model responses of a session. One response can carry several tool calls, so this number is lower than the number of calls.
- **Codex CLI series** (10 and 12 November) ran on Codex CLI with `gpt-6-luna` at low reasoning effort and without a judge. Their costs are calculated from published API prices.
- **September sessions** were rebuilt on 7 October 2026 from the session log after the first stand was emptied by a cleanup of the temporary folder. The printed tables survived; the transcripts of single sessions did not.
