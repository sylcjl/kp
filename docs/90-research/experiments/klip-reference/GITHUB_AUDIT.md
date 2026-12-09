# 官方研究與 GitHub 核對總表

核對日期：2026-12-09。八個研究實作，加上 Salesforce 公開 SDK；每節分清程式閱讀、機制實測及未重現的效益。這是完整交付包中的核對報告，並非對所有上游部署的全面品質評價。



---

## 原始研究程式碼核對與本地驗證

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




---

## ACE：論文、程式與本地驗證對照

本目錄是原始程式行為查核，不是 ACE benchmark 重現，也不是對所有 ACE 衍生實作的判定。

## 固定來源與授權

- 論文：[Agentic Context Engineering, v3](https://arxiv.org/html/2510.04618v3)，2026-03-29 版本；arXiv 摘要頁註記 ICLR 2026。
- 官方 repo：[ace-agent/ace](https://github.com/ace-agent/ace)。論文頁直接連結此 repo。
- 固定 commit：`82709de050e1db6e6ef2f07bcb0393560b94992a`。
- 來源檔案、Git blob SHA、固定 URL：`sources.json`。
- 保留原始 `upstream/LICENSE.txt`，Apache-2.0。`upstream/` 內 8 個檔案都與 Git blob SHA 相符，沒有改寫。
- 本地新寫的測試不會執行 upstream 的安裝、初始化、網路或 API 流程；以 AST 選取原始定義，保留函式內容。

## 三種不同層級的證據

**論文主張。** 第 3 節以 Generator、Reflector、Curator 分工，採 itemized bullets 與 incremental delta 更新，避免每輪重寫整份 context；第 3.2 節將語意相似度用於去除冗餘。這支持採用小單位、版本化、有來源的 lesson。論文第 A.6 節另有 context 長度觸發 pruning 的結果；這些是作者報告，我們沒有重跑。

**固定 commit 的程式事實。** `playbook_utils.apply_curator_operations` 真正落地的操作是 ADD；UPDATE、MERGE、DELETE、CREATE_META 明列為 TODO。`Curator._extract_and_validate_operations` 允許多種 operation type，但僅對 ADD 檢查必要欄位是否存在，沒有完整欄位型別驗證。`BulletpointAnalyzer` 是另外一條相似度去重／LLM merge 路徑。它不能與前述 ADD 套用函式混稱為完整 CRUD 或權限生命週期。

**本地實測。** `verify_original_functions.py` 執行 10 個行為案例，固定輸入重複 5 次；共 50 次檢查結果一致，詳見 `results.json`。這些重複是可再現性檢查，並非 50 個獨立模型效益樣本。

## 主要可重現結果

| 行為 | 原始函式的觀察 | KLIP 應採取的要求 |
|---|---|---|
| DELETE delta | 原條目保留，操作沒有作用 | Adapter 必須宣告實際支援的操作；不可把接受 JSON 等同套用成功 |
| 重送 ADD / helpful tag | 分別新增另一 ID / 再次加分 | 以 producer event identity 與 body digest 去重；識別碼由 registry 管理 |
| Merge 回應格式錯誤或 client 丟例外 | 保留第一條，卻仍刪除組內其餘條目 | Merge 失敗 MUST 保留所有來源，不得標記 superseded |
| Merge 格式合法但 ID/count 錯誤 | 原函式接受 fixture 的新 ID 與 999 helpful | LLM 只能產生候選內容，不能改寫 authoritative identity 或 counters |
| Simple dedup | 不看效益 counters，保留第一條；排列改變結果 | 相似度僅產生 merge proposal；需比較適用條件、例外、來源與證據 |
| 相似群重疊 | 固定向量產生 `[0,2]`、`[1,2]`；忠實加總的 mock merge 使總 helpful 3→4 | Evidence 必須依唯一來源聯集計算，不能將重疊群的計數相加 |
| 缺少 dedup dependencies | 完整保留原 playbook | 對未執行的維護顯示狀態，不宣稱已去重 |
| ADD 型別檢查 | list section 與 object content 可通過 `_extract_and_validate_operations` | Registry 以正式 schema 與 semantic validators 驗證 |

分析器測試用固定的單位向量替代 embeddings，並以明示的 mock client 測試成功、格式錯誤及例外回應。它們證明控制流程的行為；沒有測量真實模型的錯誤率或自然語言相似度準確率。

## 對提案的採用範圍

採用 ACE 的增量、小單位、反思與整理分工。KnowledgePlatform 的權限、跨專案採用、相容性、撤銷、不可變版本及 retirement 是另外設計的 registry protocol，並非 ACE 已經實作的能力。合併產物應建立新 revision，保留來源聯集；只有當候選通過驗證並由本地 binding 採用後，才能替換供應內容。

## 重跑

```bash
python klip_v0_1/research_verification/ace/verify_original_functions.py
```

需要 Python 與 NumPy；本次環境為 Python 3.12.16、NumPy 2.3.5。腳本先驗證上游 blob SHA，再執行行為案例，輸出 `results.json` 與 `run.log`。沒有模型權重、付費 API 或實際 agent runtime 整合。



---

## ExpeL：跨任務經驗、規則修訂與汰除的原始程式查核

## 固定來源與授權

- 論文：[ExpeL: LLM Agents Are Experiential Learners, v3](https://arxiv.org/html/2308.10144v3)，2024-12-20 版本；arXiv 摘要頁註記 AAAI-24。
- 官方 repo：[LeapLabTHU/ExpeL](https://github.com/LeapLabTHU/ExpeL)。論文直接連結此 repo。
- 固定 commit：`e41ec9a24823e7b560c561ab191441b56d9bcefc`，committer timestamp 2024-12-20。
- 4 個來源檔案、Git blob SHA、固定 URL：`sources.json`。`upstream/` 檔案均未改寫，與原始 blob SHA 相符。
- 原始 Apache-2.0 授權存於 `upstream/LICENSE`。

## 論文與程式如何對應

論文第 4.2 節從同一任務的成功／失敗配對，以及多個任務的成功經驗，抽出可跨任務使用的自然語言 insights。論文以 ADD、EDIT、UPVOTE、DOWNVOTE 描述操作：新 insight 的 importance count 為 2；UPVOTE 或 EDIT 加分、DOWNVOTE 扣分，降到零時移除。第 4.4 節跨領域轉移會再使用目標任務示例調整 insights。這支持「共享內容可遷移，當地適用性仍要驗證」的 KLIP 設計。

固定 commit 的 `agent/expel.py` 使用 ADD、EDIT、AGREE、REMOVE 名稱。原始 `update_rules` 的確落實 ADD=2、AGREE +1、EDIT +1、REMOVE −1，`list_full=True` 時 REMOVE −3；最後移除 count≤0 並依 count 排序。`create_rules` 以 `max_num_rules + 5 <= 目前數量` 設定 `list_full`。

這是抽取迴圈的 importance／支持度，不是每條 insight 在真實任務上的因果效益，也不是 ACL、保留政策或跨專案採用協議。論文的原始模型效益實驗未於本次重跑。

## 原始函式的實際驗證

以 AST 擷取原封不動的 `parse_rules`、`retrieve_rule_index`、`is_existing_rule`、`update_rules`，使用固定規則與操作輸入；9 案例各重複 5 次，共 45 次行為檢查結果一致。沒有呼叫模型、環境或網路。重複次數用於再現性檢查，不代表獨立效益試驗。

| 實測觀察 | 對 KLIP 的具體含意 |
|---|---|
| count 2 經普通 REMOVE 降至 1，再次 REMOVE 才移除；list_full 時一次即移除 | 將容量處理與證據退役分開；不要把省 token 的決策說成知識已被推翻 |
| 新文字包含舊規則時，ADD 被忽略，即使另加了條件 | 用 applicability / exception / evidence 的結構化比較，避免文字包含關係吃掉新條件 |
| 空規則集的一批相同 ADD 會留下兩條 | 同批與跨次提交都要檢查重複 identity / proposal |
| 同一 AGREE 重送兩次會計兩次 | 觀察事件必須去重，不能把重試當新證據 |
| EDIT 0 被當 Python index −1，修改最後一條 | 外部操作需要型別、範圍與精確 revision identity 驗證 |
| 長／短規則逐次 ADD 的順序不同，最後條數不同 | 匯入順序與 batching 是實驗條件，應記錄並測試敏感性 |
| 單行不完整句子不被解析；多行時，不完整 ADD 可吸收下一行 AGREE 標籤 | Consumer 不應直接執行自由文字 operation parser 的輸出；使用正式 schema 與 deterministic apply |

結果逐案存於 `results.json`；新寫的 harness 是 `verify_original_functions.py`。這些是特定 commit 的可重現行為，不推論所有 ExpeL 實作都相同。

## 對提案的採用範圍

採用成功／失敗對照、跨任務共通 insight 與可修訂支持度。importance count 可作候選整理的其中一個 signal；決定 production adoption 或 retirement 應依目標場景的 Assessment、當前依賴與明確政策。REMOVE proposal 應產生可稽核的退役候選，不直接物理刪除不可變內容與來源證據。

## 重跑

```bash
python klip_v0_1/research_verification/expel/verify_original_functions.py
```

只需要 Python 標準函式庫；本次環境為 Python 3.12.16。腳本先驗證 blob SHA，再執行案例並寫入 `results.json`。沒有重現完整 agent、模型或 benchmark 效果。



---

## NoteTaker 與 ReasoningBank：固定版本原函式檢查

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



---

## Salesforce Agent Context SDK：消費端契約核對

核對日期：2026-12-09。限定範圍：官方SDK的請求、回應與framework adapter；沒有研究或重現Salesforce私有server。

## 官方對應與版本

Salesforce的 [Agent Memory in Data 360官方開發文件](https://developer.salesforce.com/docs/data/agentic-memory-context/guide/agentic-memory-context-home.html) 直接把「GitHub: Agent Context SDK」連到 [salesforce-misc/agent-context-sdk](https://github.com/salesforce-misc/agent-context-sdk)。

固定HEAD：`63973edc49f9f5374ba6976decd0e00fe789e4be`，commit時間 `2026-12-09T05:35:06Z`。官方文件目前使用 Agent Memory，註明原名Agent Context Engine。

這個repository可公開閱讀，但 [LICENSE.txt](https://github.com/salesforce-misc/agent-context-sdk/blob/63973edc49f9f5374ba6976decd0e00fe789e4be/LICENSE.txt) 是Salesforce Public Code License／專有條款，不是MIT或Apache；此審查不將它分類為OSI開源。這份交付只有來源manifest與分析，不複製上游程式碼。

## 已核對的實際SDK契約

| 機制 | 固定程式來源 | 已讀到的實作 |
|---|---|---|
| Default GetContext | [retrieval.py](https://github.com/salesforce-misc/agent-context-sdk/blob/63973edc49f9f5374ba6976decd0e00fe789e4be/src/agentic_context/retrieval.py#L396-L419)、[共用body](https://github.com/salesforce-misc/agent-context-sdk/blob/63973edc49f9f5374ba6976decd0e00fe789e4be/src/agentic_context/retrieval.py#L1427-L1445) | POST `/api/v1/agentic/context`；body只有conversation_id、owner_id、agent_id、owner_type。dataspace另走`ctx-dataspace-ds_name` header。同步／非同步client共用body建構。 |
| LangGraph request binding | [retrieval_node.py](https://github.com/salesforce-misc/agent-context-sdk/blob/63973edc49f9f5374ba6976decd0e00fe789e4be/adapters/langgraph/src/agentic_context_langgraph/retrieval_node.py#L221-L259) | 從state/config取owner與session，缺任一就不發retrieval；回應再轉graph state delta。Exception記錄後回空delta，避免中斷agent turn。 |
| LangGraph response normalization | [retrieval_normalize.py](https://github.com/salesforce-misc/agent-context-sdk/blob/63973edc49f9f5374ba6976decd0e00fe789e4be/adapters/langgraph/src/agentic_context_langgraph/retrieval_normalize.py#L139-L243) | 依序呈現summary、conversation_summary、userContext facts。fact type與numeric confidence是annotation。可選text/type去重與urgent排序，預設保持server順序。 |
| 不重複累積context | [context_to_system_message](https://github.com/salesforce-misc/agent-context-sdk/blob/63973edc49f9f5374ba6976decd0e00fe789e4be/adapters/langgraph/src/agentic_context_langgraph/retrieval_normalize.py#L210-L243) | 預設SystemMessage使用穩定ID `agentic-memory-context`，由LangGraph add_messages替換舊版本。空payload沒有message。 |
| OpenAI框架instruction assembly | [adapter.py instructions_provider](https://github.com/salesforce-misc/agent-context-sdk/blob/63973edc49f9f5374ba6976decd0e00fe789e4be/adapters/openai/src/agentic_context_openai/adapter.py#L883-L944) | 依序組合base instructions、server instruction、context-pack catalog。session開啟時取catalog；catalog失敗走pinned fallback且該次session不持續重試catalog。released auth回base。 |
| OpenAI mid-turn recall | [recall tool](https://github.com/salesforce-misc/agent-context-sdk/blob/63973edc49f9f5374ba6976decd0e00fe789e4be/adapters/openai/src/agentic_context_openai/adapter.py#L950-L974)、[response](https://github.com/salesforce-misc/agent-context-sdk/blob/63973edc49f9f5374ba6976decd0e00fe789e4be/adapters/openai/src/agentic_context_openai/adapter.py#L1020-L1051) | owner/session在adapter綁定，model不傳customer id。topic只供audit log，不轉成server query。首個recall可消費auto-seed cache，後續live read；回傳JSON，尚無session時回not_ready。 |
| Best-effort first-turn seed | [adapter.py](https://github.com/salesforce-misc/agent-context-sdk/blob/63973edc49f9f5374ba6976decd0e00fe789e4be/adapters/openai/src/agentic_context_openai/adapter.py#L1522-L1553) | seed cache鍵為session+connection；讀取錯誤不終止turn，留下後續重試機會。與catalog一次性fetch是不同生命週期。 |
| Context packs | [retrieval.py contract notes](https://github.com/salesforce-misc/agent-context-sdk/blob/63973edc49f9f5374ba6976decd0e00fe789e4be/src/agentic_context/retrieval.py#L35-L50) | named pack另有context_pack/params形狀及server catalog。標示preview，某些環境可能404/405。不能把它與default四identifier read混為已普遍部署的generic query+token budget API。 |

## 上游測試證據：已閱讀，未在本次執行

[LangGraph request/error tests](https://github.com/salesforce-misc/agent-context-sdk/blob/63973edc49f9f5374ba6976decd0e00fe789e4be/adapters/langgraph/tests/test_retrieval_node.py#L74-L134) 用respx/httpx mock核對四個body欄位、auth/dataspace headers、空payload、缺owner/thread以及500時空delta。

[LangGraph normalization tests](https://github.com/salesforce-misc/agent-context-sdk/blob/63973edc49f9f5374ba6976decd0e00fe789e4be/adapters/langgraph/tests/test_retrieval_normalize.py#L115-L154) 核對空payload、SystemMessage內容與穩定ID。

[OpenAI instructions-provider tests](https://github.com/salesforce-misc/agent-context-sdk/blob/63973edc49f9f5374ba6976decd0e00fe789e4be/adapters/openai/tests/test_instructions_provider.py#L274-L309) 使用AsyncMock核對base→server instruction→catalog的順序、每session只取一次，以及避免重複instruction。

**這些測試是上游提供的mock contract tests；本次只閱讀，沒有將它們計入先前53項已執行檢查。** 沒有credentials、server/model呼叫，也沒有Salesforce performance重現。

## 對KnowledgePlatform標準協議的可採用部分

1. Request必須綁定tenant/data space、subject/owner、agent、session/task；授權與owner解析在trusted host完成，不任由模型修改。
2. Response與consumer binding是獨立契約。協議物件要能轉成framework message、tool result或state delta，並提供穩定context slot ID，避免每回合重複堆疊。
3. Context assembly應記錄傳給模型的完整版本、來源與選取原因。Salesforce已讀SDK顯示注入路徑；不能據此聲稱私有server的治理、排序、權限實作已由我們驗證。
4. 將empty、not_ready、unauthorized、transient_error等狀態分開；adapter可依policy降級，但監控不可把錯誤當成真正沒有lesson。
5. Cache要綁定tenant/owner/connection與context版本，並有失效條件。首輪seed與catalog不是同一cache。
6. 我們若增加task query、capability constraints、token budget、lesson revision IDs與usage receipt，應標為KP提案設計，不說這些就是Salesforce default GetContext wire contract。

## 哪些仍只是產品文件主張

官方文件描述的server端記憶抽取、組合、資料治理與object/field/record權限，需要Salesforce服務或server實作才能驗證。公開SDK只可核對用戶端如何帶識別、取得payload與注入framework；它不是整個context assembly engine。此audit不以產品說明當成實測結果，也不推估延遲、正確率或跨agent成功率。

機器可讀的固定版本與各檔Git blob SHA列於 `source_manifest.json`。

## Producer 場景補充查核（2026-12-09）

Agent Lake：官方架構與 LangSmith／SmithTune 固定原碼已核對，未執行服務或模型。詳見 [Agent Lake audit](research_verification/producers/agentlake/README.md)。

WikiSkill：論文與 GoogleCloudPlatform 下游 helper 分別核對；原始 helper 的 8 個案例重複 3 次，24 次一致重現。這不是已確認的論文作者完整實驗 repository，也不是論文 benchmark 重現。詳見 [WikiSkill audit](research_verification/producers/wikiskill/AUDIT.md) 與 [結果](research_verification/producers/wikiskill/results.json)。

三者接入的統一與分工見 [Producer Contract](PRODUCER_CONTRACT.md)。
