# The 18 benchmark tasks

These are the tasks behind the [benchmark results](README.md). Each one is a question about a real open-source repository at a fixed version. The agent sees only the question. The answer key lists the files and tests that a complete answer must include. It was written from the repository code and is never shown to the agent.

The task files with the full keys are [fourteen.json](../../tools/AgentBenchmark/tasks/fourteen.json) and [rich-fluentvalidation.json](../../tools/AgentBenchmark/tasks/rich-fluentvalidation.json). How keys and scores work is described in [Methodology.md](Methodology.md).

## Repositories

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

Tasks N1 and D1 run on prepared copies: N1 on httpx with uncommitted edits, D1 on hono with one new commit. The four tasks on rich and FluentValidation use two repositories that no DevProjex fix was written for.

## Tasks

<!-- generated:tasks -->
### T1: Cause of a bug (httpx)

> A user reports that when the client follows a redirect to a different host, the Authorization header is still sent to the new host in some cases and dropped in others, and they cannot tell which rule applies. Find where the client decides which headers are kept or removed when it follows a redirect, explain the exact rule (same origin, scheme upgrade, host change), and name the files a developer must read or change to adjust that rule, plus the tests that cover it.

Key: 1 required file, 2 required tests.

### T2: Everything a change touches (httpx)

> I plan to add a new required constructor parameter to the default HTTP transport classes (both the sync and the async one). List every place in the library and in the test suite that constructs these transports and would break, the documentation that shows construction examples, and say which of them are tests.

Key: 7 required files, 1 required test.

### T3: Where to add a feature (httpx)

> I want to add client-level default request extensions: a dictionary given to the Client constructor that is merged into every request's extensions the same way default headers, cookies and query params are merged today (per-request values win). Collect the minimal set of files I must read to implement this correctly, including where the existing merging happens, where request extensions are defined and validated, the public documentation to update, and the tests to extend. Explain why each file is needed.

Key: 4 required files, 1 required test.

### T4: Cause of a bug (hono)

> Path parameters that contain percent-encoded characters sometimes reach the handler decoded and sometimes not, and an invalid percent sequence used to throw. Explain exactly where and when the framework decodes the request path and the path parameters, what happens with an invalid sequence today, and name the files involved and the tests that pin this behavior.

Key: 3 required files, 3 required tests.

### T5: Everything a change touches (hono)

> I am going to change the signature of the JSON response helper on the request context (the method handlers call to return JSON) so that it takes an options object instead of positional status and headers. List what would break: the type definitions that encode its return type for typed clients, the built-in middleware that calls it, and the tests that assert its behavior. Group your answer into implementation, types, middleware, and tests.

Key: 3 required files, 10 required tests.

### T6: Where to add a feature (hono)

> I need to write a new built-in middleware that rejects requests whose Content-Type is not in an allow list, following this project's conventions exactly. Tell me which existing middleware to copy as a template (a small one with options), which files register a middleware for distribution so users can import it from the package, and which test file conventions to follow. List the files with one reason each.

Key: 2 required files, 0 required tests.

### T7: Cause of a bug (serilog)

> A user reports that a per-source minimum level override behaves inconsistently: an override configured for one namespace sometimes applies to a logger in a deeper namespace and sometimes does not, and they cannot work out the rule. Find where the effective minimum level for a source context is resolved, explain the exact matching rule including how a longer context is shortened and what counts as a boundary, say what happens when no override matches, and name the files a developer must read or change to adjust that rule, plus the tests that cover it.

Key: 4 required files, 3 required tests.

### T8: Everything a change touches (serilog)

> I am going to change the signature of the enrichment interface that adds properties to a log event: the method that enriches an event will take an extra required argument. List every place in the library and in the test suite that implements this interface or calls that method and would therefore break, including the ones that wrap or aggregate other implementations, name the configuration surface that accepts implementations of it, and say which of the places you list are tests.

Key: 10 required files, 3 required tests.

### G1: Cause of a bug (gin)

> Behind our load balancer, the client IP that our web service logs is sometimes whatever the caller put in X-Forwarded-For, and sometimes the load balancer's own address. Find where this framework decides which address to report as the client IP, explain the exact rule (which headers it looks at and in what order, how it walks a multi-address header, which proxies it trusts out of the box, and when it falls back to the socket address), and name the files a developer must read or change to adjust that rule, plus the tests that cover it.

Key: 3 required files, 2 required tests.

### J1: Everything a change touches (gson)

> We're thinking about changing the signature of `readNumber`, the single method of the `ToNumberStrategy` interface, so that it also receives the declared target type. Before I agree, I need the exact blast radius: which files in this repository would have to be edited to keep everything compiling, main code and tests alike? List every one of them and say for each whether it is the declaration, an implementation, or a call site. Also tell me which built-in implementations exist and which strategy is the default for `Object` values versus `Number` values, and name any files that mention the interface but would NOT need an edit.

Key: 5 required files, 3 required tests.

### R1: Everything a change touches (axum)

> We want the JSON body extractor to also accept requests sent with `Content-Type: text/json`. Before anyone changes code, list everything this touches: every place in this repository that implements the "is this a JSON content type" check (I suspect there is more than one copy), exactly what the check accepts today, which rejection a request with a wrong content type gets (type name, HTTP status and body text), what the optional form of the extractor does when the Content-Type header is absent, the tests that currently assert `text/json` is rejected, and the docs that describe the behaviour. Group the answer into implementation, rejection, tests and docs.

Key: 4 required files, 0 required tests.

### N1: Review of a change (httpx, with uncommitted edits)

> I have uncommitted changes in this working tree that I am about to commit. Tell me exactly which files I changed and what each change does to the library's behaviour, which other modules use the changed values and therefore change behaviour too, and which test files I should run before committing.

Key: 3 required files, 1 required test.

### N2: Dependencies of one folder (hono)

> Treat only src/adapter/bun/ as in scope for editing. Before refactoring this adapter I need its contract with the rest of the framework: list every file outside src/adapter/bun/ that the adapter's non-test source files import, what each one provides to the adapter, and where the adapter is exposed to package consumers. Also name the adapter's own test files. Keep every search, tree and dependency query restricted to src/adapter/bun/ with the tools' path or include filters, and name a file outside that folder only when a tool result points to it.

Key: 9 required files, 3 required tests.

### D1: Review of a change (hono, with one new commit)

> Review the most recent commit in this repository before it is released. List every file it changed and what each change does to the framework's behaviour, which other parts of the codebase are affected by the change and how, and which existing test files cover the changed behaviour and should be run.

Key: 8 required files, 7 required tests.

### P1: Everything a change touches (rich)

> I am going to change the cell-width helper in rich/cells.py that pads or crops a string to an exact cell width (set_cell_size) so that it takes a new required argument. List every place in the library that calls it and would break, naming the enclosing function or method of each call, and the test files that exercise it directly or through those callers.

Key: 4 required files, 1 required test.

### P2: Where to add a feature (rich)

> I want to add a new progress column to rich that shows the estimated wall-clock time when a task will finish, following the project's conventions exactly. Tell me which existing column to use as the template, where columns are defined and how they plug into Progress, where the available columns are documented for users, and which test file and existing tests to follow. List the files with one reason each.

Key: 2 required files, 1 required test.

### C1: Everything a change touches (fluentvalidation)

> I am going to add a new required parameter to the asynchronous validation method of FluentValidation's async property validator interface (IAsyncPropertyValidator.IsValidAsync). List every implementation in the library and in the test suite that would break, every place that calls the method, and the rule-builder surface that accepts async validators.

Key: 9 required files, 1 required test.

### C2: Where to add a feature (fluentvalidation)

> I want to add a new built-in FluentValidation rule, .IsUlid(), that checks a string is a valid ULID, following the project's conventions exactly. Tell me which existing built-in validator to copy as a template, where the extension method that users call must be added, where the default error message must be defined, which documentation page lists the built-in validators, and which test file to follow. List the files with one reason each.

Key: 3 required files, 0 required tests.
<!-- /generated:tasks -->
