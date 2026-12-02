# RAG Storage & Retrieval｜Source-aware Partitioning 與資料庫選型

> Source: https://app.notion.com/p/4292cf37e09d81ed9e19eead7291ca6f  
> Notion ID: `4292cf37e09d81ed9e19eead7291ca6f` — Notion is authoritative.  
> Status: Proposed; synced 2026-12-01.

**狀態：Proposed｜Architecture Candidate Assessment**　｜　更新：2026-12-01　｜　Notion 為 SSOT；GitHub 僅為版本化鏡像。未決定 Retrieval Backend、分區門檻或正式 SLA。

## Executive Summary

KP v1 需要同時滿足來源權限、跨 Space Hybrid Retrieval、來源資產重用及可擴展搜尋。已確認的模型是 Workspace 管理 KB、Application、選用及 Wiki 資產；Canonical 為平台共用資產，Workspace 必須先獲准來源 Scope 才能引用。RAG Chunk/Embedding 的 Source-owned 共用是本次建議，尚未定案，且須符合版本、Processing Profile、資料政策及實際 ACL。

**建議將 Source-aware、Workload-aware Partitioning 作為 DB-independent 候選原則。** 不以 Workspace 或每次 Binding 複製資料；以實際共同搜尋、Binding Affinity、主題相似度、資料量與讀寫負載分組。大型或高負載 Space 可獨立配置。MongoDB（M3/M4）、Elasticsearch（E3）、PostgreSQL（P2/P3）都能採這種策略，差異主要在跨分區搜尋、原生索引管理、授權防護及維運成本。

| 決策 | 建議與理由 |
| --- | --- |
| 資源模型 | 沿用 Workspace-owned / Source-owned 分工；依現有 ADR 的 Workspace Source Binding → KB 成員 → App/Serving 選用。 |
| 主要候選 | M3：MongoDB 分池；M4：Indexed Views（條件式）；E3：ES 分池 + Routing；P2/P3：PG 分區 / Partial HNSW。 |
| 基準組 | M1、E1（有/無 Routing）；P1 作 PG 基準。M2、E2 作獨立來源對照。 |
| 例外與組合 | W1 Workspace 搜尋副本僅限必要隔離；D1 Knowledge Storage / Retrieval Separation 可配 E/P。 |
| 主要取捨 | MongoDB 託管優勢但跨 Collection Fusion 自行整合；ES 原生分散式 Retrieval 但新增維運；PG RLS/交易優勢但 ANN 過濾與 Hybrid Ranking 需驗證。 |
| 下一步 | 先盤點真實 Space/Binding/Query 分布及託管能力，固定品質與成本比較 P95/P99、QPS、Recall、撤權、索引同步與遷移。 |

**主管決策重點：** 現有 Production 案例只證明各技術有大型應用可行性，不證明 KP 的動態跨來源權限工作負載達標。先確立候選與 POC，不應因單一案例的資料量或原廠延遲數字選定 DB。v0.5 不新增 RAG 承諾；v1 既有 HYB-01、RAG-01、PIPE-02、SEC-01、OPS-01/02 不因研究而修改。

**決策追蹤：** [ADR（草案）｜RAG Source-aware Partitioning 與 Retrieval Backend 選型](../../91-architecture-decisions/pages/adr-rag-source-aware-partitioning.md)。04.3 要求 v0.5 完成 v1 檢索選型評估；本報告是該工程評審候選依據，正式 Hybrid RAG 仍屬 v1。

## 架構圖集

**圖示版本（2026-12-01）：** 各方案與共通流程採逐案卡片式 Presentation Diagram，後附 Mermaid Source；總圖集只作快速總覽。

![十二種 RAG 儲存與搜尋候選架構](../assets/rag-architecture-atlas.svg)

以下各方案另有完整 Mermaid 圖。Notion 原頁另保留 HTML 圖集與 Markdown 附件。

## 1. Purpose / Scope / 既有決策

目的：比較 RAG 實體儲存、全文與向量索引分區、來源授權檢索、擴容及遷移策略。排除 Wiki 生成策略、LLM 回答品質本身及尚未排期的多 Provider。依 2026-11-30 的正式 ADR：Workspace 先申請並獲准 Source Scope；KB 取用核准來源；App 選用 KB／來源與 Serving Scope。舊版「Resource Binding 直接指向 KB」已被取代。Canonical 平台共用已 Confirmed，Wiki 為 Workspace 資產；其他 Artifact 是否跨 Workspace 共用仍 Proposed。Source Space 是主要來源權限邊界，若原生 Document/Attachment 有更細 ACL 必須依原粒度判定。User-level 預設；Application-level 需可信共同讀權證明，不另設 Publication Grant。

![resource-model — Card-style architecture](../assets/rag-diagrams/resource-model.svg)

**Mermaid Source（可維護原稿）**

```mermaid
flowchart TD
 W1["Workspace A / KB + Application"] --> B1["Approved Workspace Source Scope"]
 W2["Workspace B / KB + Application"] --> B2["Approved Workspace Source Scope"]
 B1 --> A["Source A"]
 B1 --> B["Source B"]
 B2 --> B
 B2 --> C["Source C"]
 A --> CA["Canonical + RAG Assets (proposed reuse)"]
 B --> CB["Canonical + RAG Assets (proposed reuse)"]
 C --> CC["Canonical + RAG Assets (proposed reuse)"]
 W1 --> WA["Workspace Wiki A"]
 W2 --> WB["Workspace Wiki B"]
```

圖 1：Workspace B 與 A 引用同一 Source B，並非因綁定複製 Canonical 或 RAG；Workspace Wiki 仍各自管理。圖中的 RAG 共用是提案。

相關正式文件：[ADR｜平台共用 Canonical 與 Workspace Source Scope 授權](https://app.notion.com/p/4282cf37e09d818abd7fc8e0fd94a329)、[ADR｜Wiki 資產解耦與 Source ACL Serving Strategy](https://app.notion.com/p/4282cf37e09d81c9a1f5cb72fba7c451)、[04.3 — 部署、儲存與可靠性](../../04-platform-technical-architecture/pages/04.3-部署儲存與可靠性.md)、[08.1 — Knowledge Serving、Retrieval 與 Reference](../../08-agent-knowledge-services/pages/08.1-knowledge-serving-retrieval-與-reference.md)、[09.3 — 來源 ACL 與衍生資料可見性](../../09-security-governance/pages/09.3-來源-acl-與衍生資料可見性.md)、[02.1 — Overall Feature Map｜產品能力地圖](https://app.notion.com/p/4252cf37e09d815a96a8d60457bf1597)、[02.2 — Release Roadmap｜版本與交付範圍](https://app.notion.com/p/4252cf37e09d81138f80df295808b3bc)。

## 2. 基本術語與架構變數

| 概念 | MongoDB | Elasticsearch | PostgreSQL |
| --- | --- | --- | --- |
| 儲存容器 | Collection | Index | Table |
| 單筆資料 | BSON Document | JSON Document | Row |
| 全文索引 | Search Index / Lucene | Inverted Index / BM25 | GIN + tsvector / ts\_rank |
| 向量索引 | Vector Search Index | dense\_vector kNN | pgvector |
| 不搬移基礎資料的索引子集 | Indexed View | 無直接等價；Alias 不建獨立 HNSW | Partial Index |
| 物理分區 | Collections / Sharding | Indexes / Primary Shards | Declarative Partitions |
| 查詢路由 | KP Registry / filter | Multi-index + custom routing | SQL planner / partition pruning |

Shared / Dedicated Collection 只是資料配置模式，不是 MongoDB 特殊類型。ES Index Group 只是多 Index 的邏輯集合，不是 ES 原生資源；Alias 可提供共同入口，不能取代授權。HNSW 是多層圖近似近鄰索引，不是資料容器，通常犧牲部分 Recall 換取搜尋速度；Flat/ENN 在小範圍可採精確比對。MongoDB Search/Vector Search 由 mongot 非同步維護；ES HNSW 建於 Lucene Segment；PG pgvector ANN filter 及索引掃描行為須實測。

## 3. 候選方案總覽與逐案比較

以下十二種配置包含十種 Backend 方案（M1–M4、E1–E3、P1–P3）與兩種跨 Backend 模式（W1、D1）。圖中 A–G 為示意來源，查詢授權範圍 A、D、G；群組 A/B/C、D/E/F、G 為假設，不是實際資料統計。Search Index 與 Chunk 實體儲存是不同層級；除 W1 或遷移暫態外，預設不因 Workspace Binding 複製資料。

| ID | 架構 | 候選定位 |
| --- | --- | --- |
| M1 | MongoDB — Single Shared Collection | P0 baseline |
| M2 | MongoDB — Collection per Source Space | P1 isolated control |
| M3 | MongoDB — Source-aware Collection Partitioning | P0 primary candidate |
| M4 | MongoDB — Shared Collection + Indexed Views | P0 conditional |
| E1 | Elasticsearch — Single Shared Index | P0 baseline |
| E2 | Elasticsearch — Index per Source Space | P1 isolated control |
| E3 | Elasticsearch — Source-aware Index Partitioning + Routing | P0 primary candidate |
| P1 | PostgreSQL — Shared Table + pgvector + RLS | P1 baseline |
| P2 | PostgreSQL — Source-aware Table Partitioning + pgvector | P0 primary candidate |
| P3 | PostgreSQL — Shared Table + Partial HNSW Indexes | P0 primary candidate |
| W1 | Per Workspace — Materialized Search Projection | P2 exception |
| D1 | Knowledge Storage / Retrieval Separation | P0 composition if needed |

### M1｜MongoDB — Single Shared Collection

共用一個 Collection，Chunk、Embedding、Metadata 同 Document；Space ID 與必要的文件 ACL 欄位同時進入全文及向量過濾。HNSW 為基準；小有效範圍另測 ENN／Flat。

![m1 — Card-style architecture](../assets/rag-diagrams/m1.svg)

**Mermaid Source（可維護原稿）**

```mermaid
flowchart TD
 R["PEP: authorized sources A D G"]
 P0["rag_chunks / A B C D E F G / Text + Vector Index · Space pre-filter"]
 R --> P0
 O["MongoDB Hybrid Fusion"]
 P0 --> O
```

圖 M1：rag\_chunks；MongoDB Hybrid Fusion。圖為概念示意，不代表固定部署拓撲。

| 維度 | 說明 |
| --- | --- |
| 優點 | 不需 Workspace 副本；容器與索引數最少；同 Collection 的 Hybrid Fusion 原生支援；初期開發與維運簡單。 |
| 缺點 | 巨型共享索引與嚴格 Filter 可能增加搜尋成本、降低 Recall；大型來源的讀寫與重建可能影響其他來源；無獨立硬體隔離。 |
| 遷移 / 擴容 | 資料容量不足可 Shard；搜尋吞吐不足優先評估 Search Nodes。拆 Pool 時需資料遷移與索引驗證。 |
| 候選定位 | P0 baseline |

### M2｜MongoDB — Collection per Source Space

每個來源一個 Collection 及各自搜尋索引；只查授權的 Collections，必要時使用 \$unionWith；同模型下向量分數可比較，但全文分數統計與候選截斷仍需處理。

![m2 — Card-style architecture](../assets/rag-diagrams/m2.svg)

**Mermaid Source（可維護原稿）**

```mermaid
flowchart TD
 R["PEP: authorized sources A D G"]
 P0["rag_space_a / A / Text + Vector"]
 R --> P0
 P1["rag_space_d / D / Text + Vector"]
 R --> P1
 P2["rag_space_g / G / Text + Vector"]
 R --> P2
 O["KP 跨 Collection Fusion / Rerank"]
 P0 --> O
 P1 --> O
 P2 --> O
```

圖 M2：rag\_space\_a、rag\_space\_d、rag\_space\_g；KP 跨 Collection Fusion / Rerank。圖為概念示意，不代表固定部署拓撲。

| 維度 | 說明 |
| --- | --- |
| 優點 | 來源生命週期、獨立調校及刪除直觀；小範圍搜尋無跨 Space HNSW 干擾；資料只保存一次。 |
| 缺點 | 大量 Collection、Index、Change Stream 的資源開銷；跨來源 Fan-out；原生 $rankFusion/$scoreFusion 不能跨 Collections；Collection 不等於安全或硬體隔離。 |
| 遷移 / 擴容 | 單一來源可獨立重建；數量大時需合併池及受控搬移。 |
| 候選定位 | P1 isolated control |

### M3｜MongoDB — Source-aware Collection Partitioning

以 Source Partition Registry 將經常共同查詢、相近且符合容量/政策的來源放入同一 Collection；大型或高負載來源獨立。

![m3 — Card-style architecture](../assets/rag-diagrams/m3.svg)

**Mermaid Source（可維護原稿）**

```mermaid
flowchart TD
 R["PEP: authorized sources A D G"]
 P0["rag_pool_01 / A B C / Text + Vector · filter A"]
 R --> P0
 P1["rag_pool_02 / D E F / Text + Vector · filter D"]
 R --> P1
 P2["rag_space_g / G / Dedicated Text + Vector"]
 R --> P2
 O["KP Parallel Retrieval + Global Fusion"]
 P0 --> O
 P1 --> O
 P2 --> O
```

圖 M3：rag\_pool\_01、rag\_pool\_02、rag\_space\_g；KP Parallel Retrieval + Global Fusion。圖為概念示意，不代表固定部署拓撲。

| 維度 | 說明 |
| --- | --- |
| 優點 | 限制巨型索引與過量小索引；來源可重用；可逐步擴展，無 Indexed View 版本依賴；善用既有 MongoDB 託管。 |
| 缺點 | 需要 Registry、跨 Collection 候選整合、容量控制；跨池遷移要寫入與刪除；同一叢集仍共享資源。 |
| 遷移 / 擴容 | 先複製現有 Chunk/Embedding，補追更新，確認可搜尋與權限後切換 generation，最後清理舊副本。 |
| 候選定位 | P0 primary candidate |

### M4｜MongoDB — Shared Collection + Indexed Views

底層 Documents 共用；mongot 在初始建索引及持續 Change Stream 同步時套用 View Definition。M4a 固定 Space 清單，移動時 collMod；M4b 固定 partition\_id 條件，透過 Document Metadata 改變 membership。

![m4 — Card-style architecture](../assets/rag-diagrams/m4.svg)

**Mermaid Source（可維護原稿）**

```mermaid
flowchart TD
 R["PEP: authorized sources A D G"]
 B["rag_chunks · A–G 原始 Documents 僅一份"]
 R --> B
 P0["View 01 / A B C / Flat/HNSW + Text"]
 B --> P0
 P1["View 02 / D E F / HNSW + Text"]
 B --> P1
 P2["View G / G / HNSW + Text"]
 B --> P2
 O["KP Router + Cross-view Fusion"]
 P0 --> O
 P1 --> O
 P2 --> O
```

圖 M4：View 01、View 02、View G；KP Router + Cross-view Fusion。圖為概念示意，不代表固定部署拓撲。

| 維度 | 說明 |
| --- | --- |
| 優點 | 不必跨 Collection 搬移 Documents；各 View 可定義不同索引；小/大來源採不同演算法；可將來源所有權與索引分區分離。 |
| 缺點 | 每個 View Index 仍耗 RAM、Disk、同步資源；跨 View Fusion 需驗證，不能假設與同 Collection Fusion 等價；部署版本限制；View 不等於安全邊界。 |
| 遷移 / 擴容 | M4a 修改 Definition 的重建/服務影響須實測；M4b 對 N 筆 Chunk 更新 metadata，預期增量索引移除/插入但非已驗證效能保證。雙 membership 或新 generation 確認可搜尋後才切換。 |
| 候選定位 | P0 conditional |

### E1｜Elasticsearch — Single Shared Index

單一 Index 含多個 Primary Shards。測試一般分布及 source\_resource\_id custom routing 兩變體；永遠附權限 Filter。

![e1 — Card-style architecture](../assets/rag-diagrams/e1.svg)

**Mermaid Source（可維護原稿）**

```mermaid
flowchart TD
 R["PEP: authorized sources A D G"]
 P0["rag_chunks · shard 0 / A B C D E F G / Lucene segments"]
 R --> P0
 P1["shard 1 / A B C D E F G / BM25 + Vector"]
 R --> P1
 P2["shard 2 / A B C D E F G / BM25 + Vector"]
 R --> P2
 O["ES Coordinator · global candidates / RRF"]
 P0 --> O
 P1 --> O
 P2 --> O
```

圖 E1：rag\_chunks · shard 0、shard 1、shard 2；ES Coordinator · global candidates / RRF。圖為概念示意，不代表固定部署拓撲。

| 維度 | 說明 |
| --- | --- |
| 優點 | 原生全文、向量與 Hybrid；跨 Shard 整合；索引數少；Routing 可減少查詢 Shards。 |
| 缺點 | 高選擇性 Filter 仍影響 HNSW；來源共用索引與資源；Routing hotspot；Primary Shard 數變更通常需 Split/Shrink/Reindex。 |
| 遷移 / 擴容 | 新增 Nodes 搬移既有 Shards；不會自動重切 Primary Shards。以版本化 Index + Alias 做受控發布。 |
| 候選定位 | P0 baseline |

### E2｜Elasticsearch — Index per Source Space

一個 Space 對一個 Index；搜尋時傳授權 Index 清單及 Filter，Coordinator 統一查詢。

![e2 — Card-style architecture](../assets/rag-diagrams/e2.svg)

**Mermaid Source（可維護原稿）**

```mermaid
flowchart TD
 R["PEP: authorized sources A D G"]
 P0["rag_space_a / A / BM25 + HNSW"]
 R --> P0
 P1["rag_space_d / D / BM25 + HNSW"]
 R --> P1
 P2["rag_space_g / G / BM25 + HNSW · 多 Shards"]
 R --> P2
 O["ES Multi-index Search + RRF"]
 P0 --> O
 P1 --> O
 P2 --> O
```

圖 E2：rag\_space\_a、rag\_space\_d、rag\_space\_g；ES Multi-index Search + RRF。圖為概念示意，不代表固定部署拓撲。

| 維度 | 說明 |
| --- | --- |
| 優點 | 來源生命週期一致；可獨立 Mapping、Shard、重建與 Alias；原生 Multi-index Search。 |
| 缺點 | 大量小索引造成 Oversharding、Cluster State 及 Fan-out 開銷；不同 Shard 的 BM25 統計並非天然一致；需維護 ES。 |
| 遷移 / 擴容 | 獨立 Index 版本化重建與 Alias 切換；不需同步 Workspace 副本。 |
| 候選定位 | P1 isolated control |

### E3｜Elasticsearch — Source-aware Index Partitioning + Routing

來源按 Affinity、容量和負載分組；Shared Index 內可用 Source Routing，超大來源獨立 Index。實際 routing 可能碰撞；跨不同 index 的 routing keys 用聯集時可能多查 Shards，仍必須 filter。

![e3 — Card-style architecture](../assets/rag-diagrams/e3.svg)

**Mermaid Source（可維護原稿）**

```mermaid
flowchart TD
 R["PEP: authorized sources A D G"]
 P0["rag_pool_01 / A B C / routing A + filter A"]
 R --> P0
 P1["rag_pool_02 / D E F / routing D + filter D"]
 R --> P1
 P2["rag_space_g / G / Dedicated index · 多 Shards"]
 R --> P2
 O["ES Multi-index Coordinator + Hybrid Fusion"]
 P0 --> O
 P1 --> O
 P2 --> O
```

圖 E3：rag\_pool\_01、rag\_pool\_02、rag\_space\_g；ES Multi-index Coordinator + Hybrid Fusion。圖為概念示意，不代表固定部署拓撲。

| 維度 | 說明 |
| --- | --- |
| 優點 | 兼顧索引數與搜尋範圍；原生 Multi-index、Hybrid Ranking、Custom Routing；來源遷移與版本化可解耦 Binding。 |
| 缺點 | Registry、Mapping 相容性與 Routing 規劃；熱來源可能造成 Shard 偏斜；遷移 Reindex/Bulk Write；ES 維運與同步成本。 |
| 遷移 / 擴容 | 新 Index 先建置、catch-up 更新與刪除、驗證，再原子切換 Alias 或 Registry。Alias 不會自動同步資料。 |
| 候選定位 | P0 primary candidate |

### P1｜PostgreSQL — Shared Table + pgvector + RLS

共享 Table；RLS 依可信授權上下文限制 Rows，配合明確 WHERE 條件。使用 tsvector/GIN 及 ts\_rank 類排序（非原生 BM25），或另評擴充。

![p1 — Card-style architecture](../assets/rag-diagrams/p1.svg)

**Mermaid Source（可維護原稿）**

```mermaid
flowchart TD
 R["PEP: authorized sources A D G"]
 P0["rag_chunks table / A B C D E F G / pgvector HNSW/IVFFlat + GIN + RLS"]
 R --> P0
 O["SQL Top K + Keyword / Vector Fusion"]
 P0 --> O
```

圖 P1：rag\_chunks table；SQL Top K + Keyword / Vector Fusion。圖為概念示意，不代表固定部署拓撲。

| 維度 | 說明 |
| --- | --- |
| 優點 | RLS、交易一致性、SQL 關聯、原生 exact baseline；不需外部搜尋程序同步。 |
| 缺點 | ANN filter 常在索引掃描後套用，嚴格 Filter 可能不足 K；Iterative Scan、索引容量及 Vacuum 調校；Hybrid Fusion 需實作；PG 託管能力待確認。 |
| 遷移 / 擴容 | 可逐步新增 Partial Index 或建立分區表再遷移；RLS 使用非 BYPASSRLS 角色，必要時 FORCE ROW LEVEL SECURITY，限制連線池授權上下文。 |
| 候選定位 | P1 baseline |

### P2｜PostgreSQL — Source-aware Table Partitioning + pgvector

依 Space 或 Pool LIST/HASH 分區，每個實體 Partition 有獨立索引。Query 提供適用 partition key 條件以觸發 pruning；確認跨分區 ANN 計畫。

![p2 — Card-style architecture](../assets/rag-diagrams/p2.svg)

**Mermaid Source（可維護原稿）**

```mermaid
flowchart TD
 R["PEP: authorized sources A D G"]
 B["Parent table · RLS + explicit partition predicate"]
 R --> B
 P0["Partition 01 / A B C / HNSW + GIN"]
 B --> P0
 P1["Partition 02 / D E F / HNSW + GIN"]
 B --> P1
 P2["Partition G / G / HNSW + GIN"]
 B --> P2
 O["SQL Planner / Merge Top K + Fusion"]
 P0 --> O
 P1 --> O
 P2 --> O
```

圖 P2：Partition 01、Partition 02、Partition G；SQL Planner / Merge Top K + Fusion。圖為概念示意，不代表固定部署拓撲。

| 維度 | 說明 |
| --- | --- |
| 優點 | 原生分區與 RLS；透過 Parent Table 管理；索引建置可分批；可縮小掃描範圍。 |
| 缺點 | 多分區增加 Planner/DDL 成本；分區移動涉及 row migration；一般 PostgreSQL Partitioning 非水平分散；跨區 Fusion/效能須驗證。 |
| 遷移 / 擴容 | 新 Partition 建置、資料遷移、鎖定/切換與驗證；大型部署評估獨立檢索 PG/Replica。 |
| 候選定位 | P0 primary candidate |

### P3｜PostgreSQL — Shared Table + Partial HNSW Indexes

同 Table 上建立不同 predicate 的 Partial HNSW；也可疊加 P2，像 CORTO 的 Hash 分區 + per-firm partial HNSW。SQL 條件須能讓 Planner 推論 partial predicate；參數化 generic plan 與跨多池 query 須 EXPLAIN 驗證。

![p3 — Card-style architecture](../assets/rag-diagrams/p3.svg)

**Mermaid Source（可維護原稿）**

```mermaid
flowchart TD
 R["PEP: authorized sources A D G"]
 B["rag_chunks table · Rows 僅一份 · RLS"]
 R --> B
 P0["Partial HNSW P01 / A B C / WHERE partition_id = 01"]
 B --> P0
 P1["Partial HNSW P02 / D E F / WHERE partition_id = 02"]
 B --> P1
 P2["Partial HNSW P03 / G / WHERE partition_id = 03"]
 B --> P2
 O["SQL per-pool candidates + Global Fusion"]
 P0 --> O
 P1 --> O
 P2 --> O
```

圖 P3：Partial HNSW P01、Partial HNSW P02、Partial HNSW P03；SQL per-pool candidates + Global Fusion。圖為概念示意，不代表固定部署拓撲。

| 維度 | 說明 |
| --- | --- |
| 優點 | 不搬移底層 Rows 即可分區索引；可搭配 RLS；索引子集合可獨立調校。 |
| 缺點 | 索引數、WAL、MVCC、Vacuum 成本；Planner 未必選預期索引；跨部分索引仍需 SQL/平台整合；無原生 BM25。 |
| 遷移 / 擴容 | 修改 partition\_id 觸發 row/index 更新，需測量鎖定、WAL、延遲、跨池可見性及 rollback。 |
| 候選定位 | P0 primary candidate |

### W1｜Per Workspace — Materialized Search Projection

Source-owned RAG Master 只生成一次，依 Binding 發布到每 Workspace 搜尋容器；B 會有兩份 projection。

![w1 — Card-style architecture](../assets/rag-diagrams/w1.svg)

**Mermaid Source（可維護原稿）**

```mermaid
flowchart TD
 R["Source master: A B C"]
 P0["Workspace A projection / A B / Text + Vector · B 副本"]
 R --> P0
 P1["Workspace B projection / B C / Text + Vector · B 副本"]
 R --> P1
 O["Workspace-specific search"]
 P0 --> O
 P1 --> O
```

圖 W1：Workspace A projection、Workspace B projection；Workspace-specific search。圖為概念示意，不代表固定部署拓撲。

| 維度 | 說明 |
| --- | --- |
| 優點 | Workspace 可獨立配置、保留與搜尋範圍；適用強制物理/加密隔離（仍須部署層落實）。 |
| 缺點 | 副本、索引與寫入放大；Binding 變化需同步；跨 Workspace 版本、刪除、重試與一致性成本；不符合預設引用重用。 |
| 遷移 / 擴容 | Temporal/Outbox 發布、idempotent upsert、版本水位與 reconciliation；先停供再清理。權限撤銷不等待副本更新。 |
| 候選定位 | P2 exception |

### D1｜Knowledge Storage / Retrieval Separation

PG Control Plane；MongoDB 管 Canonical 與 Workspace Wiki；ES 或 pgvector 專門管理可重建 RAG Search Projection。Chunk/Embedding 可直接存在 Retrieval Backend，若重建 SLA 需要則額外保留版本化 Build Artifact，而非永久雙份查詢資料。

![d1 — Card-style architecture](../assets/rag-diagrams/d1.svg)

**Mermaid Source（可維護原稿）**

```mermaid
flowchart TD
 R["PG Control Plane + Resource Binding"]
 P0["MongoDB Canonical / Wiki / Canonical + Workspace Wiki / 版本與 Lineage"]
 R --> P0
 P1["Temporal / Chunk · Embed · Quality Gate / Publication / CDC / retry"]
 P0 --> P1
 P2["ES / PG retrieval / A B C D E F G / Chunks + Embeddings + Search"]
 P1 --> P2
 O["Knowledge Retrieval API"]
 P2 --> O
```

圖 D1：MongoDB Canonical / Wiki、Temporal、ES / PG retrieval；Knowledge Retrieval API。圖為概念示意，不代表固定部署拓撲。

| 維度 | 說明 |
| --- | --- |
| 優點 | 各系統專注 Workload；儲存與搜尋獨立擴展；可替換 Retrieval Backend；不必複製 Workspace 資料。 |
| 缺點 | 增加部署、同步與 HA/DR 責任；跨 DB publication lag；重建可能須重新 Embedding；必須驗證版本與刪除傳播。 |
| 遷移 / 擴容 | Temporal 發布、版本化 manifest、catch-up、切換與回復；只讓 Active generation 可查。 |
| 候選定位 | P0 composition if needed |

## 4. Permission-aware Retrieval 與資料契約

![permission-flow — Card-style architecture](../assets/rag-diagrams/permission-flow.svg)

**Mermaid Source（可維護原稿）**

```mermaid
flowchart TD
 I["Principal + App / operation"] --> P["PEP: entry permission + approved Workspace scope"]
 P --> K["Legal KB membership + App / Serving selection"]
 K --> ACL["Current KM ACL + delegation + data policy"]
 ACL --> E["Effective authorized source / document scope"]
 E --> REG["Source Partition Registry"]
 REG --> TXT["Text pre-filter"]
 REG --> VEC["Vector pre-filter"]
 TXT --> V["Candidate ACL + active version + lineage validation"]
 VEC --> V
 V -->|allowed| F["Fusion / Reranking / Context / Reference"]
 V -->|denied or unknown| X["Drop without disclosure"]
```

圖：授權在搜尋前與候選供應前均執行。嚴格禁止將受限標題、摘要、正文、分數或引用送入外部 Reranker／LLM，或透過 cache、debug、舊連結洩漏。索引、Routing、RLS/DLS 皆不替代平台對有效授權的核對。Application-level 只有共同讀權證明有效時可最佳化；未知或失效時 fail closed。

**Proposed Chunk Schema：** chunk\_id、source\_resource\_id、document\_id、canonical\_version\_id、build\_id、processing\_profile\_id、chunk\_index、content、embedding、必要 ACL filter 欄位、reference/lineage、partition\_id（依方案）、published generation。不得用 Workspace ID 作來源資產所有權／唯一共用鍵。相同來源、版本、profile、政策與安全邊界才可共用。可用 deterministic ID、版本化 build、active manifest；歷史及 staging 不必索引。Embedding Model 不同即使維度相同也不能直接比較；先固定一個 profile 作 POC。

**同步與發布：** Ingestion → Canonical version → Chunk/Embed → Quality Gate → staging → 確認索引可檢索 → active generation 切換 → 清理舊版。Search ready 狀態不等於新增文件已可檢索；需測資料可見性與完整性。撤權、刪除先由 PEP／active pointer 阻斷，不能等待非同步搜尋索引清理。Rollback 恢復舊 generation 仍依現行權限驗證。Temporal 管理冪等操作、重試、reconciliation 與版本水位。

## 5. Source-aware / Workload-aware Placement

目標是減少實際搜尋跨分區成本，不以來源語意相似度作唯一依據。共同搜尋優先於相似內容；例如設備手冊與維修紀錄不同主題表達但經常共同查詢，應優先共置。

| Signal | 計算或使用方式 |
| --- | --- |
| Query Affinity (Q) | 以近 30 天經授權有效搜尋範圍的共同出現次數 c(i,j)、Jaccard c(i,j)/(c(i)+c(j)-c(i,j)) 與時間衰減；同時保留絕對流量與樣本信心。 |
| Binding Affinity (B) | 已有效的 Workspace Scope、KB 成員及 App 選用的共同配置，依預估/實際 App 流量加權；Cold Start 主要訊號。 |
| Semantic Affinity (S) | 授權內 Source Metadata、主題標籤、摘要向量或分類相似度；只作初始分組／缺乏 Query Logs 時的弱訊號。 |
| Footprint | Chunk count、向量維度、Text/HNSW RAM、Disk、build time、資料成長率。 |
| Workload | Peak read/write QPS、更新頻率、P95/P99、並行搜尋與 Noisy Neighbor。 |
| Hard constraints | 資料分類、地域／加密／保留政策、可共置安全邊界、Backend index/schema/model 相容性及容量上限。 |

初始 pair score（假設、待調校）：Affinity(i,j) = 0.6Q + 0.3B + 0.1S，分數皆正規化 0–1。共查比例高但只有 1 次請求不可與高頻熱群組同等看待；需最小樣本門檻或 Bayesian smoothing／流量加權。大量廣域查詢會形成高階共存關係，可後續採 weighted hypergraph 而非 pair graph。對授權範圍不等於實際 fan-out 的場景，記錄實際 dispatch 的來源集合與 partition 集合，避免由現有 layout 的偏誤自我強化；Query scope telemetry 僅內部彙總，不存未授權內容，限制存取與保留時間。

![affinity — Card-style architecture](../assets/rag-diagrams/affinity.svg)

**Mermaid Source（可維護原稿）**

```mermaid
flowchart LR
 subgraph G1["High co-access: maintenance"]
 A["A: manual"] --- B["B: repair records"]
 B --- C["C: SOP"]
 A --- C
 end
 subgraph G2["High co-access: R&D"]
 D["D: specification"] --- E["E: design"]
 E --- F["F: tests"]
 D --- F
 end
 C -. low affinity .- D
 G["G: large/hot source"] -. capacity rule .- X["Dedicated"]
 G1 --> P1["Pool 01"]
 G2 --> P2["Pool 02"]
 X --> P3["Pool 03"]
```

圖：A/B/C、D/E/F 依共同搜尋群組分池；G 即使與其他來源相關，仍可能因容量或熱點限制獨立。參考 [Schism: Workload-Driven Database Replication and Partitioning](https://dspace.mit.edu/entities/publication/69e184d2-4369-4362-84a9-d5ba0d0263a3)；原研究是交易型 DB，不是 RAG，因此 KP 的採用屬借鑑。

優化目標：min Σq f(q)·(number\_of\_partitions(q) − 1) + λ·latency/imbalance penalty + μ·migration cost。固定允許的容量、安全與可用性上限；不能為降低 fan-out 讓所有來源落在一個過大的分區。以實際 Trace replay 評估 weighted fan-out、p99、負載與遷移成本，非只按相似度聚類。初期可 greedy bin-packing：先獨立放置受政策限制或超大來源；依查詢頻率排序，將新 Space 放入可行且 incremental cross-partition cost 最低的 Pool。若無可行 Pool 建新 Pool。共同搜尋可納入後續 graph/hypergraph partitioner（不是 v1 必做）。

![planner — Card-style architecture](../assets/rag-diagrams/planner.svg)

**Mermaid Source（可維護原稿）**

```mermaid
flowchart TD
 T["Binding graph + authorized query logs + resource metrics"] --> A["Affinity and workload estimates"]
 A --> C["Hard policy / capacity constraints"]
 C --> P["Source Partition Planner"]
 P --> V["Replay and estimate benefit / migration cost"]
 V -->|benefit meets gate| H["Human approval / scheduled migration"]
 V -->|no| S["Keep stable placement"]
 H --> M["Temporal build / catch-up / validate"]
 M --> R["Registry generation cutover"]
 R --> T
```

圖：Planner 產生提案，不直接修改 Binding 或權限。v1 Proposed 最小實作：Registry + 手動分配 + Query Telemetry；後續才評估自動 Rebalance（需另排版本）。新增或移除 App Binding 只變邏輯範圍，不直接搬資料。

### 5.1 Registry、Placement 與 Rebalance

| 欄位 | 責任 |
| --- | --- |
| source\_resource\_id / profile\_id / policy\_domain | 穩定來源與版本／處理及安全邊界 |
| partition\_id / backend\_type | 邏輯 Pool 及實作類型 |
| physical\_target / routing | Collection、View、ES Index、PG partition/index；Backend-specific |
| generation / status | active / building / migrating / retired；原子切換 |
| placement reason / metrics | 容量、affinity、QPS、決策證據 |
| source\_version / publication watermark | 追蹤版本完整性與更新同步 |

Cold Start：依 Binding/Metadata 初始化；Stable：查詢日誌、資源趨勢；Promotion：超大/高流量/隔離來源；Consolidation：小來源合併；Rebalance：持續超門檻且 replay 顯示改善、migration budget 可接受。建議 hysteresis、cooldown、一次遷移上限及人工核准，具體數字待 POC；不因短期流量波動頻繁調整。

![migration — Card-style architecture](../assets/rag-diagrams/migration.svg)

**Mermaid Source（可維護原稿）**

```mermaid
flowchart LR
 A["Old P01: A B C · active"] --> B["Build target P03 for C"]
 B --> C["Catch-up changes + deletes"]
 C --> D["Verify index availability / data + ACL"]
 D --> E["Atomic registry generation switch"]
 E --> F["Retire old C after rollback window"]
 D -->|fail| A
```

圖：新舊索引暫時共存；Registry 決定 active target。切換前保留舊來源可搜尋，去重並驗證版本；切換失敗回舊路徑。撤權仍以最新可信授權判定。

### 5.2 變更、Rebalance 與成本

| 動作 | M3 Collection | M4 Indexed View | E3 Index/Routing | P2/P3 PG |
| --- | --- | --- | --- | --- |
| Binding / ACL 變動 | 更新 scope，無物理遷移 | 同左 | 同左 | 同左 |
| Space 加入 Pool | 寫入目標 Collection | 新資料帶 partition\_id | Bulk index + routing | Insert rows / predicate |
| Space 移出 Pool | 搬 N 筆 / 索引刪增 | M4a 改 View 定義；M4b 更新 N 筆 metadata | Reindex/Bulk + delete | Row migration / partial index update |
| 資料量擴展 | Mongo Sharding/Balancer | 底層 Sharding；索引驗證 | 加 Node/Replica、必要時 Split/Reindex | 本機擴容、Replica／額外分散架構 |
| 關鍵驗證 | 跨 Collection Fusion | 是否 rebuild、增量同步、雙 membership 及索引可見性 | Shard hotspot、routing fan-out、alias cutover | Planner、WAL、Vacuum、鎖定 |

M4a 不應假定修改 View 只改 metadata 且零成本；M4b 不應假定增量同步必然按 N 筆成本線性。MongoDB View 文件指出 v8.0 查來源 Collection 上的 View index，v8.1+ 可查 View，v8.2+ 可在 View pipeline 使用 $rankFusion；僅支援指定 stage（如 $match、$set、$addFields），公司版本及 Search 功能必須確認。例：固定 View predicate = partition\_id 01；把 C 的 5 萬筆文件由 01 改 02，無須重新生成 Embedding，卻仍需 Document Update、索引刪增、Change Stream、Segment merge 與一致性驗證。可使用暫時雙 membership（View predicate 須支援）或新 generation，不能直接 updateMany 就宣稱零中斷。

MongoDB Sharding 主要分散資料/寫入，可新增 Shard、Balancer 遷移 range、Resharding 改 key；Search 的 Scatter-Gather 與索引重建/可見性須另測，不能將一般 CRUD targeted routing 當成搜尋 routing。ES Rebalance 搬整個 Shard，Primary Shard 數不自動變更；Split/Shrink 需符合條件並通常停來源寫入，Reindex 需 catch-up。PG Partitioning 不等於分散式 Sharding，RLS 不等於實體分區。

### 5.3 Source Placement Registry：ES Alias、Splunk Bucket 與 KP 平台抽象（Proposed｜2026-12-02）

**Executive Summary**

本補充延續 5.1 的 Source Partition Registry，採更清楚的名稱 Source Placement Registry（同一概念，不新增第二套 Registry）。它不是另一個資料庫或搜尋引擎，而是 Control Plane 中的來源搜尋資產位置與版本指標：Workspace/KB/App 保持引用穩定的 Source Resource ID，Retrieval Service 在解析有效授權後才找實際 Collection、View、Index、Alias 或 Table Partition。Planner 可依共同搜尋、容量與負載提出調整方案；遷移與發布由 Temporal 負責，底層 Shard、Replica、Node 仍交資料庫管理。v1 先評估 Registry + 手動配置 + Query Telemetry，不把自動 Rebalance 或跨 Backend 遷移列為正式交付承諾。

#### 5.3.1 與 Elasticsearch、Splunk 的設計對照

![Logical Identity vs Physical Search Target](../assets/rag-diagrams/placement-alias-splunk-comparison.svg)

**Mermaid Source（可維護原稿）**

```mermaid
flowchart LR
 subgraph ES["Elasticsearch"]
  direction TB
  A["Alias A / B"] --> AF["Index reference + filter / routing"]
  AF --> I["Shared index: Space A / B / C"]
 end
 subgraph SP["Splunk cluster"]
  direction TB
  LI["Logical index / time buckets"] --> CM["Manager: generation + primary copies"]
  CM --> I1["Peer 1: bucket 1"]
  CM --> I2["Peer 2: bucket 2"]
  CM --> I3["Peer 3: bucket 3"]
 end
 subgraph KP["KP — Proposed"]
  direction TB
  S["Stable source A / B / C"] --> R["Placement Registry"]
  R --> P1["Shared pool: A + B"]
  R --> P2["Dedicated pool: C"]
 end
```


| 機制 | 原生責任與限制 | KP 的借鑑 |
| --- | --- | --- |
| Elasticsearch Index Alias | 邏輯名稱指向一個或多個 Index；可定義 Query DSL filter、routing、write index，支援原子別名操作。Alias 本身不搬資料、不建立獨立 HNSW，也不保證來源授權。以 document ID 直接 GET 不套用 alias filter。 | 讓來源的穩定邏輯引用與實體 Index、索引版本分離；若採 ES，優先使用原生 Alias，而非重新實作相同能力。 |
| Splunk Logical Index / Bucket | Index 是邏輯事件域；Bucket 包含時間範圍的事件及相關索引。Cluster Manager 管理 bucket copies 及 primacy，Search Head 取得 Generation ID 與 peer list，peer 依 generation 選擇 primary bucket copy，避免同一 bucket 的副本重複搜尋。 | 借鑑邏輯資源、實體配置與查詢協調的分離，以及可版本化的搜尋目標。Splunk Generation 是叢集 primary bucket 副本配置，不等於 KP 的內容版本、Build ID 或索引發布 generation，也不是原生 KM Space mapping。 |
| KP Source Placement Registry | Source + Representation/Profile + policy domain → active search target set / generation。可對應不同 Backend 的搜尋容器及 filter/routing 契約。 | 將 ES Alias 的 logical indirection 提升到平台層；將 Splunk 的實體搜尋單元管理思想轉化為 source-aware placement，不複製其底層時間分桶或叢集管理。 |

官方依據：[Elastic — Aliases](https://www.elastic.co/docs/manage-data/data-store/aliases)、[Splunk — Buckets and indexer clusters](https://help.splunk.com/en/splunk-enterprise/administer/manage-indexers-and-indexer-clusters/10.6/how-indexer-clusters-work/buckets-and-indexer-clusters)、[Splunk — How search works in an indexer cluster](https://help.splunk.com/en/splunk-enterprise/administer/manage-indexers-and-indexer-clusters/10.6/how-indexer-clusters-work/how-search-works-in-an-indexer-cluster)。此處為架構借鑑，不宣稱三者具相同效能、資料模型或安全語意。

#### 5.3.2 三項職責與 Retrieval Path

![KP Source Placement — Responsibility Boundaries](../assets/rag-diagrams/placement-registry-responsibilities.svg)

**Mermaid Source（可維護原稿）**

```mermaid
flowchart TD
 W["Workspace / KB / App"] --> B["Approved Resource Binding / selection"]
 B --> A["Effective Scope: current source ACL + PEP"]
 A --> Q["Retrieval Service / Router"]
 Q --> R["Placement Registry: active target + generation"]
 T["Query telemetry / metrics"] --> P["Placement Planner"]
 P --> H["Approved placement plan"]
 H --> M["Temporal migration"]
 M --> R
 Q --> F["Backend adapter + source filter"]
 R --> F
 F --> MO["MongoDB collection / view"]
 F --> ES["Elasticsearch index / alias / routing"]
 F --> PG["PostgreSQL table / partition / partial index"]
```


| Component | 問題 | 責任與不負責事項 |
| --- | --- | --- |
| Resource Binding | 可以使用哪些來源？ | Workspace 已核准 Source Scope → KB 成員 → App Knowledge Scope；只是使用範圍上限，不賦予原生讀權、不記錄實體容器。 |
| Source Placement Registry | 來源的搜尋資產現在在哪？ | 維護來源、表示、profile、政策邊界、實體 target set、active generation 與狀態；不決定讀權、不自行搬資料。 |
| Source Placement Planner | 來源應該放在哪？ | 依 Query Affinity、Binding Affinity、Semantic Affinity、容量、熱點及安全政策產生配置或遷移提案；初期手動，後續再評估自動化。 |
| Retrieval Service / Router | 本次查詢實際去哪查？ | PEP 解析當前主體有效來源及文件範圍；查 Registry，按 target、profile、必要的 ACL filter/routing 分組；執行候選檢索、驗權、融合及引用。 |
| Temporal Migration Workflow | 如何安全完成配置變更？ | Build / catch-up / validate / cutover / cleanup / rollback；冪等操作、更新與刪除傳播、錯誤恢復。 |

Runtime 順序為 Scope Resolution → current Source ACL / PEP → Placement Resolution → Backend Search → Candidate validation → Global Fusion / Reference。Registry 所列 target 是候選搜尋位置，不是授權結果。查詢時同一實體容器所涵蓋的已授權來源可以合併成一次查詢，但保留精確的 source/document ACL 與 active generation 條件；任何未知權限或未知 target 都不允許擴大搜尋範圍。對未授權資料的標題、摘要、分數、引用及外部重排輸入也須防止洩漏。

#### 5.3.3 最小 Registry Contract（候選）

初始可使用 Control Plane 的 Mapping Table（PostgreSQL 為現行候選，不是本節定案），避免另建分散式 placement service。下列為一個 RAG profile、相容政策及同一 MongoDB backend 的示意，非正式 DDL。

| Source Resource | Profile / Policy Domain | Active Target | Filter | Generation |
| --- | --- | --- | --- | --- |
| Space A | p1 / domain-1 | rag_pool_01 | A | 7 |
| Space B | p1 / domain-1 | rag_pool_01 | B | 3 |
| Space C | p1 / domain-1 | rag_pool_01 | C | 2 |
| Space D | p1 / domain-1 | rag_space_d | D | 5 |

長期候選欄位：source_resource_id、representation_type、processing_profile_id、policy_domain、placement_id、backend_type、physical_target、backend-specific filter/routing、active_generation、status、publication_watermark。Source 可以對多個 target（例如超大型來源分段）；多個相容 Source 可以對同一 pool。Generation 指向已驗證的搜尋資產配置，須與 canonical_version/build manifest、embedding model、chunk schema 及可見版本契約相容，不能把每個來源的 generation 當成全域共用單一數字。相同內容 hash 不等於相同來源授權；跨 Workspace 共享 RAG 仍為 Proposed，只有同來源、版本、profile 與政策相容時才評估共享。

v1 可先一個來源一個 active target set，資料模型預留一對多；不需要把實際節點 IP、Shard ID、replica、磁碟路徑寫進 Registry。選用 Single Shared Collection/Index 時，Registry 仍可簡化成共用 target + source predicate，不強制預先拆 Pool。

#### 5.3.4 ES Alias 的使用邊界

若使用 Elasticsearch，Backend Adapter 可將 registry target 實作為 ES index/alias，例如 alias_space_a 指向 rag_pool_01 並配置 source_resource_id = A 的 filter；若寫入依 Source ID routing，查詢必須採相容 routing。遷移後 alias_space_a 改指向 rag_space_a；多 index alias 或 atomic alias swap 可利用原生功能。Alias Filter 不是 ACL，且不適用 GET by ID；index routing 不是資料隔離。索引新增或搬移、補追變更、版本檢查、刪除、readiness 與權限驗證仍由 KP workflow 管理。

若使用 MongoDB，target 可為 Collection／Indexed View + source predicate；PostgreSQL 可為 table／partition／partial-index predicate，實際 plan 須驗證。不要假定 View、Partial Index 等同 ES Alias。使用 ES alias 時應先決定 active generation 的唯一權威：Registry 保存 generation-specific target（可為不變的 versioned alias），或讓 Alias 成為 ES 實體切換權威並由 Registry 維護可驗證的映射及狀態。避免 mutable alias 和 Registry 各自獨立切換造成讀路徑漂移。跨資料庫 metadata 與 ES alias 操作不是同一筆原子交易；需要冪等步驟、版本比對與 reconciliation，失配時 fail closed。

#### 5.3.5 Space A 從 Shared Pool 升級為 Dedicated Target

![Source A — Promotion Without Binding Changes](../assets/rag-diagrams/placement-registry-migration-cutover.svg)

**Mermaid Source（可維護原稿）**

```mermaid
flowchart LR
 B["Workspace / KB / App: Source A (unchanged)"]
 B --> R7["Registry g7: A → rag_pool_01"]
 R7 --> OLD["Old pool: A / B / C"]
 OLD --> BUILD["Build target rag_space_a"]
 BUILD --> C["Catch-up updates + deletes"]
 C --> V["Validate completeness / search visibility / ACL"]
 V -->|pass| CUT["Atomic registry pointer switch: g8"]
 CUT --> NEW["Active: A → rag_space_a; B/C remain in pool"]
 NEW --> CLEAN["Retire old A after rollback window"]
 V -->|fail| OLD
```


在示意中 A、B、C 位於 rag_pool_01，A 的 chunk 數或讀寫負載持續超過容量門檻，Planner 建議獨立配置。Temporal 建立 rag_space_a（或對應新 View / index），重用相容的現有 Embeddings、補追新增／更新／刪除並確認可搜尋性；用 Registry generation 或選定的原生 Alias 權威切換新 target。切換期間須控制併發更新、去重、回復及歷史 target 退役；失敗保留舊 active 路徑，撤權依最新權限處理，不等待索引遷移。A 移出後 B、C 仍在舊 pool，Workspace、KB、App 與 Source A 的 Binding 全程不變。

#### 5.3.6 驗收與決策狀態

| 驗證 | 預期行為 |
| --- | --- |
| Binding stability | Source A 遷移前後 logical source ID、Workspace/KB/App 選用配置不變。 |
| Authorization | 跨 pool、direct lookup、Reference、候選、快取與重排皆按 current ACL；零未授權曝光。 |
| Publication consistency | 新 target 未完整可搜尋前不切換；更新/刪除不遺失；Registry/alias 失配可偵測、回復。 |
| Query fan-out | 按 authorized source set 分組 target，量測共置前後 P95/P99、Recall、QPS、fan-out 與 TCO。 |
| Migration overhead | 量測資料與索引重建成本、暫態副本、availability、Noisy Neighbor；不能只比較修改 mapping 的成本。 |

本節為對既有 Proposed ADR 的補充，不新增第二份 ADR、不改動 Feature ID 或 Release。未決項包含最終 Backend、資料共用政策、target granularity、唯一 active pointer 權威、Registry schema、Planner 門檻、遷移驗收與 rollout 範圍。建議初期只實作必要的 mapping/resolve 與手動配置，根據真實 workload 再擴充自動 Planner。


## 6. 跨 Backend 能力與 Trade-offs

| 項目 | MongoDB | Elasticsearch | PostgreSQL/pgvector |
| --- | --- | --- | --- |
| 來源原生授權 | Collection RBAC；Shared 需 KP PEP | Index RBAC、DLS（版本/授權方案） | RLS（需正確 DB role 與上下文） |
| 分組方案 | M3 Collection / M4 Indexed View | E3 Index / Shard Routing | P2 Table Partition / P3 Partial HNSW |
| 跨容器 Retrieval | \$unionWith 可跨集合；原生 fusion 單 Collection，KP 合併 | 原生 Multi-index + 分散式候選整合 / RRF | SQL / Planner 或自行組合多池候選 |
| 排名 | 全文、Vector native；跨池融合 | BM25、kNN、RRF；BM25 local stats 仍需評估 | GIN FTS + pgvector，融合自行設計 |
| 高選擇性 Filter | pre-filter、ANN/ENN、Flat；待測 | kNN pre-filter、routing；待測 | ANN 候選過濾、iterative scan、partial / partition；待測 |
| 獨立 Search 資源 | Dedicated Search Nodes（若提供） | Data Nodes/replica allocation | 讀 replica 或獨立檢索 cluster |
| 維運 | 既有託管優勢，Search 範圍未確認 | 需確認是否有託管／成本 | 既有 PG 託管較弱，待核實 |
| 同步 | mongot 非同步 | ES near-real-time refresh + KP publication | 同 DB transaction 但讀 replica lag／索引維護 |

M1/E1/P1 是最少容器基線；M2/E2 最易獨立來源管理但容器數膨脹；M3/M4/E3/P2/P3 平衡分區與聚集；W1 除必要隔離外避免。所有基於來源共用的方案須先通過資料政策與共享相容性條件。搜尋結果整合應比較 local top-K overfetch、全域向量 score（同模型/metric）、全文排名差異、按各 modality 全域候選後 RRF、Reranking 及去重；不得將各 pool 的 local rank 直接視作全域 rank。

## 7. Production Evidence / Research References

下列為公開來源自述或原廠受控測試，不是相同硬體與權限條件下的獨立比較。未公布的 QPS、P95、硬體、實際索引分區，不推定為已驗證。

| 案例 | 證據、方法與數字 | 適用與限制 |
| --- | --- | --- |
| MongoDB 官方 Benchmark（2025-07-21） | Amazon Reviews subset 15.3M，Voyage voyage-3-large 2048d，量化；\<50ms、90–95% Recall；約 3% filter、低 limit binary quantization 特定情境約 4× 搜尋工作量，非 4× latency。三 Shards throughput 只小幅改善；原廠建議 Search Node/core 擴容。 | 支持 M1 規模可行性，凸顯 KP 高選擇性 filter；不是跨 Space ACL 或 production SLA。 |
| Condé Nast（MongoDB 客戶案例） | 約 2M image vectors，推薦 1500 QPS、搜尋 500 QPS。 | Production 使用證據；未公開 Collection layout、權限與 P95。 |
| Document360（MongoDB 客戶案例） | 知識庫採 MongoDB Hybrid、權限相關 metadata 及 Reranking；先前討論引用早期 retrieval 數據，非獨立驗證。 | 整合儲存/搜尋與 ACL 參考，不證明 KP 大型共享索引。 |
| MongoDB Community（2024-11-11） | 1000 客戶、每個預計 20k–100k；推薦共享 collection + tenant pre-filter，發文者初步回報約 100ms。 | 單客戶 query；未公開實際載入量、Recall、硬體/併發，不能當作 production benchmark。 |
| MongoDB × Temporal PRA | staging、idempotence、版本化 knowledge collection、模型升級與 active config。 | 公開 reference implementation，非客戶 production 測試；借鑑發布/回復。 |
| Elasticsearch Cypris（2025-05-06） | 5 億級向量/文獻搜尋；初期 30–60 秒，經量化與 segment 最佳化後約 5–10 秒；低於一秒是後續目標。 | 大語料庫真實工程挑戰；不能直接比對 Mongo 受控 benchmark。 |
| Elasticsearch Canals | 全 fleet 約 90M indexed products、50M vectors、400k daily queries；BM25/dense/sparse + downstream ranking，top-3 正確率 63%→96%。 | Production hybrid；案例未完整揭露 index layout、權限與 P95/P99。 |
| Elastic Multi-tenancy engineering | 從 per-tenant index → shared index/routing → 大 tenant 獨立。 | E3 設計參考，未提供 KP 同工作負載數字。 |
| PostgreSQL CORTO / AWS（2026-08-26） | 亞太 46 TB Aurora PG，7.6B 向量、2.5B 文件，384d Nomic；firm\_id HASH + per-firm partial HNSW；writer ingestion、read replica retrieval；DynamoDB text/metadata，S3 原文；案例宣稱 sub-second。 | 大型 production，P2+P3、D1 強證據；單一事務所範圍，不遍歷全 7.6B，Aurora 不等於自管 PG。 |
| PostgreSQL Linear | Google Cloud 案例：300 partitions，獨立 vector search database，DB 整體數十 TB。 | 索引建置與分區實務；向量總數、P95 未公開，待逐篇核實詳細環境。 |
| RAGFlow / WeKnora | RAGFlow 公開 issue 討論 tenant index + KB filter；WeKnora issue #913 討論 shared / per-KB index。 | 開源設計討論，不將提案視為現行版本已交付；最新程式碼未完整核對。 |

### 7.1 Source list

- MongoDB [Vector Search multitenancy](https://www.mongodb.com/docs/vector-search/deployment/multi-tenant-architecture/)；[Search multitenancy](https://www.mongodb.com/docs/search/deployment/multi-tenant-architecture/)；[View support](https://www.mongodb.com/docs/vector-search/query/view-support/)；[rankFusion](https://www.mongodb.com/docs/manual/reference/operator/aggregation/rankfusion/)；[scoreFusion](https://www.mongodb.com/docs/manual/reference/operator/aggregation/scorefusion/)；[Benchmark overview](https://www.mongodb.com/docs/vector-search/benchmark/overview/)；[Benchmark results](https://www.mongodb.com/docs/vector-search/benchmark/results/)。
- MongoDB [Condé Nast](https://www.mongodb.com/solutions/customer-case-studies/conde-nast)；[Document360](https://www.mongodb.com/solutions/customer-case-studies/kovai-ai)；[Community partitioning discussion](https://www.mongodb.com/community/forums/t/vector-search-index-partitioning/303836)；[MongoDB × Temporal PRA](https://github.com/mongodb-partners/mdb-temporal-pra)。
- Elastic [Cypris](https://www.elastic.co/search-labs/blog/building-hybrid-search-at-cypris)；[Canals](https://www.elastic.co/customers/canals)；[Multi-tenancy](https://www.elastic.co/blog/found-multi-tenancy)；[Routing](https://www.elastic.co/docs/reference/elasticsearch/mapping-reference/mapping-routing-field)；[GenAI HA](https://www.elastic.co/docs/deploy-manage/reference-architectures/genai-search-high-availability)；[Shard sizing](https://www.elastic.co/docs/deploy-manage/production-guidance/optimize-performance/size-shards)。
- PostgreSQL [CORTO / AWS](https://aws.amazon.com/blogs/database/cortos-billion-scale-legal-semantic-search-with-aurora-postgresql-pgvector/)；[pgvector official](https://github.com/pgvector/pgvector)；[RLS](https://www.postgresql.org/docs/current/ddl-rowsecurity.html)；[Table partitioning](https://www.postgresql.org/docs/current/ddl-partitioning.html)；[Partial indexes](https://www.postgresql.org/docs/current/indexes-partial.html)；[Running pgvector in production on Aurora](https://aws.amazon.com/blogs/database/running-pgvector-in-production-on-amazon-aurora-postgresql/)。Linear Google Cloud 文章為先前研究線索，原始精確 URL 待定位。
- [WeKnora issue #913](https://github.com/Tencent/WeKnora/issues/913)；[RAGFlow issue #15812](https://github.com/infiniflow/ragflow/issues/15812)；[Schism](https://dspace.mit.edu/entities/publication/69e184d2-4369-4362-84a9-d5ba0d0263a3)。

本次直接重新核對 MongoDB 官方多租戶、View、fusion、Benchmark、Condé Nast、Community partitioning、Elastic Cypris/Canals 與 CORTO AWS 頁；其他連結保留先前研究線索，需核對版本、細節和數字。原廠自述並非獨立重現。

## 8. POC Design / Acceptance

**先盤點：** 來源數量、各 Space p50/p95/max Chunk 及 Index size、資料分布/成長、實際每次搜尋所含 Space 數、共同搜尋次數、有效授權比例、更新及刪除 QPS、主要語言、Search feature/版本/licensing、硬體/HA/DR、公司 SLA。固定相同 dataset、Embedding model、dimensions、distance metric、chunking、query set 與 ACL ground truth；先用相同品質目標比較 latency/QPS，再在相同 SLA 比 TCO。不能用不同硬體或不同 Recall 直接宣稱較快。

| Workload | 測試級距（提案） |
| --- | --- |
| Corpus | 100k / 1M / 10M chunks；依真實成長追加 100M 壓力 |
| Sources | 10 / 100 / 1000；均勻 / 長尾、少數 hot source |
| Authorized scope | 1 / 5 / 20 / 100 spaces；0.01% / 0.1% / 1% / 10% / 100% selectivity，取可行組合 |
| Query | exact identifiers、語意改寫、Hybrid、單源/跨源；zh/en 與專有名詞 |
| Load | 10 / 50 / 100 / 200 concurrent；read-only / concurrent ingestion、冷/暖 cache |
| Index variants | HNSW / exact / flat（可用時）、quantization、routing、pool layout、ANN search params |
| Operational | insert/update/delete、撤權、index publication lag、hot source、partition migration、重建、故障恢復 |

| Metric | 初始建議（非已確認 SLA） |
| --- | --- |
| Unauthorized candidate leakage / outputs | 0；涵蓋全文、向量、候選、Reranker/LLM、Reference/cache/trace |
| Permission revocation / freshness | 符合公司 SLA；fail closed；其他有權者可繼續使用 |
| Filtered Recall@20 | ≥95%（同一授權子集 exact search ground truth） |
| Hybrid nDCG@10 / MRR / Recall@K | 人工標註真實需求，不能以 ANN Recall 替代相關性 |
| Vector P95 / Hybrid P95 | 初始 100ms / 200ms；排除 query embedding、LLM/外部 reranking，另量端到端 |
| P99 / QPS | 固定 Recall/quality 量測，避免平均值掩蓋 tail |
| Resource / TCO | index RAM/disk、CPU、WAL/IO、replicas、建置時間、運維人力；固定 SLA |
| Operational consistency | 無有效內容遺失/未授權內容，量化 migration、publication lag、rollback、backup/restore |
| Placement | average/P95 partition fan-out、single-partition hit rate、weighted cross-partition cost、resource skew、placement benefit vs migration cost |

比較 random pooling、semantic-only pooling、binding-only、query-affinity pooling 及 per-space，使用同一個真實/匿名化 trace replay。分區規劃者的優化目標不是單純減少平均 fan-out；同時控制 P99、Recall 及熱點，並量測 pool migration 對線上 SLA 影響。先以 M1/E1/P1 baseline，再測 M3/E3/P2/P3；若 Mongo 版本允許，M4 提前。M2/E2 用作單源隔離對照；W1 非預設；D1 組合驗證。P0 指研究優先順序，非 release priority 或承諾。人力有限時按版本能力淘汰不可用配置，不一次實作所有方案。

## 9. Decision Framework / Proposed ADR

Hard Gate：通過來源授權正確性、撤權、資料政策、可追溯性、完整性、公司可部署/運維條件。任何不合格方案不得以效能或成本抵銷。通過後按 1–5 分，分數須附實測證據。

| 維度 | 權重（建議） |
| --- | --- |
| 搜尋效能及品質 | 30% |
| 水平擴展／負載隔離 | 20% |
| Partition 管理與遷移 | 15% |
| 基礎設施與維運成本 | 15% |
| 開發複雜度 | 10% |
| 資產重用與一致性 | 10% |

候選決策：M3/M4、E3、P2/P3 以同 workload 評審，不預填主觀分數；P1/M1/E1 基準。Source-aware Partitioning 及 RAG 共用資產策略仍 Proposed；若證據顯示簡單 shared 已符合 SLA，初期不必自動分區。若 Mongo 只提供 CRUD 無 Search、或跨池效能無法達標，需重評 ES/PG；若 PG RLS 是企業硬門檻，另驗 DLS/隔離可否滿足；若 ES 額外 TCO 不足以合理化改善，優先維持已有託管方案。

Open：公司實際 MongoDB/Search/View/ES/PG/pgvector 支援及授權；Scope 數據、共享政策及 ACL 展開；跨 pool ranking；索引 lag、遷移及 rollback；Placement 門檻；最終 SLA。此研究不更改既有 Accepted ADR、Feature Map 或 Roadmap；未定案候選須連回 Proposed ADR，正式決定另行評審。
