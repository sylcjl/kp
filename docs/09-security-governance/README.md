# 09 — Security & Governance

> Source: https://app.notion.com/p/4252cf37e09d8172849adbc6dc0c520c  
> Notion ID: `4252cf37e09d8172849adbc6dc0c520c` — Notion is authoritative.  
> Synced: 2026-11-30 (Wiki asset decoupling / Source ACL strategy).

## 目的

定義平台安全、身分、授權與資產治理政策。建立「平台共用資料資產、Workspace 獨立來源授權、逐層限縮配置、依當前主體執行授權、獨立治理決策」的一致安全模型。

## 範圍與責任邊界

本卷維護隔離、授權、來源權限、稽核、資料分類與保留政策。03 定義領域關聯；05、06、08 與 10 消費或執行政策，不自行定義另一套。

**2026-12-02｜Serving-first（Confirmed）。** [ADR｜Serving-first 資源綁定與 Derived App Knowledge Scope](../91-architecture-decisions/pages/adr-serving-first-derived-app-knowledge-scope.md) 更新 App 資源關係：Application 透過分型 Serving Binding 使用知識服務，Wiki-only 直接選擇同 Workspace 的發布 Wiki 與核准來源 ceiling，不需要 App→KB；RAG Binding 才選同 Workspace Virtual KB／明確來源。KB 仍是 Wiki 生成與 RAG 檢索的邏輯來源範圍。Derived App Knowledge Scope 是各 Binding ceiling 的治理摘要，不授予查詢權；每個 Binding 按有效 Workspace approval、自身 ceiling、合法 target 來源、當前 Source ACL、委派、政策及實際完整 Lineage 驗權。原有資料歸屬、來源核准、Wiki 獨立資產、撤權及 v0.5／v1／v2 交付邊界維持。舊文中「App 選 KB」須依 RAG／生成配置解讀，非 Wiki-only 通用前置。最新完整圖與契約見 [03.2 — Workspace 與知識資源綁定](../03-knowledge-architecture/pages/03.2-workspace-與知識資源綁定.md)。

## 主題總覽

本卷區分平台資產與 Workspace 的取用授權。Canonical 為平台共用資產；Workspace 是管理、配置與資料取用隔離邊界，建立時須申請 Source Scope，核准後 Resource Binding。Virtual KB 只能從 Workspace Source Scope 選取來源；Wiki 從合法來源生成，Wiki-only App 經 Wiki Binding 取發布資產，RAG Binding 才選同區 KB／明確來源。Derived App Scope 不作運行授權。Authorization 依有效 Binding、目標資源、操作、主體、當前來源讀權、政策與委派判定。共用不代表公開。Wiki 為 Workspace 下的獨立知識資產；App 經 Serving Binding 選用。來源內容讀權以 KM Source ACL 為權威，預設 User-level 動態驗權；Application-level 僅為已驗證 App 受眾共同讀權的供應策略，不另設 Publication Grant。[ADR｜Wiki 資產解耦與 Source ACL Serving Strategy](../91-architecture-decisions/pages/adr-wiki-asset-decoupling-source-acl-serving-strategy.md)。[ADR｜平台共用 Canonical 與 Workspace Source Scope 授權](../91-architecture-decisions/pages/adr-platform-canonical-workspace-source-scope.md)。完整定義、關係圖、隔離及操作案例見 [09.2 — Workspace 隔離、資源角色與委派](pages/09.2-workspace-隔離資源角色與委派.md)，衍生資料 ACL 見 09.3。下表為本卷設計責任導覽，不是已定案的角色矩陣。

| 權限範圍 | 需要分開判斷的操作 |
| --- | --- |
| 09.1 身分驗證與授權執行 | 企業 SSO、公司 PDP、KP PEP、可信 Authorization Context、平台／Workspace／App 三類操作。 |
| 09.2 Workspace 隔離與資源配置 | 共用 Canonical、Workspace Source Scope 申請核准及 Binding、KB／App 選用、操作矩陣與隔離方式。 |
| 09.3 來源 ACL 與衍生資產可見性 | 逐來源與 Lineage 驗證、Wiki 頁面、RAG、Reference、跨入口一致性。 |
| 09.4 Agent 執行與撤權 | 平台同步、背景生成、直接操作及代人執行；撤權影響、Temporal 重驗與失效處置。 |
| 09.5 資產治理與稽核 | Canonical 平台治理、Workspace Wiki 治理、Quality Gate、Human Review、發布、分類、稽核及保留。 |

**2026-12-03 治理擴充提案（Proposed）。** [ADR（草案）｜雙授權模式、Serving Grant 與 Owner 治理視圖](../91-architecture-decisions/pages/adr-dual-authorization-serving-grant-owner-governance.md) 記錄候選 Application-authorized mode 與 Serving Grant、Binding-level 模式選擇及啟用；Source Space Owner 需能治理本來源的跨 Workspace 下游使用、供應受眾及回收，Workspace Owner 則治理本區來源、KB、Wiki、App、Serving Binding 與稽核。詳細四張卡片圖及契約由 [09.5 — 治理權限、稽核與保留](pages/09.5-治理權限稽核與保留.md) §6.1 維護。新模式需公司正式確認，在此之前沿用既有來源 ACL 及不新增 Publication Grant 的規則。

## 跨章節安全原則與分期

- **資料所有權不等於資料使用權。** Canonical 平台共用；每個 Workspace 各自申請、核准、Binding；Workspace 管理權不授予平台資產修改權。
- **配置上限不等於內容讀權。** KB、App 只能限縮來源。當前來源 ACL、適用委派、資料政策及完整 Lineage 仍須驗證。
- **授權與治理不相互取代。** 同步、配置、讀取、編修、品質處置、審核及發布皆有獨立 Action；品質及人審不能覆蓋硬性限制。
- **撤權不等待內容重建。** 對受影響的主體及來源先阻斷取用，依政策另行清理；不同 Workspace 的有效獨立授權不因單一 Binding 撤銷而失效。

v0.5 以預先核准固定 Source Scope、API 上傳、單一共同讀權群組及既有唯讀 Agent 驗收；v1 驗證同一既有 KM 多 Space 配置、逐人逐文件 ACL、背景委派與個別撤權，並承接 Wiki 編修／治理。Workspace 自助申請審批、完整跨 Workspace Canonical 共用驗收、其他 Provider、實體 Schema 及角色關係待另排；詳 [02.2 — Release Roadmap｜版本與交付範圍](../02-product-definition/pages/02.2-release-roadmap-版本與交付範圍.md)。本卷不新增 Release 承諾。

## 架構視覺圖集

[第九章與 Serving Strategy 視覺圖](diagrams/README.md)

## 子頁導覽

- [09.1 — 身分驗證與授權執行](pages/09.1-身分驗證與授權執行.md)

說明 SSO、PDP、PEP、平台級／Workspace 級／App 級 Action、可信 Context 及決策失效。

- [09.2 — Workspace 隔離、資源角色與委派](pages/09.2-workspace-隔離資源角色與委派.md)

定義 Workspace、KB、Application、Workspace Resource、Resource Binding 與 Canonical；說明資源關係、資料隔離、操作授權判定及設備維護／客服案例。

- [09.3 — 來源 ACL 與衍生資料可見性](pages/09.3-來源-acl-與衍生資料可見性.md)

說明來源 ACL、Canonical 及 Wiki／RAG 衍生資產的可見性、逐頁依賴判斷、上傳與讀取分權，並以請假指南案例說明。

- [09.4 — Agent 執行身分與撤權](pages/09.4-agent-執行身分與撤權.md)

區分平台同步、Workspace 背景、直接與代人執行；說明撤權矩陣、拒絕屏障、在途作業及 Temporal 重驗。

- [09.5 — 治理權限、稽核與保留](pages/09.5-治理權限稽核與保留.md)

區分平台共用 Canonical 與 Workspace 衍生資產治理，定義品質處置、發布、人審、分類、稽核、保留與刪除。

## 跨卷依賴

[03 — Knowledge Architecture](../03-knowledge-architecture/README.md)、[04 — Platform Technical Architecture](../04-platform-technical-architecture/README.md)、[06 — Knowledge Management](../06-knowledge-management/README.md)、[07 — Knowledge Evolution](../07-knowledge-evolution/README.md)、[08 — Agent & Knowledge Services](../08-agent-knowledge-services/README.md)、[10 — Operations & Administration](../10-operations/README.md)。

## 決策與待確認事項

**Open：** 公司 PDP／SpiceDB 契約、來源申請審批權威及狀態、來源 ACL 傳播及撤權一致性、Canonical 與其他 Artifact 物理歸屬、分類與保留政策、治理角色及風險分流。平台共用 Canonical 已確認；其他跨 Workspace 處理結果重用仍是提案。

相關決策：[ADR｜平台共用 Canonical 與 Workspace Source Scope 授權](../91-architecture-decisions/pages/adr-platform-canonical-workspace-source-scope.md)（Confirmed）、[ADR（草案）｜Workspace 資源授權與 Application／Agent 身分](../91-architecture-decisions/pages/adr-workspace-資源授權與-application-agent-身分.md)（分工已確認、整合契約 Proposed / Open）、[ADR（草案）｜依風險分流的知識發布 Gating Policy](../91-architecture-decisions/pages/adr-依風險分流的知識發布-gating-policy.md)（Proposed）；[ADR（草案）｜跨 Workspace 處理結果重用與獨立授權](../91-architecture-decisions/pages/adr-跨-workspace-處理結果重用與獨立授權.md)（Proposed）；正式變更記錄於 [91 — Architecture Decisions (ADR)](../91-architecture-decisions/README.md)。

## 參考資料

應用場景來源：[應用場景原始記錄｜Agent 維護、LLM Wiki 客製與 Gating Policy](../92-working-notes/pages/應用場景原始記錄-agent-維護-llm-wiki-客製與-gating-policy.md)。

[Knowledge Platform — Architecture & Capability Consolidation v0.1](../92-working-notes/pages/knowledge-platform-architecture-capability-consolidation-v0.1.md)、[KP Blueprint — Volume Boundary Audit v0.1](../92-working-notes/pages/kp-blueprint-volume-boundary-audit-v0.1.md)。
