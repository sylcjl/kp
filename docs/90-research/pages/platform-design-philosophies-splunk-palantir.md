# 成熟資料與知識平台架構研究｜Splunk、Palantir Foundry 與其他系統

> Source: https://app.notion.com/p/4292cf37e09d81bca0b2f5b2fae8c200?pvs=204  
> Notion ID: `4292cf37e09d81bca0b2f5b2fae8c200` — Notion is authoritative.  
> Status: Proposed; synced 2026-12-01.

**狀態：Proposed / Research Synthesis｜2026-12-01。** Notion 為 SSOT；GitHub 為版本化鏡像。此研究為架構借鑑，不是新技術選型或 Release 承諾。

## Executive Summary

KP 的 RAG 選型應從比較 MongoDB、Elasticsearch、PostgreSQL 的儲存實作，提升到比較成熟平台如何分離資源所有權、邏輯知識表示、實體配置、搜尋執行與安全治理。

- **Splunk：** Search Head、logical Index、physical Bucket、Indexer 與 App/Knowledge Objects 的責任分離。可借鑑穩定 logical resource ID、versioned search unit 與 workload-aware cache；不直接套用 log 的時間分桶。
- **Palantir Foundry：** 最值得長期深研的是 Ontology。它以 Object、Link、Action、Function 和 Security 將資料提升為可查詢、可操作、可治理的業務物件。OSv2 區分 indexing 與 query；Document RAG 也可用 linked Chunk Objects 表示。Object/property read policies 和 mandatory control propagation 的區分對 KP Lineage 特別重要。
- **Databricks / Snowflake：** Workspace-catalog binding、data sharing 與 independent compute 為應用和資料所有權解耦提供先例。
- **Trino / Vespa：** Query planner、capability pushdown、local/global ranking 是跨 partition retrieval 的工程借鑑。
- **Druid / ClickHouse：** Segment / Part 及版本化發布、compaction、pruning 啟發物理儲存生命週期。

**建議：** 沿用既有 Workspace-owned / Source-owned / Resource Binding。近期先完善 logical source、representation/build version、partition/generation registry、retrieval contract；長期才驗證 Knowledge Object Model、typed relation、受治理的 knowledge actions。原本 12 種 RAG 選型仍成立，不因研究改變 v0.5／v1／v2 承諾。

| 決策領域 | 借鑑 | KP 狀態 |
| --- | --- | --- |
| Ownership / binding | Unity Catalog、Snowflake | 沿用既有已確認設計 |
| Distributed retrieval | Splunk、Trino、Vespa | Proposed，先採最小 Retrieval Service |
| Index generation & lifecycle | Splunk、Druid、Palantir Funnel | Proposed，沿用 Temporal |
| Knowledge abstraction | Palantir Ontology | 研究候選，不取代 RAG / Wiki |
| Governed feedback | Palantir Actions / AIP | 後續研究，不承諾業務寫回 |

## 1. 研究範圍及方法

以官方架構與安全文件為證據，比較 logical resource、physical unit、ownership、authorization、query execution、lifecycle、semantic model。區分官方描述與 KP 應用推論；未公開的物理拓撲或同條件 performance 不補造。對照 [RAG 儲存選型](https://app.notion.com/p/4292cf37e09d81ed9e19eead7291ca6f)、[Source Scope ADR](https://app.notion.com/p/4282cf37e09d818abd7fc8e0fd94a329)、[Source ACL ADR](https://app.notion.com/p/4282cf37e09d81c9a1f5cb72fba7c451)、[04.3 Storage](https://app.notion.com/p/4252cf37e09d81149339d4d4cf3e2d4c)、[08.1 Retrieval](https://app.notion.com/p/4252cf37e09d8103829df65250fddf18)、[09.3 ACL](https://app.notion.com/p/4252cf37e09d8116b0f4f14ba0939302)。Canonical 平台共用、Workspace Wiki 獨立、KM ACL 權威不變。RAG 共用資產、實體配置與新語意模型仍需評審。

## 2. Splunk — Search-centric Data Platform

### 2.1 Resource model / distributed search

Index 是邏輯事件資料域，Indexer 執行攝入、索引與搜尋；Search Head 派送查詢到 search peers，收集及合併結果。常見 map 階段由 indexers 執行，reduce 在 Search Head。Knowledge Objects（saved search、欄位抽取、資料模型等）隸屬 App context，可依權限設 private、App 或 global scope；知識物件分享不等於取得底層 index 資料的讀權。來源：[Distributed search](https://help.splunk.com/en/splunk-enterprise/administer/distributed-search/10.6/overview-of-distributed-search/about-distributed-search)、[Map/reduce](https://help.splunk.com/en/splunk-enterprise/administer/distributed-search/9.1/manage-parallel-reduce-search-processing/overview-of-parallel-reduce-search-processing)、[Knowledge object permissions](https://help.splunk.com/en/splunk-enterprise/manage-knowledge-objects/knowledge-management-manual/10.4/get-started-with-knowledge-objects/manage-knowledge-object-permissions)。

![Splunk — Logical Index / Physical Bucket](../assets/platform-design/splunk.svg)

**Mermaid Source（可維護原稿）**

```mermaid
flowchart TD
 A["Apps / Knowledge Objects"] --> S["Search Head / role & index scope"]
 S --> I1["Indexer 1"]
 S --> I2["Indexer 2"]
 S --> I3["Indexer 3"]
 I1 --> R["Merge / reduce"]
 I2 --> R
 I3 --> R
 I1 --> B["Logical indexes / physical time buckets"]
 I2 --> B
 I3 --> B
 B --> C["Local hot / cached warm"]
 B -. SmartStore .-> O["Remote warm bucket master"]
```

圖： Bucket 主要按時間；SmartStore 仍由 indexer 搜尋本機或取回的 bucket。

### 2.2 Logical Index / Physical Bucket

| 層次 | 實際責任 | KP 類比（非同義） |
| --- | --- | --- |
| App / Knowledge Objects | 使用場景、可分享設定 | Application / KB / Wiki / retrieval config |
| Index | 邏輯事件域、資料管理與搜尋設定 | Logical Source / Retrieval Domain |
| Bucket | 有限時間範圍的壓縮 rawdata、tsidx、metadata | 可版本化物理索引單元 |
| Indexer | 本地索引、搜尋、資料管理 | Retrieval Backend / worker |
| Search Head | 查詢分派與結果整合 | Retrieval Coordinator |

同一 Index 可隨資料增加而建立許多 Bucket；Bucket 並非只存搜尋索引，也包含對應 rawdata。SmartStore 將 warm bucket 的主要副本放到遠端 object storage，Indexer 維持 hot buckets、metadata 和近期或常用的本地 cache；未命中的 bucket 先取回再搜尋。這是依搜尋工作集調整物理位置的機制，不是直接對 object store 查詢。[Index storage](https://help.splunk.com/en/data-management/manage-splunk-enterprise-indexers/9.0/indexing-overview/manage-index-storage/how-the-indexer-stores-indexes)、[SmartStore architecture](https://help.splunk.com/en/data-management/manage-splunk-enterprise-indexers/10.4/implement-smartstore-to-reduce-local-storage-requirements/smartstore-architecture-overview)。

Splunk 可透過角色的 srchIndexesAllowed、srchIndexesDefault、srchIndexesDisallowed 定義 index access。App context／knowledge object 權限是另一層。[authorize.conf](https://help.splunk.com/en/splunk-enterprise/administer/admin-manual/10.6/configuration-file-reference/10.6.0-configuration-file-reference/authorize.conf)。

### 2.3 KP 的借鑑

1. logical source identity 不應等於 collection / index / shard。單一大型 Source 可以對應多個 physical units，小型且常一起搜尋的 Sources 可共用 pool。
2. Search Head 的概念支持 Retrieval Coordinator；依已授權 scope 決定 dispatch，保留本地 candidate 和全域融合。
3. Source-aware Placement 不只 affinity grouping，還可日後研究 hot set、cache、prewarming。向量索引對 RAM、冷啟動、遠端取回的效能需另測。
4. Splunk 的 time buckets、事件 schema、SPL 與 KP 文檔向量檢索不同；不能照搬時間分割或宣稱 KP Recall / latency 受其 production 證明。

**2026-12-02 延伸設計（Proposed）。** Splunk Logical Index／Bucket 與 ES Alias 啟發 KP Source Placement Registry：穩定來源 ID 對應實體搜尋位置與發布 generation，而非讓 Workspace Binding 直接指向資料庫容器。Splunk 的 cluster generation 只描述叢集副本配置，並非 KP 的內容版本。對照圖、Registry/Planner 職責及最小實作詳見 [RAG Storage & Retrieval｜Source-aware Partitioning 與資料庫選型](rag-storage-retrieval-candidates.md) 第 5.3 節。既有選型、ADR 狀態及 Release 承諾不變。

## 3. Palantir Foundry — Ontology-centric Operational Platform

### 3.1 Ontology 是什麼？

Foundry 將資料集、模型映射至現實實體；Ontology 包含 Object Types、Link Types、Action Types、Interfaces、Shared Properties 等。Object Type 定義 schema，Object 是具有主鍵與屬性值的實際實體。Link Type 定義關係；Function 與 Action 將可執行的業務邏輯、變更契約及安全規則結合。Ontology 不只是 knowledge graph 或 catalog，而是企業操作層。[Ontology overview](https://www.palantir.com/docs/foundry/ontology)、[Ontologies and spaces](https://www.palantir.com/docs/foundry/ontologies)。

![Palantir Foundry — Ontology-centric Platform](../assets/platform-design/palantir-ontology.svg)

**Mermaid Source（可維護原稿）**

```mermaid
flowchart TD
 APP["Workshop / OSDK / AIP"] --> ON["Ontology: objects / links / actions / functions"]
 ON --> OMS["Ontology Metadata Service"]
 ON --> OSS["Object Set Service"]
 ON --> ACT["Actions / Functions"]
 OSS --> DB["Object databases / OSv2"]
 ACT --> DB
 DS["Datasets / Streams / Models"] --> F["Object Data Funnel"]
 F --> DB
 OMS -. schema .-> F
```

圖： Ontology 是操作層，不等於單一圖資料庫、RAG 或 LLM Wiki。

| Palantir | Responsibility | KP 研究對應 |
| --- | --- | --- |
| Dataset / stream / model | Backing sources | Canonical / raw / structured source |
| Object Type | 可治理的語意 schema | Typed knowledge entity schema |
| Object | 穩定 PK 的實際實體 | Entity / knowledge asset instance |
| Property / Link | 屬性、typed relation、traversal | Evidence / applies_to / related_to |
| Interface | 共用屬性與行為 contract | 跨領域 schema 契約 |
| Function | 可執行邏輯 | Tool / Skill / rule（依責任） |
| Action Type | 可驗證、受控的變更 | Knowledge revision / publish 操作 |
| Object Set | 靜態 PK 或動態 filter 表示 | Saved logical query / scope（候選） |

官方 Ontology 與 Space 為一對一，支持 private/shared ontologies；project-based permissions 管理 schema 資源，object access 則另行授權。KP Workspace 並不是 Foundry Space 的同義詞，不應直接把 Ontology、物件型別或 physical index 一對一綁定 KM Space。

### 3.2 OSv2 Backend / Object Set Service

![Palantir — Object Storage v2](../assets/platform-design/palantir-backend.svg)

**Mermaid Source（可維護原稿）**

```mermaid
flowchart TD
 OMS["Ontology Metadata Service"] -. schema .-> F["Object Data Funnel"]
 DS["Datasets / streams"] --> F
 A["Validated Actions"] --> F
 F --> OS["Object databases / OSv2"]
 OS --> OSS["Object Set Service"]
 OSS --> APP["Apps / Functions"]
 A --> LOG["Action history"]
```

圖： OSv2 責任切分已公開；具體引擎、實體分片鍵與配置演算法未公開。

| Service | Responsibility |
| --- | --- |
| Ontology Metadata Service（OMS） | Object type、Link、Action 等 metadata/schema |
| Object Data Funnel | Batch / streaming datasource indexing、資料同步及 edits |
| Object databases / OSv2 | 已索引的物件資料、查詢計算、協調 edits |
| Object Set Service（OSS） | Search、filter、aggregate、load；保存 Object Sets |
| Actions | 受控物件編輯及 Action 歷史 |
| Functions | 操作情境中的可執行業務邏輯 |

OSv2 將原 OSv1 中耦合的 indexing/querying 責任拆分。Funnel 依資料來源、成本、延遲支援 batch 或 streaming；低延遲情境可評估 direct datasource。靜態 Object Set 保存 PK 集合，動態 Object Set 保存 filter definition；後者隨資料變化更新有效成員。資料集合定義可與物理 object store 分離。[Ontology backend architecture](https://www.palantir.com/docs/foundry/object-backend/overview)、[Indexing / Funnel](https://www.palantir.com/docs/foundry/object-indexing/overview)、[Query compute](https://www.palantir.com/docs/foundry/ontologies/query-compute-usage)。

KP 可參考 OMS/Funnel/OSS 責任分離：Control Plane 維護資源與 representation schema；Temporal 管理建置、發布及重試；Retrieval Service 提供穩定、受授權查詢契約，Backend 專注索引。OSv2 內部 DB 品牌、分片鍵、index format、placement algorithm 未由這些公開文件揭露，不能推定其採用 MongoDB/ES/PG 中任何一種策略。

### 3.3 Security：Schema、Object、Property 與政策傳播

![Palantir — Object Security & Policy Propagation](../assets/platform-design/palantir-security.svg)

**Mermaid Source（可維護原稿）**

```mermaid
flowchart TD
 U["User / AIP"] --> T["Object type / resource access"]
 U --> P["Object / property read policy"]
 U --> M["Mandatory marking / classification"]
 T --> R["Authorized read"]
 P --> R
 M --> R
 R --> D["Derived output"]
 M -->|propagates| D
 R --> A["Separate action submission checks"]
 A --> W["Controlled write / audit"]
```

圖： KP 保留現行來源 ACL 與完整 Lineage；不能將 Palantir 的 read-policy 解耦當作擴權。

Foundry project/Compass 權限管理 Ontology resource definition，物件實例與 property value 由 object/property security policy 或 datasource policy 管理。適用的 object / property policies 可限制 row、column、cell 的可見性，並與 marking、classification-based access control、organization 等 mandatory controls 組合。配置 granular object policy 時，可將讀取權與 backing datasource 的 Viewer access 分離；legacy 模式及資料政策有不同限制。[Ontology permissions](https://www.palantir.com/docs/foundry/object-permissioning/ontology-permissions)、[Object security policies](https://www.palantir.com/docs/foundry/object-permissioning/object-security-policies)。

**重要區別：** Foundry 文件明確說明 row/column read filters 並不自動傳播至 downstream outputs；需要 mandatory controls 才能在衍生或匯出等流向保護資料。[Access control propagation](https://www.palantir.com/docs/foundry/security/access-control-propagation)。

對 KP：讀取前的 Source ACL Filter 只能證明本次可讀；不能保證 Wiki、Agent summary、快取或衍生 Entity 不洩漏。維持現有完整 Lineage、來源權威、現行授權與撤權一致性。若摘要實質依賴 A+B，任何消費者仍須通過 A+B 必要依賴的授權。Palantir 的政策設計是借鑑，不可直接套用為 KP 放寬 KM 原生讀權的理由。

### 3.4 Palantir 如何做 RAG？

![Palantir — RAG as Linked Objects](../assets/platform-design/palantir-rag.svg)

**Mermaid Source（可維護原稿）**

```mermaid
flowchart TD
 PDF["PDF / media set"] --> P["Extract / chunk / embed"]
 P --> DOC["Document object"]
 P --> CH["Chunk: id / text / vector"]
 CH -->|link to original| DOC
 CH -. KP example .-> E["Equipment / Fault / Procedure"]
 Q["Authorized query"] --> CH
 Q --> E
 DOC --> R["Evidence + operational context"]
 E --> R
 R --> APP["Workshop / AIP"]
 APP -. governed action .-> A["Action / audit"]
```

圖： Chunk Object 連回原始 Object 為官方範例；Equipment／Fault／Procedure 為 KP 示例。

官方 Semantic Search workflow 將文本嵌入向量並存至 Object Type 的 vector property。Document processing 範例：PDF media set → text extraction → chunking → embeddings。每個 Chunk 是具有 ID、文字、vector 的物件，連回原始文件物件，Workshop 可在檢索後對照原始媒體。[Semantic Search workflow](https://www.palantir.com/docs/foundry/ontology/using-palantir-provided-models-to-create-a-semantic-search-workflow)、[Document processing / chunking](https://www.palantir.com/docs/foundry/ontology/document-processing)。

KP 已有 Canonical + versioned chunks + Reference；Palantir 的額外價值在於 Chunk 可連至穩定的業務實體，而不是只停在文字相似度。

| Object（維修示例，KP Proposed） | Properties | Typed links |
| --- | --- | --- |
| Equipment | equipment_id、model、location | has_fault、governed_by |
| Fault | fault_id、code、symptom | observed_on、resolved_by |
| Procedure | procedure_id、steps、version | applies_to、supported_by |
| Document | canonical_id、source_version | contains_chunk |
| Chunk | chunk_id、content、embedding | evidence_for、part_of |

以「P-101 泵浦振動異常怎麼處理」為例：先找可讀的相關手冊/案例，透過 entity identity、型號、故障、Procedure 關係收斂範圍，回傳有版本及位置的 evidence；業務工單由有權的外部 Agent / 系統執行，而不是 KP 取得直接業務寫權。這是研究示例，並非已確認產品能力。

### 3.5 Actions、Functions 與 AIP

Action Type 定義一組受控的 object changes 及 side effects；submission criteria 可結合主體、參數、物件狀態和執行上下文，限制何時允許提交。AIP Logic 將 data、logic、action 工具提供給 LLM 提出呼叫，執行仍受 invoking user permissions 控制。AIP 的 workflow / chatbot / eval 在 Ontology 與現有治理基礎上運作。[Action types](https://www.palantir.com/docs/foundry/action-types/overview)、[Submission criteria](https://www.palantir.com/docs/foundry/action-types/submission-criteria)、[AIP Logic blocks](https://www.palantir.com/docs/foundry/logic/blocks)、[AIP overview](https://www.palantir.com/docs/foundry/aip)。

KP 應將知識變更視為可檢查的操作契約，而非 Agent 直接寫 DB。可研究 ProposeRevision、ValidateEvidence、Approve、Publish、Rollback：每個操作有明確參數、版本、授權、品質門檻、審核證據及歷史紀錄。這與既有 Wiki 編修、Quality Gate、v2 WKID Feedback 相容，但不是在 v1 增加完整 Palantir Action runtime 或業務 writeback 的承諾。

### 3.6 Trade-offs / 建議驗證

| 優點 | 代價與限制 |
| --- | --- |
| 物件語意、穩定 identity、關係 | Schema 維護、entity resolution、關聯品質成本 |
| 受治理讀取與受控操作 | 原生 ACL、衍生 policy、審核和版本的複雜度 |
| 可連接 RAG evidence 與業務物件 | 非每份文件需要圖結構；不必將每個 Chunk 都轉成 KG 節點 |
| Indexing / Query 責任分離 | 未公開 OSv2 實體分片與 filtered ANN benchmark |
| AIP 工具及 Action 整合 | KP 需維持 Agent Platform、業務系統與自身知識管理邊界 |

建議以 Document–Chunk–Equipment–Procedure 的小型 typed entity POC 比較一般 RAG、RAG + entity filters/links、Wiki procedure retrieval；固定模型、語料、ACL，量測 evidence accuracy、nDCG、task success、引用定位、撤權與生成錯誤。先用現有儲存與可驗證關聯，不預設 Graph DB。只有質量改善明確才考慮擴充 Knowledge Object Model。

## 4. Databricks Unity Catalog & Snowflake

![Databricks & Snowflake — Logical Entitlement](../assets/platform-design/catalog-sharing.svg)

**Mermaid Source（可維護原稿）**

```mermaid
flowchart TD
 WA["Databricks workspace A"] --> B["Workspace-catalog binding"]
 WB["Databricks workspace B"] --> B
 B --> C["Catalog / table + grants"]
 C --> S["Managed or external storage"]
 P["Snowflake provider objects"] --> SHARE["Secure share"]
 SHARE --> R["Read-only consumer database"]
 R --> W1["Virtual warehouse A"]
 R --> W2["Virtual warehouse B"]
```

圖： Binding 不等於個別授權；Snowflake 直接分享不代表所有跨區／跨雲情境皆零副本。

**Unity Catalog：** workspace-catalog binding 限制 catalog 能由哪些 workspace 取用；即使個人有 SELECT，來自未綁定 Workspace 仍拒絕。Binding 可 read-only。物件 grants、ABAC、row filters、column masks、external locations 和 storage credentials 各有責任。[Workspace-catalog binding](https://docs.databricks.com/aws/en/data-governance/unity-catalog/access-control/workspace-catalog-binding)、[Access control](https://docs.databricks.com/aws/en/data-governance/unity-catalog/access-control/)、[Unity Catalog architecture](https://docs.databricks.com/aws/en/lakehouse-architecture/deployment-guide/unity-catalog)。對 KP 最直接的先例：Workspace Scope 不等於 Source ownership；binding 不等於個別讀權。

**Snowflake：** Storage、Virtual Warehouse Compute、Cloud Services 分層。直接 Secure Data Sharing 在支援範圍內讓 consumer 以 read-only database 引用 provider share、使用自己的運算資源，不需要複製底層資料。[Architecture](https://docs.snowflake.com/en/user-guide/intro-key-concepts)、[Secure Data Sharing](https://docs.snowflake.com/en/user-guide/data-sharing-intro)。對 KP：資料可共用但運算配額／資源應可分離。跨區分享限制、搜尋節點是否能隔離 compute、RAM／cache 成本仍須驗證。Storage/compute separation 不是授權本身。

## 5. Trino & Vespa — Query Planning / Distributed Ranking

![Trino & Vespa — Distributed Query / Ranking](../assets/platform-design/query-execution.svg)

**Mermaid Source（可維護原稿）**

```mermaid
flowchart TD
 T["Trino coordinator"] --> CA["Connector A / worker"]
 T --> CB["Connector B / worker"]
 CA --> TM["Merge / residual processing"]
 CB --> TM
 V["Vespa container"] --> N1["Content node / local rank"]
 V --> N2["Content node / local rank"]
 N1 --> G["Global-phase rank"]
 N2 --> G
 TM -. lesson .-> KP["KP retrieval planner"]
 G -. lesson .-> KP
```

圖： Trino 是 SQL federation、Vespa 是 retrieval/ranking；KP 必須自行驗證跨池 ANN 與 Hybrid 語意。

Trino Coordinator 解析、最佳化及分派 query，workers 經 connector 讀資料；依 connector 支援程度下推 predicate、projection、aggregation、join、limit、Top-N，未下推部分由引擎執行，可用 EXPLAIN 查證。[Trino concepts](https://trino.io/docs/current/overview/concepts.html)、[Pushdown](https://trino.io/docs/current/optimizer/pushdown.html)、[Connector SPI](https://trino.io/docs/current/develop/connectors.html)。

Vespa container dispatch，content nodes 執行 matching、全文／向量、filter、first/second-phase ranking，container 對 merged candidates 做 global-phase ranking。[Distributed serving](https://vespa.ai/ai-search-platform/architecture/distributed-serving/)、[Phased ranking](https://docs.vespa.ai/en/ranking/phased-ranking.html)。

KP 可先定義小型 Retrieval Plan：effective scope、processing profile、search targets、可下推 ACL filter、candidate budgets、deadline、ranking/failure mode。不同 Backend capability 不同，不能假設 local BM25 score、local RRF rank 或不同 embedding 模型分數天然可比較。必要時 overfetch、全域 modality ranks、dedup、authorized reranking；不能安全 pre-filter 的路徑不得將未授權候選送出。此處不建議 v1 實作完整 distributed SQL/ANN engine。

## 6. Apache Druid & ClickHouse — Physical Unit Lifecycle

![Druid & ClickHouse — Physical Unit Lifecycle](../assets/platform-design/physical-units.svg)

**Mermaid Source（可維護原稿）**

```mermaid
flowchart TD
 D["Druid datasource"] --> S1["Time chunks / segments"]
 S1 --> H["Historical / broker"]
 S1 --> C["Compaction / versioned replacement"]
 M["ClickHouse MergeTree"] --> P["Sorted parts in partitions"]
 P --> R["Sparse index / pruning"]
 P --> B["Background merges"]
 C -. lesson .-> KP["Versioned search generation manifest"]
 B -. lesson .-> KP
```

圖： 時間分桶與 Columnar Part 並非 RAG Vector Index；只借鑑生命週期和局部性。

Druid 將 datasource 依時間及 secondary dimension 分成 immutable segments；segment ID 包含 datasource、interval、version、partition。Broker query、Historical 載入與執行、Coordinator 管理 availability；compaction/replacement 治理過小 segments。[Architecture](https://druid.apache.org/docs/latest/design/architecture/)、[Partitioning](https://druid.apache.org/docs/latest/ingestion/partitioning/)、[Segments](https://druid.apache.org/docs/latest/design/segments/)。

ClickHouse MergeTree 把批次寫入存為 sorted/compressed parts，partition key 分組、sort key 建立 sparse index、背景合併同分區 parts。[MergeTree](https://github.com/ClickHouse/ClickHouse/blob/master/docs/get-started/quickstarts/create-your-first-mergetree-table.mdx)、[Parts and merges](https://github.com/ClickHouse/clickhouse-docs/blob/main/docs/managing-data/core-concepts/parts.md)。

KP 借鑑不可變版本／manifest：SourceResource + CanonicalVersion + ProcessingProfile + BuildGeneration → active physical targets；Temporal 建置、驗證可搜尋性、切版、rollback、退役。索引碎片與 placement migration 由資料生命週期管理。Druid/Splunk time partitions 及 ClickHouse OLAP parts 與向量索引不同，不當作直接的 RAG 最佳分區數據。

## 7. 跨系統設計比較與 KP 候選抽象

| Platform | Logical resource | Physical / execution unit | Query coordination | KP 主要啟發 |
| --- | --- | --- | --- | --- |
| Splunk | Index / App / Knowledge Object | Time bucket / indexer | Search Head | 邏輯資料域與實體 bucket 解耦 |
| Palantir | Ontology / Object / Object Set | Object database / index | OSS / Functions | 可治理的語意、行動與證據 |
| Databricks | Catalog / Schema / Table | Managed / external storage | SQL/Spark compute | Workspace binding 與個別 grants 分離 |
| Snowflake | Share / data object | Storage / virtual warehouse | Cloud services | 同源引用、compute 分離 |
| Trino | Catalog / query plan | Connector / task | Coordinator | Capability pushdown、residual |
| Vespa | Schema / rank profile | Content node | Container | Local / global ranking |
| Druid | Datasource | Segment | Broker | 版本化不可變物理單元 |
| ClickHouse | Table | Part / partition | Query engine | 局部性、pruning、merge |

![KP — Logical Knowledge / Retrieval Abstraction](../assets/platform-design/kp-synthesis.svg)

**Mermaid Source（可維護原稿）**

```mermaid
flowchart TD
 W["Workspace App / KB / Serving"] --> A["Effective scope / PEP"]
 A --> C["Source catalog / Canonical versions"]
 C --> RR["Representation registry / lineage"]
 A --> Q["Retrieval planner"]
 RR --> Q
 Q --> PR["Partition / generation registry"]
 PR --> M["MongoDB"]
 PR --> E["Elasticsearch"]
 PR --> P["PostgreSQL"]
 M --> V["Validate / global fusion / context"]
 E --> V
 P --> V
 V --> F["Feedback / quality gate (future)"]
```

圖： 全部新增抽象仍 Proposed；不新增 v1 Graph DB、分散式引擎或業務寫回承諾。

### 7.1 最小分工與未決項

| Contract | Responsibility | 建議階段（非正式 Release） |
| --- | --- | --- |
| Source Catalog | 穩定來源 identity、policy、Canonical version | 沿用已確認資源模型 |
| Representation Registry | RAG/Wiki profile、build、version、lineage；未來 typed entity | v1 用既有 metadata；typed entity 待研究 |
| Resource / Serving Binding | Workspace scope、KB 成員、App 選用 | 不含 physical DB 名稱 |
| Retrieval Plan | Effective scope、targets、filter、budget、ranking/fallback | 最小可測試 contract，不做通用 DSL |
| Partition / Generation Registry | Source + profile + policy domain → one or more physical targets / active generations | 先手動配置，affinity planner 後續 |
| Publication Workflow | Idempotent build / validate / cutover / rollback | 以 Temporal 與既有 Quality Gate 實作 |
| Result Contract | Source/version/reference、ranking mode、ACL、partial failure | 延續 SEC-01、HYB-01 |
| Typed Knowledge / Knowledge Action | Entity、relations、evidence、受治理知識操作 | 研究候選；非 v1 或 v2 新承諾 |

Binding 回答可以用什麼；Representation Registry 回答有哪種表示與版本；Physical Registry 回答去哪裡搜尋；Retrieval Plan 回答本次在何種授權範圍下如何查。不得將四者混成同一資源或 Collection。

### 7.2 POC / decision questions

| POC | 問題 | 指標 |
| --- | --- | --- |
| Logical ID stability | 搬移 Space 或替換 Backend 是否修改 Binding？ | 0 非必要 Binding 變更；Reference 一致 |
| Query planning | 能否縮小合法 fan-out 並維持品質？ | P95 fan-out、Recall、P99、QPS |
| Generation publication | 可否受控切換、rollback、撤權即時阻斷？ | Publication lag、miss/leak、rollback |
| Typed Knowledge Object | 物件/關係/證據是否改善真實任務？ | Evidence accuracy、nDCG、task success |
| Derived policy propagation | 是否在 Wiki、RAG、cache、Agent outputs 保護必要依賴？ | 0 unauthorized exposure |
| Cost / scale | 不因邏輯資源增加引起不可接受物理索引開銷 | Index size、TCO、noisy neighbor |

## 8. Evidence & limitations

本報告為公開官方技術文件研究，未取得 Palantir OSv2 具體底層物理分區演算法、客戶 workload、同條件 RAG SLA；亦未對八套平台實際做 benchmark。所有 KP conceptual mapping、typed knowledge POC、placement contract 仍是 Proposed。保留原 12 種 RAG 候選與現行 ADR；確認採用才新增或更新正式 ADR。後續另以 04.3、08.1、09.3 評審影響。

主要引用已置於各節。卡片圖為依官方概念重繪的理解層，Mermaid 說明更精確資料流；不是 vendor 原圖或未公開拓撲。
