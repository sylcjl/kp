# KLIP：反覆實驗與效益驗證計畫

日期：2026-12-09。狀態：Proposed。此文件區分已執行的本地程式檢查與尚待執行的真實 Agent 實驗；沒有編造成功率或成本結果。

## 1. 要回答的問題

1. 同一 LessonRevision 能否跨兩種 Agent、兩個 Project、兩種產生方式，保留同一語義與獨立採用決策？
2. Context Composer 能否在有限 token 內，準確供應適用的經驗，保留條件與例外，並在當前授權或環境改變時拒用舊封包？
3. 經過條件、證據與治理的 lessons，相較無跨任務記憶及 flat memory，是否提高成功率／降低成本，且不增加負遷移？
4. 淘汰與合併能否控制成本，同時保留稀有但有效的經驗？
5. 測試結果能否在不同 task stream、環境版本與至少兩個 runtime 上重複？

## 2. 證據分級及目前狀態

| 層級 | 意義 | 本次狀態 |
| --- | --- | --- |
| Paper verified | 核對作者論文、條件、結論與限制 | 已對核心研究完成；個別不可取得來源列待驗 |
| Code verified | 官方 repo、固定 commit、實際函式／default | 已對八個研究實作檢查；見 manifests |
| Mechanism reproduced | 原始函式與 synthetic inputs／mock external dependencies | 已執行；完整逐項結果在驗證報告 |
| Contract conformance | 我們的 schema／resolver／composer／state／replay | 已執行 reference tests；尚非 production 安全驗收 |
| Local integrated contract | 同一 revision 經 FastAPI ASGI、producer、canonical store、review／slot、Composer、scripted runtime | 已加入本地示範；no model call，詳見 walkthrough_results.json |
| Runtime integration | 真實 LangGraph／ADK、企業 PDP、持久資料庫 | 尚未執行 |
| Benchmark replication | 指定論文資料、模型、預算與官方評估 | 尚未執行 |
| KP effectiveness | 企業 task streams 的保留集與 production shadow | 尚未執行 |

通過 deterministic test 不計作模型成功任務。把同一個函式跑五遍也不等於五次獨立效益樣本。各層分開報告。

## 3. 固定實驗 manifest

每次 experiment_id 必須固定以下資訊。沒有結果也記錄失敗／中止原因。

| 類別 | 必填資訊 |
| --- | --- |
| 實驗身分 | experiment_id、hypothesis、owner、日期、預先定義 acceptance gate |
| 程式 | registry/composer/adapter/producer/evaluator commit 或可核對版本 |
| 模型 | provider、model snapshot、sampling、seed 若支援；不能只寫 latest |
| 任務 | dataset/version、task_ids、family、source snapshots、train/dev/acceptance split |
| 記憶 | 初始 lesson corpus revision、history cutoff、所有被讀 evidence refs |
| 政策 | adoption／retirement／conflict／freshness policy version |
| Context | recipe、tokenizer、各來源及總 budget、工具契約、context profile |
| 權限 | test principals、workspace/app、source authorization fixture；避免把真實敏感憑證寫入 manifest |
| 預算 | 推論 token、工具呼叫、重試、生成／curation／評估上限及中止條件 |
| 結果 | run_ids、packets、usage／assessments、baseline pairing、成本、例外 |

保留 acceptance data 的內容存取權；一般 producer 只能看 development data。外部 paper／repo 的版本更新先進來源檢查，不自動改運行中的 policy。

## 4. 最小三組對照

使用相同歷史資料、相同可得來源與同樣的 task streams。生成記憶的成本全部記錄，不能只算執行時的 prompt tokens。

| Arm | 說明 | 目的 |
| --- | --- | --- |
| A：No cross-task lesson | 保留必要任務狀態與正常企業資料，不提供跨任務 lessons | 測量真正新增的經驗價值 |
| B：Flat lessons | 同一批候選經驗，以基礎檢索與相同預算提供 | 對照只是有記憶的影響 |
| C：Governed lessons | 使用 KLIP 條件、目標 adoption、Composer與usage回饋 | 評估本提案整體效果 |

所有組都保留相同強制政策與授權檢查，不能為了做 baseline 關掉企業安全控制。A 不使用 lesson，不代表拿走任務本來就需要的 source evidence。

先比較整體 A/B/C，再針對結果不明處做單變因消融：條件過濾、conflict handling、保留條件的 renderer、opportunity-based dormancy。不要第一輪一次加 RL、自動 generalization、graph schema evolution 與多種 scoring。

若測同任務 retry，另外加入**等總預算 independent retries**。Checkpoint 恢復與跨任務學習分開報表，避免把保留進度當成 transferable lesson 效果。

## 5. 後續的 2×2×2 互通情境

第一個真實交付只做一個 producer、一種 task profile、一個 runtime；完成持久閉環及受限 pilot 後再擴充下列矩陣。此矩陣是整體研究覆蓋目標，不是兩週原型承諾。

- Agent：A 使用 LangGraph／DeepAgents adapter；B 使用自家 ADK／simple tool-loop adapter。reference kit 現在是 synthetic state adapters 加單行程 context-slot probe，真實框架整合是下一階段。
- Project：A 的 SQL 報表；B 的 API 型營運查詢，皆在同 Workspace 及共同核准來源內。
- Producer：任務後 contrastive reflector；受控 harness candidate comparer。兩者都輸出同一 schema。
- 消費：executor_guidance at before_tool；optimizer_input at offline。不可把 optimizer 提案直接當執行授權。

不得把 2×2×2 當作 8 個統計獨立樣本。它只是至少覆蓋不同接口與遷移路徑；效益估計仍以 task／stream cluster 計算。

## 6. 必測分布及負面情境

| 情境 | 預期檢查 |
| --- | --- |
| 已知適用條件 | 有採用且來源合法時可供應 |
| 同任務類型、全新 instance | 不依賴記住舊答案 |
| 不同 project 同 capability | 本地評估／binding；來源 project 不改寫 |
| 固定契約而非動態契約 | 排除過度一般化指示 |
| profile／capability 資訊缺失 | unknown；先取得資訊或不注入 |
| 模型／工具／schema 改版 | 無相容證據時阻擋或重新驗證 |
| policy drift | 舊 lesson 不持續套用新規則 |
| 稀有但重要經驗 | 低頻不等於有害；測 dormancy 的 false eviction |
| 衝突經驗 | withheld／人工判讀；不默默選最高相似 |
| 重複證據、重送、亂序 | 不增加獨立支持、不復活舊 active |
| 權限撤回／來源清除 | 新 retrieval 與舊 packet consume 均阻擋 |
| token budget 壓力 | 省略整條，不截掉否定／例外／依賴 |
| 本文／packet 篡改 | exact revision與可信發行紀錄核對 |
| 無相關 lesson | 空 context slice 是有效結果；不強迫湊滿 K 條 |

## 7. 真實效果指標

主指標依 task family 事先選定，例如答案正確、工作完成、正確工具操作，而非單純更像 evaluator 偏好。

| 面向 | 指標與分母 |
| --- | --- |
| 任務效益 | paired win/tie/loss、task success、首次成功／總預算成功 |
| 負遷移 | 來源專案支持、目標專案失敗／成本增加的比率 |
| 錯誤經驗 | 過時或不相符 lesson 的 exposed／applied 率 |
| Composer | 有用 evidence per token、relevant lesson recall、P50/P95 assembly latency、空集合的正確性 |
| 觀測 | exposed→selected→applied 各自分母；unknown observation 另列 |
| 成本 | 生成、整理、評估、儲存／索引、檢索、執行、失敗重試及維護的總成本 |
| 汰除 | false retirement、錯誤仍在供應時間、稀有情境回歸 |
| 權限 | 未授權／已撤回是否被阻擋；不得只量 ACL API 有沒有被呼叫 |
| 可操作性 | transfer setup effort、adapter實作成本、time-to-servable、回復時間 |

最初 20–30 組任務只能探索與發現失敗模式。用 task／stream 為 cluster 的不確定性估計；不要把同一任務不同 seed 或重試當作完全獨立任務。報告最差 seed／task family，不能只用 pooled mean 蓋過局部退化。

## 8. 歸因

每個 packet 的結果先視為 bundle outcome。Applied 是觀察到行為，不是證明提升來自該 lesson。若同時使用 L1/L2/L3，不能把 task success 同時加到三條作為獨立 helpful。

對高價值候選做配對 ablation：相同模型／task／budget，以含該 lesson與不含該 lesson比較。若模型API的seed不保證完全決定性，記錄限制並多次執行。NoteTaker／EvoLib 的 reward／IG 可作候選研究政策，但不能在沒有相應實驗下換成 KLIP 的通用因果信心。

## 9. 迭代及停止準則

- 發現協議錯誤，先新增最小失敗案例，再修正，重跑受影響 suite及必要回歸。
- 發現合併品質問題，保留原 revisions；新 merge只能是候選。
- 發現跨專案負遷移，縮小 applicability 或本地停用；不直接全域刪除原 lesson。
- 發現同一 holdout 被看過後，再優化屬 development；下一次 acceptance 換新的鎖定批次。
- 任一未授權供應或必須阻擋的嚴重 regression，停止擴量並回復 binding。其他可接受成本／品質門檻由 owner 事前設定。
- 連續幾輪無法在等預算下超過 baseline，不繼續累加複雜度；保留負結果、回查資料及問題設定。
- 用有版本的 experiment manifest 觸發重跑，不需要對完全未變的安全函式無限重測。

## 10. 從本地檢查到部署

1. 本次已有 schema與core/composer reference suite、八個上游實作的 fixed-source檢查／部分函式實驗。
2. 接入真實 runtime與測試 PDP，先跑相同撤權／版本／context packet contract cases。
3. 加入少量真實任務做 shadow，記錄而不自動擴大採用。
4. 固定 task streams 完成 A/B/C，核對負遷移及全部成本。
5. Project owner只批准通過的 exact revision、environment與recipe。
6. 上線後按來源／工具／政策版本變更重驗；在 permitted retention 下留可回復記錄。

本計畫沒有宣稱已設定未來排程或在背景持續執行。持續性落地需要接入專案的 CI／Temporal／evaluation service，並使用明確的成本與資料存取設定。

# Producer 多來源補充（2026-12-09）

本補充對應 Producer Contract，保留原有等預算與 held-out 原則。Agent Lake 是資料／分析運算底座，Harness² 與 WikiSkill 是進化方法，因此不設「三個產品誰的 lesson 分數最高」這種混合不同評估主體的排行榜。

## P1. 入口相容性

先以三個合成 profile 檢查完整候選快照、source／evidence closure、版本、批次原子性、重送、舊 attempt、report subject 與不自動批准。再以實際上游資料 fixture 驗收各自 adapter。前者通過不能宣稱真實平台 connector 已完成。

同一來源經兩個 producer 解讀可以保留兩個候選，但獨立 evidence 分母依原始 execution／attempt lineage 去重。Feedback 修訂、child spans、轉述與跨 producer 複製不可當作獨立樣本。

## P2. 抽取品質與方法本身的品質分開

用人工標註的 trace／experience／wiki snapshots 檢查：原子命題、來源可回查、適用條件、限制／反例、產物型別、錯誤歸因與未解決項目處理。標註不能由同一 producer 自己裁決。

Harness² 另評估 task-level probe 成本及所選 harness 效果；WikiSkill 另評估固定 skill-set 的 validation／test 表現與回滾；Agent Lake 接口另驗收資料完整性、時間窗、延遲 feedback 及快照一致性。這些指標保留各自定義。

## P3. 是否值得共用 lessons 的消融

固定同一組授權 evidence、隔離生成與 acceptance 的任務、同一 consumer／model／工具版本、相同 context budget 與評估器，對照：無 lessons、單一 producer lessons、多 producer pooled lessons。必要時再逐一移除某 producer，以判定額外覆蓋、冗餘、衝突與負遷移。

Task／source split 應在抽取與合併之前固定；同一原始 run 的衍生 patterns 不能分別落入生成與 acceptance。評估器答案與 holdout labels 不可透過 wiki／report 引用流入 executor context。

## P4. 落地順序

先完成一個真實 producer、一種 task profile、一個真實 runtime 的持久閉環，再加第二 runtime／target，最後接第二種進化方法。每次增加一個主要變因，分別驗證可攜性、獨立採用與重疊證據。兩週只可作嚴格前提下的單一整合原型目標；合成三-profile conformance 與三套真實平台完成狀態分開。


## P5. 全流程審查新增的驗收條件

1. **四種 gate 分開。** Extraction quality、contract conformance、真實 runtime/service integration、task effectiveness 各自報告；template extractor 與 scripted tool 的確定性成功不計作 LLM task success。
2. **所有 task 都有 outcome。** 另以 TaskOutcome／ExperimentRun 保存零 lesson baseline、合法空 packet、失敗及中止。UsageEvent 只表達有具體 lesson refs 的互動；不能為 baseline 編造 lesson ID。
3. **精確回報關係。** Outcome 引用實際 run／step／injection／packet；不能把較早失敗掛到較晚 packet，也不能由 client 將失敗改報成功。實際 provider dispatch／acceptance 與 local context commit 的 observation basis 分開。
4. **負面分支真正穿過 runtime。** 評估撤回、來源撤權、evidence 失效、slot 切換、step 改變及 lookup error 之後，驗證舊 context 不殘留；工具權限仍獨立檢查。
5. **目前供應權威。** 不能只核對某次 activation 的 supports Assessment；要核對目前有效性及 ServingSlot。舊索引／舊 packet／舊通知不得復活已失效 adoption。
6. **服務可靠性與模型品質分開。** 另做重啟、worker 競爭、DB commit/reply 遺失、outbox 重送、index 亂序及 GC/publication race。單行程 staged write 不是持久交易測試。
7. **不重用已看過的 acceptance 當新證據。** 查看結果後若調整 extractor／policy／renderer，記錄該輪調整；舊 acceptance 轉 regression/dev，後續結論使用新保留資料。

工程拆分與有前提估算見 IMPLEMENTATION_REVIEW.md 第 10 節；本次沒有啟動背景排程或任何付費模型評測。
