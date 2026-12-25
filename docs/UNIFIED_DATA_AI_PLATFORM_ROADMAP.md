# TigerDataLab: Unified Data-to-AI Platform Roadmap

**Status:** Strategic engineering plan  
**Baseline:** v4.1.2 (repository main at the time this plan was created)  
**Principle:** Preserve the public API and build incrementally. Do not rewrite mature upstream libraries.

## Product thesis

TigerDataLab should be the Python engineering layer that connects data work to reliable AI systems:

**ingest → understand → validate → transform → govern → retrieve → build agents → evaluate → operate**

It should be excellent at orchestration, contracts, reproducibility, governance, and production integration. It should use NumPy, pandas, PyArrow, DuckDB, scikit-learn, PyTorch, Hugging Face, and model-provider SDKs where they are the best implementation engines. TigerDataLab's value is the coherent developer experience and production guarantees across them.

We will not claim to be faster or better than NumPy, pandas, or LangChain without repeatable benchmarks and independent evidence.

## Product pillars

### 1. Data Engine

- Stable dataset and schema contracts, explicit type handling, null semantics, and deterministic transformations.
- In-memory, streaming, and out-of-core execution paths.
- Arrow/Parquet interoperability and DuckDB query execution for large datasets.
- Data profiling, quality rules, anomaly detection, validation, lineage, and reproducible reports.
- Incremental processing, partition pruning, caching, and memory-aware execution.
- Clear adapters for pandas and NumPy; no unnecessary conversion or copies.

### 2. ML and AI Data Engine

- Dataset versioning, split reproducibility, leakage checks, deduplication, PII controls, and lineage.
- Validated SFT, preference, classification, and evaluation dataset schemas.
- Backend adapters for Hugging Face Datasets, Transformers, TRL, and PEFT.
- Data-centric evaluation: quality, coverage, contamination, drift, and task-specific metrics.

### 3. AI and Agent Runtime

- Provider-neutral model interface with explicit capability negotiation and predictable fallbacks.
- Typed tools with input/output schemas, permissions, timeouts, retries, and idempotency contracts.
- Durable graph execution with checkpoints, resumability, cancellation, concurrency limits, and backpressure.
- Human approval gates, tenant isolation, secrets handling, and audit events.
- RAG pipelines with pluggable ingestion, chunking, embedding, vector stores, retrieval, reranking, citations, and evaluation.
- Agent tracing and reproducible replay; no hidden/unbounded agent loops.

### 4. Enterprise Platform

- PostgreSQL-backed shared state and queues; SQLite only as an optional local backend.
- Tenant-aware authorization, RBAC, quotas, retention policies, and audit logs.
- OpenTelemetry-compatible traces, metrics, structured logs, and health diagnostics.
- Operational controls: migrations, backups, recovery tests, rate limits, and graceful shutdown.
- Deployment-neutral packaging: Python library first; no required Vercel or hosted control plane.

## Engineering standards (non-negotiable)

1. Backward compatibility: preserve existing imports and documented APIs; deprecate before removing.
2. Optional dependencies: importing the base package must not import heavyweight or optional backends.
3. Correctness before speed: typed contracts, deterministic behavior, property tests, failure tests, and data-quality invariants.
4. No silent fallback that changes results. Report the selected backend and any degraded capability.
5. Security by default: validate untrusted inputs, protect secrets, isolate tenants, and make permissions explicit.
6. Python support: test every advertised version and operating system; publish only what CI validates.
7. Documentation: every public API has examples, input/output contracts, failure behavior, and compatibility notes.

## Phased execution

### Phase 0 — Establish a trustworthy baseline

- Inventory public APIs, dependency graph, optional imports, and module ownership.
- Capture current test coverage and identify flaky, slow, and untested paths.
- Add benchmark datasets and baseline scripts for load, profile, clean, join, group-by, ETL, RAG retrieval, and graph execution.
- Record hardware, Python version, dependency versions, dataset size, wall time, throughput, and peak memory.
- Add a compatibility suite for current public imports and examples.

**Exit criteria:** reproducible baseline report; all public APIs inventoried; no unverified performance claims.

### Phase 1 — Reliable core and extension architecture

- Split stable contracts from implementation backends.
- Define plugin/adapter protocols and capability discovery.
- Keep optional imports lazy and provide actionable missing-extra errors.
- Standardize exceptions, configuration, logging, and result metadata.
- Test clean installs for base, data, large, AI, training, PostgreSQL, and all extras independently.

**Exit criteria:** base install remains lightweight; each extra installs and imports independently; API compatibility suite passes.

### Phase 2 — High-performance data execution

- Add explicit execution plans: pandas for ergonomic in-memory work; Arrow for columnar interchange; DuckDB for analytical/out-of-core queries.
- Add streaming readers and writers, chunked transforms, and bounded-memory operations.
- Avoid implicit copies and repeated conversions; expose memory and execution diagnostics.
- Add correctness parity tests against pandas/NumPy reference results.
- Benchmark representative workloads and publish results, including cases where TigerDataLab is slower.

**Exit criteria:** measured improvements on named workloads without correctness regressions; bounded-memory behavior demonstrated on large fixtures.

### Phase 3 — Production AI and agent runtime

- Harden durable execution, checkpoint formats, idempotency, retries, cancellation, and recovery.
- Add typed tool contracts, per-tool permissions, tenant-scoped context, and approval policies.
- Add RAG evaluation datasets and metrics for retrieval relevance, groundedness, citation correctness, latency, and cost.
- Add trace/replay support and provider conformance tests.
- Test adversarial inputs, timeouts, provider outages, duplicate events, and process restarts.

**Exit criteria:** repeatable recovery tests; no cross-tenant data access; evaluation results available for every release.

### Phase 4 — Enterprise operations and ecosystem

- PostgreSQL migrations, connection pooling, queue contention tests, and disaster-recovery exercises.
- OpenTelemetry integration and operational dashboards.
- Stable plugin SDK, integration guides, and semantic versioning policy.
- Publish compatibility matrix, security policy, support policy, and release provenance.
- Build real-world reference projects and collect external user feedback.

**Exit criteria:** documented deployment runbooks; tested upgrade/rollback path; security and load test evidence.

## Benchmark policy

Every performance claim must include:

- Public benchmark code and fixed input data or a reproducible generator.
- Hardware, OS, Python, package versions, warm-up, repetitions, and statistical summary.
- Wall-clock time, throughput, peak RSS, and output equivalence checks.
- Baseline comparisons against the relevant upstream library, not a deliberately weak implementation.
- Separate results for small, medium, and large workloads.

We optimize end-to-end workflows and memory safety, not vanity microbenchmarks. Upstream libraries remain the reference implementations where appropriate.

## Release gates

A release is not production-ready solely because the package builds. Required gates:

- Full unit, integration, compatibility, and failure-mode suites.
- Base/extra dependency matrix and clean wheel installation tests.
- Static analysis, dependency and secret scanning, and license review.
- PostgreSQL integration tests for enterprise features.
- Benchmark regression report for performance-sensitive changes.
- Migration, rollback, and recovery checks where state formats change.
- Changelog, API docs, examples, and verified release artifacts.

## Initial implementation order

1. Audit public APIs, dependency graph, and current tests.
2. Add benchmark and memory-profiling harness.
3. Establish typed dataset/schema contracts and backend adapter protocols.
4. Improve Arrow/DuckDB streaming execution with parity tests.
5. Harden agent runtime and RAG evaluation.
6. Complete enterprise security, observability, and recovery gates.

Each step should ship as a small reviewed pull request. No broad rewrite and no breaking change without a migration path.
