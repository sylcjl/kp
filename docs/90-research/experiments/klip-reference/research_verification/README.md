# 原始研究程式碼核對與本地驗證

核對日期：2026-12-09。這份驗證只處理經驗的確認、保留、去重、評分與准入規則，不把 deterministic unit tests 說成完整研究重現。

## 已完成的實驗

執行 `python run_original_code_checks.py`，結果 **53/53 項通過**：

| 種類 | 數量 | 實際驗證內容 |
|---|---:|---|
| 上游來源完整性 | 1 | 13 個原始檔案／授權檔，Git blob SHA 與 SHA-256 完全一致 |
| TokenEconomizer 原始 Lifecycle | 6 | 確認、need gate、檔案重疊、負支持退休、未 exercise 的衰減、candidate 到 active 的時序 |
| Sico 未修改的上游測試 | 6 | 原始 `test_playbook_prune.py` 的全部六個測試函數 |
| Sico 額外邊界案例 | 4 | cap 下不淘汰、REMOVE 未強制 helpful 保護、重複 TAG、時間折扣下限 |
| Sico 重複合成 replay | 30 | seed 0–29，共 1,200 個合成 bullets，執行原始 prune 函數 |
| Sico 原始 AST 函數 | 2 | merge 的分數／soft-delete 行為，以及分 section／KEEP 的相似度篩選 |
| EvoLib 原始 deterministic 方法 | 3 | IG、Future IG 對照條件、merge 帳務、threshold 邊界 |
| Harness² 原始 AST 函數 | 1 | cue / lesson / evidence 的非空字串准入條件 |

環境：Python 3.12.16、NumPy 2.3.5。完整逐案例結果在 `verification_results.json`，程式在 `run_original_code_checks.py`。

**通過代表觀察到的行為與原始程式一致，不代表該行為適合所有場景。** 沒有執行 LLM calls、真實 agent 任務、semantic embedding 品質評估、成本／成功率 benchmark，沒有重現論文宣稱的 performance gains。Sico scanner 與 EvoLib merge 使用明確記錄的合成向量；EvoLib curator output 是固定測試替身。Harness² 與 Sico 部分函數由原始 AST 擷取執行，函數 body 未改寫，只避開模型客戶端初始化。這些限制也保存在結果 JSON。

## 固定程式版本

| 官方 repository | commit | 此 commit 日期 |
|---|---|---|
| microsoft/TokenEconomizer | `7993da53b42288263e2837c96707a2fc30f90066` | 2026-12-01 |
| microsoft/EvoLib | `98266b2d22e146c19c651b1126ae81ff072f65e0` | 2026-06-10 |
| microsoft/Sico | `10b3805cc757ef19731e23f92840a13665e3ce9e` | 2026-12-07 |
| google-research/harness2 | `6868817518876de8fd170c6a8354daca273b6191` | 2026-11-02 |

完整原始路徑、固定 permalink、Git blob SHA、SHA-256 在 `source_manifest.json`。Microsoft 專案各自 MIT LICENSE、Google 專案 Apache-2.0 LICENSE 均保留。測試用的原始模組與完整 agent runtime 分離；不修改任何上游 repository。

## 論文／程式／實驗對照

| 研究與主張 | 論文或官方文件 | 固定程式碼 | 已確認的實作與測試結果 | 仍有限制／提案應如何表述 |
|---|---|---|---|---|
| TokenEconomizer：經驗確認、need gating、反證退休 | [論文 §3.1、Appendix C/F](https://arxiv.org/html/2610.22732v1) | [lifecycle.py](https://github.com/microsoft/TokenEconomizer/blob/7993da53b42288263e2837c96707a2fc30f90066/tokeneconomizer/microskills/lifecycle.py#L17-L118)，`Lifecycle.update / injectable / score` | K=3、γ=.8、λ=5、need≥.4 且至少4 exercises；RETIRED 不因後來確認恢復。3次確認先 active，第4次 exercise 才可能 injectable。未 exercise 1,000 次仍 ACTIVE 且可 injectable。 | 衰減本身不等於 stale retirement。低 need 是 withheld。code fact 用不重疊檔案；environment fact 可 `drift=False`。負支持 candidate 在成為 active 的同次 update 不立刻退休，下一次 update 才檢查。協議不能把所有數值寫成通用 MUST。 |
| TokenEconomizer：研究參數與 plugin 設定 | 同上及官方 README | [plugin/config.py](https://github.com/microsoft/TokenEconomizer/blob/7993da53b42288263e2837c96707a2fc30f90066/tokeneconomizer/plugin/config.py#L190-L199) | 原始設定驗證 microskills off、propose_every3、toolprune evidence10/min_sessions2/sessions5。 | 論文 proposer 每5 tasks 與 plugin 每3 sessions 是不同配置。不要聲稱 paper preset 就是現行 plugin 全部預設。此檔為程式閱讀，未測完整 plugin。 |
| EvoLib：IG / Future IG 與 consolidation | [論文](https://arxiv.org/abs/2605.14477) | [evolib_agent.py](https://github.com/microsoft/EvoLib/blob/98266b2d22e146c19c651b1126ae81ff072f65e0/EvoLib/evolib_agent.py#L178-L246)，`add_new_skills / compute_IG / update_future_IG_for_skills` | IG=log(best)−log(mean scores)；Future IG baseline 使用未包含該 abstraction 的候選。沒有這種 baseline 就不更新。相似度嚴格 >.8 才交給 consolidation；單項 merge 用 .5舊IG+.5新IG，繼承 FutureIG list，刪除舊 key。 | 不是每條 lesson 的嚴格因果實驗。原始核心沒有跨專案 provenance DAG；保存完整版本譜系是本提案加強項。合併語義品質未重現，僅驗證原始 deterministic 帳務。 |
| Sico：結構化 DeltaBatch 與 helpful 保護 | [官方 technical report](https://github.com/microsoft/Sico/blob/10b3805cc757ef19731e23f92840a13665e3ce9e/docs/technical_report.md) | [delta.py](https://github.com/microsoft/Sico/blob/10b3805cc757ef19731e23f92840a13665e3ce9e/core/app/experiences/playbook/delta.py)；[model.py mutation](https://github.com/microsoft/Sico/blob/10b3805cc757ef19731e23f92840a13665e3ce9e/core/app/experiences/playbook/model.py#L384-L419)；[prompts.py](https://github.com/microsoft/Sico/blob/10b3805cc757ef19731e23f92840a13665e3ce9e/core/app/experiences/prompts.py#L493-L534) | DeltaOperation 支援 ADD/UPDATE/TAG/REMOVE。TAG 只允許 helpful/harmful/neutral。helpful>3 保護在 prompt；測試 helpful20 的 bullet 仍會被 REMOVE hard-delete。同一 TAG batch 呼叫兩次會累加兩次。 | structured delta 不等於跨操作 transaction，也不自帶全域 idempotency。此結論限 model API，不能延伸為整個服務完全沒有重複輸入防護。KP 必須自行提供 event_id 去重、版本與服務端 promotion/retention gate。 |
| Sico：實際 retention 與 pruning | [官方專案](https://www.microsoft.com/en-us/research/project/sico/) | [model.py RetentionPolicy](https://github.com/microsoft/Sico/blob/10b3805cc757ef19731e23f92840a13665e3ce9e/core/app/experiences/playbook/model.py#L100-L132)；[prune](https://github.com/microsoft/Sico/blob/10b3805cc757ef19731e23f92840a13665e3ce9e/core/app/experiences/playbook/model.py#L241-L262)；[service.py](https://github.com/microsoft/Sico/blob/10b3805cc757ef19731e23f92840a13665e3ce9e/core/app/experiences/service.py#L57-L71) | service cap預設300；class default500；cold3days、half-life20days。只有 active 超cap才啟動。先移除 harmful>helpful 或零tag且冷的項目，再依 smoothed hit rate × bounded time decay 排序補足。折扣最低.5。prune hard-delete。6個上游測試與30seed/1,200 bullets replay通過。 | cap下的 harmful bullet 不會被此 prune 處理；不能當成一個即時 truth invalidation 機制。hard-delete 與維持 audit trace 是不同設計。30 seeds 是合成邊界／組合 replay，並非30個真實 agent benchmark。 |
| Sico：語義去重、KEEP 與 soft deletion | 同上 | [similarity.py](https://github.com/microsoft/Sico/blob/10b3805cc757ef19731e23f92840a13665e3ce9e/core/app/experiences/playbook/similarity.py#L119-L163)；[consolidator.py](https://github.com/microsoft/Sico/blob/10b3805cc757ef19731e23f92840a13665e3ce9e/core/app/experiences/playbook/consolidator.py#L21-L153) | 預設 similarity≥.84、within_section_only；KEEP pair 不再進相似度候選。merge 加總 feedback、source標invalid、更新內容後清embedding。consolidation DROP也soft-delete。 | 此路徑與 Delta REMOVE / prune 的 hard-delete 不同。embedding 相似只是候選生成，沒有證明兩條 lesson 可安全合併。合併 feedback 會產生 evidence lineage 去重需求，KP 不應直接相加重疊來源的成功次數。 |
| Harness²：經驗寫入／跨任務 library | [論文](https://arxiv.org/abs/2610.14224) | [core/library.py](https://github.com/google-research/harness2/blob/6868817518876de8fd170c6a8354daca273b6191/harness2/core/library.py#L43-L152)，`has_experience / Library.add / forget` | gate 要 cue/lesson/evidence 為非空字串；confidence不是必填或numeric gate。測試 confidence0、未驗證 evidence 字串仍通過shape gate。Library按domain分目錄，保留 adopted harness tree；forget會刪entry目錄。 | 結構完整不等於 evidence valid。此library的domain隔離不是跨agent/project語義標準。完整harness restore不能當作lesson transfer的效果證明。AST gate已測，完整文件操作僅閱讀。 |

## 對標準協議的直接影響

1. **分離真假、效用、適用性與儲存狀態。** Contradicted / not needed / not retrieved / archived 不能共用一個分數或狀態。
2. **所有 evidence 需有來源與去重鍵。** 重試、同一 run 被多 agent 轉述、merge 的重疊來源，都不能變成新獨立成功。
3. **Policy profile 有版本，protocol 不硬編碼研究超參數。** 可提供 TokenEconomizer paper preset、Sico-style retention preset，但部署前校準。
4. **強制守門由程式執行。** useful-count 保護、scope compatibility、授權及版本條件不能只存在 curator prompt。
5. **Serving withdrawal 與 evidence retention 分離。** 原始程式存在 hard-delete、soft-delete、withhold、permanent retirement、manual forget/unforget 等不同語義；跨場景交換必須逐項說明。
6. **每次 lesson revision 重新綁定適用性、證據與 embedding。** 不能把舊內容評分與相似度快取無條件轉移到重寫後內容。
7. **為強 claim 做後續真實 task-stream 實驗。** 目前結果只證實本地機制行為；跨agent/project效益需等預算多seed、held-out任務、時間漂移與負遷移評估。

## 重跑

在此目錄執行：

```bash
python run_original_code_checks.py
```

依賴只有 Python 3.11+ 與 NumPy。script不讀取任何 LLM credentials、不發出網路請求，只重寫本目錄的 `verification_results.json`。保留 seed 0–29 的逐次結果。

## 已查但未重現

Sico Dec7 commit新增 [Beyond Self-Improving Agents: Toward Co-Evolving Human–AI Systems](https://github.com/microsoft/Sico/blob/10b3805cc757ef19731e23f92840a13665e3ce9e/docs/papers/position-paper.pdf)。此處只核對 repository中的檔案與標題，未完整閱讀PDF，也沒有把GUI benchmark數字當成lessons協議驗證。

本輪也核對過 NoteTaker、DejaVuBench、Demystifying the Autoresearch Harness 的一手論文。它們支持 delayed utility、長序列評估、task-local active-set管理等研究方向，但沒有在此目錄重現其原始程式與benchmark。SOMem指定條目的arXiv頁面本輪無法存取，保留待驗，不作強制實作依據。

