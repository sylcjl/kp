# Agent Evolution Governed Stages｜主管簡報與運作框架

> Source: [Agent Self-Evolution × Harness²](https://app.notion.com/p/42b2cf37e09d81c6a265c3573fe348a7)  
> Notion ID: `42b2cf37e09d81c6a265c3573fe348a7` — Notion is authoritative.  
> Scope: Derived view of「Agent Evolution Governed Stages｜主管簡報與運作框架」章節，非整頁研究鏡像。  
> Updated: 2026-12-17 · Proposed / Experimental.


更新：2026-12-17。**狀態：Proposed / Experimental。** 本次確認主管簡報的命名、流程呈現與責任邊界，保留 Improve、Memory、Distill 三個核心的同等重要性。機制與實際效益仍待驗證，未改變既有 KP Release、Feature Map 或 ADR。

### 可編輯投影片與逐頁預覽

[Agent_Evolution_Governed_Stages.pptx](../artifacts/Agent_Evolution_Governed_Stages.pptx) — 三頁可編輯主管簡報

**第 1 頁：三個核心的責任與成果**

![Improve、Memory、Distill 並重，保留 Benchmark Datasets 與 Human Gating](../assets/knowledge-evolution/Agent_Evolution_01_Three_Cores.png)

**第 2 頁：Day 0–2 的完整運作流程**

![三個階段容器、Benchmark 回饋，以及 Memory 的取用與回寫](../assets/knowledge-evolution/Agent_Evolution_Governed_Stages.png)

**第 3 頁：同一查詢案例中的角色分工**

![欄位資訊過期情境，僅為機制示意，未宣稱實測效果](../assets/knowledge-evolution/Agent_Evolution_03_Example.png)

### 階段、工作與交付邊界

| 位置 | 主要工作 | 交付或放行內容 |
| --- | --- | --- |
| Day 0／Improve | Propose、Probe、Compose，參考可用經驗並以 Benchmark 比較候選方案 | 候選改善版本與評測結果 |
| Day 1／Human Gating | Performance、Robustness、Approval，驗證改善效果與跨模型／Benchmark 穩健性，再由人工審核 | 核准變更與部署，未通過則退回 Improve |
| Day 2／任務執行與 Distill | 執行任務並留下 Trace，篩選高價值紀錄、診斷並提煉候選資產 | 候選 Lessons、Benchmark Datasets 與改善提案 |
| 跨階段／Memory | 整理、去重、版本管理，依情境與採用條件供應經驗 | 可供 Improve 與任務執行使用的經驗指引 |

Day 0–2 表示生命週期階段。Improve 位於流程左側；Memory 橫跨各階段，不能取代 Day 1 的 Human Gating。Distill 在本文件指 Experience Distillation（經驗蒸餾），涵蓋 Trace 篩選、診斷與候選資產形成。

### Benchmark Datasets 的回饋與用途

Distill 從實際案例形成下一輪評測資料，Benchmark Datasets 分別支援 Improve 比較方案，以及 Human Gating 驗證候選品質與穩健性。改善提案回到 Improve，仍須經獨立驗證與人工核准才能部署。

圖面以共用資產表示資料集的用途；實作時須分離開發資料與獨立驗收資料，保留版本與來源。新增案例經整理及審查後納入下一輪，不任意更動當輪已封存的驗收標準。沒有適用 Memory 內容時，Improve 仍可由任務、既有 Benchmark 或開發假設啟動。

### Memory 在哪裡生效

| 關係 | 時點與行為 | 作用 |
| --- | --- | --- |
| Memory 提供給 Improve | 形成與測試改善方案時取用相關經驗 | 作為候選方案與實驗設計的依據 |
| Improve 回寫 Memory | 每輪實驗後整理成敗心得 | 保留可供下一輪參考的候選經驗 |
| Memory 提供給任務執行 | 在符合情境的關鍵步驟提供指引 | 作為 Agent 選擇下一步做法的依據 |
| Distill 回寫 Memory | 從新 Trace 診斷並形成候選 Lessons | 補充後續可驗證、可採用的經驗 |

候選經驗保存、符合供應條件、實際採用與結果改善需要分開觀測。相關消費角色與契約沿用 [Lessons 標準協議與 Context Composer｜KLIP 0.1 落地提案](https://app.notion.com/p/4312cf37e09d81af91c1da3663ac955a) 的 Proposed 設計；本次簡報沒有新增 Runtime 效益證據。

### 呈現決策與版本化成果

- 三個核心在總覽及案例頁使用同等層級，主流程保留 Human Gating 與 Benchmark Datasets。
- 各 Day 使用完整外框、固定標頭與可見產出，階段交界標明送審、核准及退回。
- 上方呈現 Benchmark 的補充與使用路徑，下方呈現 Memory 的兩個取用點與兩個回寫來源。
- 原有 Workshop、研究增量與歷史圖繼續保留；涉及最新主管敘事時，以本章節與附檔為準。

[GitHub 主管說明與三頁預覽](https://github.com/sylcjl/kp/blob/main/docs/90-research/pages/agent-evolution-governed-stages.md) · [PPTX 版本化檔案](https://github.com/sylcjl/kp/blob/main/docs/90-research/artifacts/Agent_Evolution_Governed_Stages.pptx)


## 檔案版本與一致性

PPTX 與三張 PNG 均直接取自本次已完成的三頁簡報。檔案大小與 SHA-256 見 [artifact manifest](../artifacts/Agent_Evolution_Governed_Stages.manifest.json)。

