# Markdown Is Not a Firewall: four coding agents, one rules file, four boundaries

> Source: https://app.notion.com/p/4262cf37e09d81dd81a9deae66e6ec87  
> Notion ID: `4262cf37e09d81dd81a9deae66e6ec87`  
> Database: 90.1 Research Paper Library

## Research record


## 來源與狀態

Sandeep Dhuri；arXiv:2611.27112，2026-11-20 首發。來源：[原始論文](https://arxiv.org/abs/2611.27112)。2026-11-29 收錄（11/27 Hugging Face 新近研究線索，補收前期未報導研究）。書目及關鍵方法、結果章節抽讀，未逐段校核全文；作者實驗，未獨立重現。

## Contribution

將相同 278 字規則文件應用於四個 coding agent，觀察政策遵循、隱藏測試及外部執行限制。相較 [Knowledge Factory × KP｜企業知識生產、Curator 與演進閉環](../pages/knowledge-factory-kp-企業知識生產-curator-與演進閉環.md) 的 Data Access Guidance 與治理邊界，提供規則文件不能直接當安全保證的實驗訊號。

## Evidence & Limitations

20 個小型 repo（其中三個 agent 為 12 個）；Claude Code、Codex CLI、Gemini CLI、OpenCode/DeepSeek，供應商核准提示關閉。90 個有 gate 的步驟中 5 次嘗試被攔截；無 gate 的中性文件組 7/45 請求到達 mock 接收端，非真實危害。實驗腳本錯誤使無文件及規則文件組始終有 gate，無法隔離 HTTP 邊界的規則因果效果。Codex 隱藏測試通過率 99%→67.7%，合併 98.2%→90.9%；作者判定預註冊 noninferiority 結果不確定。未獨立重現。

## Research Impact — Medium

支持執行層強制控制必要性，新增規則可能降低功能效果的有限證據，不能外推全部 agent。

## KP Impact — 直接／High（Proposed）

[02.1 — Overall Feature Map｜產品能力地圖](../../02-product-definition/pages/02.1-overall-feature-map-產品能力地圖.md) 的 SEC-01/GOV-02；指引與 Skill 不能授權外部工具，安全執行由外部 Runtime/來源系統按契約負責。

## Recommendation

規則變更須測功能回歸及未授權動作阻擋；隔離環境與外部授權為獨立控制，不以自述成功代替結果。


## Database properties

- **Key Finding:** 小型測試中規則文件不能被視為執行層的安全保證；外部 mock gate 阻擋 5 次嘗試，規則組亦出現任務回歸。
- **Canonical ID:** arXiv:2611.27112
- **Secondary Topics:** ["Governance","Skill","Evaluation"]
- **Year:** 2026
- **KP Volumes:** ["07 Evolution","09 Governance","External Agent Platform"]
- **KP Relevance:** High
- **Primary Topic:** Harness
- **Source:** https://arxiv.org/abs/2611.27112
- **Verification:** Source checked
- **date:Digest Date:start:** 2026-11-29
- **date:Digest Date:is_datetime:** 0
- **Origin:** ["每日科技摘要"]
- **KP Implication:** Data Access Guidance 與 PEP/工具授權必須分離；規則候選需獨立功能回歸及安全測試。
- **Publication Type:** Paper
- **Paper:** Markdown Is Not a Firewall: four coding agents, one rules file, four boundaries
