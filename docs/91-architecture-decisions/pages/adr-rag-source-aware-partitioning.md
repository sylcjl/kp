# ADR（草案）｜RAG Source-aware Partitioning 與 Retrieval Backend 選型

> Source: https://app.notion.com/p/4292cf37e09d813cac02c085a80616be  
> Notion ID: `4292cf37e09d813cac02c085a80616be` — Notion is authoritative.  
> Status: Proposed; synced 2026-12-01.

\*\*狀態：Proposed（未決）\*\*｜日期：2026-12-01｜編號、決策負責人：待定。

## Executive Summary

保留已確認的 Workspace Source Scope、KB／App 選用與 Source ACL；Canonical 平台共用，Workspace Wiki 獨立。建議評估來源擁有的 RAG 資產與工作負載感知分區，讓相容且經常共同搜尋的 Space 共置，不因 Binding 複製資料。主要候選 M3/M4（MongoDB）、E3（Elasticsearch）、P2/P3（PostgreSQL/pgvector）。正式選型以實測、公司可部署能力及安全 Hard Gate 為準，並不在本 ADR 接受任何 Backend。完整報告、圖示、案例與 POC 評估在 [RAG Storage & Retrieval｜Source-aware Partitioning 與資料庫選型](../../90-research/pages/rag-storage-retrieval-candidates.md)。

**2026-12-02 Serving-first 對齊（邏輯原則 Confirmed，實體仍 Proposed）。** [ADR｜Serving-first 資源綁定與 Derived App Knowledge Scope](adr-serving-first-derived-app-knowledge-scope.md) 確認 Placement 的 runtime 入口為選定的 RAG Serving Binding → 有效 KB／明確來源與 ceiling → current ACL／PEP → Registry。Wiki-only App 無須依賴 RAG 或 App→KB 路徑；Derived App Scope 聯集不作查詢範圍。原 Registry、Planner、遷移及 Backend 選型狀態不變，詳 [03.2 — Workspace 與知識資源綁定](../../03-knowledge-architecture/pages/03.2-workspace-與知識資源綁定.md)。

## Context / Existing decision

依 [ADR｜平台共用 Canonical 與 Workspace Source Scope 授權](https://app.notion.com/p/4282cf37e09d818abd7fc8e0fd94a329) 與 [ADR｜Wiki 資產解耦與 Source ACL Serving Strategy](https://app.notion.com/p/4282cf37e09d81c9a1f5cb72fba7c451)，來源共用不能放寬原生 ACL。既有 04.3 保留 MongoDB Search 優先候選及 PG/ES 對照；本草案補足可比較的分區配置，不推翻既有已接受決策。v0.5 完成 v1 檢索選型評估；正式 Hybrid RAG 在 v1，無新增交付承諾。

## Proposed alternatives / Rationale

- Shared baseline：M1、E1、P1；獨立來源對照 M2/E2。
- Source-aware：M3 Collection Pools、M4 Indexed Views、E3 Index Pools / Routing、P2 PG Table Partitions、P3 Partial HNSW。
- W1 僅於必要的 Workspace 隔離／副本情境；D1 為主要知識儲存與檢索分離的可選組合。
- Registry 以 Source Resource + Processing Profile + policy domain 映射 active physical target/generation；初始手動 placement + query telemetry 為提案。後續 Planner 以 Query Affinity 優先、Binding 次之、Semantic 輔助，受容量／政策限制，不以 Binding 或 ACL 變動直接搬移物理資料。

```mermaid
flowchart TD
 W["Workspace scope / KB / App"] --> A["Current source ACL + PEP"]
 A --> R["Authorized sources / Registry"]
 R --> M["MongoDB collections / indexed views"]
 R --> E["ES indexes / routing"]
 R --> P["PG partitions / partial indexes"]
 M --> G["Candidate validation / fusion / reranking"]
 E --> G
 P --> G
```

**2026-12-02 補充（Proposed）。** Source Placement Registry 與原 Source Partition Registry 為同一概念；Resource Binding 管使用範圍，Registry 管實體搜尋位置及 active generation，Planner 管配置建議。ES Alias 可作原生 target 抽象，但不能取代 ACL，也不應與 Registry 形成兩套獨立的 active pointer。詳細契約、遷移及驗收見 [RAG Storage & Retrieval｜Source-aware Partitioning 與資料庫選型](../../90-research/pages/rag-storage-retrieval-candidates.md) 第 5.3 節。既有選型、ADR 狀態及 Release 承諾不變。

**2026-12-02 資源模型對齊（Proposed implementation）。** Virtual KB 與 App Scope 均使用穩定來源識別，不依實體 search target；Workspace-owned Wiki 獨立生成及供應。Source Placement Registry／Planner 的抽象須支援此不變式：切換搜尋容器不得修改 Resource Binding／KB／App／Wiki 的邏輯配置。Registry 最小映射可供 v1 Backend 評審，正式實作範圍、遷移自動化、共享 RAG 與自動 Placement 均須依既有選型及 [02.2 — Release Roadmap｜版本與交付範圍](../../02-product-definition/pages/02.2-release-roadmap-版本與交付範圍.md) Backlog 評估。完整資源模型與圖示由 [03.2 — Workspace 與知識資源綁定](../../03-knowledge-architecture/pages/03.2-workspace-與知識資源綁定.md) 維護；本 ADR 仍 Proposed。

## Impact / Validation / Recovery

比較相同授權資料、Embedding、Recall 目標與成本條件：過濾 Recall、Hybrid nDCG、P95/P99、QPS、中文全文、Fan-out、遷移、更新可見性、撤權、Noisy Neighbor、RPO/RTO、TCO。先確認部署版本／授權與必要的 Search 託管能力。Hard Gate 為無未授權內容、完整 Lineage 與符合資料政策；未通過不得以效能分數抵銷。Temporal 管理 build/catch-up/validate/cutover/cleanup；保留舊 generation 供回復，所有讀取依現行 ACL。

Open：最終 Backend、是否允許 RAG 跨 Workspace 共用、容器粒度、Placement 權重／門檻、View 遷移行為、Ranking Fusion、正式 SLA。決策與實測未完成，維持 Proposed。

受影響設計：[04.3 — 部署、儲存與可靠性](../../04-platform-technical-architecture/pages/04.3-部署儲存與可靠性.md)、[08.1 — Knowledge Serving、Retrieval 與 Reference](../../08-agent-knowledge-services/pages/08.1-knowledge-serving-retrieval-與-reference.md)、[09.3 — 來源 ACL 與衍生資料可見性](../../09-security-governance/pages/09.3-來源-acl-與衍生資料可見性.md)。
