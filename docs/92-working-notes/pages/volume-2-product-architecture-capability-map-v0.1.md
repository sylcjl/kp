# Volume 2 — Product Architecture & Capability Map v0.1

> Source: https://app.notion.com/p/4252cf37e09d81988951fa984730cbac  
> Notion ID: `4252cf37e09d81988951fa984730cbac` — Notion is authoritative.


> **文件定位：v0.1 能力明細與歷史參考。** 正式產品入口為 [02 — Product Definition & Capability Architecture](../../02-product-definition/README.md)。以下保留 D1–D9 定義、旅程及原始優先順序供追溯；P0–P2 為 Proposed，不等同交付承諾。畫面、外部服務及工程細節分別由 [11 — UI/UX & Applications](../../11-ui-ux-applications/README.md)、[08 — Agent & Knowledge Services](../../08-agent-knowledge-services/README.md)、[12 — Engineering & Implementation](../../12-engineering-implementation/README.md) 維護。

> **Status:** Working baseline / Proposed. This is a product capability definition, not a finalized implementation or technology decision. Capabilities are grouped by domain; delivery priorities are indicative.

## 1. Product Architecture Goals

The product should enable enterprise users to:

- Connect and synchronize enterprise sources.
- Transform raw sources into governed, traceable knowledge representations.
- Inspect, organize, curate and manage knowledge assets across their lifecycle.
- Understand and test retrieval quality before exposing knowledge to applications.
- Publish knowledge through applications, APIs, Agents and MCP.
- Govern access, usage, lifecycle, quality and operational reliability.

**Product principle:** design around end-to-end knowledge lifecycle outcomes, not around isolated screens or infrastructure components.

## 2. Product Domains

### D1 — Platform & Workspace Administration

**Purpose:** Establish the tenant, workspace, identity, configuration and operating context.

Capabilities:

- Organization / tenant / workspace management
- User, group and role management
- Identity provider / SSO integration
- Workspace-level configuration and quotas
- Resource registration and ownership
- Environment and configuration management
- Audit and administrative events

### D2 — Knowledge Source Management

**Purpose:** Connect, register and maintain the source assets from which knowledge is derived.

Capabilities:

- File and folder upload
- URL / web source ingestion
- Structured data and API source registration
- Connector management and credentials
- Source identity, metadata and provenance
- Synchronization, incremental updates and change detection
- Source status, errors and retry
- Source permission metadata capture
- Source disable, archive and deletion lifecycle

### D3 — Knowledge Processing & Transformation

**Purpose:** Transform source assets into reusable, versioned representations.

Capabilities:

- Processing configuration and pipeline profiles
- Parser selection and routing
- Text, layout, table and multimodal extraction
- OCR and media extraction
- Normalization / Markdown conversion
- Chunking and parent-child structure
- Metadata enrichment, classification and tagging
- Embedding generation
- Full-text and vector index creation
- Graph extraction / projection
- Wiki synthesis and derived knowledge generation
- Pipeline versioning and stage outputs
- Processing job orchestration, retries and recovery
- Reprocess / backfill / selective stage rerun
- Quality, cost, latency and throughput reporting

### D4 — Knowledge Asset Management

**Purpose:** Provide lifecycle management and inspection for core knowledge assets.

Asset classes:

- Source records
- Documents and document versions
- Chunks and chunk versions
- Collections / Knowledge Bases / logical scopes
- Derived representations
- Curated Knowledge assets (e.g., SOP, procedures, rules, methods and playbooks)

Capabilities:

- Browse, search and filter assets
- Organize assets into collections/scopes
- Metadata and tags
- Asset detail and content inspection
- Edit / annotation where permitted
- Version history, diff and rollback
- Lifecycle state and publication status
- Lineage and provenance
- Archive, delete and downstream cleanup

### D5 — Representation Services

**Purpose:** Manage the multiple representations generated from a source or knowledge asset.

Representations:

- Normalized / canonical representation (definition and scope TBD)
- Chunked retrieval representation
- Search index / vector index projections
- Knowledge Graph
- LLM Wiki / synthesized pages
- Structured extraction / tables / entities
- Curated knowledge artifacts

Capabilities:

- Representation registry and type management
- Representation versioning
- Source-to-representation lineage
- Generation and refresh policies
- Representation inspection
- Update impact tracking
- Quality and freshness state
- Representation-specific lifecycle and cleanup

> A representation is not necessarily a new source of truth. The platform should distinguish immutable source assets, editable managed assets and derived projections.

### D6 — Knowledge Retrieval & Explore

**Purpose:** Make retrieval behavior inspectable, testable and measurable.

Capabilities:

- Search playground
- Semantic, keyword and hybrid retrieval
- Metadata and permission filters
- Collection / scope selection
- Query rewriting / retrieval configuration
- Ranking and reranking configuration
- Context assembly inspection
- Result, document and chunk inspection
- Source citation and lineage display
- Retrieval debugging and trace
- Test cases / evaluation datasets
- Retrieval quality evaluation and comparison

### D7 — Knowledge Applications & Agent Services

**Purpose:** Expose knowledge and platform capabilities to end users and external systems.

Capabilities:

- Knowledge portal / search application
- Knowledge assistant / Agent configuration
- Application and Agent registration
- API and SDK management
- MCP endpoint / server exposure
- A2A interoperability (where applicable)
- Embedding / application integration
- Service configuration and credentials
- Usage analytics and feedback
- Application-level knowledge scope and permissions

### D8 — Governance & Security

**Purpose:** Enforce enterprise security, policy, auditability and lifecycle governance across domains.

Capabilities:

- Authorization policy integration
- Resource / relationship-based access control
- Role and permission administration
- Source permission propagation
- Application enforcement / PEP integration
- Policy evaluation / PDP integration
- Audit trail
- Data access and usage governance
- Knowledge promotion / approval workflow
- Sensitive data policy integration (scope TBD)
- Retention, archive and deletion policy
- Tenant and workspace isolation

### D9 — Operations & Observability

**Purpose:** Operate the platform and its workloads reliably.

Capabilities:

- Job and pipeline monitoring
- Processing failure diagnosis
- Retry / recovery controls
- System and workload health
- Service metrics and logs
- Agent / retrieval / processing trace
- Cost and resource usage
- Capacity and concurrency visibility
- Queue / worker health (implementation-facing)
- Alerts and operational controls

## 3. Primary Product Navigation (Console)

Proposed navigation:

1. **Overview** — usage, health, activity, important failures and quick actions
2. **Knowledge** — Sources, Documents, Collections, Knowledge assets and representations
3. **Processing** — Jobs, pipeline profiles, processing history and failures
4. **Explore** — Search / QA Playground, retrieval debugging and evaluation
5. **Applications** — Agents, knowledge apps, APIs, SDK, MCP and integration
6. **Governance** — access, policy, audit and lifecycle controls
7. **Administration** — tenant, workspace, users, configuration and platform settings

Navigation is a presentation grouping, not a strict domain boundary. Some capabilities may be surfaced in context within other domains.

## 4. Core End-to-End Product Journeys

### Journey A — Onboard and operationalize knowledge

1. Select or register source.
2. Configure ingestion and processing.
3. Run processing and inspect status.
4. Inspect document, extracted content and chunks.
5. Resolve errors or adjust processing.
6. Organize assets into a knowledge collection / scope.
7. Test retrieval.
8. Publish or consume through an application.

### Journey B — Create and validate a knowledge application

1. Create application or Agent.
2. Select knowledge scope and access policies.
3. Configure retrieval and relevant tools.
4. Test against representative queries.
5. Inspect sources, retrieved context and trace.
6. Evaluate against test set.
7. Publish API / MCP / user-facing application.
8. Monitor usage and feedback.

### Journey C — Maintain knowledge freshness

1. Source changes or sync event occurs.
2. Identify affected assets and representations.
3. Reprocess only necessary stages where safe.
4. Refresh affected projections.
5. Evaluate impact and quality.
6. Publish or promote updated representations.
7. Track lineage, versions and rollback where supported.

### Journey D — Govern and promote knowledge

1. Identify candidate knowledge or derived asset.
2. Review evidence, provenance and quality.
3. Validate permissions and policy.
4. Approve or reject.
5. Publish / promote and version.
6. Monitor reuse, impact and feedback.

## 5. Cross-Domain Capability Services

These are cross-cutting services and should not be implemented as independent product silos:

- **Identity & authorization:** authentication, permission context, policy enforcement and source permission propagation.
- **Asset identity & lineage:** stable identity, versioning and relationships across source → processing → representation → knowledge asset.
- **Configuration management:** reusable source, processing, retrieval and application configurations.
- **Event & lifecycle coordination:** change events, processing triggers, projection refresh and deletion propagation.
- **Evaluation:** parsing, extraction, retrieval and knowledge quality.
- **Observability:** trace, metrics, logs, usage, cost and failure diagnostics.
- **API / integration framework:** internal and external contracts, API, SDK, MCP and future interoperability.

## 6. MVP and Delivery Prioritization

### P0 — Core vertical slice

- Workspace / basic tenant model
- File upload and basic source registration
- Processing job lifecycle
- Parsing and normalized content
- Chunk inspection
- Collection / Knowledge Base organization
- Basic retrieval and search playground
- Source citations and retrieval result inspection
- Basic authorization and audit foundations

**Goal:** prove the full loop from source onboarding to usable and inspectable retrieval.

### P1 — Enterprise usability

- Connector framework and incremental sync
- Processing profiles, retries and selective reprocessing
- Versioning and lineage
- Hybrid retrieval and configurable ranking
- Application / Agent integration
- API and MCP access
- Access scope and source permission propagation
- Quality evaluation
- Operational dashboards

### P2 — Advanced knowledge capabilities

- Wiki synthesis and incremental Wiki maintenance
- Knowledge Graph representation and exploration
- Advanced multimodal processing
- Curated knowledge assets and promotion workflow
- Impact-aware updates and quality gates
- Advanced governance, policy and retention
- A2A and expanded interoperability
- Advanced analytics and compounding metrics

Priorities should be revised based on target users, workloads and validated scenarios; this is not a commitment to a fixed roadmap.

## 7. Product Domain vs Implementation Boundary

| Product domain | Product responsibility | Potential implementation components (not decisions) |
| --- | --- | --- |
| Platform & Workspace | tenant, workspace, users, config | Control Plane APIs, relational metadata, identity integration |
| Source Management | source lifecycle and sync | connector framework, source registry |
| Processing | transformation and job lifecycle | workers, orchestrator, queue, stage contracts |
| Asset Management | documents, chunks, collections, curated assets | asset store, metadata, version/lineage |
| Representation Services | derived views and projections | canonical/structured store, indexes, Wiki, graph |
| Retrieval & Explore | search and retrieval quality | retrieval service, search engine, vector index, reranker |
| Applications & Agent Services | user-facing and external consumption | Agent runtime, API, SDK, MCP |
| Governance & Security | policies and audit | PEP/PDP integration, authorization service |
| Operations | health, trace, cost, failures | observability, telemetry, operational tooling |

This mapping is intentionally logical. A domain does not imply a microservice or separate database.

## 8. Product Architecture Open Questions

- What is the definition and boundary of Collection / Knowledge Base / Workspace / Tenant?
- Should representations be first-class managed assets, or mostly projections with selected lifecycle controls?
- Which knowledge asset types require authoring, approval and publication workflows?
- What are the required source connector types for the first target scenario?
- Which retrieval configurations should be user-controlled vs platform defaults?
- What is the minimum Agent/application configuration surface?
- How should source permissions and derived representation permissions propagate?
- What quality signals are required before promoting or publishing knowledge?
- What is the Wiki maintenance lifecycle and incremental update policy?
- What are the initial P0 success metrics?

## 9. Suggested Success Metrics

- Time from source onboarding to first usable retrieval
- Ingestion / processing success and recovery rate
- Processing throughput, latency and cost per source / document
- Retrieval relevance and answer quality on evaluation sets
- Citation / provenance coverage
- Freshness and update propagation latency
- User adoption and reuse across applications
- Knowledge asset reuse / cross-task consumption
- Agent task success attributable to knowledge services
- Governance compliance and audit completeness

## 10. Reference Systems and Adaptation

- **WeKnora:** reference for integrated knowledge ingestion, retrieval, Agent and Wiki experiences, document/chunk inspection, configuration and operational visibility.
- **Nashsu LLM Wiki:** reference for immutable source inputs, structured Wiki maintenance protocols, linked Markdown and incremental synthesis.
- **LangChain OpenWiki:** reference for evidence-aware claims, incremental refresh and update reconciliation patterns. Its repository-centric evidence model must be adapted to enterprise documents and connectors.

References:

- WeKnora: [https://github.com/Tencent/WeKnora](https://github.com/Tencent/WeKnora)
- WeKnora Wiki: [https://github.com/Tencent/WeKnora/blob/main/website-docs/03-features/14-wiki.md](https://github.com/Tencent/WeKnora/blob/main/website-docs/03-features/14-wiki.md)
- Nashsu LLM Wiki: [https://github.com/nashsu/llm\_wiki](https://github.com/nashsu/llm_wiki)
- LLM Wiki concept: [https://github.com/Nuos/nashsu-llm\_wiki/blob/main/llm-wiki.md](https://github.com/Nuos/nashsu-llm_wiki/blob/main/llm-wiki.md)
- LangChain OpenWiki: [https://github.com/langchain-ai/openwiki](https://github.com/langchain-ai/openwiki)
- OpenWiki architecture: [https://github.com/langchain-ai/openwiki/blob/main/openwiki/architecture/overview.md](https://github.com/langchain-ai/openwiki/blob/main/openwiki/architecture/overview.md)

## 11. Derived Documentation

This capability map should be the reference baseline for:

- **Volume 4 — Platform Technical Architecture:** logical components, contracts, deployment and storage decisions.
- **Volume 5 — Knowledge Processing & Transformation:** pipeline stages, stage contracts, orchestration, versioning and recovery.
- **Volume 6 — Knowledge Management:** asset model, lifecycle, versioning, lineage and governance.
- **Volume 7 — Knowledge Evolution:** candidate generation, evaluation, human gating and promotion.
- **Volume 8 — Agent & Knowledge Services:** consumption interfaces, contextual retrieval, Agent, API, SDK and MCP.

