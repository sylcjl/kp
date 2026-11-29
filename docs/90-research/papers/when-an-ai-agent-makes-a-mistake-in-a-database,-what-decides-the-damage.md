# When an AI agent makes a mistake in a database, what decides the damage?

> Source: https://app.notion.com/p/4262cf37e09d81a591d4d00ef0c02bc6  
> Notion ID: `4262cf37e09d81a591d4d00ef0c02bc6`  
> Database: 90.1 Research Paper Library

## Research record


## 來源與狀態

Abdullah Kaya et al.；arXiv:2611.30483，2026-11-23 首發。來源：[原始論文](https://arxiv.org/abs/2611.30483)。2026-11-29 收錄（11/27 Hugging Face 新近研究線索，補收前期未報導研究）。書目及關鍵方法、結果章節抽讀，未逐段校核全文；作者實驗，未獨立重現。

## Contribution

比較預先定義的 DB 錯誤情境與 Agent 直接操作的結果，將模型表現和資料層防護分離。與 [Knowledge Factory × KP｜企業知識生產、Curator 與演進閉環](../pages/knowledge-factory-kp-企業知識生產-curator-與演進閉環.md) 的 Data Access Guidance 及來源權責邊界相符。

## Evidence & Limitations

預註冊 model-free 22 種錯誤、4 種關聯式引擎、5 種權限及 2 種恢復設定，792 cells、874 次恢復試驗；另有 9 種引擎、9,468 次 Agent 試驗及額外 2,916 次試驗。只有 3/7 假設滿足預先規則；模型多為小型本地量化開放權重模型，部分比較事後且未校正；樣本具群聚依賴，資料損害與原列損失的計量不同。不能據此作普遍引擎或模型排名；未獨立重現。

## Research Impact — Medium

支持防護和恢復應獨立於模型，補強資料操作風險研究。

## KP Impact — 間接／Medium（Proposed）

來源系統或外部 Agent Platform 負責工具授權及恢復，KP 提供具來源、適用條件的指引，不擴張執行權限；對照 [01 — Platform Strategy & Foundation](../../01-platform-strategy/README.md)、[02.1 — Overall Feature Map｜產品能力地圖](../../02-product-definition/pages/02.1-overall-feature-map-產品能力地圖.md) 的 SEC-01。

## Recommendation

持續追蹤；隔離測試權限、狀態差異、回復完整性，並核對實際結果而非 Agent 自述；無新增正式 Feature。


## Database properties

- **Key Finding:** 以 model-free 錯誤與 Agent 試驗區分權限、恢復配置及模型選擇對資料庫錯誤損害的影響。
- **Canonical ID:** arXiv:2611.30483
- **Secondary Topics:** ["Tool","Governance","Environment"]
- **Year:** 2026
- **KP Volumes:** ["08 Services","09 Governance","External Agent Platform"]
- **KP Relevance:** Medium
- **Primary Topic:** Evaluation
- **Source:** https://arxiv.org/abs/2611.30483
- **Verification:** Source checked
- **date:Digest Date:start:** 2026-11-29
- **date:Digest Date:is_datetime:** 0
- **Origin:** ["每日科技摘要"]
- **KP Implication:** Data Access Guidance 不能取代資料庫最小權限及可恢復性；外部工具執行責任與 KP 分開。
- **Publication Type:** Paper
- **Paper:** When an AI agent makes a mistake in a database, what decides the damage?
