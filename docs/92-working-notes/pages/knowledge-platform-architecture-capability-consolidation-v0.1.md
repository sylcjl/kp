# Knowledge Platform — Architecture & Capability Consolidation v0.1

> Source: https://app.notion.com/p/4252cf37e09d81d39d5ac90665eec868  
> Notion ID: `4252cf37e09d81d39d5ac90665eec868` — Notion is authoritative.


> **文件定位：原始工作稿，非正式決策。** 已整理的內容由 [02 — Product Definition & Capability Architecture](../../02-product-definition/README.md)、[04 — Platform Technical Architecture](../../04-platform-technical-architecture/README.md)、[05 — Knowledge Processing & Transformation](../../05-knowledge-processing/README.md)、[06 — Knowledge Management](../../06-knowledge-management/README.md) 維護；外部比較從 [90 — Research & Reference](../../90-research/README.md) 進入。下文保留資料與研究脈絡；技術比較或舊說法不代表架構已定案。

> Working consolidation of previously discussed platform design decisions and capability ideas. This is an evidence-backed working draft, not a final architecture decision record. Confirmed direction, proposals, and open decisions are distinguished.

## 1. Scope of this consolidation

This document pulls together previous discussions that map primarily to:

- **Volume 2 — Product Architecture**
- **Volume 4 — Platform Technical Architecture**
- **Volume 5 — Knowledge Processing & Transformation**
- **Volume 6 — Knowledge Management**

External reference systems considered: Tencent WeKnora, Nashsu's LLM Wiki pattern / implementation, and LangChain OpenWiki. These are references for design patterns, not blueprints to copy.

## 2. Product Architecture — initial capability map

### 2.1 Product experience / console domains

Previously discussed console structure:

1. **Overview** — platform/tenant/workspace overview, usage and operational status.
2. **Knowledge** — Sources, Documents, Collections/Knowledge Bases, metadata and asset browsing.
3. **Processing** — jobs, pipelines, progress, errors, retry and processing configuration.
4. **Explore** — search/QA playground, retrieval debugging, source/chunk inspection.
5. **AI Applications** — Agents, API/SDK, MCP integration, embedding/publishing surfaces.
6. **Governance & Administration** — tenant/org, users, access control, audit and settings.

### 2.2 Core user journey (vertical slice)

**Source onboarding → processing → document inspection → chunk/representation inspection → organize into knowledge collection → search/retrieval test → consume via Agent/API/MCP**

This vertical slice should be the product's early coherence test. It connects ingestion, processing, knowledge management, retrieval and service exposure instead of implementing disconnected feature screens.

### 2.3 Product delivery model

- PaaS: source/processing/asset/governance infrastructure.
- AaaS: knowledge consumption and agent-facing capabilities, retrieval, Skills, APIs, MCP.
- SaaS: ready-to-use portal, knowledge search, Wiki and assistants.

## 3. Technical Architecture — previously discussed direction

### 3.1 Logical separation: Control Plane and Data Plane

**Control Plane**

- Organization / tenant / workspace lifecycle and configuration
- Identity and platform-level authorization integration
- Knowledge resource registration and policy/configuration
- Service/app/agent registration, keys and settings
- Governance, audit and administrative APIs

**Knowledge Data Plane**

- Source and connector lifecycle
- Source/document representations and versions
- Processing orchestration and processing artifacts
- Knowledge asset and chunk lifecycle
- Retrieval and projection lifecycle
- Wiki, graph and other derived representations

Logical separation is a strong design principle; physical deployment can initially remain a modular monolith or tightly integrated services until scaling/operational requirements justify separation.

### 3.2 Storage and infrastructure discussion (proposal, not locked)

Previous exploration favored considering:

- **PostgreSQL** — Control Plane and strongly relational platform metadata; potentially also canonical asset metadata depending on model.
- **MongoDB** — considered for flexible knowledge/document representation in the Data Plane, but not a settled decision; validate transaction, query, versioning, tenant isolation and operational complexity against alternatives.
- **Elasticsearch / search engine** — full-text, hybrid retrieval and search projection workloads; evaluate against Postgres/pgvector, Mongo capabilities and workload benchmarks rather than assume.
- **Redis** — cache, transient coordination, rate limiting and possibly queue primitives; not the durable source of truth for knowledge or business state.
- **SpiceDB** — external authorization relationship/PDP integration considered for platform resource authorization.

Storage should be chosen by workload and domain boundary, not simply assigned one database per layer. Consider canonical data, metadata, search projections and derived representations separately.

### 3.3 Processing infrastructure

Previously discussed processing design:

- Processing workers as stateless or minimally stateful, independently scalable executors.
- Processing stages and outputs should be versioned and observable.
- Separate orchestration/job state from content/knowledge source of truth.
- Queue and concurrency governance by workload/model/stage may be needed; avoid overengineering before workloads are measured.
- Retry, idempotency, partial-stage recovery and reprocessing with new configuration should be first-class.
- A pipeline is not a separate product domain by itself; it is execution infrastructure supporting transformation and enrichment capabilities.

## 4. Knowledge Processing & Transformation — working inventory

### 4.1 Ingestion and source management

- File, directory, URL and structured source ingestion
- Connectors and external source synchronization
- Incremental updates/change detection
- Source identity, provenance, permission and metadata capture
- Ingestion status, retries, failure diagnostics

### 4.2 Parsing and extraction

- Parser routing and format-specific handling
- Layout-aware PDF/document parsing
- OCR, table extraction and multimodal image understanding
- Audio transcription and video/media extraction as required
- Structured extraction and metadata generation
- Raw parser output preservation

### 4.3 Transformation

- Markdown/normalized content conversion
- Chunking strategies and parent-child structure
- Metadata enrichment, classification and tagging
- Canonical model / canonical representation (design and scope still open)
- Embedding generation and indexing
- Keyword/full-text and vector indexes
- Knowledge Graph extraction/projection
- Wiki generation and synthesis
- FAQ or question generation where justified

### 4.4 Processing lifecycle / quality

- Per-source and per-batch processing configuration
- Versioned pipeline configurations and stage outputs
- Processing timeline, logs, status, failure and retry
- Reparse/reprocess without re-uploading original source
- Evaluation of parsing, extraction, retrieval and transformation quality
- Cost, latency, throughput and resource visibility

## 5. Knowledge Management — working inventory

### 5.1 Asset types

- Sources and source records
- Documents and document versions
- Chunks and chunk versions
- Knowledge collections / bases / logical scopes
- Derived representations: canonical data, retrieval indexes, Wiki pages, graphs
- Reusable Knowledge assets: procedures, rules, SOPs, methods, playbooks
- Wisdom/Skills/workflows (connected to but not necessarily managed in the same lifecycle as information assets)

### 5.2 Lifecycle and controls

- Create/import, organize and browse
- Metadata and tagging
- Asset-level configuration
- Inspection/editing where permitted
- Version history, diffs, rollback
- Publication and lifecycle state
- Source lineage/provenance
- Access control and audit
- Delete/archive and downstream index cleanup

### 5.3 One source, multiple representations

Treat original source content as preserved source truth; transformations should produce versioned derived representations with lineage rather than silently overwriting source content. Editing a derived representation may be allowed under its own workflow, but must be explicit about whether it is a correction, annotation, generated projection or promoted knowledge asset.

## 6. Wiki design — lessons from references

### 6.1 WeKnora

Observed pattern: a knowledge base can expose RAG/search, agent reasoning and Wiki as complementary experiences over shared knowledge assets. Wiki pages are linked, source-cited, editable and versioned, with graph navigation. It also illustrates chunk/document management, per-ingestion processing options, retrieval pipeline configuration and evaluation/observability.

**Potentially useful patterns**

- Shared corpus and permission scope across search, agent and wiki.
- Wiki pages with source references and links.
- Page editing and revision rollback.
- Wiki and graph as derived knowledge views rather than source replacements.
- Pipeline-stage visibility, chunk inspection and retrieval debugging.

**Caution:** avoid tightly coupling our domain model to WeKnora's specific implementation, schemas or technology choices.

### 6.2 Nashsu / LLM Wiki pattern

Observed pattern: immutable raw sources → LLM-maintained Wiki → human-maintained schema/instructions. Wiki pages are incrementally synthesized, linked and updated as sources change. The schema/protocol defines how the maintainer agent works; source files remain immutable.

**Potentially useful patterns**

- Separate source truth, derived Wiki and maintenance rules.
- Incremental rather than regenerate-everything maintenance.
- Linked Markdown pages, index/navigation page and schema/maintenance protocols.
- Human review/curation of Wiki behavior.
- Wiki is a knowledge representation that compounds across source ingestion and query cycles, but compounding is not guaranteed without quality controls.

### 6.3 LangChain OpenWiki

Observed pattern: agent-maintained wiki pages, source-grounded claims for repository evidence, incremental refresh when evidence changes, search/read interfaces, linked workspaces and agent integrations.

**Potentially useful patterns**

- Evidence/claim granularity and source version tracking.
- Updating only impacted pages.
- Durable wiki outputs plus lightweight agent orientation.
- Interoperable Markdown and graph visualization.
- Lifecycle tools/API/MCP as a knowledge access surface.

**Boundary:** OpenWiki's grounded-claim mechanics are primarily designed around repository/code evidence; adapt carefully to enterprise document and connector provenance.

## 7. Comparative reference matrix

| Area | WeKnora | Nashsu LLM Wiki | OpenWiki | Implication for our platform |
| --- | --- | --- | --- | --- |
| Primary orientation | Enterprise RAG/Agent/Wiki platform | LLM-maintained personal/domain Wiki pattern | Agent-facing code/knowledge documentation wiki | Platform should support multiple representation and consumption patterns |
| Source preservation | Source/document management and processing | Immutable raw sources | Repository evidence/version tracking | Preserve source truth and lineage |
| Derived Wiki | Linked, cited, editable pages | Persistent linked Markdown | Linked Markdown, evidence-grounded claims | Wiki should be a first-class derived representation |
| Retrieval | Hybrid, rerank, graph and chunk retrieval | Wiki navigation and retrieval | Search/read and graph/workspace | Shared retrieval service with representation-specific interfaces |
| Update | Reprocessing and Wiki generation | Incremental source-driven updates | Evidence-aware page refresh | Impact-aware updates and lineage needed |
| Governance | Enterprise permissions, RBAC and operational controls | Schema/instructions and human curation | Evidence and lifecycle controls | Enterprise governance must exceed personal/code wiki patterns |
| UI/operations | Full platform UI and observability | Desktop application in implementation | CLI, visualizer and integrations | Build enterprise console and agent-facing access separately |

## 8. Proposed platform domain decomposition (working hypothesis)

1. **Platform & Tenant Management** — org, tenant, workspace, identity, configuration.
2. **Knowledge Source Management** — source registration, connectors, sync and provenance.
3. **Knowledge Processing** — parsing, transformation, enrichment, processing jobs.
4. **Knowledge Asset Management** — document, chunk, version, collection, metadata and lifecycle.
5. **Representation Services** — canonical, RAG/search indexes, Wiki, graph and structured representations.
6. **Knowledge Retrieval** — query, filters, hybrid retrieval, ranking, contextual retrieval and evaluation.
7. **Knowledge Applications & Agent Services** — portal, assistants, API, SDK, MCP and A2A surfaces.
8. **Governance & Security** — policy, permissions, audit, provenance, lifecycle and promotion.
9. **Operations & Observability** — jobs, tracing, metrics, cost, failure management and reliability.

## 9. Open architecture questions to carry forward

- What exactly is the Canonical Knowledge/Data Model, and what is its purpose versus a normalized content representation?
- What is the boundary between a Knowledge Base/Collection, tenant, workspace and logical access scope?
- Which representations are primary assets versus derived projections?
- PostgreSQL vs MongoDB vs search engine vs pgvector: compare workload-specific use cases, consistency, tenant isolation, write/read patterns, operational burden and benchmark evidence.
- How should permission propagation from source systems work, and how does SpiceDB fit with application-level PEP/PDP?
- What should be durable processing state versus queue/cache state?
- What are the versioning and lineage invariants across source → transformation → representation → knowledge asset?
- What is the minimum end-to-end product vertical slice?
- How should Wiki generation be triggered, incremental, reviewed, merged and evaluated?
- Which features should be core platform capabilities versus optional representation/processing plugins?

## 10. Next documents to derive

- Volume 2: Product Architecture & Capability Map
- Volume 4: Logical/Physical Technical Architecture and storage decision matrix
- Volume 5: Processing pipeline model and lifecycle
- Volume 6: Knowledge Asset Model and lifecycle

## 11. Reference sources

- WeKnora: [https://github.com/Tencent/WeKnora](https://github.com/Tencent/WeKnora)
- WeKnora Wiki docs: [https://github.com/Tencent/WeKnora/blob/main/website-docs/03-features/14-wiki.md](https://github.com/Tencent/WeKnora/blob/main/website-docs/03-features/14-wiki.md)
- Nashsu LLM Wiki: [https://github.com/nashsu/llm\_wiki](https://github.com/nashsu/llm_wiki)
- LLM Wiki concept: [https://github.com/Nuos/nashsu-llm\_wiki/blob/main/llm-wiki.md](https://github.com/Nuos/nashsu-llm_wiki/blob/main/llm-wiki.md)
- LangChain OpenWiki: [https://github.com/langchain-ai/openwiki](https://github.com/langchain-ai/openwiki)
- OpenWiki architecture: [https://github.com/langchain-ai/openwiki/blob/main/openwiki/architecture/overview.md](https://github.com/langchain-ai/openwiki/blob/main/openwiki/architecture/overview.md)

