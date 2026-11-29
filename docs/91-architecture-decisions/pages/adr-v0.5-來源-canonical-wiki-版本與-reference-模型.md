# ADR（草案）｜v0.5 來源、Canonical、Wiki 版本與 Reference 模型

> Source: https://app.notion.com/p/4252cf37e09d811ab591e7d0fdf2ba97  
> Notion ID: `4252cf37e09d811ab591e7d0fdf2ba97` — Notion is authoritative.


**狀態：v0.5 上傳受理與 Canonical 回復的對外行為已確認；實體模型 Proposed。** 已確認 Reader 與既有唯讀 Agent 共用同一正式 Wiki 和引用。實體 Schema、儲存引擎、來源同步、品質門檻及具體審核流程仍待評審。

## 問題與方案

首版需要讓人與 Agent 查閱同一份已發布 Wiki，還能核對引用，且不能因頁面合成、搜尋或舊版本而擴大來源權限。建議分開三個身分層：來源文件及版本、Canonical 表示及內容錨點、Wiki 頁面及發布版本。Reference 採結構化記錄，不把 Markdown URL 當成唯一事實來源。版型、索引位置或外部 URL 變動不應改寫舊版本的證據歸屬。

| 實體 | 最小邏輯資料與關係 |
| --- | --- |
| SourceDocument／SourceRevision | v0.5 辨認上傳的邏輯來源、實際收到的資料版本、可核對位置與授權範圍。同一來源再次提交時，保留各次版本及對應作業。若有外部來源 ID、版本或連結，可額外保留；每次受理連回 Workspace 的獨立資源登錄。跨 session 的來源鍵映射、更新排序與缺席附件語意仍待設計。 |
| CanonicalDocumentVersion／CanonicalBlock | 對應來源版本、Schema 版本、正規化內容、結構及可定位的段落／區塊錨點。若採用存量對應索引或 Chunk，應指回 Canonical 錨點；不預設 Canonical 與檢索 Chunk 一樣。 |
| Wiki／WikiPage／PageVersion | Wiki 在 Workspace 內透過 App 配置，來源限 App 從 Workspace KB 選用的範圍。頁面有穩定 ID 與可改的 slug。每個 PageVersion 保存內容、連結、實際來源依賴與對應 Generate Profile 版本。Wiki Release 指向已發布的頁面版本集合。 |
| EvidenceRef | 綁定頁面版本或段落、Canonical 版本暨錨點、來源文件／來源版本及受控定位。UI 可顯示來源與跳轉；Agent 可沿引用核對。v0.5 以實際上傳的那一版原始內容為證據；外部連結可補充。上傳版本或位置無法核對時須明示。 |

## 授權與引用的界線

用於顯示的引用（Citation）可以只顯示重要證據；用於授權的來源依賴（Lineage）必須涵蓋實際影響產物的輸入，不能以模型最後列出的幾筆引用代替。v0.5 僅收錄單一固定來源中全試點群組均可讀的文件與附件。需能核對頁面的實際依賴均在此範圍內，無法確認時不供應。v1 再驗證同一 KM 內混合不同文件的 Wiki 頁對各讀者的可見性，無法安全拆分時拒絕整頁。權限分期見 [ADR（草案）｜Workspace 資源授權與 Application／Agent 身分](adr-workspace-資源授權與-application-agent-身分.md)。索引、頁名、摘要、引用與深層連結同樣授權，來源撤權不用等候 Wiki 重建。v0.5 群組取用及資料上傳邊界見 [ADR｜KM 至知識服務的七步邏輯流程與介面邊界](adr-km-至知識服務的七步邏輯流程與介面邊界.md)；未來直接對接來源系統時，另依其 ACL 契約驗證。

**v0.5 設計位置：** [03 — Knowledge Architecture](../../03-knowledge-architecture/README.md) 維護來源版本、錨點與 Reference，[06 — Knowledge Management](../../06-knowledge-management/README.md) 維護正式 Wiki，[08 — Agent & Knowledge Services](../../08-agent-knowledge-services/README.md) 維護 Agent 的讀取及 Reference 解析。本草案不決定實體 Schema。

## 替代方案與代價

只存 URL 看起來容易，但無法重現引用、處理改名或精確撤權。逐主張 Claim 可支援更細的品質檢查，代價是更複雜的生成驗證與權限沿革。v0.5 建議先交付頁面／段落 Reference 與完整且可檢查的來源依賴；逐主張 Ledger、區塊級授權不先定案。

## 驗證與待決

v1 的 KM 範圍驗證以同一既有 KM 中的 A／B 兩個 Space 為例。只有 A 權限的人，只收到 A 頁與可用引用；讀 A／B 的人可收到符合政策的混合頁。對 B 撤權後舊版、索引、直接引用與 Agent 回答均不能對受影響人洩露 B；有權者不受影響。生成候選不能頂替現行 Release。v0.5 須驗證試點上傳資料的版本／錨點、群組讀權及阻擋或整份停供。v1 另驗證同一 KM 內各來源文件的 ACL、撤權時效與混合內容呈現；Canonical Gate 的規則與處置人保持 Open，Wiki Quality Gate／Human Review 流程不在此決議。

正式模型入口：[03 — Knowledge Architecture](../../03-knowledge-architecture/README.md)。關聯：[04 — Platform Technical Architecture](../../04-platform-technical-architecture/README.md)、[05 — Knowledge Processing & Transformation](../../05-knowledge-processing/README.md)、[08 — Agent & Knowledge Services](../../08-agent-knowledge-services/README.md)、[09 — Security & Governance](../../09-security-governance/README.md)。

## 設計子頁

[03.3 — 來源 Lineage、版本與 Reference](../../03-knowledge-architecture/pages/03.3-來源-lineage-版本與-reference.md)、[08.1 — Knowledge Serving、Retrieval 與 Reference](../../08-agent-knowledge-services/pages/08.1-knowledge-serving-retrieval-與-reference.md)。此處只提供設計入口，不變更決策狀態。

## 同一引用模型如何支援文件檢索

**Proposed。** 文件 Hybrid RAG 的每筆命中可沿用來源版本、Canonical 版本與位置的解析語意。以命中的檢索單元代替 Wiki 段落作為引用起點；文字與向量命中相同文字但來源版本不同時，兩者各自保留版本證據。若無法取得該版原文，應回報無法核對；位置粒度、索引更新策略與 API 欄位仍為 Open。此為後續文件檢索的契約提案，v0.5 以已發布 Wiki 的查證為範圍。相關 [03.3 — 來源 Lineage、版本與 Reference](../../03-knowledge-architecture/pages/03.3-來源-lineage-版本與-reference.md)、[08.1 — Knowledge Serving、Retrieval 與 Reference](../../08-agent-knowledge-services/pages/08.1-knowledge-serving-retrieval-與-reference.md)、[v1｜文字＋向量 Hybrid RAG 與可編修 LLM Wiki](../../02-product-definition/pages/v1-文字向量-hybrid-rag-與可編修-llm-wiki.md)。

## 已確認的 v0.5 行為與待評審的實作

- **DP-03 上傳受理。** 同一 session 的主檔與列入 manifest 的附件須全部到齊且校驗通過，由 client 明確完成提交。未完成或受拒時為零個 ingestion job；成功受理整批建一個 job，相同 completion 重送取得同一 job ID。契約及驗收案例見 [05.1 — 來源 Connector、匯入與同步](../../05-knowledge-processing/pages/05.1-來源-connector-匯入與同步.md)。
- **DP-02 Canonical 回復。** 從 C2 回復 C1 時追加 C3，保留歷史及原始來源引用。C3 的 Wiki 候選通過同版品質與治理審核並正式發布前，Reader 與既有唯讀 Agent 在現行授權範圍內繼續讀既有正式版；正式發布後兩端共同切至新 release。失權依既有阻擋或停供規則生效。
- **Proposed 實作。** 03.2／03.3 的 PG 指標、Mongo 不可變正文、release manifest、跨庫寫入方式及 DDL 仍以 DP-01、DP-02 技術評審與實測為準。

