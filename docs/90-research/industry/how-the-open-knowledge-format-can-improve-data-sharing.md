# How the Open Knowledge Format can improve data sharing

> Source: https://app.notion.com/p/4262cf37e09d8152998bec6cf00bec58  
> Notion ID: `4262cf37e09d8152998bec6cf00bec58`  
> Database: 90.2 Industry & Engineering Intelligence

## Research record


## 來源與狀態

[原始文章](https://cloud.google.com/blog/products/data-analytics/how-the-open-knowledge-format-can-improve-data-sharing)；Google Cloud，2026-06-12 發布，2026-11-29 首次收錄。證據：Official claim。

## Contribution

Open Knowledge Format（OKF）v0.1 使用目錄與 Markdown、YAML frontmatter（type）、連結，選用 index/log；提供 BigQuery metadata（schema、join 關係）等示例及參考 enrich agent/visualizer。區分知識生產者、消費者。相較 [Knowledge Factory × KP｜企業知識生產、Curator 與演進閉環](../pages/knowledge-factory-kp-企業知識生產-curator-與演進閉環.md) 的 OpenWiki/Context Hub，重點是跨系統交換表示而非完整知識維護產品。

## Evidence & Limitations

官方文章與示例，非控制實驗；不能假定穩定跨路徑身分、ACL、完整來源 lineage、撤權及正式版本管理。未測互通及企業部署。2026-06-12 舊文，2026-11-29 因首次針對 Data Access Guidance 與可攜表示對照補收，非當日新發布。

## Research Impact — Medium

補充知識交換、資料存取指引的可攜表示候選。

## KP Impact — 直接／High（Proposed）

[Knowledge Factory × KP｜企業知識生產、Curator 與演進閉環](../pages/knowledge-factory-kp-企業知識生產-curator-與演進閉環.md)、[01 — Platform Strategy & Foundation](../../01-platform-strategy/README.md)、[02.1 — Overall Feature Map｜產品能力地圖](../../02-product-definition/pages/02.1-overall-feature-map-產品能力地圖.md) WIKI-01/02、REF-01。可作為外部匯入／匯出 representation；保留內部 Canonical、來源 ID、版本與授權。

## Recommendation

PoC：選擇少量帶有 schema、來源引用、適用條件及 ACL 的知識頁，測 export/import、路徑移動、引用可解析、欄位保留與未授權資料隔離；不變更現有 schema 或 Roadmap。


## Database properties


- **Limitations:** 早期規格與官方示例，非成熟互通 benchmark；不能假設內建 ACL、移動後穩定 ID 或完整 lineage。
- **date:Last Reviewed:start:** 2026-11-29
- **date:Last Reviewed:is_datetime:** 0
- **KP Volumes:** ["03 Knowledge Architecture","05 Processing","06 Management","08 Services","09 Governance"]
- **KP Implication:** 作為 Wiki 交換／匯出 projection 的候選，而非替換 Canonical、版本、來源權限與治理契約。
- **KP Relevance:** High
- **Origin:** 每日科技摘要
- **Source Type:** Engineering Blog
- **date:Published:start:** 2026-06-12
- **date:Published:is_datetime:** 0
- **Key Finding:** OKF v0.1 以 Markdown 目錄、路徑、YAML 類型及連結表達可攜知識，分離生產與取用端。
- **Publisher:** Google Cloud
- **Canonical ID:** [https://cloud.google.com/blog/products/data-analytics/how-the-open-knowledge-format-can-improve-data-sharing](https://cloud.google.com/blog/products/data-analytics/how-the-open-knowledge-format-can-improve-data-sharing)
- **Topics:** ["Knowledge / Wiki","Ingestion / Retrieval","Workflow / Architecture","Governance"]
- **Source:** https://cloud.google.com/blog/products/data-analytics/how-the-open-knowledge-format-can-improve-data-sharing
- **Evidence:** Official claim
- **Title:** How the Open Knowledge Format can improve data sharing
