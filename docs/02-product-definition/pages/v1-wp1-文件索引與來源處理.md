# WP1｜文件索引與來源處理

> Source: https://app.notion.com/p/4252cf37e09d818096abe9c25f2d2f73  
> Notion ID: `4252cf37e09d818096abe9c25f2d2f73` — Notion is authoritative.


**建議分工，User Stories 為草案。** 版本範圍與驗收見 [v1｜文字＋向量 Hybrid RAG 與可編修 LLM Wiki](v1-文字向量-hybrid-rag-與可編修-llm-wiki.md)。對照編號：1-A、1-G、1-H、1-I、1-J、1-K、1-M。

## User Stories 與工作交付

設計與驗收來源：[05.2 — Data Pipeline、Projection 與重跑](../../05-knowledge-processing/pages/05.2-data-pipeline-projection-與重跑.md)、[03.3 — 來源 Lineage、版本與 Reference](../../03-knowledge-architecture/pages/03.3-來源-lineage-版本與-reference.md)、[08.1 — Knowledge Serving、Retrieval 與 Reference](../../08-agent-knowledge-services/pages/08.1-knowledge-serving-retrieval-與-reference.md)。

**Story 1-1-01** · PIPE-02／RAG-01／REF-01／SRC-01／SRC-02／OPS-01／SEC-01／PLAT-02

身為檢索服務維護者，我希望從合格 Canonical 產出同一文件來源的文字與向量檢索表示，以便讓兩路結果可合併、可追蹤、可驗權。

- **驗證例：** 兩路結果可對到來源版本與授權參照；來源更新前後能辨識索引版本，不把舊索引當現行授權依據。
- **邊界／待決：** 全文與向量引擎依 v0.5 DP-01 的選型決策建置。Embedding、索引更新及回復策略仍待評審。
- **1-G｜同一 KM 的多 Space 自助配置。** 承接 v0.5 的固定 App 設定畫面，讓管理者從 Workspace KB 已收錄的 Space 中，將 App 的選用範圍由 A 擴為 A+B，儲存並重開。從 App 移除 B 後，重開核對 App 範圍縮回 A，B 仍在 Workspace KB。用受控 API 上傳樣本，對照下一筆作業所用的 App 選用範圍與背景委派；將無配置權、越過 Workspace 上限及未獲委派的反例交 WP5／WP0。
- **1-J｜三級排程。** 對已獲授權且可執行的 ingestion job 提供 NORMAL（預設）、HIGH、CRITICAL，讓資料提供者能加急服務既有 Wiki 或 RAG 流程的來源更新。記錄申請／有效級別與 job ID，以有效級別安排等待中的工作；重試沿用該級別且只提交一次。用 parser 或 LLM 容量受限的混合負載驗證高優作業先獲資源，並在持續注入 HIGH／CRITICAL 時觀察到 NORMAL 進展。交 WP0 各級等待、派送與完成紀錄，以及舊作業晚完成而正式版未倒退的對照。規格與待評估的排程細節見 [05.2 — Data Pipeline、Projection 與重跑](../../05-knowledge-processing/pages/05.2-data-pipeline-projection-與重跑.md)。

**Story 1-1-02** · OPS-01／OPS-02／SRC-02／SEC-01

身為營運者，我希望用專用進度畫面查看單筆匯入與 Wiki 生成作業，知道資料處理到哪一步、為何失敗，以及這次生成結果是否已發布。我需要能追查異常、依權限恢復作業，並從指標及告警判讀服務是否恢復。

- **1-K 驗證例。** 用同一作業識別核對受理、匯入／處理及生成階段。分別查看成功作業與失敗作業的最後階段及可揭露原因，再以生成成功但尚待發布的候選核對畫面。實際執行一筆授權重試或文件化的復原程序，將處置與原作業相連，驗明同版僅一次有效提交、較新的發布版受到保護，並測無權操作的拒絕結果。
- **1-M 驗證例。** 交付作業量、成功／失敗、排隊與處理時間、容量與積壓、請求／作業量及資源耗用等指標與關聯 Trace。成本管理另列未指定版本 Backlog。與 WP2、WP6、WP0 執行一次代表性告警演練，保留從觸發、送達、診斷、處置到核實恢復的紀錄。
- **交接。** 將畫面與後端作業及發布狀態的對照交 WP0，與 WP5 核對不同身分的可見範圍。即時更新 SLA 與取消操作另行評估。

## 交接

交 WP6 同一來源版本的文字與向量索引、命中位置與 Canonical 錨點對照；交 WP5 來源授權參照。保留一例來源已換版、兩路索引尚未同步的資料，標明各自使用的版本，由 WP6 驗證 Reference 不指向不相符的段落，WP0 彙整。按 1-G 交設定畫面讀回的 App 選用範圍、實際背景工作讀取的 App、同一既有 KM 的 Space／文件及委派範圍。按 1-H／1-I 交每份文件的 ACL 參照、來源變更確認時間與來源版本，使 WP5／WP6 能在不重建索引時重驗。KM 案例以既有或等效可信的來源授權管道核對查詢及撤權訊號。資料可由受控 API 上傳；此工作包的取證不要求新建 Connector。

