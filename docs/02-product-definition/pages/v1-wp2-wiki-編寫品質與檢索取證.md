# WP2｜Wiki 編寫品質與檢索取證

> Source: https://app.notion.com/p/4252cf37e09d81b7be7ffb578b945671  
> Notion ID: `4252cf37e09d81b7be7ffb578b945671` — Notion is authoritative.


**建議分工，User Stories 為草案。** 版本範圍與驗收見 [v1｜文字＋向量 Hybrid RAG 與可編修 LLM Wiki](v1-文字向量-hybrid-rag-與可編修-llm-wiki.md)。對照編號：1-A、1-E、1-M、1-N。

## User Stories 與工作交付

設計與驗收來源：[05.3 — Canonical 與 Wiki Quality Gate](../../05-knowledge-processing/pages/05.3-canonical-與-wiki-quality-gate.md)、[08.1 — Knowledge Serving、Retrieval 與 Reference](../../08-agent-knowledge-services/pages/08.1-knowledge-serving-retrieval-與-reference.md)、[12.2 — 契約測試、整合驗證與證據](../../12-engineering-implementation/pages/12.2-契約測試整合驗證與證據.md)。

**Story 1-2-01** · QLT-02／ASSET-02／REF-01／OPS-02／WIKI-02

身為Wiki 品質維護者，我希望取得人員或 Agent 寫入變更的品質與來源證據，以便避免修改後的內容失去可驗證性。

- **驗證例：** 品質結果可對應同一修改版本；證據不能確認時不得冒充通過；具體機制待定。
- **邊界／待決：** 不承諾某套評估引擎、全自動放行或數值門檻。
- **1-N｜內容結構驗證。** 以同一獲准來源比較 WP3 提供的兩種 Wiki Schema 與一份自訂後樣本。核對候選頁型、章節或欄位符合實際使用的 Schema ID／版本，並將同一候選的品質證據交 WP0；正式版按既有發布流程切換。

**Story 1-2-02** · HYB-01／REF-01

身為檢索品質評審者，我希望用代表性問題看到文字與向量訊號均參與同一查詢，以便能驗收混合能力，不只看到兩個獨立搜尋框。

- **驗證例：** 在固定語料選精確代號與同義改寫各一例，記下可支持結果的來源，用同題比較文字、向量與融合結果。保留足以辨識各路對結果影響的候選或排名紀錄。另記單路無結果或不可用時的實際行為與原因，以便和正常融合區分。
- **邊界／待決：** 融合、權重、fallback 及品質／延遲門檻待定；此列不是新增 RAG Gate。

## 交接

提供取證給 WP0；Wiki 同版品質結果交 WP4。按 1-M 將檢查通過、未通過及檢查不可用的訊號交 WP1／WP0，可用作業或候選版本識別連回原有品質紀錄。

