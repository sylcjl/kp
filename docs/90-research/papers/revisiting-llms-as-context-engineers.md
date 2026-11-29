# Revisiting LLMs as Context Engineers

> Source: https://app.notion.com/p/4262cf37e09d816d8f86e5bb6d8d2c53  
> Notion ID: `4262cf37e09d816d8f86e5bb6d8d2c53`  
> Database: 90.1 Research Paper Library

## Research record


## 來源與狀態

Junrui Zhang et al.；arXiv:2611.30494，2026-11-23 首發。來源：[原始論文](https://arxiv.org/abs/2611.30494)。2026-11-29 收錄（11/27 Hugging Face 新近研究線索，補收前期未報導研究）。書目及關鍵方法、結果章節抽讀，未逐段校核全文；作者實驗，未獨立重現。

## Contribution

比較 GEPA、TF-GRPO、ACE 與 CoT、ICL 等基線。演進對象為外部文字 Context，而非模型權重。相對於既有 [ExpeL: LLM Agents Are Experiential Learners](expel-llm-agents-are-experiential-learners.md) 經驗萃取方向及 [Harness Updating Is Not Harness Benefit: Disentangling Evolution Capabilities in Self-Evolving LLM Agents](harness-updating-is-not-harness-benefit-disentangling-evolution-capabilities-in-self-evolving-llm-ag.md) 歷史筆記，新增對改進效果及失敗異質性的實驗限制。

## Evidence & Limitations

Qwen3-8B、Gemma-4-E4B-it、Ministral-3-8B；MiddleMatch、IFBench、MATH500、HotpotQA、AppWorld。15 組中 7 組最佳 LCE 超越最佳基線逾 1 個百分點，5 組顯著。作者報告失敗多樣性與增益相關 r=-0.5、p≤0.05，並非因果；部分收益源自初始 prompt。模型與任務範圍有限，未測 KP，未獨立重現。

## Research Impact — High

限制「經驗累積即可普遍改善」假設；新增失敗異質性可能降低可遷移性的實驗訊號。

## KP Impact — 直接／High（Proposed）

[Knowledge Factory × KP｜企業知識生產、Curator 與演進閉環](../pages/knowledge-factory-kp-企業知識生產-curator-與演進閉環.md) 的 Curator 與 Knowledge Gap Attribution、[07.1 — 評估證據與改善候選](../../07-knowledge-evolution/pages/07.1-評估證據與改善候選.md) 的候選評估、[02.1 — Overall Feature Map｜產品能力地圖](../../02-product-definition/pages/02.1-overall-feature-map-產品能力地圖.md) 的 FB-01。先分類知識缺失、過期、矛盾、適用錯誤及非知識故障，再依領域與條件形成候選。不推定產品版次。

## Recommendation

PoC：比較無更新、全域抽象與依失敗類型／領域分群的候選；固定模型及來源，測 held-out pass@1、舊任務 regression、引用正確率與含 curation 成本。不將相關性當因果。

## Proposed Design & Visual Research Assets — 2026-11-29

**Scoped Knowledge Curation（研究建議，未定案）**：根據作者報告的失敗異質性與改善幅度負相關，提出先歸因、再依適用條件整理知識的流程。非知識故障交由相應責任系統處理；知識候選保留來源、適用條件與版本，經獨立任務驗證及治理後才發布。此設計是研究推論，不是論文原始方法。

<embed source="notion-file-block://4272cf37-e09d-8124-8085-f71d8fdc637f/91fe9ce2-f4b4-4f14-941e-3257ba602467?space_id=87034d61-cb16-4a4e-ae6a-b8e5ba9f9c29&name=scoped-knowledge-curation.html" />

**待驗證假設**：分群與條件化知識是否比全域歸納更能改善下一個獨立任務？固定模型、來源、任務經驗與預算，比較 Baseline（不更新）、Global（全域歸納）、Scoped（條件化歸納）；使用未參與知識生成的 held-out 任務，衡量 pass@1、Regression Rate、Evidence Coverage、引用正確率及含整理成本的 Cost per Success。若無實質增益或出現不可接受的回歸，不晉升候選。

圖表為每日摘要兩張研究建議圖的 HTML/CSS 重製，保留可修訂來源。相關主題：[Knowledge Factory × KP｜企業知識生產、Curator 與演進閉環](../pages/knowledge-factory-kp-企業知識生產-curator-與演進閉環.md)。不變更正式架構、Feature 或 Release。

## Related Research

[程式碼](https://github.com/costa-nus/LCEBench)。既有 ExpeL 與 Harness Updating 記錄僅作歷史方法對照，未重新核驗。


## Database properties

- **Key Finding:** 15 組模型／任務中僅 7 組最佳 LCE 超過最佳 baseline 1 個百分點，5 組顯著；失敗樣態多樣性與改善幅度呈負相關。
- **Canonical ID:** arXiv:2611.30494
- **Secondary Topics:** ["Evaluation","Memory","Knowledge / Wiki"]
- **Year:** 2026
- **KP Volumes:** ["07 Evolution","08 Services","External Agent Platform"]
- **KP Relevance:** High
- **Primary Topic:** Prompt / Context
- **Source:** https://arxiv.org/abs/2611.30494
- **Verification:** Source checked
- **date:Digest Date:start:** 2026-11-29
- **date:Digest Date:is_datetime:** 0
- **Origin:** ["每日科技摘要"]
- **KP Implication:** 先歸因及依條件分群，再讓 Curator 抽象經驗；比較全域與分群知識的獨立任務效益。
- **Publication Type:** Paper
- **Paper:** Revisiting LLMs as Context Engineers
