# ADR｜KM 至知識服務的七步邏輯流程與介面邊界

> Source: https://app.notion.com/p/4252cf37e09d812abe7be59ba4f62879  
> Notion ID: `4252cf37e09d812abe7be59ba4f62879` — Notion is authoritative.


**狀態：Accepted（目前已定義的邏輯流程；不代表實作與選型已定案）**  
**編號與負責人：待指派**

## 背景與範圍

企業使用場景是將既有知識資料轉成可由人與 Agent 使用的 LLM Wiki，v0.5 的資料由呼叫者上傳到平台。資料來源未來可擴到其他系統；來源接入和知識呈現需要分開演進。

## 已定義的邏輯流程

1. Data Source：v0.5 由上傳 API 收到的資料開始，保留對接 KM 與其他系統的擴充點。
2. Data Pipeline：接入、解析、正規化。
3. Canonical Data Model：作為來源管線與衍生知識之間的共用資料契約。
4. Projection：把 Canonical 資料轉成對應知識型態。
5. Knowledge Type：v0.5 供應 LLM Wiki；v1 增加文件 Hybrid RAG，Knowledge Graph（KG）保留長期表示位置。
6. Knowledge Serving：提供知識服務，包含 Agent 取用；不等於所有請求都必須經 Agent。
7. 人員介面／UI Chat：跨版本架構包含對話入口。v0.5 由 Wiki Reader 與一個既有唯讀 Agent 提供取用。

系統介面是 GUI Chat、Agent、Knowledge API，對應流程後段。此記錄不定義每一個 API endpoint，也不承諾 5–7 必須做成一對一的三個獨立服務。既有 Wiki 瀏覽、搜尋與授權編輯場景保留，不以 Chat 取代。

## 理由與影響

來源接入與知識型態分離後，新來源可沿用 Canonical 契約，同一來源也可產出不同表現。Projection、Serving 與對外介面仍須保留來源沿革與可見性：背景處理限獲准的來源，對人輸出遵守現行讀權。v0.5 以獲准共同使用的上傳資料驗證；對接外部 KM 時，適用原 KM 的授權邊界。

## 增補決策：品質與人工審核節點

**Confirmed（流程要求）：** Canonical 在步驟 3 完成後、進入步驟 4 Projection 前，必須經過 Quality Gate。LLM Wiki 在步驟 5 產出候選版後、對步驟 6 正式供應前，必須有 Quality Gate 與 Human Review 機制。本次不將 Wiki 的 Human Review 要求擴張到 RAG、KG 或 Canonical。

Canonical Gate 的目的是驗證供下游共同使用的資料；Wiki Gate 的目的是驗證衍生知識的品質。Human Review 處理政策要求人員判斷的候選，不能覆蓋來源授權或硬性品質限制。

**Open：** Canonical 的品質規則、門檻，以及誰能調整規則、查看異常資料、修正、重跑、核准例外或放行。LLM Wiki 的審核角色、觸發條件及是否有必審類型也待確認；風險分流與低風險自動放行仍是提案，不能視為已定案。

發布策略見 [ADR（草案）｜依風險分流的知識發布 Gating Policy](adr-依風險分流的知識發布-gating-policy.md)；來源 [應用場景原始記錄｜Agent 維護、LLM Wiki 客製與 Gating Policy](../../92-working-notes/pages/應用場景原始記錄-agent-維護-llm-wiki-客製與-gating-policy.md)。

## 已確認的版本邊界

- **V1：** 交付文字＋向量混合檢索的文件 RAG 與 LLM Wiki；有權人員及經明確授權的 Agent 可編寫 KP Wiki；讀、編寫與發布分權。保留 Wiki 索引、頁間連結、Reference、來源 ACL，以及送審與正式發布的區隔。候選流程與角色細節維持 Proposed／Open；不包含回寫 KM、獨立實體／關係 KG 或 GraphRAG。
- **V2：** 基礎人員與 Agent 編寫均屬 V1；V2 已定向為 Knowledge Feedback 與 WKID 任務執行小循環。任務內依回饋調整 Knowledge 或 Wisdom，於同一任務的後續步驟驗證；跨入口統一收件及進階 Agent 協作仍為候選。見 [v2｜Knowledge Feedback 與 WKID 小循環](../../02-product-definition/pages/v2-knowledge-feedback-與-wkid-小循環.md)。
- **未來：** 有回寫 KM 的場景，版本、寫入對象、衝突與授權契約另定。

**範圍澄清：** 同版交付 RAG 與 LLM Wiki，不要求在同一查詢中聯合檢索兩者。混合排名、fallback 與驗收細節，以及服務綁定與正式回饋仍待評審。版本承諾與驗收見 [v1｜文字＋向量 Hybrid RAG 與可編修 LLM Wiki](../../02-product-definition/pages/v1-文字向量-hybrid-rag-與可編修-llm-wiki.md)。服務綁定與回饋見 [ADR（草案）｜Workspace／Application／Wiki 的服務綁定與統一回饋](adr-workspace-application-wiki-的服務綁定與統一回饋.md)。

**版本調整紀錄：** 原規劃 V1 唯讀、V2 首次提供人員 Wiki 編修；已改為 V1 提供有權人員及明確授權的 Agent 編寫；Agent 是否可獨立發布仍未決。七步邏輯流程與品質、審核及來源授權邊界不變。

## v0.5 來源接入決策｜資料上傳到 KP API

**Accepted｜產品場景，****<date start="2026-11-28" />****。** v0.5 從授權呼叫者把資料送到 KP 的上傳 API 開始。固定來源可以是一組企業文件及其附件，KM 匯出檔只是可能的輸入。平台負責接收、限制可提交的範圍、辨認來源與上傳版本。清單缺附件時保留已驗證檔案的上傳進度，讓呼叫者只補缺件。整批驗證通過且呼叫者明確提交，平台才受理一筆攝入作業，接續 Canonical、品質檢查、Wiki 候選、發布與唯讀取用。受理與重送的驗收案例見 [05.1 — 來源 Connector、匯入與同步](../../05-knowledge-processing/pages/05.1-來源-connector-匯入與同步.md)。呼叫端如何取得資料、直接串接 KM、掃描 Space、輪詢或訂閱來源事件不列入本次試點；外部 Connector 的交付版本另議。

- **更新與證據。** 同一來源有修訂時，呼叫者再透過 API 上傳新版。須能區分上傳已受理、後續處理結果、Wiki 已正式發布，並將作業連回實際收到的那一版。Reader 與 Agent 的 Reference 應回到該上傳版本可核對的位置。來源提供的外部連結可作補充。
- **權限與使用。** 上傳只授予提交指定資料的操作能力；提交者須有權提供資料，試點群組須另有使用資料及其衍生內容的依據。丟失讀權時直接阻擋，或在可靠得知變更後停供整份試點 Wiki。需依賴即時外部 ACL 且無可信變更途徑的資料暫不納入。收件 API 可以寫入來源資料；讀者與既有 Agent 取用 Wiki 仍為唯讀。平台端的受控驗證可獨立執行，外部系統新對接不構成開工條件；只有實際 Agent 讀回才可記為 Agent 端到端已驗。
- **決策沿革與待定。** 這項決定取代先前 v0.5 以 App 綁定真實 KM、由背景 Connector 拉取，以及必須回開原 KM 才能驗收的接入假設。七步流程及品質、治理、資產與授權的責任沿用。初始格式 PPT／PDF／MD、client 主動開始與結束、KP 上傳不用 POST、成功受理整批一個 job 及重送同一 completion 取得原 job ID 已確認。檔案大小、PPT／PPTX 樣本相容性、傳輸細節、不同 session 的同來源版本排序及缺席附件的解讀待核定。

## v0.5 的交付切片

**Confirmed：** v0.5 定位為最小可行產品（MVP），先交付人員讀取已發布 Wiki，以及 Agent 在授權範圍內取用 Wiki；不以完整 RAG／Hybrid、Wiki Edit、回寫 KM 或多版本 Serving 端點為此版門檻。來源授權、品質與發布檢查均保留。試點限一個共同可讀來源與單一群組，正式條件以 Release 為準，詳 [02 — Product Definition & Capability Architecture](../../02-product-definition/README.md)。

## v0.5 驗收決策補充

Reference 是必要能力；以一個既有 Agent 與單一入口驗證找頁、讀頁及附來源回答。首次 API 上傳後，以同一來源再上傳新版來更新；撤權不等待重傳或重跑。群組失權時可由既有控制阻擋，或在可靠得知變更後暫停整份試點 Wiki，各入口一併生效。同一既有 KM 內的資源配置、逐人逐文件授權與個別撤權後其他有權者持續可用由 v1 驗證，跨獨立來源擴充列入 backlog，分期見 [ADR（草案）｜Workspace 資源授權與 Application／Agent 身分](adr-workspace-資源授權與-application-agent-身分.md)。本次版本決策已將 Reader 的 Wiki 基本搜尋（FIND-01）與獨立 App 設定頁（PLAT-02，可設定並核對從 Workspace KB 選用的固定來源）納入 v0.5。實際試點來源與帳號仍待確認。詳 [02 — Product Definition & Capability Architecture](../../02-product-definition/README.md)；Reference 設計另見 [ADR（草案）｜v0.5 來源、Canonical、Wiki 版本與 Reference 模型](adr-v0.5-來源-canonical-wiki-版本與-reference-模型.md)。

## v0.5 實作設計入口

元件／交接見 [04.2 — 七步邏輯架構與元件交接](../../04-platform-technical-architecture/pages/04.2-七步邏輯架構與元件交接.md)；v0.5 長時間作業由 Temporal 執行，採單一預設排程與無 Redis 的試點部署；三級攝入排程歸 v1。v1 全文／向量引擎於 v0.5 完成選型，v1 才提供正式 Hybrid RAG。物理選項與驗證責任見 [04.3 — 部署、儲存與可靠性](../../04-platform-technical-architecture/pages/04.3-部署儲存與可靠性.md)。各工作包與設計的對應從 [v0.5｜Wiki 可讀與 Agent 取用](../../02-product-definition/pages/v0.5-wiki-可讀與-agent-取用.md) 的「工作包一覽」進入。詳細設計仍按各卷與對應 Proposed ADR 的狀態，不因本 ADR 已接受七步流程而自動定案。驗收以 [v0.5｜Wiki 可讀與 Agent 取用](../../02-product-definition/pages/v0.5-wiki-可讀與-agent-取用.md) 為準。

## 任務內調整、受委派編寫與來源更新

**Confirmed（需求適用範圍）。** 任務執行循環中，Agent 可調整解題用的 Knowledge 與 Wisdom；當次任務所取用的 Data 與 Information 維持唯讀。若因任務需要重新匯入 Data，須先取得人工核准。人員或 Agent 持明確寫權修訂 KP Wiki，是一個可追溯、受治理的資產維護動作。讀取任務本身不賦予這項權限。Connector 的例行同步／來源管理者執行的手動更新另依該來源的操作與授權契約，是否一律送人審仍為 Open。依據見 [01 — Platform Strategy & Foundation](../../01-platform-strategy/README.md)；資產編寫設計見 [06.3 — Wiki 編修與人員／Agent 協作](../../06-knowledge-management/pages/06.3-wiki-編修與人員-agent-協作.md)。

## 尚未定案

Canonical 的實體欄位與儲存方式、Projection 的重建策略、Wiki 編修沿革、介面契約、部署拓撲與資料庫選型仍待工程評審。Canonical 獨立版本、回復新增版本以及發布後兩個入口共同切版，依 [ADR（草案）｜v0.5 來源、Canonical、Wiki 版本與 Reference 模型](adr-v0.5-來源-canonical-wiki-版本與-reference-模型.md) 的已確認行為。v1 混合檢索的實作與驗收門檻、KG 的未來交付時程另行評估。七步描述邏輯責任，不要求每次都依序跑完、每種資料都建立全部 Projection，或每一步都獨立部署。

正式定義見 [04 — Platform Technical Architecture](../../04-platform-technical-architecture/README.md)；使用場景與介面詳見 [02 — Product Definition & Capability Architecture](../../02-product-definition/README.md)、[08 — Agent & Knowledge Services](../../08-agent-knowledge-services/README.md)、[11 — UI/UX & Applications](../../11-ui-ux-applications/README.md)。需求原文見 [應用場景原始記錄｜Agent 維護、LLM Wiki 客製與 Gating Policy](../../92-working-notes/pages/應用場景原始記錄-agent-維護-llm-wiki-客製與-gating-policy.md)。

