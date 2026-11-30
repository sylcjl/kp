# ADR（草案）｜LLM Wiki 生成設定的作用範圍與版本

> Source: https://app.notion.com/p/4252cf37e09d81e2bea3e3d0b6d0ca76  
> Notion ID: `4252cf37e09d81e2bea3e3d0b6d0ca76` — Notion is authoritative.  
> Synced: 2026-11-30 (Wiki asset decoupling / Source ACL strategy).

**2026-11-30｜生成模型更新：** [ADR｜Wiki 資產解耦與 Source ACL Serving Strategy](adr-wiki-asset-decoupling-source-acl-serving-strategy.md) 確認 Wiki 為 Workspace 獨立資產，依 Source Scope、Generate Profile / Schema、治理政策生成；優先依相同有效 ACL 與相容資料政策分區，非固定一 Space 一 Wiki。生成限有效 Workspace Scope、所選 KB 來源及服務委派；由 App 發起時再驗 App Scope，非所有 Wiki 永久歸 App 所有。來源 ACL 與完整 Lineage 保留，跨 App 重用及分區實作交付另排。既有 v1 Schema 客製化與版控提案狀態不變。

**狀態｜v1 Wiki 內容 Schema 客製化已確認；完整 Generate Profile 的實作與漸進釋出設計待評審。**  
**編號與負責人：待指派**

## 背景與變更範圍

不同應用可對同一批經授權的來源產出不同 Wiki。提案把生成設定綁定 Wiki、解析後的來源範圍與版本，保護 Workspace 內的原始來源與其他 Wiki 的設定。

## 已確認｜v1 Wiki 內容 Schema

有設定權的維護者可從至少兩種結構不同的 Wiki 內容 Schema 選擇，調整頁型、章節、欄位或頁面模板，儲存後綁定目標 Wiki，並查明其生效版本。每次生成記錄所用的 Schema 識別與版本，供維護者從作業追到候選頁，核對實際產出符合所選及客製結構。儲存設定或生成候選後，仍須通過既有品質檢查及適用發布治理才供一般 Reader 使用。驗收操作見 [05.4 — LLM Wiki Generate Profile 與重建](../../05-knowledge-processing/pages/05.4-llm-wiki-generate-profile-與重建.md) 及 [v1｜文字＋向量 Hybrid RAG 與可編修 LLM Wiki](../../02-product-definition/pages/v1-文字向量-hybrid-rag-與可編修-llm-wiki.md)。

## 其餘生成設定的建議方案

- 設計提案允許從平台預設、Preset 或經授權自訂的 Wiki Profile 建立 Wiki，設定變更保留版本。Workspace 可提供預設設定。多個 Wiki 是否共用完全相同的來源集合，以及 Wiki Profile 如何限縮 App 的選用範圍，仍待評審。App 從 Workspace KB 選取來源，Wiki 的生成範圍可在該 App 的選用範圍內再限縮。
- v0.5 驗證一份 Wiki 與固定的生成配置，記錄實際工作流程及來源版本。v1 納入組成 Wiki 內容 Schema 的頁型、章節、欄位與模板客製化。語言、抽取粒度、更新模式等較廣的生成調參介面另行評審。
- 每次執行固定配置與來源版本，結果附完整 Lineage。變更設定形成可比較的候選版；已發布內容在新候選通過適用的品質與治理決策後才切換。回退 Profile 僅影響後續作業，不能回復已撤銷的來源讀權。
- 設定本身不賦予來源讀取權。Wiki 讀取、生成可用來源與發布門檻分開處理；無法安全保留來源權限的混合內容分拆或不發布。

## 多來源場景的適用限制

[02 — Product Definition & Capability Architecture](../../02-product-definition/README.md) 在 v1 驗證有配置權者為目標 App 從 Workspace KB 自助選用同一既有 KM 的多個 Space，調整後儲存並查閱生效集合。跨獨立來源的擴充列入 backlog。每份 Wiki 的實際輸入受同一 Workspace 內的 App 範圍限縮。每個來源對應幾份 Wiki 仍待評審。生成設定、來源範圍與使用者可見範圍是不同約束。候選和發布版需保留實際來源依賴；對混合來源的內容，只有在讀者能讀取所有必要來源或能安全分離時才提供。來源變動或撤權先套用 [ADR（草案）｜Workspace 資源授權與 Application／Agent 身分](adr-workspace-資源授權與-application-agent-身分.md)，再非同步更新內容。

## 替代方案與代價

Workspace 內統一設定最簡單，但應用間互相影響；每個 App 各複製來源資料 自由度高但重複資料與治理。Wiki 級版本化設定可隔離用途，但要追蹤生成成本、版本、影響範圍及來源撤權。

## 完整 Generate Profile 的獨立工作線｜分階段釋出

**Confirmed（範圍）：** 完整 Generate Profile 的評估、逐步釋出與回退可獨立規劃。v1 交付內容 Schema 選用、客製、綁定、版本追溯與實際生成。Wiki 編輯、Agent 協助編修、編修候選與合併，不是這一階段的前置；人員編修的交付版本以 Release Roadmap 為準，與 Generate 版控無前置綁定。Serving Runtime 多版本及 KM 回寫亦不在第一階段。

**Proposed（最小切版）：** 每個生成工作在開始時固定 Generate Profile 版本與 Canonical 來源版本，記錄實際使用的生成配置。對照現行版與候選版，使用相同且可驗證授權的來源版本比較內容差異、引用與品質；候選結果不覆寫既有發布版。通過評估與核准才切換後續作業使用的 Generate Profile。已在跑的 Job 不改版本。每次生成的輸出若要發布，仍經 Wiki Quality Gate 及適用的 Human Review；生成設定核准不等於內容已核准。

第一階段可先用作業參數或內部路由指定版本，不必開每版對外端點。**回退生成設定只影響後續工作，不自動回滾 Wiki 內容或來源權限。** 首輪驗收：同一組 Canonical 資料能比較兩版；未核准的候選不影響既有 Wiki；切版／回退能追到生效版本。

## 驗證與待決

後續多 Wiki 測試可在同一 Workspace 內，以 App 從 Workspace KB 選用的同一組授權來源配置兩份 Wiki，修改其中一組 Profile 後，只產生該 Wiki 的預覽新版，不影響另一組或現行已發布內容。以缺少來源權限的開發者測試預覽與生成均不擴權。待確認來源及 Wiki 基數、自訂欄位、配額、人工編輯與再生成的合併規則。

關聯：[03 — Knowledge Architecture](../../03-knowledge-architecture/README.md)、[05 — Knowledge Processing & Transformation](../../05-knowledge-processing/README.md)、[06 — Knowledge Management](../../06-knowledge-management/README.md)、[09 — Security & Governance](../../09-security-governance/README.md)、[11 — UI/UX & Applications](../../11-ui-ux-applications/README.md)。

## 來源

[應用場景原始記錄｜Agent 維護、LLM Wiki 客製與 Gating Policy](../../92-working-notes/pages/應用場景原始記錄-agent-維護-llm-wiki-客製與-gating-policy.md)。
