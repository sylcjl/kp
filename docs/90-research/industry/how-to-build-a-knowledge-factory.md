# How to build a knowledge factory

> Source: https://app.notion.com/p/4262cf37e09d81259abeda24f22ee1bb  
> Notion ID: `4262cf37e09d81259abeda24f22ee1bb`  
> Database: 90.2 Industry & Engineering Intelligence

## Research record


## 來源與證據

[原始來源](https://www.langchain.com/blog/knowledge-factory) · LangChain / Harrison Chase · 2026-11-21

證據分類：Official claim。本次整理日期 2026-11-29。

## 核心發現

Task Agent 回報知識不足或錯誤；定期運作的 Curator 結合原始來源、回饋與執行紀錄更新 domain knowledge、skills 與資料取用指引。

文章以收入報告為例：Agent 發現 BigQuery 欄位變更，並由財務主管修正格式；後續維護者分析回報及 trace，修訂資料取用與報表技能。建議先做一個反覆發生的工作流，而非事先窮舉企業知識。

## 對 KP 的啟發（Proposed）

研究 07 的跨任務候選產生者及 08 的回饋介面；資料取用指引與實際資料分離，避免不必要複製。

## 限制

作者自述內部實作及客戶合作，文章未揭露完整平台權限、驗證／發布契約或量化成效，非獨立驗證。

本筆是外部研究來源及分析，不代表已採用的 KP 架構、交付範圍或內部實驗結果。


## Database properties


- **Limitations:** 作者自述內部實作及客戶合作，文章未揭露完整平台權限、驗證／發布契約或量化成效，非獨立驗證。
- **date:Last Reviewed:start:** 2026-11-29
- **date:Last Reviewed:is_datetime:** 0
- **KP Volumes:** ["01 Foundation","03 Knowledge Architecture","06 Management","07 Evolution","08 Services","09 Governance"]
- **KP Implication:** 研究 07 的跨任務候選產生者及 08 的回饋介面；資料取用指引與實際資料分離，避免不必要複製。
- **KP Relevance:** High
- **Origin:** 主題研究
- **Source Type:** Engineering Blog
- **date:Published:start:** 2026-11-21
- **date:Published:is_datetime:** 0
- **Key Finding:** Task Agent 回報知識不足或錯誤；定期運作的 Curator 結合原始來源、回饋與執行紀錄更新 domain knowledge、skills 與資料取用指引。
- **Publisher:** LangChain / Harrison Chase
- **Canonical ID:** [https://www.langchain.com/blog/knowledge-factory](https://www.langchain.com/blog/knowledge-factory)
- **Topics:** ["Knowledge / Wiki","Skill","Prompt / Context","Agent Lake / Trace","Governance"]
- **Source:** https://www.langchain.com/blog/knowledge-factory
- **Evidence:** Official claim
- **Title:** How to build a knowledge factory
