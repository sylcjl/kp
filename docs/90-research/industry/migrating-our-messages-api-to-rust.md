# Migrating our Messages API to Rust

> Source: https://app.notion.com/p/4262cf37e09d81c6814ae32f697f233b  
> Notion ID: `4262cf37e09d81c6814ae32f697f233b`  
> Database: 90.2 Industry & Engineering Intelligence

## Research record


## 來源與證據

[原始來源](https://www.anthropic.com/research/migrating-api-to-rust) · Anthropic Engineering · 2026-11-25

證據分類：Official claim。本次整理日期 2026-11-29。

## 核心發現

以 sandbox 快速驗證、production shadow 驗證及記憶迴圈進行遷移；把人員更正整理成規則與可執行檢查。作者報告上線後 CPU/request 約減 70%、median TTFT 約減 20%。

2026-11-28 摘要已收錄。本案例強調獨立 verifier、回歸檢查及 human gating；本筆為工程案例，不納入論文庫。

## 對 KP 的啟發（Proposed）

可借鏡任務內重試、跨任務候選驗證、人審及回歸；以原始證據與實際成效分開判定。

## 限制

單一正式系統的作者工程案例，Rust 改寫本身影響效能；不能推論 KP 需要改用 Rust 或所有收益都來自 Agent。

本筆是外部研究來源及分析，不代表已採用的 KP 架構、交付範圍或內部實驗結果。


## Database properties


- **Limitations:** 單一正式系統的作者工程案例，Rust 改寫本身影響效能；不能推論 KP 需要改用 Rust 或所有收益都來自 Agent。
- **date:Last Reviewed:start:** 2026-11-29
- **date:Last Reviewed:is_datetime:** 0
- **KP Volumes:** ["07 Evolution","08 Services","10 Operations","External Agent Platform"]
- **KP Implication:** 可借鏡任務內重試、跨任務候選驗證、人審及回歸；以原始證據與實際成效分開判定。
- **KP Relevance:** High
- **Origin:** 每日科技摘要
- **Source Type:** Case Study
- **date:Published:start:** 2026-11-25
- **date:Published:is_datetime:** 0
- **Key Finding:** 以 sandbox 快速驗證、production shadow 驗證及記憶迴圈進行遷移；把人員更正整理成規則與可執行檢查。作者報告上線後 CPU/request 約減 70%、median TTFT 約減 20%。
- **Publisher:** Anthropic Engineering
- **Canonical ID:** [https://www.anthropic.com/research/migrating-api-to-rust](https://www.anthropic.com/research/migrating-api-to-rust)
- **Topics:** ["Harness","Agent Lake / Trace","Memory","Evaluation","Governance"]
- **Source:** https://www.anthropic.com/research/migrating-api-to-rust
- **Evidence:** Official claim
- **Title:** Migrating our Messages API to Rust
