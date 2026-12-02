# 02 — Product Definition & Capability Architecture

> Source: https://app.notion.com/p/4252cf37e09d8163bbf9fc2e737a87ba  
> Notion ID: `4252cf37e09d8163bbf9fc2e737a87ba` — Notion is authoritative.  
> Synced: 2026-11-30 (Wiki asset decoupling / Source ACL strategy).

## 目的

將平台策略轉為產品責任、使用者旅程、能力與優先順序。

## 範圍與責任邊界

本頁維護跨版本的產品需求、使用情境及應有行為。不在這裡定義任何一版的測試案例、門檻或上線條件；也不以 UI 選單代替領域分類，或將領域直接等同微服務。權限由 09 維護，畫面規格由 11 維護，工程排程由 12 維護。

**2026-12-02｜Serving-first（Confirmed）。** [ADR｜Serving-first 資源綁定與 Derived App Knowledge Scope](../91-architecture-decisions/pages/adr-serving-first-derived-app-knowledge-scope.md) 更新 App 資源關係：Application 透過分型 Serving Binding 使用知識服務，Wiki-only 直接選擇同 Workspace 的發布 Wiki 與核准來源 ceiling，不需要 App→KB；RAG Binding 才選同 Workspace Virtual KB／明確來源。KB 仍是 Wiki 生成與 RAG 檢索的邏輯來源範圍。Derived App Knowledge Scope 是各 Binding ceiling 的治理摘要，不授予查詢權；每個 Binding 按有效 Workspace approval、自身 ceiling、合法 target 來源、當前 Source ACL、委派、政策及實際完整 Lineage 驗權。原有資料歸屬、來源核准、Wiki 獨立資產、撤權及 v0.5／v1／v2 交付邊界維持。舊文中「App 選 KB」須依 RAG／生成配置解讀，非 Wiki-only 通用前置。最新完整圖與契約見 [03.2 — Workspace 與知識資源綁定](../03-knowledge-architecture/pages/03.2-workspace-與知識資源綁定.md)。

## 核心內容

### 使用者與產品成果

| 使用者 | 要完成的工作 | 如何判斷有價值 |
| --- | --- | --- |
| 知識管理者／來源管理者 | 接入企業來源，檢視匯入、Canonical 與衍生結果，追蹤異常及更新。 | 知道哪個來源及版本造成問題，能在授權範圍內處理，不必要求開發者手動排查。 |
| 知識使用者 | 找到可讀的內容、核對來源，在開放編修且有權時提出修正。 | 能完成真實查詢或修訂任務；搜尋、瀏覽和 Agent 不會給出越權資訊。 |
| 應用開發者／App Owner | 在被委派的範圍配置 App 與來源，測試整合、檢索和引用。 | 能用代表性問題驗證結果，知道是哪個來源、知識版本或取用配置造成差異。 |
| 審核者及平台營運人員 | 按角色審查、發布或追查異常，管理服務與稽核。 | 能看到足以做決策的品質證據與狀態，但不能因處理工作而繞過來源授權。 |

### 端到端產品旅程

| 旅程 | 從哪裡開始、如何完成 |
| --- | --- |
| A｜導入與供應 | 選擇來源及範圍 → 啟動處理 → 檢視版本、失敗與品質結果 → 產出候選表示 → 依適用審核發布 → 人與 Agent 取用。例如，獲授權的呼叫者上傳企業文件，發布後由讀者或代查 Agent 核對 Wiki 引用。 |
| B｜建立與驗證 App | 設定 App 與授權資料範圍 → 以代表性任務測試 Retrieval／Wiki → 核對引用與返回結果 → 開通適用入口 → 收集使用回饋。 |
| C｜維持新鮮度 | 來源有異動 → 確認影響範圍 → 重新處理必要部分 → 驗證新版再發布。撤權是獨立控制，不等待重建。 |
| D｜審核與知識升級 | 提出候選 → 檢查內容品質與證據 → 依政策審批及發布 → 追蹤成效、影響及回復。Quality、Governance、Security 責任分離。 |

### 產品成效與驗證

**Proposed：** 以真實任務驗證整條旅程，而非只展示單一畫面。候選指標含首次取得可用知識的時間、任務完成率、Reference 覆蓋、更新成功率與撤權生效時間。[02.2 — Release Roadmap｜版本與交付範圍](pages/02.2-release-roadmap-版本與交付範圍.md) 提供版本對照。各 Release 子頁維護適用的驗收案例及門檻，未定案的數值標示為待確認。

### 產品文件分工

- **02 主頁**：跨版本的使用者、產品情境與行為約束。
- [02.1 — Overall Feature Map｜產品能力地圖](pages/02.1-overall-feature-map-產品能力地圖.md)：Layer、功能描述、Feature ID 及責任邊界；不列版本承諾。
- [02.2 — Release Roadmap｜版本與交付範圍](pages/02.2-release-roadmap-版本與交付範圍.md)：唯一的跨版本對照；各版本子頁維護本版範圍、排除、待決與驗收。
- WP 文件管團隊做法與交接，不另訂驗收條件。技術決策在 ADR，工程排程在 Volume 12。

改動內容前先確認唯一維護位置；其他頁只放必要連結。

### 應用場景與能力需求

| 場景 | 產品需求 | 細部責任 |
| --- | --- | --- |
| KP-UC-01 人與 Agent 維護知識 | Workspace Owner 可在企業政策內委派。Reader 只能讀，Editor 可在授權範圍編輯，指定 Agent 可依授權提出變更或維護草稿；可查知由誰發起、由誰執行。 | [06 — Knowledge Management](../06-knowledge-management/README.md)、[09 — Security & Governance](../09-security-governance/README.md) |
| KP-UC-02 依應用配置 LLM Wiki | Application Developer 在獲授權時，可在建立或修改 Wiki 時使用平台預設、選擇其他建立方式或自訂。修改可先比較結果，不影響其他應用或擴大來源可見性。 | [03 — Knowledge Architecture](../03-knowledge-architecture/README.md)、[05 — Knowledge Processing & Transformation](../05-knowledge-processing/README.md)、[11 — UI/UX & Applications](../11-ui-ux-applications/README.md) |
| KP-UC-03 風險分流的人工審核 | Wiki 候選須通過品質檢查與適用的人審，違反硬性政策時系統拒絕發布。依風險自動分流是提案，哪些低風險變更可自動放行、哪些變更必審及角色分工仍待確認。 | [07 — Knowledge Evolution](../07-knowledge-evolution/README.md)、[09 — Security & Governance](../09-security-governance/README.md) |

以上是已提出的產品需求，不代表方案、優先順序或交付已定案。Application 與 API 的授權契約見 [08 — Agent & Knowledge Services](../08-agent-knowledge-services/README.md)。

### 主使用場景｜上傳企業資料、生成與使用 LLM Wiki

**API 上傳與來源查證。** 授權呼叫者可上傳獲准範圍內的企業文件、附件或 KM 匯出資料，並以同一來源識別提交新版。平台記錄受理、處理及發布結果，讓 Reader 與代查 Agent 可沿 Wiki 引用核對實際上傳的版本與段落。

**外部 KM 使用情境。** 企業需要把既有 KM 中的資料轉成可用的 LLM Wiki。單一 Application 可經 RAG Binding 從 Workspace Virtual KB 選用同一 KM 的多個 Space；Wiki-only App 經 Wiki Binding 取發布 Wiki，不必直接選 KB。受 Application 委派的 Agent 要能在已配置且授權的完整範圍內彙整、查詢及協助維護 Wiki；人員能直接在介面瀏覽、搜尋、編輯自己有權的 Wiki，也能請 Agent 代查或修改。上述編輯的對象是 KP Wiki；回寫原 KM 是獨立的後續場景。各項能力的釋出順序見 Release Roadmap。

**來源與服務授權。** 背景作業的處理範圍取有效 Workspace Source Scope、Wiki 或 App 已選 KB 來源與執行身分的委派交集；由 App 發起時再受其選用範圍限制。對人供應的內容還須落在該使用者當前的有效來源讀權內。直接上傳資料依可信的授權依據判定，KM 來源須遵守其有效 ACL。Wiki 提案、編修及發布另按目標資源、操作權與治理政策判定。

**撤權與衍生內容。** 撤權獨立於內容重跑。Reader、Agent、Reference 與已開放的檢索入口都須依當前權限供應。混合頁須涵蓋完整來源依賴，無法安全分離時拒絕整頁。共同群組及逐人撤權的處理情境、版本與通過條件見 [02.2 — Release Roadmap｜版本與交付範圍](pages/02.2-release-roadmap-版本與交付範圍.md)。

Workspace 是資產的管理與隔離邊界。平台可有多個 Workspace，每個 Workspace 可擁有多個知識庫（Knowledge Base，KB），每個 KB 歸屬一個 Workspace。Canonical 為平台共用資產；Workspace 先申請核准 Source Scope 後 Resource Binding，KB 只能從核准 Scope 選用來源。App 經 typed Serving Binding 選同區 Wiki 或 RAG；RAG Binding 可選 Virtual KB 與明確來源，跨 KB 查詢交付待排。Derived App Knowledge Scope 為各 Binding ceiling 聯集，僅治理用途。調整單一 App 的選用範圍只改變該 App 的設定。背景處理與實際讀取分別核對委派和來源授權。歸屬決策見 [ADR｜Workspace Knowledge Base 歸屬、來源綁定與 App 使用範圍](../91-architecture-decisions/pages/adr-workspace-knowledge-base-歸屬來源綁定與-app-使用範圍.md)。Wiki 為 Workspace 獨立資產，App 經 Serving Binding 選用；具體實體基數及交付待確認。[ADR｜Wiki 資產解耦與 Source ACL Serving Strategy](../91-architecture-decisions/pages/adr-wiki-asset-decoupling-source-acl-serving-strategy.md)。領域模型見 [03.2 — Workspace 與知識資源綁定](../03-knowledge-architecture/pages/03.2-workspace-與知識資源綁定.md)。相關授權與生成設定見 [ADR（草案）｜Workspace 資源授權與 Application／Agent 身分](../91-architecture-decisions/pages/adr-workspace-資源授權與-application-agent-身分.md)、[ADR（草案）｜LLM Wiki 生成設定的作用範圍與版本](../91-architecture-decisions/pages/adr-llm-wiki-生成設定的作用範圍與版本.md)；原文見 [應用場景原始記錄｜Agent 維護、LLM Wiki 客製與 Gating Policy](../92-working-notes/pages/應用場景原始記錄-agent-維護-llm-wiki-客製與-gating-policy.md)。

### 對外介面與 Console 邊界

GUI Chat、Agent 與 Knowledge API 是知識服務入口；人亦可直接瀏覽或搜尋有權的 Wiki，不必先走對話。Console 的舊提案可用 Overview、Knowledge、Processing、Explore、Applications、Governance 與 Administration 作導覽參考，**不是領域定義或已定案選單**；畫面由 [11 — UI/UX & Applications](../11-ui-ux-applications/README.md) 維護，對外契約由 [08 — Agent & Knowledge Services](../08-agent-knowledge-services/README.md) 維護。各入口何時交付以 [02.2 — Release Roadmap｜版本與交付範圍](pages/02.2-release-roadmap-版本與交付範圍.md) 為準。

### 跨版本品質與審核要求

**Confirmed（需求）：** Canonical 在成為 Projection 輸入前經過 Quality Gate；LLM Wiki 在正式供應前具備品質檢查及人工審核路徑。不合格的 Canonical 不成為下游正式輸入，需要人工審核且尚未核准的 Wiki 候選不進入 Serving。各版如何驗證這兩項要求由對應 Release 頁維護。規則、角色及例外仍待評審。見 [ADR｜KM 至知識服務的七步邏輯流程與介面邊界](../91-architecture-decisions/pages/adr-km-至知識服務的七步邏輯流程與介面邊界.md)。

### App、Wiki 與服務入口的產品假設

**Confirmed：** Workspace 管理獨立 KB、Wiki 與 Applications；App 可透過 Wiki Binding 選擇符合核准 ceiling 與完整 Lineage 的發布 Wiki 版本，或透過 RAG Binding 選擇合法 KB／來源；不強制所有 App 直接選 KB。預設 User-level，Application-level 僅可在受眾共同具備 KM Read Permission 時啟用，不另設 Publication Grant。[ADR｜Wiki 資產解耦與 Source ACL Serving Strategy](../91-architecture-decisions/pages/adr-wiki-asset-decoupling-source-acl-serving-strategy.md)。**Proposed：** 「Wiki 開通預設 Agent、API 與 Chat」先當產品便利性，不把服務基數定成硬性 1:1。正式回饋建議統一收件，按回答或 Wiki 版本定位，而非依入口分三套。參見 [ADR（草案）｜Workspace／Application／Wiki 的服務綁定與統一回饋](../91-architecture-decisions/pages/adr-workspace-application-wiki-的服務綁定與統一回饋.md)、[WeKnora、Nashsu、OpenWiki 與 GitBook 對照｜Wiki 維護、檢索與編修](../90-research/pages/weknora-nashsu-openwiki-與-gitbook-對照.md)。

### Wiki 生成與編修分工

Wiki Generate 能獨立於編修流程演進；生成版本切換不能跳過品質或適用的人工審核。能力詳 Overall Feature Map；版本承諾詳 Release Roadmap。

## 跨卷依賴

[01 — Platform Strategy & Foundation](../01-platform-strategy/README.md)、[03 — Knowledge Architecture](../03-knowledge-architecture/README.md)、[05 — Knowledge Processing & Transformation](../05-knowledge-processing/README.md)、[08 — Agent & Knowledge Services](../08-agent-knowledge-services/README.md)、[09 — Security & Governance](../09-security-governance/README.md)、[11 — UI/UX & Applications](../11-ui-ux-applications/README.md)、[12 — Engineering & Implementation](../12-engineering-implementation/README.md)。

## 決策與待確認事項

Wiki 的 Workspace 獨立歸屬及 Serving Binding 解耦已確認，實體基數、跨 App 共用與策略 UI 的交付仍待確認；版本特定的使用者、Connector、檢索配置與驗收門檻在 [02.2 — Release Roadmap｜版本與交付範圍](pages/02.2-release-roadmap-版本與交付範圍.md) 的對應版本頁維護，不在此頁另列一份。

## 參考資料

應用場景來源：[應用場景原始記錄｜Agent 維護、LLM Wiki 客製與 Gating Policy](../92-working-notes/pages/應用場景原始記錄-agent-維護-llm-wiki-客製與-gating-policy.md)。

[Volume 2 — Product Architecture & Capability Map v0.1](../92-working-notes/pages/volume-2-product-architecture-capability-map-v0.1.md)、[Knowledge Platform — Architecture & Capability Consolidation v0.1](../92-working-notes/pages/knowledge-platform-architecture-capability-consolidation-v0.1.md)。

- [02.1 — Overall Feature Map｜產品能力地圖](pages/02.1-overall-feature-map-產品能力地圖.md)

- [02.2 — Release Roadmap｜版本與交付範圍](pages/02.2-release-roadmap-版本與交付範圍.md)
