# WeKnora 設計對照｜租戶權限、Wiki 版本與知識發布

> Source: https://app.notion.com/p/4252cf37e09d81b3bee5cc610042e361  
> Notion ID: `4252cf37e09d81b3bee5cc610042e361` — Notion is authoritative.


## 目的與範圍

對照 KP 的四個 P0 缺口：資源與隔離、Application／Agent 有效權限、Wiki 更新與正式版本、人工 Gating。查閱 Tencent/WeKnora 官方 GitHub 的 main 分支文件與程式碼；未部署驗證。個別 issue 是歷史觀察，不代表 main 仍有同樣行為。本文是研究，不變更 KP 的 ADR 狀態。

## 結論

**可以借：** 分清 Workspace 角色與資源所有權、機器金鑰用「動作 × KB 範圍」、將自動生成與 Wiki 人工／API 維護拆開，以及保留編輯來源、變更歷程與問題清單。

**KP 要自己定義：** 使用者委派與背景 App 身分、同 KB 多 Wiki 的治理需求、候選版與已發布版、衍生正文的來源撤權，以及依內容風險決定是否人工發布。WeKnora 的工具操作審批與事後修復可參考，但不能代替這些規則。

## 1. Tenant、Workspace、KB、Agent 與所有權

**WeKnora 觀察：** 產品裡的 Workspace 以 Tenant 表達，同一 User 可加入多個 Tenant。TenantMember 記錄租戶角色；KB、Agent 則有資源歸屬與建立者。授權分別檢查租戶角色、建立者或管理角色，以及能否接觸特定 KB。Organization 是透過顯式分享連接多個 Tenant 的協作層，不是 Workspace 裡固定再套的一層。來源：[空間與權限](https://github.com/Tencent/WeKnora/blob/main/website-docs/03-features/01-tenant-auth.md)、[KB 建立程式碼](https://github.com/Tencent/WeKnora/blob/main/internal/application/service/knowledgebase.go)。

**KP 已確認的模型。** Workspace 是唯一的租戶邊界。KB 歸屬於 Workspace。有權者將來源綁定至 KB，個別 App 再從中選用來源以界定自己的 Knowledge Scope。授權時要分別核對主體、動作、資源歸屬與來源讀權。Workspace 的管理者或 App 的建立者需另具內容讀權，Agent 也只能依當次委派取用資料。現行模型見 [03.2 — Workspace 與知識資源綁定](../../03-knowledge-architecture/pages/03.2-workspace-與知識資源綁定.md)。關聯：[03 — Knowledge Architecture](../../03-knowledge-architecture/README.md)、[09 — Security & Governance](../../09-security-governance/README.md)、[ADR（草案）｜Workspace 資源授權與 Application／Agent 身分](../../91-architecture-decisions/pages/adr-workspace-資源授權與-application-agent-身分.md)。

## 2. Application／Agent／API 有效權限

**WeKnora 觀察：** 人員 JWT 與機器 API Key 走不同判斷。受限 Key 要有路由對應 capability，再進 KB 範圍檢查；未聲明 Key 政策的路由預設拒絕。Wiki Agent 的讀取範圍與寫入資格分開，文件另列網頁嵌入或其他唯讀呼叫場景。來源：[API 總覽](https://github.com/Tencent/WeKnora/blob/main/website-docs/04-api/01-api-overview.md)、[Key 路由守衛](https://github.com/Tencent/WeKnora/blob/main/internal/middleware/api_key_gate.go)、[Wiki 工具與 Scope](https://github.com/Tencent/WeKnora/blob/main/website-docs/03-features/14-wiki.md)。

**KP 建議（Proposed）：** 借用 capability × resource scope 與預設拒絕；API 作入口，App／Agent 作為可獨立委派的執行身分。公司 PDP 判斷資源權限，平台 PEP 執行。仍需分別定義「管理 App、呼叫 App、讀取 Knowledge Scope 內的來源內容」；互動請求取使用者與執行身分權限交集，背景作業只用明確委派，且不借用配置者的身分。Key／Token 不應取代資源授權；不要照搬 full-access Key。來源範圍、長作業提交、快取與串流需用同一套授權語意。關聯：[08 — Agent & Knowledge Services](../../08-agent-knowledge-services/README.md)、[09 — Security & Governance](../../09-security-governance/README.md)、[ADR（草案）｜Workspace 資源授權與 Application／Agent 身分](../../91-architecture-decisions/pages/adr-workspace-資源授權與-application-agent-身分.md)。

## 3. Wiki 設定、版本、人工編修與來源撤權

**WeKnora 觀察：** KB 有獨立 Wiki Config 與索引開關；文件顯示可調抽取粒度，也可停用自動生成但保留人員、API 或 Agent 維護。這是「生成方式可替換，讀寫介面仍存在」的先例，不是同一 KB 掛多個獨立 Profile／Wiki 的證據。版本可區分人員、Agent、管線與回復；回復會建立新版本。程式碼明示回復正文等內容欄位時保留當前 provenance refs，並非把舊版證據一起恢復。另有 v0.8.3 的使用者報告指出再生成可蓋掉運行期間的人工作業；本輪未重現或判定 main 是否已修。來源：[Wiki 文件](https://github.com/Tencent/WeKnora/blob/main/website-docs/03-features/14-wiki.md)、[KB 型別](https://github.com/Tencent/WeKnora/blob/main/internal/types/knowledgebase.go)、[頁面回復程式碼](https://github.com/Tencent/WeKnora/blob/main/internal/application/service/wiki_page.go)、[歷史 issue #4826](https://github.com/Tencent/WeKnora/issues/4826)。

**KP 建議（Proposed）：** 先借用「標準／聚焦／完整」三種抽取粒度與停用自動生成的操作概念，不先開放任意腳本。若不同用途需要同時維護不同發布內容，才將 Profile 綁定獨立 Wiki；若只是檢索範圍不同，可先驗證是否用 App 的 Scope 就能解決。再生成應產生候選版，帶著基準頁版、來源版與設定版；提交時若基準已變，保留差異，不無聲覆寫人工修改。回復按新發布處理，重新驗權、驗證證據並保留軌跡。

**來源撤權另外處理：** WeKnora 有來源刪除後的非同步 Wiki 清理與管線剔除失效輸入，可參考它的影響追蹤；未驗證能在清理完成前，按個別讀者的來源 ACL 阻止所有衍生正文、摘要、引用、歷史與 App 回傳。KP 將來源撤權與內容重算分開。v0.5 的單一群組試點可整份停供；v1 再處理混合來源頁面及逐人授權，依據見 [ADR（草案）｜Workspace 資源授權與 Application／Agent 身分](../../91-architecture-decisions/pages/adr-workspace-資源授權與-application-agent-身分.md)。來源：[Wiki Ingest 程式碼](https://github.com/Tencent/WeKnora/blob/main/internal/application/service/wiki_ingest.go)。關聯：[05 — Knowledge Processing & Transformation](../../05-knowledge-processing/README.md)、[06 — Knowledge Management](../../06-knowledge-management/README.md)、[ADR（草案）｜LLM Wiki 生成設定的作用範圍與版本](../../91-architecture-decisions/pages/adr-llm-wiki-生成設定的作用範圍與版本.md)。

## 4. Gating Policy

**WeKnora 觀察：** 官方列出 Agent 執行層的唯讀、確認後寫入與自動寫入模式；Wiki 另有 lint、問題記錄、人工或自動修復。手工來源文件也有草稿與發布入口。但已查的 Wiki 生成與寫入路徑未證實存在可配置的內容風險分流、Reviewer 與 Publisher 分權，或核准綁定候選版本的預發布流程。來源：[專案功能說明](https://github.com/Tencent/WeKnora/blob/main/README.md)、[Agent 官方文件](https://github.com/Tencent/WeKnora/blob/main/website-docs/03-features/07-agent.md)、[Wiki 官方文件](https://github.com/Tencent/WeKnora/blob/main/website-docs/03-features/14-wiki.md)。

**KP 建議（Proposed）：** 分開「工具可不可以寫」與「這份知識可不可以發布」。借用問題分類與自動檢查，將可確定的格式／連結修正放入低風險放行清單；改 SOP、核心主張或證據衝突才打擾 Reviewer；缺授權或違反硬性政策就阻擋，不交給 Reviewer 代為放行。關聯：[07 — Knowledge Evolution](../../07-knowledge-evolution/README.md)、[09 — Security & Governance](../../09-security-governance/README.md)、[ADR（草案）｜依風險分流的知識發布 Gating Policy](../../91-architecture-decisions/pages/adr-依風險分流的知識發布-gating-policy.md)。

## 下一個驗證場景

在同一 Workspace KB 內，挑選兩個都會使用同一組已納管來源的業務用途。先測 App 的範圍設定是否足夠。若兩個用途需要各自產文與發布，再驗證是否需要多個 Wiki。背景重建時人工修改頁面，確認候選差異保留且不蓋掉已發布版；涉及 SOP 時送審。在 v1 的既有 KM 情境，撤掉一位使用者對部分 KM 文件的權限，驗證舊版全文、快取、搜尋與 App 回傳都不再對該使用者暴露內容，而授權仍有效的使用者可繼續讀取適用內容。

## WeKnora 實際操作與 KP 採用範圍

查核日 <date start="2026-11-28" />。版本基準見 [WeKnora v0.9.1 發布紀錄（71c32af）](https://github.com/Tencent/WeKnora/releases/tag/v0.9.1)。下列操作核對官方 main 文件與所列程式變更。main 會繼續演進，不能據此推定某個部署版本具備全部行為。本次為文件及程式碼對照，未實際部署 WeKnora。

| 使用者要完成的事 | WeKnora 可查證的做法 | KP 的取捨 |
| --- | --- | --- |
| 來源管理者從既有 KM 更新一份文件 | 來源綁定知識庫；可手動同步，資料源留有同步紀錄。來源抓取、解析與非同步 Wiki 生成可各自完成或失敗。[資料源同步](https://github.com/Tencent/WeKnora/blob/main/website-docs/03-features/10-datasource.md) · [非同步任務](https://github.com/Tencent/WeKnora/blob/main/website-docs/02-architecture/05-async-tasks.md) | KP 的 MVP 由呼叫者透過 API 首次上傳，之後再送同一來源新版。以收件與作業紀錄分別追查處理、品質、發布及實際讀回；WeKnora 的來源同步僅作外部案例。 |
| 讀者或既有 Agent 從答案核對證據 | 人員在知識庫的 Wiki 頁籤讀頁。Agent 可找頁、讀頁及回讀原文。在 Chat 回答中，引用角標可開啟來源面板；有原件讀權時，PDF 可定位頁面、PPT 可定位投影片，Markdown 可定位文字。[Wiki 閱讀與工具](https://github.com/Tencent/WeKnora/blob/main/website-docs/03-features/14-wiki.md) · [引用面板與原文定位](https://github.com/Tencent/WeKnora/blob/main/website-docs/03-features/18-chat-experience.md) | KP 把核對原文的動作放在 Reader 的相關主張旁，沿用同一引用供既有 Agent 回答。KP 要驗的是當次發布版、實際提交的檔案版本、可核對的位置與當前讀權。原件檢視器、並排面板及高亮可依既有能力選用。[WeKnora 官方截圖說明](https://github.com/Tencent/WeKnora/blob/main/website-docs/README.md) 收錄的是 Chat 引用畫面。 |
| 編輯者修正 Wiki，或委派 Agent 修正 | 人員可編輯並查看歷程；Agent 可整頁寫入或替換特定文字。新增來源文件有另一條入庫與建索引路徑。[官方 Wiki 文件](https://github.com/Tencent/WeKnora/blob/main/website-docs/03-features/14-wiki.md) · [區分來源入庫與 Wiki 修訂的程式變更](https://github.com/Tencent/WeKnora/commit/20597163de353de530601fd553b0840d29e13fb9) | v1 需能看到真實內容變更並定位修訂。讀取、編寫與發布分權；修訂與品質結果如何交給治理、何時切版，依 KP 本身契約。差異工具、歷史瀏覽與回復另按版本評估。 |
| 使用者查精確代號或語意相近的文件 | 文件文字與向量各自召回，混合時可按名次用加權 RRF 融合。Wiki 工具可另供 Agent 查用。[RAG 流程](https://github.com/Tencent/WeKnora/blob/main/website-docs/02-architecture/04-rag-pipeline.md) · [融合設定的程式變更](https://github.com/Tencent/WeKnora/commit/a77d83fe0ee40518aa057fa3e69f50538c72873a) | 把 RRF 當可比較的實驗基線。用同一語料檢查兩路對結果的貢獻、引用與授權；入口、融合策略、門檻和單路失效的處置仍由 KP 拍板。 |
| 來源管理者撤掉某位讀者的權限 | WeKnora 記載 Workspace 角色、KB 所有權和組織分享所形成的產品存取範圍。[空間、資源與分享](https://github.com/Tencent/WeKnora/blob/main/website-docs/03-features/01-tenant-auth.md) | v0.5 用共讀群組與可信異動核對阻擋或停供；v1 再用原 KM 的逐人讀權和撤權測試。兩版皆需從實際開放入口取證。 |

**介面分工。** 來源操作與結果看 [11.1 — Console 導覽與管理體驗](../../11-ui-ux-applications/pages/11.1-console-導覽與管理體驗.md)，讀者與來源查證看 [11.2 — Wiki Reader、搜尋、Reference 與 Chat](../../11-ui-ux-applications/pages/11.2-wiki-reader-搜尋-reference-與-chat.md)，編寫及審核看 [11.3 — Wiki 設定、編修與審核介面](../../11-ui-ux-applications/pages/11.3-wiki-設定編修與審核介面.md)。版本取捨與試點準備度看 [v0.5｜Wiki 可讀與 Agent 取用](../../02-product-definition/pages/v0.5-wiki-可讀與-agent-取用.md)、[v1｜文字＋向量 Hybrid RAG 與可編修 LLM Wiki](../../02-product-definition/pages/v1-文字向量-hybrid-rag-與可編修-llm-wiki.md)。

## 多來源企業搜尋與授權對照（2026-11-28）

| 參考系統 | 已記載機制 | KP 借鑑與限制 |
| --- | --- | --- |
| [Onyx](https://github.com/onyx-dot-app/documentation/blob/main/security/architecture/access_controls.mdx) | 來源 ACL 同步、群組限制、每次搜尋過濾 | 來源管理與內容讀權分離；[Document Sets](https://github.com/onyx-dot-app/onyx/blob/main/documentation/overview/core_features/connectors.mdx) 組合多來源。商業版本限制需留意。 |
| [Azure AI Search](https://learn.microsoft.com/azure/search/search-document-level-access-overview) | 文件授權 metadata 與檢索過濾 | Chunk 保留授權參照；原生 ACL 功能部分仍為 Preview，索引同步延遲須處理。 |
| [Elastic DLS](https://www.elastic.co/docs/reference/search-connectors/es-dls-overview) | 內容與 ACL 分開同步 | 權限更新不必重做 Embedding；缺 ACL 可無限制的預設不適用 KP，須 fail closed。 |
| [Google Agent Search](https://docs.cloud.google.com/generative-ai-app-builder/docs/data-source-access-control) | 企業 IdP 與來源文件授權 | 個人搜尋共用來源資料；功能為 Preview。 |
| [SpiceDB](https://authzed.com/docs/spicedb/concepts/querying-data) | CheckPermission、CheckBulkPermissions、LookupResources | 依可讀集合規模採前置過濾或批次驗權，而非複製角色引擎。 |

WeKnora 主要參考平台資產、Owner、Scope 與分享控制；Onyx 主要參考來源 ACL、Connector 與 Document Set。兩者不證明多來源生成 Wiki 的安全性，該部分由 KP 依 Lineage 自行設計。以上基於公開文件，未執行原始碼或效能驗證。

