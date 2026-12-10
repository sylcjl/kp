# Harness² → KLIP：轉換程式入口與交付版本

日期：2026-12-10。這是原生 demo 轉換的已驗證程式索引；Notion 維護說明與決策，GitHub 維護可執行原始碼。研究狀態仍為 Proposed。

## 先看這三個檔案

| 程式 | 入口與責任 |
| --- | --- |
| [bridge/run_conversion.py](../experiments/harness2-conversion/bridge/run_conversion.py) | 主轉換器。`register_snapshot()` 固定來源；`prepare_task()` 映射原生 experience、artifact、report；`admit()` 提交候選；`lab_delivery()` 驗證並返回 optimizer context。 |
| [bridge/test_conversion.py](../experiments/harness2-conversion/bridge/test_conversion.py) | 15 項有界測試，涵蓋原生映射、重送、來源或內容變更、artifact 缺件、task 身分與候選歸因錯配、profile／供應邊界。 |
| [run_trial.py](../experiments/harness2-conversion/run_trial.py) | 一鍵重跑五階段：官方 demo → raw audit → KLIP 轉換 → boundary tests → 獨立 bridge audit。在新目錄保留當次程式快照、hash、logs 與結果。 |

## 轉換程式實際做的事

1. `register_snapshot(raw, out)` 建立來源檔案清單與內容快照；`verify_snapshot()` 核對 raw file 與 archive object。
2. `native_edit()` 解析原生 component、候選與 verdict；`prepare_task()` 核對 task／mode／rollout 身分、完整 harness 檔案集合與真正的答案／trajectory。
3. `prepare_task()` 原樣保存 cue、lesson、evidence、confidence、edits，將 lesson 轉成 `optimization_insight / optimizer_input / offline` 候選。confidence 只保留為產生者自評。
4. 每個 task 連到 9 份 evidence：CSV 加上 4 次執行的答案與 trajectory。完整 5 個 harness component 另成 artifact，report subject 明確指向該 artifact。
5. `admit()` 使用既有 `ProducerInbox`，先檢查來源及本地受控 manifest，再作 candidate-only admission；重送同 bytes 不重複新增。
6. `lab_delivery()` 使用另外重算的算術結果，僅在 lab target 建立採用 binding，再執行 compose／consume。返回的 exposure 事件是未提交模板，沒有宣稱真實 Agent 注入或應用。

這個 mapper 只涵蓋已知官方帳本 demo 的原生格式與語義；遇到未知 lesson／profile 時停止，尚不是任意模型輸出的通用語義轉換器。

## 必要依賴與修改範圍

| 檔案／目錄 | 用途 |
| --- | --- |
| [reference_runtime/reference/klip.py](../experiments/harness2-conversion/reference_runtime/reference/klip.py) | 實驗副本加入 ledger context profile，保留原 structured-query profile。 |
| [ledger-profile.patch](../experiments/harness2-conversion/reference_runtime/ledger-profile.patch) | 相對原 reference 的精確變更。 |
| [producer.py](../experiments/harness2-conversion/reference_runtime/reference/producer.py)、[composer.py](../experiments/harness2-conversion/reference_runtime/reference/composer.py) | 沿用候選接入與 context 組裝／消費檢查。 |
| [schema](../experiments/harness2-conversion/reference_runtime/schema) | 核心紀錄、ProducerSubmission、provenance、context packet 四份 JSON Schema。 |
| [audit](../experiments/harness2-conversion/audit) | 原始資料稽核、修正前反例、修正後獨立稽核與重跑程式。 |
| [upstream](../experiments/harness2-conversion/upstream)、[upstream_manifest.json](../experiments/harness2-conversion/upstream_manifest.json) | 官方固定 commit 的 42 份檔案及 hash；保留 Apache-2.0 授權。 |

轉換器依賴上述 runtime 與 schema；單獨下載一個 `.py` 用於閱讀，執行請下載完整套件或 clone repository。既有精簡服務沒有在這次交付中被修改。

## 重跑

Python 3.12 或 3.13：

```bash
cd docs/90-research/experiments/harness2-conversion
python -m pip install -r requirements.txt
python run_trial.py
```

下載 ZIP 後，進入解壓後的 `harness2_conversion_trial` 目錄，執行後兩行命令即可。

若已有本機剛產生的原生 demo bundle，單獨轉換：

```bash
python bridge/run_conversion.py --raw-run raw_run --out results/new-conversion
```

歷史原始資料含當時的絕對執行路徑，為保持來源完整性未改寫。移到新電腦後，優先使用 `run_trial.py` 產生新的本地資料再稽核；不要將歷史路徑直接當作當前檔案位置。

## 已驗證版本

- GitHub 原始碼基準 commit：`fd0325023f99e1a2975722c70fdc222a4615a5bf`。
- 轉換主程式 SHA-256：`c69ea93259bd3bb561f200fddd54010a2d2dde7f10bdbce25a9ffebe884096c4`。
- [最終五階段重跑紀錄](../experiments/harness2-conversion/reruns/20261210T120048920655Z/run_summary.json)與當時程式快照一致。
- 原始資料稽核 58/58、邊界測試 15/15、獨立 bridge 稽核 39/39 分別通過；不是業務成效分數。
- 2 份原生 experience → 2 條候選、2 份 artifact、2 份 optimizer context。模型呼叫 0；官方改動與反思由固定規則產生。

本次附件與 GitHub 程式使用相同 bytes，沒有重新修改已驗證的轉換邏輯。完整內容清單與 hash 保留在套件的 `CHECKSUMS.json`。


## 完整下載

- [完整程式、依賴與實跑證據 ZIP](../artifacts/Harness2_KLIP_Conversion_2026-12-10.zip)
- [套件版本、大小及 SHA-256](../artifacts/Harness2_KLIP_Conversion_2026-12-10.manifest.json)
