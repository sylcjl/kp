# Building Evidence-Grounded Agent Memory with OpenWiki and Graphs

> Source: https://app.notion.com/p/4262cf37e09d81fca4dcd5bebe2d9eee  
> Notion ID: `4262cf37e09d81fca4dcd5bebe2d9eee`  
> Database: 90.2 Industry & Engineering Intelligence

## Research record


## 來源與證據

[原始來源](https://www.langchain.com/blog/building-agent-memory-openwiki-graphs) · LangChain / Eugene Liu · 2026-10-28

證據分類：Published experiment。本次整理日期 2026-11-29。

## 核心發現

在 111 份合成保險文件及 972 個事實的資料庫中，跨來源問答的 search-only accuracy 0.10、Wiki 0.52；以 evidence graph 補強 Wiki 後，作者報告正確率相對改善 27%、引用一致性約加倍。

優先驗證跨文件關係、引用可重現性與每個正確回答的總成本（含建置與維護）。不要把作者報告的相對增幅直接外推至企業 KM。

## 對 KP 的啟發（Proposed）

以 KP 03.3 Lineage 與 Wiki 引用建立可遍歷 evidence links，先比較直接搜尋、Wiki 與 Wiki＋證據連結，不預設需獨立 KG DB。

## 限制

合成資料集與特定 agent/search baseline；成本不含 Wiki 初次編譯與更新。單一查詢 Wiki 無優勢且更慢。未獨立重現。

本筆是外部研究來源及分析，不代表已採用的 KP 架構、交付範圍或內部實驗結果。


## Database properties


- **Limitations:** 合成資料集與特定 agent/search baseline；成本不含 Wiki 初次編譯與更新。單一查詢 Wiki 無優勢且更慢。未獨立重現。
- **date:Last Reviewed:start:** 2026-11-29
- **date:Last Reviewed:is_datetime:** 0
- **KP Volumes:** ["03 Knowledge Architecture","05 Processing","06 Management","08 Services"]
- **KP Implication:** 以 KP 03.3 Lineage 與 Wiki 引用建立可遍歷 evidence links，先比較直接搜尋、Wiki 與 Wiki＋證據連結，不預設需獨立 KG DB。
- **KP Relevance:** High
- **Origin:** 主題研究
- **Source Type:** Engineering Blog
- **date:Published:start:** 2026-10-28
- **date:Published:is_datetime:** 0
- **Key Finding:** 在 111 份合成保險文件及 972 個事實的資料庫中，跨來源問答的 search-only accuracy 0.10、Wiki 0.52；以 evidence graph 補強 Wiki 後，作者報告正確率相對改善 27%、引用一致性約加倍。
- **Publisher:** LangChain / Eugene Liu
- **Canonical ID:** [https://www.langchain.com/blog/building-agent-memory-openwiki-graphs](https://www.langchain.com/blog/building-agent-memory-openwiki-graphs)
- **Topics:** ["Knowledge / Wiki","Memory","Ingestion / Retrieval","Evaluation"]
- **Source:** https://www.langchain.com/blog/building-agent-memory-openwiki-graphs
- **Evidence:** Published experiment
- **Title:** Building Evidence-Grounded Agent Memory with OpenWiki and Graphs
