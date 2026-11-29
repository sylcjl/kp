# v2｜Knowledge Feedback 與 WKID 小循環

> Source: https://app.notion.com/p/4252cf37e09d81e89971cdbc2274a34e  
> Notion ID: `4252cf37e09d81e89971cdbc2274a34e` — Notion is authoritative.


## 版本目標｜方向已確認，功能範圍與正式驗收待定

v2 以 Knowledge Feedback 實現任務內的 WKID 小循環。Agent 從目標與情境出發，運用 Wisdom（Skill／Workflow）選擇解法，按需取用 Knowledge（規則／SOP／Playbook）、Information（Canonical／Wiki／RAG 表示）和 Data（來源版本）。任務從實際使用結果取得回饋，調整本次採用的 Knowledge 或 Wisdom，在同一任務的下一次嘗試驗證結果。v1 的授權 Wiki 編寫與多種內容 Schema 作為既有基線。[01 — Platform Strategy & Foundation](../../01-platform-strategy/README.md) · [03.1 — 知識領域模型與 DIKW](../../03-knowledge-architecture/pages/03.1-知識領域模型與-dikw.md) · [v1｜文字＋向量 Hybrid RAG 與可編修 LLM Wiki](v1-文字向量-hybrid-rag-與可編修-llm-wiki.md)

## 2-B｜Knowledge Feedback 的任務小循環

**建議的最小驗收情境（Proposed）。** 使用一個可重試、有來源證據的業務任務。詳細欄位、入口、責任人與通過門檻待確認。

| 步驟 | 試點應觀察的結果 |
| --- | --- |
| 定位一筆回饋 | 從回饋找回任務目標、原回答或操作、實際取用的知識或來源及其版本，記錄使用者指出的問題與預期結果。 |
| 判斷問題屬性 | 核對原文。若問題出在這次使用的規則、適用條件或執行策略，提出限於本任務的 K／W 調整。檢索遺漏、模型表述、工具故障或證據不足分別留原因與處理去向。 |
| 在同一任務再試 | 於同一任務依當前授權採用調整後的規則或策略再執行，記錄這次實際使用的來源與版本。比對原結果、新結果及證據，記錄採用、未採用或仍待驗證的原因，將結果連回原回饋。 |

例如，設備點檢助理第一次提供了 A 型設備的步驟，操作員回饋現場使用 B 型。若兩份已核准 SOP 均正確，Agent 可將本次執行策略調整為「先確認機型，再套用對應 SOP」，在同一筆點檢任務重試並用 B 型 SOP 的當前版本核對步驟。該次重試及結果即構成任務驗證。

**任務與正式資產的界線。** 任務內 Data／Information 保持唯讀，包括原始文件、Canonical、Wiki 與 RAG 表示。任務若要求重新匯入 Data，須先有人核准。若需修復正式 Wiki，另走受委派的資產維護流程。若要把有效做法升級成團隊或企業跨任務可重用的 SOP、Skill 或 Workflow，另行建立候選，保留適用範圍與證據，經品質評估、適用人審及版本化發布。企業 DIKW 大循環是獨立工作線。[07.1 — 評估證據與改善候選](../../07-knowledge-evolution/pages/07.1-評估證據與改善候選.md)

## 支援項目與待決設計

- **2-A 進階 Wiki 維護與發布（支援候選）。** 若試點另需處理正式 Wiki 修訂，可評估差異預覽、衝突合併、品質分流、核准紀錄與回復（ASSET-02／QLT-02／GOV-02）。任務內調整 K／W 可直接再試，正式 Wiki 切版另依既有治理。見 [06.3 — Wiki 編修與人員／Agent 協作](../../06-knowledge-management/pages/06.3-wiki-編修與人員-agent-協作.md)、[ADR（草案）｜依風險分流的知識發布 Gating Policy](../../91-architecture-decisions/pages/adr-依風險分流的知識發布-gating-policy.md)。
- **回饋入口與協作方式（FB-01）。** 2-B 以可追溯的一次任務回饋及重試為規劃基準。統一或跨入口收集、Agent 自動觸發、自動修訂與正式資產升級均待評審。見 [08.3 — Serving Binding、回饋與版本端點](../../08-agent-knowledge-services/pages/08.3-serving-binding-回饋與版本端點.md)、[ADR（草案）｜Workspace／Application／Wiki 的服務綁定與統一回饋](../../91-architecture-decisions/pages/adr-workspace-application-wiki-的服務綁定與統一回饋.md)。

**獨立或未排：** 多種 Wiki 內容 schema 的選擇、自訂及生效版本追溯已排入 v1。完整 Generate Profile 的比較、推出與回退可獨立釋出；KM 回寫、Serving 多版本端點、獨立 KG 未排入。選定代表任務、參與者與可判定的成功條件後，再確認本版的正式驗收。

能力定義見 [02.1 — Overall Feature Map｜產品能力地圖](02.1-overall-feature-map-產品能力地圖.md)；跨版對照見 [02.2 — Release Roadmap｜版本與交付範圍](02.2-release-roadmap-版本與交付範圍.md)。

## 工作包一覽

以下保留既有工作包與 Story 編號。WP0／WP6 擬承接 2-B；WP2、WP3、WP4 的進階 Wiki 工作依 2-A 個案決定。WP1、WP5 提供既有來源與授權能力。

- [WP0｜增量定義](v2-wp0-增量定義.md)

選定代表性任務，界定回饋、同任務重試與結果如何驗證。

- [WP2｜進階品質證據](v2-wp2-進階品質證據.md)

評估進階品質證據。

- [WP3｜進階 Wiki 維護](v2-wp3-進階-wiki-維護.md)

評估進階 Wiki 維護與版本回復。

- [WP4｜人審分流與回復治理](v2-wp4-人審分流與回復治理.md)

評估人審分流與回復治理。

- [WP6｜進階 Agent 協作與回饋](v2-wp6-進階-agent-協作與回饋.md)

從使用者回饋定位任務、回答或操作與來源證據，追蹤同任務再試結果。

**建議交接。** WP6 提供原任務、回饋、歸因與再試紀錄，WP0 對照目標及前後結果。若另立正式資產修訂，WP2 提供相應品質證據，WP4 留下適用政策決策，WP3 依有效決策切版。

## 目標與工作包對照

2-B 是已確認的版本方向。下表為建議分工，2-A 須另行評估是否支援本次試點。兩者的正式驗收仍待定。

| 目標編號 | 對應工作包 |
| --- | --- |
| 2-B Knowledge Feedback 與任務內 WKID 小循環（主目標） | WP0、WP6 |
| 2-A 進階 Wiki 維護與發布（支援候選） | WP0、WP2、WP3、WP4 |

## 平台擴展候選｜Proposed／Open

v1 先交付單一既有 KM 的多 Space 自助配置。P1 候選：Workspace 自助管理、跨用途的完整 Resources／Knowledge Scope UI、原生資源瀏覽、Connector Framework 與首批來源同步、政策相容的跨 Workspace Artifact 重用。上述擴展須另外評估是否有助於 2-B 及是否有開發容量。Named Scope、動態 selector、多權威 Provider、授權投影、Block-level ACL 與技術資源配額屬後續評估。個人場景（含個人 Scope 與個人 Serving）及成本管理（含金額預算與費用管控）均列入未指定版本 Backlog。沿用 Workspace 隔離與知識庫模型。每個 Workspace 可擁有多個 KB；資源綁定將來源納入指定 KB，各 App 可從同一 Workspace 的一個或多個 KB 選用來源。同區跨 KB 單次查詢的交付與驗收版本待排。

