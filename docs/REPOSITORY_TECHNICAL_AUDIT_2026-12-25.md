# TigerDataLab Repository Technical Audit

**Audit date:** 2026-12-25  
**Audited ref:** `main` at `cf1794ea3f8f5fce2bad4d886b60069c8b815581`  
**Package version in audited source:** 4.1.2  
**Scope:** Static review of selected core, data, AI runtime, PostgreSQL, tests, and packaging files. This is not a full dynamic security assessment or a claim that the entire test suite was executed.

## Executive assessment

TigerDataLab has a broad and promising foundation: data analysis, quality, DuckDB-backed access, RAG, agent execution, task queues, graph checkpoints, and deployment controls. The main risk is that breadth has grown faster than the shared contracts and safety boundaries needed to make these capabilities dependable as one platform.

**Recommendation:** prioritize correctness, isolation, bounded resource use, and compatibility before adding more surface area. Do not market the library as a drop-in replacement for NumPy, pandas, or LangChain. Compete on integrated workflows, safe defaults, interoperability, and measurable end-to-end results.

## Findings by priority

### P0 — Fix before claiming multi-tenant enterprise readiness

#### A1. PostgreSQL graph checkpoints are not tenant-scoped

**Evidence:** `tigerdatalab/ai/postgres_runtime.py` defines `tigerdatalab_graph_checkpoints` with `run_id TEXT PRIMARY KEY`. `PostgreSQLCheckpointStore.save(run_id, checkpoint)` and `load(run_id)` have no tenant argument or tenant predicate.

**Risk:** if run IDs are exposed, reused, or guessed across tenants, a caller with access to the shared checkpoint store may overwrite or retrieve another tenant's state. The task queue includes tenant scoping on `get`, but the checkpoint store does not provide the same boundary.

**Recommended fix:** introduce tenant-scoped checkpoint keys and APIs, add a migration strategy for existing rows, and test cross-tenant read/write denial. Do not silently infer a tenant from run ID.

#### A2. DuckDB query helpers interpolate caller-controlled SQL fragments

**Evidence:** `tigerdatalab/scale/duckdb_engine.py` builds SQL using f-strings in `aggregate(group_by, *agg_exprs, where, order_by, limit)`, `sample(n)`, and `to_pandas(limit)`. `query(sql)` blocks only when the first whitespace-delimited token matches a destructive keyword.

**Risk:** SQL fragments and numeric-looking parameters are not validated as values or identifiers. A first-token denylist is not a robust read-only security boundary; comments, alternate statements, DuckDB commands, and unexpected values need explicit handling. File paths are also inserted into SQL string literals without a dedicated escaping/binding mechanism.

**Recommended fix:** make the default API structured: validate/quote identifiers, represent filters as typed predicates with bound parameters, enforce integer limits, and open/configure DuckDB in a genuinely read-only mode where possible. Keep arbitrary SQL behind an explicitly named trusted/admin API with clear warnings and tests. Escape file paths correctly. Add injection regression tests for every public SQL construction method.

### P1 — Reliability and correctness risks

#### A3. Agent timeout does not stop synchronous tool/model work already running in a thread

**Evidence:** `tigerdatalab/ai/agent_runtime.py` runs synchronous model callbacks and tool functions through `asyncio.to_thread`, then wraps the await in `asyncio.wait_for`.

**Risk:** timing out the await does not terminate the underlying Python thread. A slow synchronous tool can continue performing side effects after the agent has reported a timeout. This is especially dangerous for write-capable tools.

**Recommended fix:** document cooperative cancellation requirements; require idempotency keys for side-effecting tools; support isolated worker/process execution for hard timeouts; expose cancellation state and test late side effects. Do not describe thread timeouts as hard execution termination.

#### A4. Agent memory compatibility fallback can drop tenant scoping

**Evidence:** `AgentRuntime.run_async` inspects memory adapter signatures and calls `load(conversation_id)` / `save(conversation_id, messages)` when `tenant_id` is not present.

**Risk:** an older or custom memory adapter may store conversations globally. In a multi-tenant deployment, the fallback can bypass tenant isolation without making the degraded security behavior explicit.

**Recommended fix:** require tenant-aware adapters when a non-default tenant is used; permit legacy adapters only in explicitly single-tenant mode. Add cross-tenant tests and a migration/deprecation path.

#### A5. Core analysis eagerly materializes a wide analytics result and has no explicit resource budget

**Evidence:** `tigerdatalab/core.py` loads a pandas DataFrame and `AnalysisResult.__init__` eagerly computes profiling, cleaning, KPIs, trends, category/product/customer analyses, growth, anomalies, insights, business questions, and chart specifications.

**Risk:** a simple `analyze()` call can perform many full-frame operations and create several intermediate objects. Runtime and peak memory can grow substantially with dataset size; the separate `large()` path does not automatically protect callers who use `analyze()` on large files.

**Recommended fix:** add configurable row/memory limits and clear warnings; separate quick profile from full analysis; make expensive analyses and chart generation opt-in/lazy; route large inputs to streaming/DuckDB execution with documented capability limits. Benchmark peak RSS as well as wall time.

#### A6. PostgreSQL checkpoint store lacks tenant boundary and concurrency/version controls

**Evidence:** `PostgreSQLCheckpointStore.save` performs an upsert on `run_id` and replaces checkpoint state unconditionally.

**Risk:** beyond tenant leakage, concurrent workers can overwrite newer checkpoint state with stale state. There is no expected-version/compare-and-swap guard.

**Recommended fix:** add tenant ID and checkpoint revision/version, use conditional updates, and test concurrent save races and restart recovery.

### P2 — Architecture, packaging, and developer experience

#### A7. Base dependencies are heavier than a minimal core needs

**Evidence:** `pyproject.toml` requires pandas, NumPy, openpyxl, Plotly, and charset-normalizer for every installation.

**Risk:** lightweight agent-only or runtime-only users must install the analytics stack even if they never use it. This increases install time, dependency conflicts, and platform friction.

**Recommended fix:** design optional extras such as `data`, `excel`, `visualization`, `large`, `ai`, `training`, and `postgres`. Preserve current imports and install behavior during a staged deprecation period; do not move dependencies to extras until clean-install matrix tests prove the supported paths.

#### A8. LargeDataAsset has no explicit context-manager lifecycle

**Evidence:** `LargeDataAsset` exposes `close()`, but no `__enter__` / `__exit__` methods.

**Risk:** users can easily leave in-memory DuckDB connections open, especially in long-running processes and notebooks.

**Recommended fix:** add context-manager support, closed-state checks, idempotent close, and tests for cleanup after exceptions.

#### A9. RAG retrieval is a deterministic lexical baseline, not a semantic/vector retrieval system

**Evidence:** `tigerdatalab/ai/rag.py` tokenizes English terms, applies a small suffix normalizer, and scores chunks by query-term overlap.

**Risk:** users may mistake this for semantic retrieval. It has no embeddings, language-aware tokenization, BM25/IDF weighting, reranking, or retrieval evaluation. It is a useful dependency-light baseline but will miss paraphrases and many multilingual queries.

**Recommended fix:** label the lexical backend clearly; define a retriever protocol; add BM25 and embedding/vector adapters as optional integrations; publish retrieval quality metrics on fixed datasets.

#### A10. Audit log backend is SQLite-only and imports sqlite3 directly

**Evidence:** `tigerdatalab/ai/security.py` imports `sqlite3` at module import time and implements `SQLiteAuditLog`.

**Risk:** users in restricted Python environments can import-fail when importing this security module, even if they only need in-memory rate limiting. SQLite is also not a shared multi-worker audit backend.

**Recommended fix:** move SQLite imports inside the SQLite adapter or its constructor, keep shared protocols independent, and provide a PostgreSQL audit sink for multi-worker deployments. Add restricted-runtime and multi-process tests.

## Positive foundations worth preserving

- The package root uses lazy attribute resolution, helping keep basic `import tigerdatalab` lightweight.
- Agent execution already has step/tool/token budgets, permission filtering, approval hooks, and tracing.
- PostgreSQL task claiming uses row locking with `SKIP LOCKED`, and task retrieval includes a tenant filter.
- Existing tests include restricted-runtime import checks, worker lease/retry failure tests, and deployment authentication/rate-limit checks.
- DuckDB is already used as a separate large-data execution path rather than forcing all large inputs through pandas.

## Test and benchmark gaps to close

1. **SQL safety:** malicious identifiers, predicates, sort clauses, limits, paths, comments, multiple statements, and DuckDB-specific commands.
2. **Tenant isolation:** cross-tenant checkpoint access, memory adapters, queue operations, and audit events.
3. **Agent cancellation:** timed-out sync functions that continue running; idempotency and duplicate tool calls.
4. **Data scale:** 1M/10M row CSV and Parquet fixtures, bounded-memory streaming, high-cardinality group-bys, and wide tables.
5. **Correctness parity:** compare supported operations with pandas/NumPy reference outputs, including nulls, timezone-aware dates, decimals, and categorical data.
6. **RAG quality:** recall@k, MRR/nDCG, citation correctness, multilingual and paraphrase cases.
7. **Packaging:** clean virtual environments for base-only and each extra, Python 3.10–3.13, Linux/Windows/macOS where supported.
8. **PostgreSQL:** real integration tests for migrations, isolation, concurrent claims/checkpoints, lease expiry, recovery, and schema upgrades.

## Recommended execution order

| Order | Workstream | Exit condition |
|---|---|---|
| 1 | Secure DuckDB API | No untrusted SQL interpolation in safe APIs; adversarial tests pass |
| 2 | Tenant-safe checkpoints and memory | Cross-tenant access tests pass |
| 3 | Agent timeout/cancellation semantics | No false claim of hard cancellation; side effects are idempotent/isolated |
| 4 | Bounded data analysis | Memory/row budgets and lazy expensive operations |
| 5 | Optional dependency architecture | Clean-install matrix and backward compatibility pass |
| 6 | Lifecycle and observability | Resource cleanup and production metrics work |
| 7 | RAG quality | Retrieval benchmarks and clearly documented backend capabilities |

## Audit limitations

This review inspected selected source and test files from the audited commit. It did not execute the repository's full test suite, run static analyzers, inspect every source file, provision PostgreSQL, or perform an external penetration test. Findings should be verified with focused regression tests before code changes are merged. The audit branch contains this report only; no runtime code has been modified.
