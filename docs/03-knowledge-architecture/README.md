# 03 — Knowledge Architecture

> Source: https://app.notion.com/p/4252cf37e09d814bbf27fad82e84b3a4  
> Notion ID: `4252cf37e09d814bbf27fad82e84b3a4` — Notion is authoritative.  
> Synced: 2026-11-30 (Wiki asset decoupling / Source ACL strategy).

## 目的

定義 KP 的知識領域模型與各種表示之間的關係。

## 範圍與責任邊界

本卷維護身分、關聯、版本與 Lineage；處理流程由 05 維護，實體存放由 04 維護，授權政策由 09 維護。

**2026-12-02｜Serving-first（Confirmed）。** [ADR｜Serving-first 資源綁定與 Derived App Knowledge Scope](../91-architecture-decisions/pages/adr-serving-first-derived-app-knowledge-scope.md) 更新 App 資源關係：Application 透過分型 Serving Binding 使用知識服務，Wiki-only 直接選擇同 Workspace 的發布 Wiki 與核准來源 ceiling，不需要 App→KB；RAG Binding 才選同 Workspace Virtual KB／明確來源。KB 仍是 Wiki 生成與 RAG 檢索的邏輯來源範圍。Derived App Knowledge Scope 是各 Binding ceiling 的治理摘要，不授予查詢權；每個 Binding 按有效 Workspace approval、自身 ceiling、合法 target 來源、當前 Source ACL、委派、政策及實際完整 Lineage 驗權。原有資料歸屬、來源核准、Wiki 獨立資產、撤權及 v0.5／v1／v2 交付邊界維持。舊文中「App 選 KB」須依 RAG／生成配置解讀，非 Wiki-only 通用前置。最新完整圖與契約見 [03.2 — Workspace 與知識資源綁定](pages/03.2-workspace-與知識資源綁定.md)。

## 主題總覽

本卷回答知識如何被辨識、表示與追溯。Canonical 是平台共用、可版本化的正規化資產及上游共用契約；RAG、LLM Wiki 與 KG 是衍生表示。顯示給讀者的 Reference 和用於授權的完整來源依賴分開。

## 子頁導覽

- [03.1 — 知識領域模型與 DIKW](pages/03.1-知識領域模型與-dikw.md)

界定 Canonical、Knowledge Type 和基礎知識物件。

- [03.2 — Workspace 與知識資源綁定](pages/03.2-workspace-與知識資源綁定.md)

說明 Workspace Source Scope 申請與 Binding、KB 來源選用、Workspace 獨立 Wiki、App 與 Serving Binding 的關係。

- [03.3 — 來源 Lineage、版本與 Reference](pages/03.3-來源-lineage-版本與-reference.md)

區分來源依賴與可呈現引用，說明如何解析到原始版本。

## 跨卷依賴

[01 — Platform Strategy & Foundation](../01-platform-strategy/README.md)、[04 — Platform Technical Architecture](../04-platform-technical-architecture/README.md)、[05 — Knowledge Processing & Transformation](../05-knowledge-processing/README.md)、[06 — Knowledge Management](../06-knowledge-management/README.md)、[09 — Security & Governance](../09-security-governance/README.md)。

## 決策與待確認事項

**Confirmed。** Workspace 是平台管理及隔離單位。Canonical 為平台共用資產；Workspace 建立時須申請來源範圍，核准後 Resource Binding，形成有效 Workspace Source Scope。每個 Workspace 可擁有多個 KB，KB 只可從該 Scope 選用來源；App 經 typed Serving Binding 使用知識服務；Wiki-only 直接選發布 Wiki／ceiling，RAG Binding 才選同區 Virtual KB／明確來源。跨 KB RAG 查詢的交付待排。Derived App Scope 為治理聯集，不授予查詢權。[ADR｜平台共用 Canonical 與 Workspace Source Scope 授權](../91-architecture-decisions/pages/adr-platform-canonical-workspace-source-scope.md)。Canonical 獨立版控，回復會追加版本。Wiki 為 Workspace 獨立知識資產，App 透過 Serving Binding 選用；生成優先依相同有效 ACL 邊界分區。[ADR｜Wiki 資產解耦與 Source ACL Serving Strategy](../91-architecture-decisions/pages/adr-wiki-asset-decoupling-source-acl-serving-strategy.md)。[ADR｜Workspace Knowledge Base 歸屬、來源綁定與 App 使用範圍](../91-architecture-decisions/pages/adr-workspace-knowledge-base-歸屬來源綁定與-app-使用範圍.md)。**Open。** 外部組織／來源對映、Wiki 與服務綁定基數、精確實體欄位、索引及跨庫一致性待評審。現行模型見 [03.2 — Workspace 與知識資源綁定](pages/03.2-workspace-與知識資源綁定.md)，引用與回復見 [03.3 — 來源 Lineage、版本與 Reference](pages/03.3-來源-lineage-版本與-reference.md)。

除已確認平台共用 Canonical 外，其他跨 Workspace 共用處理結果仍屬後續候選設計，見 [ADR（草案）｜跨 Workspace 處理結果重用與獨立授權](../91-architecture-decisions/pages/adr-跨-workspace-處理結果重用與獨立授權.md)。決策狀態由 [91 — Architecture Decisions (ADR)](../91-architecture-decisions/README.md) 維護。

## 參考資料

應用場景來源：[應用場景原始記錄｜Agent 維護、LLM Wiki 客製與 Gating Policy](../92-working-notes/pages/應用場景原始記錄-agent-維護-llm-wiki-客製與-gating-policy.md)。

[Knowledge Platform — Architecture & Capability Consolidation v0.1](../92-working-notes/pages/knowledge-platform-architecture-capability-consolidation-v0.1.md)、[KP Blueprint — Volume Boundary Audit v0.1](../92-working-notes/pages/kp-blueprint-volume-boundary-audit-v0.1.md)。
