# Harness² 原生 Lessons → KLIP：實跑轉換紀錄

日期：2026-12-10（Asia/Taipei）。狀態：研究實驗，Proposed；未修改 KP 產品 release 或正式 runtime。

**本次已用官方固定版本跑出原生 experience、完整 harness 與執行紀錄。Python 執行是真的；提出改動、選擇與反思文字由官方 deterministic demo 規則產生，沒有呼叫模型。** 本套件用它們檢查來源轉換、證據關聯及有條件的 context 供應。

**轉換已完成：2 份原生 experience → 2 條有各自來源的 lesson 候選、2 份 harness artifact、2 份 optimizer context packet；兩條 lesson 只有 1 種不同的 recommendation。** 未執行自動合併、模型推論或 Agent 實際應用。完整結果見 [conversion_summary.json](results/converted/conversion_summary.json)。

最終程式的一鍵重跑已完成五階段，見 [run_summary.json](reruns/20261210T120048920655Z/run_summary.json) 、[15 項轉換邊界測試](reruns/20261210T120048920655Z/conversion_tests.json) 及 [39 項獨立 bridge 稽核](reruns/20261210T120048920655Z/bridge_review.json)。該次重跑保存執行時的程式副本與 hash，避免後續修正混淆歷史結果。

## 1. 實際跑了什麼

固定官方 repository `google-research/harness2`，commit [`6868817518876de8fd170c6a8354daca273b6191`](https://github.com/google-research/harness2/tree/6868817518876de8fd170c6a8354daca273b6191)。42 個下載檔案的 Git blob SHA 與 SHA-256 已核對，官方原碼未修改，見 [來源清單](upstream_manifest.json)。

實際命令使用官方 entry point：

```bash
PYTHONPATH=upstream python -m harness2.cli.demo --output raw_run --k 1 --mode parallel
```

原始結果：[demo.json](raw_run/demo.json)。2 個任務完成、0 個任務失敗，執行 8 次 Python subprocess、8 次 scripted editor calls、0 次模型呼叫。每個任務有 base1、inv1、dom1、agg1 四次執行。

| 任務 | 原始 CSV 金額 | base 實際輸出 | inv1／dom1／agg1 實際輸出 | 獨立 Decimal 加總 |
| --- | --- | --- | --- | --- |
| ledger-1 | 100.25、−20.10、5.00 | 105.25 | 85.15 | 85.15 |
| ledger-2 | 35.50、−10.25、−5.00 | 35.50 | 20.25 | 20.25 |

官方 base script 只加總正數。官方 demo 編輯器移除 `if amount > 0`，使正負數都計入；本次完整 harness 有 5 個檔案，只有 `scripts/summarize.py` 改變。獨立核對 CSV、答案、trajectory、候選身分、採用 tree 與 library 快照的 58 項檢查通過，見 [原始資料稽核](audit/raw_run_audit.json)。

`k=1` 的 selection 只有一個 final candidate，直接採用 `agg1`；原始原因是 `trivial pool: single final at k=1; delivered without a selector session`。因此此結果表示原始與修改後程式的算術差異，不能宣稱經過多候選 selector 評選。

## 2. 這次到底有哪些資料要轉？

第一筆原始資料可從 [selection.json](raw_run/runs/demo-oc-agg1/ledger-1/selection/agg1/selection.json) 與 [EXPERIENCE.md](raw_run/library/k1/agg/accounting/harnesses/ledger-1/EXPERIENCE.md) 回查。以下保留原生欄位，不把它們改寫成未經量測的效益。

| 原生欄位／產物 | 本次實際內容 | 轉換與保存方式 |
| --- | --- | --- |
| `cue` | 帳本同時包含 credits 與 debits | 原文保留；適用條件另由已知 demo 任務契約確認為 signed-all 加總、CSV 確實包含正負兩類金額，並檢查對應 component。 |
| `lesson` | `Include both signs when summing in scripts/summarize.py.` | 建立 `optimization_insight` 候選；操作建議指向 harness 的 script，預設 `optimizer_input`。 |
| `evidence` | 描述移除正數過濾後，probe 包含原本遺漏的 credits | 保留為 producer 陳述；另解析並固定真實 CSV、script、答案、trajectory 與 selection 的快照引用。 |
| `confidence` | `high for this observed arithmetic contrast` | 原字串留 source snapshot；不轉成成功率、平台信心分數或採用核准。 |
| `edits` | component 為 `scripts/summarize.py`；文字候選為 `inv1`；verdict 為 helped | 原文保留並對照實際 tree diff；`inv1` 陳述與實際採用的 `agg1` 分開保存。 |
| `why`、chosen label、run ID | 單一 final 的直接採用，chosen label 為 `agg1` | 保留準確的選擇脈絡與來源身分，不改寫成「評分最高」。 |
| 完整 `harness/` | 5 個檔案，含修正後 summarize script | 保存不可變 artifact 版本；lesson 引用該版本，不把程式塞進 lesson 正文或自動部署。 |
| base／candidate 執行紀錄 | 每任務 4 個實際輸出及 trajectory | 固定證據快照；報告明確綁定被檢查的 artifact／run。 |
| schema／ID／來源／政策 | Harness² 未提供 KP 的租戶／專案採用資料 | Adapter 與本地實驗配置補上；政策及目標明確標為 lab fixture，沒有冒充企業 PDP。 |
| 採用與消費狀態 | 原生 library 保存表示 Harness² 的採用 | KP 保持候選、獨立局部評估與局部 binding 分離。未獲採用的資料不進正式 context。 |

同一官方規則在兩個任務產生了相同的經驗文字。這是兩份可追溯的來源觀察，**不能計成兩種不同的經驗，也不能據此推定跨領域泛化**。本次保留各自來源，未執行自動語意合併。

## 3. 轉換後的邊界

本次限定 `harness_comparison` 接入，產生 `ProducerSubmission`，保留 lesson、artifact 及 report 關係。檔案與證據的內容快照由 adapter 登錄，格式驗證沿用現有 KLIP schema。

用途為 `optimizer_input`，供進化器在下一次改動前參考。一般任務 Agent 所需要的操作指引仍須另行整理與驗證；本次沒有把原生 lesson 直接標成 `executor_guidance`。

本地算術檢查的判定來自此套件的獨立 verifier，並以實驗用目標範圍限制採用。它能支持「這份輸入上的修改結果正確」；不支持模型發現能力、企業任務收益或廣泛有效性。


### 實際轉換產物與檢查

以第一個任務為例：

- [原生來源與來源身分](results/converted/ledger-1/native_source.json)
- [完整 ProducerSubmission](results/converted/ledger-1/submission.json)、[LessonRevision](results/converted/ledger-1/lesson.json)
- [採用 harness 的 artifact](results/converted/ledger-1/artifact.json)、[獨立算術報告](results/converted/ledger-1/report.json)
- [候選入庫 receipt](results/converted/ledger-1/receipt.json)、[同 bytes 重送 receipt](results/converted/ledger-1/replay_receipt.json)
- [實驗限定 Assessment](results/converted/ledger-1/assessment.json)、[lab-only 採用 binding](results/converted/ledger-1/active_lab_binding.json)
- [Composer packet](results/converted/ledger-1/packet.json)、[實際回傳的 optimizer context](results/converted/ledger-1/optimizer_context.txt)、[consume 結果與未提交事件](results/converted/ledger-1/consume_result.json)

每條 lesson 的 9 份 evidence refs 對應 1 份 CSV 與 4 個執行的答案／trajectory；harness artifact 與原始 selection 另保留其固定版本，沒有讓一段自述冒充底層執行證據。[轉換對照表](results/converted/conversion_map.json) 與 [來源檔案 manifest](results/converted/source_manifest.json) 可逐項追蹤。

控制檢查確認：candidate 狀態、跨目標專案、一般 executor mode、缺 required provenance handler、撤回權限、未知 profile、錯誤金額語義，以及正負兩類條件未知／不成立時均不供應。轉換邊界測試另外檢查缺失或被改動的來源／archive、被替換的 recommendation、錯誤 report subject、完整 harness 缺件與來源 task 身分不一致。[實際控制結果](results/converted/ledger-1/controls.json)

### 本次反例帶來的修正

初版轉換及一鍵流程通過後，獨立反例檢查發現完整 harness 缺件與來源 task 身分不一致仍可能被接受，另指出 cue 的「同時有正負金額」沒有被機器條件完整保留。已補上來源身分核對、完整 tree 比對與明確 mixed-signs 條件，新增對應負向測試。先前的通過紀錄保留為歷史，最終結果以本節頂端的新執行與其 source snapshot 為準。兩個已保存的原始反例在最終程式均被拒絕，見 [修正前重現結果](audit/bridge_pre_fix_reproductions.json) 與 [修正後獨立稽核](audit/bridge_review.json)。history 中的修正前程式文字是事後重建供比較，並未宣稱是修正前擷取的原檔；實際前後觀測與標記分開保存。

## 4. 為何這次需要補一個 context profile？

原完整 reference 的 resolver 只登錄 structured-query profile；帳本 lesson 即使符合 schema，也應因未知 profile 暫停供應。此次在獨立的 `reference_runtime` 副本加入 `urn:kp:context-profile:ledger-signed-sum:1`，允許 `task.family`、`ledger.amount_semantics`、`harness.component`、`ledger.has_mixed_signs` 這四個欄位；原 structured-query profile 保留。正負兩類金額的條件由實際 CSV 判定，未知或不成立時不供應，沒有把原生 cue 的限制丟掉。

變更見 [ledger-profile.patch](reference_runtime/ledger-profile.patch)，來源與實驗副本的 hash 見 [SOURCE_MANIFEST.json](reference_runtime/SOURCE_MANIFEST.json)。核心 schema、producer 與 composer 原檔維持原樣。此變更尚未回寫既有精簡服務；原精簡服務仍不支援 optimizer／artifact profile。

## 5. 消費端能證明到哪裡？

原始 Harness² demo 已將 ledger-1 的經驗檔複製進 ledger-2 的三份 proposal context。這能證明內容有到達該流程，但 `DemoProposer` 的編輯規則無條件移除正數過濾，沒有依 lesson 決定改動。因此第二個任務成功，不能歸因於 lesson 學習。

本次 KLIP bridge 的 consume 檢查目標是驗證「符合條件且在 lab 範圍採用的經驗能完整供應；不符合條件時不供應」。模型是否閱讀、採用並因此改善，仍待真實 runtime 與模型實驗；沒有建立假的 applied 事件。`consume()` 回傳的 exposure event 僅是尚未提交的模板，`event_committed=false`；本次沒有聲稱已注入真實 Agent。

## 6. 重跑方式

需要 Python 3.12 或 3.13。官方 demo 本身沒有第三方依賴；KLIP 驗證使用已固定版本的 jsonschema 與 referencing。

```bash
python -m pip install -r requirements.txt
python run_trial.py
```

可指定全新輸出目錄：

```bash
python run_trial.py --output /tmp/harness2-klip-rerun-001
```

每次在新目錄依序執行官方 demo、原始證據稽核、bridge 轉換、轉換邊界測試與獨立 bridge 稽核，保存各階段 stdout、stderr、return code 及 `run_summary.json`。執行前另保存實驗程式副本與 hash；若執行期間來源變動，該次結果標為失敗。輸出路徑已存在時停止，不覆寫此套件保存的 `raw_run/`。重跑不需要模型金鑰，也不呼叫外部模型服務。

新執行的來源與執行路徑不同，因此來源身分、快照與時間戳可能不同；應比較驗證狀態與算術觀察，不要求 JSON 每個 byte 都相同。

## 7. 來源、授權與適用範圍

- [官方 demo 原碼](upstream/harness2/demo.py)、[官方 CLI](upstream/harness2/cli/demo.py)、[官方 experience 保存流程](upstream/harness2/core/library.py)。上游為 Apache-2.0，原授權見 [LICENSE](upstream/LICENSE)。
- [官方固定 commit](https://github.com/google-research/harness2/tree/6868817518876de8fd170c6a8354daca273b6191)。
- [KP 原始 reference 基線](https://github.com/sylcjl/kp/tree/3c3b059bac0665973c6ca9a6512420bdeeb5e335/docs/90-research/experiments/klip-reference)。

這是一個可重跑的資料轉換與整合實驗。未包含原生模型推論、真實企業帳本、正式身分與授權服務、多程序營運、自動淘汰或長期維護成本驗證。
