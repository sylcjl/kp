# NoteTaker 與 ReasoningBank：固定版本原函式檢查

日期：2026-12-09。來源透過 GitHub 官方 repository API 讀取。這是原始函式的隔離執行，不是論文 benchmark 重現；沒有模型、GPU、真實 Agent、企業資料或付費 API 呼叫。

| 專案 | 固定 commit | 檢查檔案 | 本次結論 |
| --- | --- | --- | --- |
| [NoteTaker](https://github.com/chentong0/notetaker) | `6296164d3e3adc9684189e96f2b4c380ab37aa8a` | `rl/advantage.py`, `rl/reward.py` | 原碼實作同位置 leave-one-out、向前面更新回傳的 suffix reward，以及按 trajectory/group 分組；無訊號時回傳零。 |
| [ReasoningBank](https://github.com/google-research/reasoning-bank) | `ed80611788292ea739f1effd31f16c53823b8a0d` | `WebArena/memory_management.py` | `select_memory` 直接接收 screening 排序後取 top-n；此函式本身未排除與當前 task_id 相同的歷史項目。 |

NoteTaker 對應[原論文](https://arxiv.org/abs/2612.06319)。其 reward 是 notebook 更新與後續任務的訓練訊號，不能直接當成每條企業 lesson 的因果效益。ReasoningBank 對應[Google 官方說明](https://research.google/blog/reasoningbank-enabling-agents-to-learn-from-experience/)。本次僅執行 `select_memory`，embedding/screening 以固定輸出替代，不代表已驗證整條管線會發生資料洩漏；這個反例支持在 KP 的評估入口明確排除同一來源任務與保留集污染。

## 實際結果

`results.json` 記錄 **10 項測試，0 失敗，0 錯誤**。其中三項性質檢查分別跑 seeds 0–99：gamma=0 與 next-task credit 等價、suffix reward 對照、sample 亂序不改變 reward grouping。重複確定性函式是測試行為穩定性，不能視為 100 次獨立的學習效益實驗。

程式先核對 Git blob SHA，再以 AST 取出已查閱的具名函式；不執行上游 module initializer、SDK 初始化或網路動作。AST 擷取是為隔離相依套件，不是安全 sandbox 的主張。

## 重跑

```bash
python research_verification/root/fetch_sources.py --source-dir /tmp/klip-upstream-sources
python research_verification/root/verify_original_functions.py --source-dir /tmp/klip-upstream-sources
```

`sources.json` 固定 repository、commit、path、Git blob SHA。下載會核對 exact bytes，任何差異停止。NoteTaker 此版本的 tree 未找到 LICENSE/COPYING 檔，因此交付包不重散布其原始碼；只提供我們的檢查程式與精確來源識別。ReasoningBank 檔頭載明 Apache-2.0，這裡同樣以原址下載重跑。

## 對協議的實際修正

1. Assessment 要分辨 observational 與 controlled，不把訓練 reward 直接寫成全域 confidence。
2. 評估使用固定 task split、資料 cutoff 與 exclusion manifest，禁止測試任務的既有答案被取回。
3. 同一 run 的多次重送、重複來源與排序變動，不可製造新的獨立支持案例。
4. Adapter 要正規化空結果（此選取函式空結果為 mapping，非空為 list），不能假定各研究的資料形狀已互通。
