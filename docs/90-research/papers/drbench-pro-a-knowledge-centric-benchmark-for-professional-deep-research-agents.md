# DRBench Pro: A Knowledge-Centric Benchmark for Professional Deep Research Agents

> Source: https://app.notion.com/p/4262cf37e09d81fc9b7aeb367e59747d  
> Notion ID: `4262cf37e09d81fc9b7aeb367e59747d`  
> Database: 90.1 Research Paper Library

## Research record


## 來源與狀態

Han Huang et al.；arXiv:2611.34852，2026-11-25 首發。來源：[原始論文](https://arxiv.org/abs/2611.34852)。2026-11-29 收錄（11/27 Hugging Face 新近研究線索，補收前期未報導研究）。書目及關鍵方法、結果章節抽讀，未逐段校核全文；作者實驗，未獨立重現。

## Contribution

從 Wikipedia 局部圖抽取知識子圖，以連邊衍生問題及評分標準，分別衡量主題分支廣度和推理鏈深度。與既有 [Knowledge Factory × KP｜企業知識生產、Curator 與演進閉環](../pages/knowledge-factory-kp-企業知識生產-curator-與演進閉環.md) 的 Evidence Graph 與 OpenWiki 跨文件 QA 比較，新增拓撲導向覆蓋指標，而非只計答對或引用。

## Evidence & Limitations

作者報告 144 題、24 領域、44,102 rubrics、16 組配置；Claude Opus 5 整體 57.04、廣度 53.09、深度 61.91。逐題幾何平均後再彙整，非直接用上述兩個總分重算。Rubric judge 對人工標註 macro-F1 0.893。10 題替代 Kimi 建構模型敏感性試驗中，同一 Claude 配置整體分數 56.84→40.20，顯示建構方式及模型評審依賴。Wikipedia 不代表企業 ACL、時效與權威來源；未獨立重現。

## Research Impact — High

補強研究覆蓋與缺口定位的量化方法，也揭示評分基準建構敏感性。

## KP Impact — 直接／High（Proposed）

對照 [02.1 — Overall Feature Map｜產品能力地圖](../../02-product-definition/pages/02.1-overall-feature-map-產品能力地圖.md) 的 QLT-02、[07.1 — 評估證據與改善候選](../../07-knowledge-evolution/pages/07.1-評估證據與改善候選.md) 及知識服務。可在可驗證的內部問題集測 evidence breadth/depth，與事實正確率、lineage、freshness、授權分開；不能替代發布治理。

## Recommendation

Benchmark：人工選定權威資料與必備證據關係，測 coverage、引用精確度、缺口定位及評審一致性；另測來源變更。不據此選定 Graph DB。

## Related Research

[Hugging Face](https://huggingface.co/papers/2611.34852)；[Knowledge Factory × KP｜企業知識生產、Curator 與演進閉環](../pages/knowledge-factory-kp-企業知識生產-curator-與演進閉環.md) 的 Evidence Graph 研究。


## Database properties

- **Key Finding:** 以知識圖拓撲及逐邊 rubric 評估研究深度與廣度；144 題、24 領域、44,102 rubrics。
- **Canonical ID:** arXiv:2611.34852
- **Secondary Topics:** ["Knowledge / Wiki","Ingestion / Retrieval"]
- **Year:** 2026
- **KP Volumes:** ["05 Processing","07 Evolution","08 Services"]
- **KP Relevance:** High
- **Primary Topic:** Evaluation
- **Source:** https://arxiv.org/abs/2611.34852
- **Verification:** Source checked
- **date:Digest Date:start:** 2026-11-29
- **date:Digest Date:is_datetime:** 0
- **Origin:** ["每日科技摘要"]
- **KP Implication:** 將 evidence coverage 與正確性、引用、授權分開衡量；適用於可界定預期覆蓋的研究任務。
- **Publication Type:** Benchmark
- **Paper:** DRBench Pro: A Knowledge-Centric Benchmark for Professional Deep Research Agents
