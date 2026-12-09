# KLIP 0.1 全流程實作審查：從 Lesson Producer 到 Agent Consume

日期：2026-12-09（Asia/Taipei）  
狀態：**Proposed／本地 reference 審查與整合示範**。本文件為主要提案的工程補充，不改變 KP 已接受的產品範圍、授權模型或儲存決策。

## 1. 審查結論

**架構可以實作；原本的模組測試不足以證明整條鏈已完成。** 四種核心紀錄、目標端獨立採用、方法專屬 producer adapters，以及共用 Registry／Composer 的分工應保留。需要補強的是各模組之間的權威狀態與實際交接：來源快照、canonical revision、當前評估有效性、目前採用版本、runtime 實際輸入，以及可信使用回報。

本輪採取兩種工作：修復可重現的確定性漏洞；加入同一筆 lesson 從原始 trace 到 runtime context 的整合示範。測試結果及可重跑入口以 [驗證報告](VALIDATION_REPORT.md)、`walkthrough_results.json` 與 `tests/test_vertical_slice.py` 為準。示範使用真實 FastAPI ASGI request handling，但儲存、授權與 Agent 執行均在單行程內；沒有模型呼叫、真實 LangGraph／ADK、企業 PDP 或持久資料庫。

可據此進入**一個 producer、一種 task profile、一個真實 runtime 的受限整合**。尚不能承諾三套上游 connectors、任意跨域泛化、production durability 或業務任務改善。

本輪最後完整執行 **95／95 PASS**：35 core、21 composer、29 producer、10 ASGI integration；另以 `run_walkthrough.py` 連續執行11個HTTP階段，保存 `walkthrough_trace.json`。後者固定 `urn:demo:source-run:1` 產生的 `urn:demo:revision:1`，供獨立的 `urn:demo:run:1` 消費，支持撤回後舊packet被拒且slot為空。這11個階段不是11個效益樣本。

## 2. 審查中發現並處理的缺口

| 問題 | 實際影響 | 本輪處理 | 正式部署仍需完成 |
| --- | --- | --- | --- |
| 入庫有 evidence 版本，核心 `evidence_refs` 卻只有 URI | 同 URI 在下一次 run 換版本後，舊 lesson 的觀察基礎可能被換掉 | URI 定義為 immutable snapshot ID；Inbox 原子保存 URI→version pin，混用版本拒收 | 持久 Evidence Catalog、原文取得／digest 核對、來源修訂及撤回事件 |
| `resolve` 原先漏查 evidence 引用授權 | 來源仍可讀時，證據引用已撤權也可能繼續出現在 context | 把 evidence_refs 納入目前派生使用及 metadata 授權檢查 | PDP 明確區分派生使用權、metadata 可見權、原文讀權 |
| wrapper 的 artifact／report 在入核心後可能遺失 | optimizer 只拿到文字，無法知道評估的是哪個 harness／skill 組合 | 必要的 `artifact-provenance` extension 保留固定產物、報告及 subject，支援可信解析 handler | 各原生 connector 的 artifact/report catalog 與權限串接 |
| Python 結構比較把 `true` 與 `1` 視為相等 | 同 ID 內容替換可能改變 applicability，卻被當作同一 revision／packet | 嚴格 JSON 比對，區分布林與數值；拒絕非有限數值 | 其他語言用同一套 conformance cases，不能直接用語言預設 equality |
| 非核准者仍可能操作停用狀態 | 可讀某 App 的呼叫者可能改變他人採用狀態 | 新增 server-owned `can_manage_state`，狀態變更明確授權 | 接到實際身分、委派及 App owner 權限 |
| Assessment 只在第一次 activation 時核對 | 評估撤回後，舊 active binding 仍可能被供應 | 整合示範加入目前有效性權威，resolve／consume 查有效採用 | 持久 validity log、可信反證／政策變更規則、影響範圍 |
| 新舊 binding 沒有單一「目前採用」指標 | 同一 lesson 的互斥版本可能並存；舊 packet 難以失效 | 整合示範加入 lineage 範圍的 ServingSlot 與 generation／CAS | 資料庫交易、競爭發布測試、重新核對後的 rollback |
| `compose`／`consume` 回文字就可能被當作已使用 | 無法證明文字進到實際 runtime input，也可能殘留上一個 step | 明確 context slot、先清除再驗證、實際提交後才產生 exposure receipt | 真實框架的 request interception、thread 重建及模型 dispatch 邊界 |
| 零 lesson 的 baseline 無法放入 UsageEvent | A/B/C 比較會漏掉沒有 lesson 的失敗或成本 | TaskOutcome／ExperimentRun 另外保存零 lesson 結果 | 統一 task verifier、成本與實驗資料管線 |

這些修正是接口與信任邊界的改善，不是對 lesson 文字品質或模型學習能力的證明。原有的本文替換、packet TTL、producer 間接 evidence 及重送 scope 反例仍保留在回歸測試中。

## 3. 四種交換紀錄，不等於只有四張資料表

核心交換協議仍為 `LessonRevision`、`Assessment`、`AdoptionBinding`、`UsageEvent`。`ProducerSubmission` 是 ingress envelope，`LessonContextPacket` 是短期供應封包。工程上還需要以下營運資料：

| 營運資料 | 主要責任 | 是否變成新的通用 lesson record |
| --- | --- | --- |
| ProducerRun／Inbox receipt | 固定來源 batch、extractor 版本、attempt、重送結果 | 否；工作及接入狀態 |
| Evidence Catalog | immutable snapshot、原始 entity/version、digest、授權及有效性 | 否；引用解析與來源權威 |
| AssessmentValidity | 當前可接受性、撤回／更正原因、generation | 否；不可變評估外的治理狀態 |
| ServingSlot | 某 target／environment／lesson lineage 目前選中的 binding | 否；採用發布指標 |
| Packet issuance／runtime receipt | 封包原始快照、實際 context bytes、run／invocation、觀測基礎 | 否；短期交付及稽核資料 |
| TaskOutcome／ExperimentRun | 包括零 lesson 在內的任務結果、成本、arm、verifier | 否；評估證據，必要時被 Assessment 引用 |
| Outbox／invalidation jobs | 可靠事件發布、投影更新、撤回與清除進度 | 否；執行基礎設施 |

Assessment 核心 schema 目前沒有通用的「更正關係」欄位，不能寫成已實作。正式部署先透過 Registry 的 validity log 關聯舊評估、新評估及更正原因；原 Assessment 保持不可變。

## 4. 從 produce 到 consume：每一站的交接

```mermaid
flowchart TD
    S["來源快照與讀取紀錄"] --> P["Producer 提出候選"]
    P --> I["Ingress 核對與保存"]
    I --> R["不可變 Revision Registry"]
    R --> E["目標評估與採用"]
    E --> A["當前有效性與 ServingSlot"]
    A --> D["候選查找與 Composer"]
    D --> C["Runtime 重驗與替換 context"]
    C --> T["獨立工具授權與執行"]
    C --> U["Usage 與 TaskOutcome"]
    T --> U
    U --> E
    V["來源修訂、撤權、可信反證"] --> A
    V --> C
```

圖中的循環不是每次模型呼叫都重跑 producer 與 evaluator。抽取、整理、評估及大部分索引工作在背景執行；消費的關鍵路徑是查候選、讀當前權威、組裝、dispatch 前重驗。

| 階段 | 輸入 → 輸出 | 誰負責 | 失敗及重試規則 |
| --- | --- | --- | --- |
| 1. Capture | 授權 run／feedback／artifact → 固定快照與來源 read-set | Runtime／source adapter | 未完成 run 與完整 run 分開；來源修訂產生新快照；同事件不重複計支持 |
| 2. Produce | 固定快照＋版本化 extractor → 0..N lessons、artifact/report refs、未解決原因 | Producer | 零輸出合法；timeout／解析失敗不等於沒有教訓；不得自行產生正式採用 |
| 3. Admit | Submission＋server manifest → candidate receipt＋canonical revision | Registry | 身分、scope、schema、來源閉包、exact IDs 全通過才提交；同 key/body 回原 receipt |
| 4. Curate | 有權候選及父版 → 新 revision proposal 或無變更 | Curator | 去重／合併是提案；失敗保留原版本，不先刪來源；共用 trace 不增加獨立樣本 |
| 5. Assess | exact revision＋target/env＋固定 gate → Assessment＋report snapshot | Evaluator／reviewer | 正式寫權與 gate 不由待測 producer 控制；上游 ACCEPTED 僅作證據；timeout 記 inconclusive |
| 6. Adopt | 目前有效評估＋新 binding → 更新 ServingSlot | App owner／Registry | 同 lineage／target／env 的 slot 以 CAS 切換；衝突須回讀重決策 |
| 7. Discover | 可信 target/context＋目前 slots → 有界候選 IDs | Retrieval adapter | 初版 metadata／keyword 足夠；索引不決定權限；錯誤與合法空集合分開觀測 |
| 8. Compose | 候選＋當前權威＋budget/recipe → LessonContextPacket | Composer | 適用不明、權威不可查、失效／衝突皆不供應；超出 budget 省略整條 |
| 9. Consume | 發行快照＋當前 runtime context → 已替換的 input slot／receipt | Runtime adapter | 先移除舊 lessons；dispatch 前重驗；失敗不能沿用舊文字 |
| 10. Execute | 實際 input＋當前工具能力 → tool calls／執行結果 | Runtime＋tool PEP | lesson 不授予 action 權限；工具執行前另檢查當前授權 |
| 11. Observe | invocation receipt＋行為＋verifier → UsageEvent／TaskOutcome | Observer／verifier | 回報重試不重跑原工具；未知採用保持 unknown；結果先屬於 task／bundle |
| 12. Revalidate | 新證據、反證、成本、來源／環境改動 → 阻擋、重評、替換或退役 | Registry＋App/source owner | 先權威阻擋，再更新索引／cache；低使用不當成反證；舊事件不能復活已撤回採用 |

## 5. Produce 必須落實的工程細節

### 5.1 固定觀察與固定產生方式

第一個 profile 建議 `trace_reflection`：已完成任務的失敗步驟、修正行為、後續 verifier 結果，以及當時可見工具／資料契約。輸出是一項有條件的建議，不是把整段 trace 摘要直接當成 lesson。

每次 extraction 固定 run IDs、資料 cutoff、來源快照、extractor code/prompt/model 版本、預算與 attempt。新 feedback 可啟動新的 extraction；上游 mutable feedback ID 不直接作 immutable evidence ID。即使 producer 有權讀大量 traces，每條輸出仍只可在可核對的來源限制下分享。

目前 Inbox 對 batch 使用來源閉包的聯集，安全但可能過度限制所有輸出。首個 pilot 先按授權範圍及少量相同問題分批。若要按 output 精確縮小閉包，需可信的讀取紀錄與 derivation trace；不能讓 producer 任意刪 source_refs 以提高分享範圍。

對外部 producer 的自報 manifest，JSON 驗證無法知道它是否暗中讀過未申報資料。第一版可接受的信任假設必須寫出來：第一方 instrumented extractor 由平台收集 read-set；外部 producer 的資料來源完整性仍須連接器、身份及資料治理支持。

### 5.2 抽取品質另設 gate

用小型人工標註集驗證：主張可追溯、條件與例外保留、沒有混淆成功主體、能區分 artifact／wiki／lesson、未把同一 run 的 child spans 當作多次成功。記錄 `abstained`、`unresolved_source`、`extraction_failed` 等不同原因。這些是 producer 品質，不等同下游 task efficacy。

服務端應另設 payload bytes、JSON 深度、每批 items、字數、references、候選數、模型 retries 與總費用上限。Schema 合法仍可能消耗過量資源。

### 5.3 三種 producer 的共同與不同

| 接入 | 第一個可信輸入 | 特有的輸出／風險 | 共用到哪裡 |
| --- | --- | --- | --- |
| Agent Lake 上的 reflector | Run／feedback 的固定快照及 trace lineage | Lake 是來源與分析底座；必須指定真正 extractor；feedback 修訂不增加獨立樣本 | 輸出符合共同 Submission 的 lessons |
| Harness² adapter | baseline／candidate harness tree、probe、experience | 整個組合的成功不等於每個組件有因果功勞；artifact 與 proposal 不自動部署 | 保存 lesson、產物及 report subject 後進共同治理 |
| WikiSkill adapter | raw traces、pattern page revision、skill-set 與 gate report | wiki pattern、lesson、skill 不同資產；下游 helper ACCEPTED 不是 KP activation | 同樣走共同治理，保留 optimizer／executor 消費目的 |

`urn:kp:extension:artifact-provenance:0.1` 保留 artifact refs 及 report refs／subjects。它是必要擴充：consumer 不認得或無權核對時拒用。歷史比較、被拒絕的候選產物是 provenance，不能一律改成「當前安裝必須等於這版」的 runtime dependency；只有確實影響執行有效性的依賴才放 `dependencies`。

精確 payload 與限制見 [Producer Contract](PRODUCER_CONTRACT.md) 及 `schema/producer-provenance.schema.json`。

## 6. 評估與採用：必須有「現在有效」的答案

### 6.1 採用判定

有效供應需要同時滿足：

1. Registry 能載入相同 exact revision；不能用 client 自帶本文。
2. Binding 在該 target／environment 獲批准且 active。
3. 目前 ServingSlot 選中此 binding；其支持評估仍符合當前 adoption policy。
4. 必要來源、evidence、required extensions 及 dependencies 可解析且仍有效。
5. 當前 principal／target 有使用派生 lesson 及顯示相關 metadata 的權限。
6. 該步驟的 profile、conditions、capabilities、mode／trigger 符合。

核心 `trusted_binding` 等 callbacks 是接口，不能當成現成的權威服務。整合示範把有效性及 slot 接到 callback；正式服務必須提供真實實作，不能用 `lambda: True` 取代。

### 6.2 ServingSlot 的粒度

概念鍵為 `(workspace, app, adoption_group, environment_profile)`，第一版 adoption_group 可使用 lesson_id／lineage。新 revision 建新 binding，通過 gate 後才切 pointer。不同 lesson 仍可同時供應；不可將整個 task family 設成只有一條 lesson 的全域 slot。

Rollback 是新的採用決策：重新核對舊版本目前權限、依賴、評估與政策後才切回。收到舊 generation 的事件，不能覆寫較新 slot。這個營運 pointer 不改寫不可變 revision。

### 6.3 Assessment 有效性

可信 reviewer 撤回支持、評估資料出錯、政策改版或有適用的可信反證，都可能改變特定 target/env 的可用性。保存不可變 assessment，加上目前 validity 及原因；不把任意外部 `refutes` 直接當全域刪除指令。

Microsoft 研究的需要程度、確認、反證退休與容量整理可以作為可替換 policy。先落實失效能阻擋供應，再討論低效／低需求的 dormancy 或 retention；容量 pruning 不能承擔正確性與撤權守門。

## 7. Agent 如何真正 consume

### 7.1 Context Composer 的實作範圍

KLIP 目前提供 Context Pack 中的 **lessons slice**：候選發現、當前合法性／適用性、衝突、整條 budget、保留條件的渲染、發行快照與消費重驗。完整 Salesforce 類型的多來源 context 組裝仍需要 facts、企業規則、任務狀態、tools、角色及其他 memory sources 的協調。

從公開的 [Salesforce 工程設計](https://engineering.salesforce.com/how-data-360-builds-trusted-context-the-enduring-layer-for-enterprise-ai/) 借用的是授權與任務情境共同決定 context 的方法，不代表其私有 server 或 benchmark 已在 KLIP 重現。

### 7.2 接到你們的 ADK／DeepAgents

推薦先選擇一個明確的模型呼叫邊界：

- Runtime 用可信 state 建立 task profile，不直接採納模型自報的 workspace、permissions 或 approval。
- 呼叫前移除舊 lessons slot，取得新 packet，consume 重驗。
- 把 exact rendered bytes 放入框架指定的 advisory context 區，保留政策優先序及 reference receipt；不能把取得的 lesson 當作系統授權。
- 捕捉實際送入模型的 request manifest；再記 exposure。錯誤、空 packet、步驟改變均確認舊 slot 已移除。
- 工具呼叫仍走當前 PEP。模型可能不採納 lesson，或用其他理由採取相同行為；observer 不能只看「我已使用」的文字。

LangChain 官方 [Middleware overview](https://docs.langchain.com/oss/python/langchain/middleware/overview) 提供模型呼叫前後及工具呼叫的介入位置，因此有合理接點；本次尚未安裝／執行 LangGraph、DeepAgents 或自家 ADK 的真實 adapter。框架版本、hook 順序、subagent 傳遞、summarization 與 checkpoint 恢復後的 slot 清理仍需逐項驗證。

### 7.3 使用事件的證據門檻

| 觀測 | 可以說明 | 不足以推論 |
| --- | --- | --- |
| Prepared packet／consume result | 已準備可供應內容 | runtime 已送入模型 |
| Exposed | exact bytes 已納入該次有效 runtime input／request manifest，附 observation basis | 模型服務已收到、理解或採用 |
| Selected | runtime／selector 明確選取 | 已執行建議 |
| Applied | tool args／行為／artifact 顯示相符做法，且有可核對觀測 | 做法由 lesson 引起或改善結果 |
| Outcome | verifier 產生 task／bundle 結果 | 每條 lesson 都各自有正貢獻 |

本地示範的 exposed 僅證明 `local_context_slot` 提交，**沒有 model dispatch**。若真實 adapter 可觀測 provider accepted，另記 delivery metadata；不可因 timeout 推論模型沒讀或已讀。

Usage 入口須綁目前 runtime principal、run、target、發行 packet、exact lesson refs 及實際 receipt。不能讓 producer 自稱 `applied`、`success` 就增加支持。零 lesson、空 packet 與 baseline 的結果另寫 TaskOutcome，避免只觀測「有曝光」樣本造成偏差。

### 7.4 撤回的邊界

Consume 重驗能阻擋下一次使用，無法抹除已送入模型的內容。Runtime 要有中止新 dispatch、取消可取消呼叫、重建乾淨 context／thread、阻擋後續 tool/output 的策略。長時間推理與遠端工具的權限變動仍有時間窗；正式 SLO 要定義事件、cache 與 request 邊界，不能宣稱零延遲撤回。

## 8. 本地整合示範怎麼讀

入口為 `reference/vertical_slice.py`；使用 FastAPI TestClient 在同一行程內發送 HTTP requests。FastAPI 官方 [Testing](https://fastapi.tiangolo.com/tutorial/testing/) 說明此模式不需真實 HTTP socket；它驗證 routing／request handling，不能取代部署、TLS、網路故障或負載測試。

從交付包根目錄執行 `python run_walkthrough.py` 可重建逐站紀錄；`python run_validation.py` 重跑合約及整合驗收。示範中名為 TaskOutcome 的資料保存的是腳本工具觀察；真實企業任務的完成判定仍需 task-level verifier，不可將一次 dictionary lookup 成功解讀為業務任務成功。

示範事件是：查詢舊欄位失敗 → inspect current schema → 用新欄位成功。固定 template extractor 從這個已記錄事件產生 candidate；不以隨機 LLM 模擬假裝測到抽取能力。

驗收的關鍵是**同一筆 admission 接受的 revision，原樣進 canonical store，再被 assessment、binding、packet 與 runtime receipt 引用**。不能 producer 測試用一個物件，consumer 又另載 fixture，最後說全程已通。

整合測試涵蓋：未採用不供應、來源／evidence／assessment 撤回、step 改變、slot 版本切換、實際 slot 清除、usage 身分／主體核對、工具權限分離、零 lesson outcome。具體測試名稱、案例數與執行結果以隨包 JSON 為準；這些是確定性跨模組案例，沒有 task success uplift 的量測。

## 9. 持久性與失敗恢復

### 9.1 初版縮小交易範圍

在既有平台允許的前提下，以一個 metadata store 保存小型 revision、assessment、binding、validity、slot、receipts 及 outbox，大型原文／artifact 重用現有 storage。這是降低 prototype 交易成本的建議，不變更 KP 尚待決的 DB 選型。

若採 PG control＋Mongo data，需明確處理：

| 故障點 | 預期處理 |
| --- | --- |
| 內容尚未寫完 | 不發布 pointer；同 operation ID 有界重試 |
| 內容完成、metadata 未 commit | orphan 可存在；retry 核對同 ID／digest，不能另造語義版本 |
| commit 成功、reply 遺失 | 從 durable receipt 返回原結果；不重跑模型／工具 |
| outbox 送出、ack 遺失 | 重送去重；consumer 讀目前 authority，不按舊 payload 恢復狀態 |
| index 亂序／延遲 | 可能漏召回，不能繞過當前 slot／validity／ACL |
| source／authority unavailable | 不供應該 lesson；runtime 是否走合法 baseline 由其任務政策決定 |
| orphan GC 與 publication 競爭 | pending operation／lease／grace＋pointer recheck，避免刪即將發布內容 |
| 必須 purge | 先 authority block，再清內容／索引／cache；核對各 sink，rollback 不復活 |

「內容發布前核對存在且可持久保存」是操作不變式，不是遠端 storage 永遠可用的保證。單行程 lock／copy-on-write 不證明 crash 或多 workers 的交易正確性。

Temporal 適合協調 capture、extract、evaluate、revalidate 等有重試工作的生命週期；[官方 Activities 文件](https://docs.temporal.io/activities) 仍要求設計 idempotent side effects。Workflow replay 不等於所有外部寫入 exactly-once，也不代替 outbox、DB constraints 或實際工具 idempotency。

### 9.2 最低營運量測

至少記錄 source lag、extraction failed／abstained、candidate backlog、time-to-servable、evaluation error、slot CAS conflicts、outbox/index lag、resolve 原因、packet invalidations、usage lag 及來源撤回至下一次 consume 被阻擋的時間。這些能定位閉環卡住的階段。

契約錯誤、ID/body 衝突、無權、過期 attempt 不能無限重試。網路暫時失敗採上限與 backoff；CAS 衝突重新做決策；LLM 每次失敗仍算成本。

## 10. 真實成效的驗收與排程

### 10.1 四個 gate 分開

| Gate | 驗收重點 | 本輪狀態 |
| --- | --- | --- |
| 抽取品質 | 主張有依據、條件保留、能 abstain、無虛構來源 | 僅固定 template 示範；真實資料待測 |
| 合約與跨模組一致性 | exact identity、scope、版本、撤回、消費 receipt | 已有 reference 與整合測試；詳見結果 |
| 真實 runtime／服務整合 | 真實模型 request、PDP、持久 DB、重啟／併行／部署 | 待實作與測試 |
| 任務效益 | 等預算 A/B/C、held-out、負遷移、總成本與 drift | 待執行；不預填成功率 |

沿用 [實驗計畫](EXPERIMENT_PROTOCOL.md) 的 A 無跨任務 lessons、B flat lessons、C governed lessons。三組保留相同強制政策與來源權限。所有 task 均記 outcome，包括 baseline、空集合及失敗；成本含 extraction／curation／evaluation／重試。20–30 task pairs 用於探索，不自動具備統計效力。

### 10.2 修正第一個交付目標

以下是有前提的估算，並非已實測工時。前提為 KP identity／PDP 基本能力、runtime／trace access、部署管線及 task／evaluator owner 已可用。

| 階段 | 固定範圍與退出條件 | 建議時間 |
| --- | --- | --- |
| M0 接口鎖定 | 確認一個 source、profile、runtime、授權及採用政策、資料 split、費用上限 | 2–3 個工作天 |
| M1 真實閉環 | 一個 producer→持久 candidate→review/eval→slot→一個真實 runtime→outcome，重啟可追蹤 | 2 位工程師約 2–3 週 |
| M2 受限 pilot | 撤回／反證、CAS／outbox 故障、baseline／空 packet、等預算小規模 A/B/C | 再約 1–2 週 |
| M3 可攜性 | 第二 runtime／target 的獨立採用與 drift，之後第二 producer／重疊證據 | 各別估算，先保留各 1–2 週驗證窗口 |

原先「兩位工程師、兩週內兩 producer＋兩 runtime＋治理＋效果驗證」應撤回為交付承諾。兩週可作嚴格前提下的單一整合原型目標，完整受限 pilot 較合理的規劃是 M0–M2 約 3–5 週再加接口決策時間；依賴缺失另計。

第一輪不要求完整 Agent Lake server、三套 producer、任意 task DSL、自動 semantic merge、全自動汰除、跨 Workspace export、RL 或技能部署。先讓一條真實流程有可追溯結果，再增加變因。

## 11. 對主要提案的決策建議

- **保留：** 四種交換紀錄、條件式 lessons、目標端 adoption、producer 方法分離、共同 Registry／Composer、研究 policy 可替換。
- **納入本次修訂：** immutable evidence identity、必要 artifact provenance、有效評估／ServingSlot、runtime exposure 邊界、TaskOutcome 與分階段交付。
- **實作前須指定：** 第一個真實 source/runtime、profile owner、evaluator／adoption owner、PDP 派生使用語義、資料 split、成本上限及 retention。
- **先不承諾：** 跨域成效、完整 Salesforce Context Engine、三套 connectors、production SLO 或自動進化收益。

本文件與 [主要提案](KP_Lessons_Protocol_Proposal.md)、[Producer Contract](PRODUCER_CONTRACT.md)、[驗證報告](VALIDATION_REPORT.md) 一起構成可交給工程團隊的 Proposed 工作基線。採納與排版號仍走既有 KP ADR／Feature／Release 流程。
