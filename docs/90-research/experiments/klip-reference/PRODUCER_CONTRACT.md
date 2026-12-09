# KLIP 0.1 Producer Contract：Agent Lake、Harness²、WikiSkill 的分工與共同接入

日期：2026-12-09（Asia/Taipei）  
狀態：**Proposed／KLIP 0.1 的接入補充**。本文件不改變四種核心 record，不代表三套上游服務已完成整合，也不調整 KP 正式 release scope。

## 1. 設計決定

**三者的架構角色分開，lessons 的交換、治理與消費契約統一。**

Agent Lake 是執行資料及其分析運算的底座；Harness² 與 WikiSkill 是兩種可運用這些資料的進化方法。KP 用方法專屬的 producer profile 接住各自產物，再把符合 lesson 定義的內容送入共用 Registry。Harness／skill 的可執行產物、wiki 投影、原始 trace 與評估報告繼續保持各自型別。

這三者可以組合，也可以獨立接入；沒有規定每個專案必須依序安裝三套系統。共用 Registry 不要求共用模型、演算法、reward、資料庫或一個全域 active 狀態。

## 2. 原版涵蓋程度與本次補強

| 部分 | 原版實際狀態 | 本次補強 |
| --- | --- | --- |
| Harness² | 已列研究矩陣，核對固定原碼，支援 origin.method／evidence refs；尚無獨立 ingress contract | 定義 experience、harness tree、probe report 的分流及映射 |
| Agent Lake | 只列為 trace／evidence 的外部持有者 | 核對官方架構、LangSmith Run／Feedback、快照與修訂語義；補 trace producer profile |
| WikiSkill | targets=skill 與 optimizer_input 可承接概念，但未完成專屬映射 | 核對論文三層模型、演化 gate 與 Google 組織下游實作；補 wiki／skill／report 分流 |
| 共用入口 | POST /v1/lessons 的概念契約 | 新增 ProducerSubmission envelope、來源 manifest、批次／重送／產物主體檢查與合成案例 |

因此，原版可以說「格式留有接入空間」，不能說「三種 producer 已完整支援」。本次的 reference kit 仍是本地接入機制示範；真正 LangSmith、Harness² runner 與 WikiSkill workspace connectors 尚待整合。

## 3. 同一張架構圖中，三者放在哪裡

```mermaid
flowchart TD
    E["Evidence snapshots：Agent Lake 或 Runtime traces"]
    R["Trace reflector：抽取可重用經驗"]
    H["Harness²：比較與改進 harness"]
    W["WikiSkill：整理知識與演化 skills"]
    P["Producer adapters 與共同 ingress"]
    L["Lesson Registry：版本與獨立採用"]
    A["Artifact references：harness、skill、wiki"]
    V["Evaluation reports：精確主體與環境"]
    C["Context Composer：依消費目的組裝"]
    E --> R
    E --> H
    E --> W
    R --> P
    H --> P
    W --> P
    P --> L
    P --> A
    P --> V
    V -.->|獨立評估與採用決策| L
    L --> C
    A -.->|另經資產授權與部署| C
```

圖中 H／W 從 evidence 接入是 KP 的整合建議，不代表兩個上游 repository 原生提供 LangSmith connector。Artifact references 是既有資產的固定版本引用；不要求第一版另建一個新微服務。Composer 看到 artifact 引用也不會因此獲得安裝／執行權。

### 3.1 執行節奏與變更衝突

KP 建議共用 orchestration 基礎設施，分別定義工作流程與預算：

| 工作 | 建議節奏 | 決策重點 |
| --- | --- | --- |
| Trace 收集／feedback 修訂 | 隨執行持續進入，分析可非同步 | 快照完整性、延遲結果及來源去重 |
| Harness² task-level 改善 | 可能位於當次任務關鍵路徑 | 明確限制 probe／token／時間預算，記錄未改善也消耗的成本 |
| Harness² 跨任務經驗整理 | 可於任務後進行 | 保留領域與模型／工具相容範圍 |
| WikiSkill 演化 | 通常作為獨立迭代工作 | 固定 task split、skill-set baseline、evaluator 與 gate |

這是 KP 部署建議，不將上游研究鎖定成唯一同步或非同步模式。共用 Temporal 等執行基礎設施也不代表要把三者串成每次請求必經的長流程。

Harness² 與 WikiSkill 若同時修改同一 skill／harness asset，應各自在 pinned parent 上產生候選分支，經資產的 CAS／合併／驗證與發布流程序列化採用。Lesson Registry 只接收經驗，不替兩個 optimizer 裁決程式合併；不能以最後寫入者直接覆蓋技能。這是後續 artifact deployment integration 的 gate，未宣稱本地 ingress 已實作真正部署。

### 3.2 三個維度必須獨立

| 維度 | 回答的問題 | 例子 |
| --- | --- | --- |
| Production method | 怎麼得到這項結果？ | trace reflection、Propose–Probe–Compose、wiki-guided skill evolution |
| Output asset type | 結果到底是什麼？ | lesson、trace、skill、harness patch、wiki page、evaluation report |
| Consumption purpose | 誰在什麼情況下使用？ | executor_guidance、optimizer_input、curator_input、evaluator_input |

例如，同一個 WikiSkill 流程可以產生供 optimizer 使用的 lesson，也可以產生供任務 Agent 執行的 skill。Producer 名稱不直接決定所有結果的消費模式；每個產物需要自己的語義與規則。

## 4. 方法專屬的 producer profiles

| Profile | 來源／觸發 | 原生產物 | 適合成為 LessonRevision 的部分 | 必須另外保存 |
| --- | --- | --- | --- | --- |
| trace_reflection | 已結束或明確標記不完整的 trace batch；新 feedback、反覆失敗、人工修正 | Run、Feedback、issue cluster、分析摘要 | 有條件的失敗模式、成功策略、下一次可採取的做法 | 原始 trace／feedback 快照、查詢篩選、未解決根因、獨立事件關係 |
| harness_comparison | task-level／harnessing-level 搜尋完成，候選選擇或不採用 | cue／lesson／evidence／confidence、選中 harness tree、probe／比較資料 | 何時選哪類 harness 改變，以及可檢驗的適用邊界 | baseline／candidate 完整樹版本、組合關係、probe 條件、未選中方案與理由 |
| wiki_skill_evolution | wiki pattern 更新、技能 proposal、validation gate 結束 | pattern pages、logs、skill-impact、SKILL.md／PURPOSE.md、skill-set snapshot | pattern 中可獨立檢驗的經驗；失敗嘗試得到的有界教訓 | wiki 修訂、技能套件、來源 pattern 關係、整個被評估 skill set、gate report |

這三個 profile 名稱由 KP 提案定義，不冒稱為上游標準。每個 profile 可以有不同 extractor、prompt、模型與 evaluator 版本，但需要滿足相同接入邊界。

### 4.1 Agent Lake：資料與分析底座，具體 extractor 才是 lesson producer

[LangChain 官方 Agent Lake 說明](https://www.langchain.com/blog/the-agent-lake)將執行 traces、outcomes 與分析運算放在同一架構。KP 的合理接法是先取得授權 evidence snapshots，再由特定版本的 extractor 提出 lessons。

本次核對 [LangSmith SDK 固定版本](https://github.com/langchain-ai/langsmith-sdk/tree/290f06a628dffb2ca690e389dc48b629f5623312)發現：

- `Run.outputs` 是任意輸出資料，不能直接當作標準 lesson。
- `Run.session_id`／`Feedback.session_id` 在此 SDK 指 project ID。Adapter 不得將其誤映射為 conversation／thread；來源缺失時記 unknown。
- 同一 Feedback ID 可以被更新。抽取時要固定 payload、digest、observed_at、上游 modified_at；內容改變是 evidence 修訂，不是多一次獨立成功。
- root trace、child span、feedback 可能描述同一次執行。不能靠筆數堆高 confidence。

`producer_id` 應指具體 extractor 的身分；Agent Lake／LangSmith 是 source system，傳輸 adapter 又是另一個身分。這三者都保留，不能用 publisher 的名字覆蓋實際 producer。

延遲 feedback 可啟動新的 extraction／assessment 作業，仍固定讀新快照；不能悄悄改寫既有 LessonRevision 的 evidence。抽不出可用 lesson 時，可以合法輸出零條 lesson，保存未能歸納的原因。

原碼與快照映射詳見 [Agent Lake audit](research_verification/producers/agentlake/README.md)。

### 4.2 Harness²：經驗與可執行 harness 同時保留

[論文](https://arxiv.org/abs/2610.14224)區分 task-level 與 harnessing-level recursion；[固定 library.py](https://github.com/google-research/harness2/blob/6868817518876de8fd170c6a8354daca273b6191/harness2/core/library.py)保存 adopted harness 的完整 component tree 與 EXPERIENCE.md。

KP 的映射：

| 原生資訊 | KLIP 映射／處理 |
| --- | --- |
| cue | 適用條件的抽取輸入；自然語言不能未經核對就變成可執行 predicate |
| lesson | statement／recommendation；保留限制與觀察基礎 |
| evidence | 解析成可回查的 immutable evidence refs；字串非空不是驗證 |
| confidence | 保存為 producer 自評 metadata，不能直接等同可信度或啟用資格 |
| adopted harness tree | 固定 artifact snapshot／digest／dependencies；不壓縮進 lesson 正文 |
| why／edits／label／run | derivation 與比較資訊；選中與未選中的主體都要清楚 |

原生 evidence 文字只是一項來源陳述。Adapter 必須取得所指的 run／artifact 固定快照，才可建立對應的已解析引用；無法取得時保存 unresolved 原因，走補件／審閱流程，或拒收 lesson candidate。不能補造來源，也不能只對這段自述取 hash 就當成原始執行證據。這同樣適用於 issue 摘要與 wiki pattern。

上游 `has_experience` 只檢查 cue／lesson／evidence 三個非空字串。既有本地原碼測試已證實：這是 shape gate，不是內容正確性或發布核准。

若一次選中的是多項改動組成的 harness，改善證據首先屬於整個組合；不能把同一成功分數複製給其中每個 skill／lesson。沒有真實 ground-truth verifier 的 probe，也必須標清它是何種比較與判斷，而不能升格為受控業務成效。

### 4.3 WikiSkill：wiki 知識、lesson 與 skill 有不同生命週期

[WikiSkill 論文](https://arxiv.org/html/2608.27454v1)區分 immutable raw traces、持續累積的 wiki 與 executable skills。Wiki patterns 是 lesson 的可能來源，整頁 wiki 不保證只包含一個可交換命題。

KP 的映射：

- `wiki/patterns/*`：抽取或核對 0..N 個原子 lessons；保留 page revision 與原始 trace lineage。
- `wiki/logs.md`：演化歷史，不把每段迭代摘要自動當 lesson。
- `SKILL.md`／`PURPOSE.md`：技能資產及 motivating patterns 關係，獨立版本與部署。
- `skill-impact.md`：來源 gate 的歷史報告；評估對象是候選 skill-set snapshot，而非自動證明所有 motivating patterns。
- wiki 的 patch：adapter 先對 pinned base 重建完整頁面／候選，再提出完整 immutable LessonRevision。Ingress 不直接執行任意 Markdown patch。

**技能被拒絕或回滾，仍可能留下有用的失敗經驗。** 同樣地，wiki 繼續保留，並不代表裡面所有推論已經通過驗證。來源 gate、lesson assessment 與目的端 adoption 是三個不同判斷。

論文在演化過程限制 inference agent 直接讀 wiki，並讓 optimizer 使用累積知識。因此 WikiSkill profile 的研究筆記通常先走 `optimizer_input`／`curator_input`；轉成 `executor_guidance` 需要另行整理適用條件與驗證。不能由 Composer 把整個研究 wiki 塞入任務 prompt。

#### 對應 GitHub 的驗證邊界

本輪沒有確認到論文作者的完整實驗 repository。已確認並執行的是 **GoogleCloudPlatform/knowledge-compiler 的 WikiSkill 下游實作**，固定 [commit ed9b6f1](https://github.com/GoogleCloudPlatform/knowledge-compiler/tree/ed9b6f137893aa6dbca294ed374799a4289f5bca)。這兩者分開標示。

其 [wikiskill_eval.py](https://github.com/GoogleCloudPlatform/knowledge-compiler/blob/ed9b6f137893aa6dbca294ed374799a4289f5bca/scripts/wikiskill_eval.py)做的是文字 required／forbidden pattern、frontmatter、大小與 isolation 檢查。本次 8 個原始函式案例重複 3 次，共 24 次得到一致結果；包含同分且全數通過仍 ACCEPTED、總分增加卻出現舊案例 regression 時 REJECTED。這與論文的 task rollout validation gate 有實質差異。

這正是協議要記錄 evaluator 與 gate policy 的原因：`ACCEPTED` 只是該 evaluator 的結果，不能轉成 KP 的 active。實測沒有呼叫模型，沒有重現論文 benchmark，也沒有部署 skill。完整結果見 [WikiSkill audit](research_verification/producers/wikiskill/README.md)。

## 5. 統一的是 ProducerSubmission，不是所有上游演算法

ProducerSubmission 是**提交 envelope／operational inbox**，不是第五種持久 knowledge record。它承載一個 producer 作業的完整候選快照、artifact refs 及評估報告引用；四種核心紀錄仍維持原來語義。

規格入口：`schema/producer-submission.schema.json`。以下是語義欄位分組；實際 JSON 欄位與必填條件以 schema 為準。

| 分組 | 必須回答 | 核對方式 |
| --- | --- | --- |
| Submission identity | 哪次提交、哪個 adapter 版本？ | 同 workspace／producer namespace 的穩定 submission ID；exact payload digest |
| Production run | 誰、用哪個方法版本、哪次 run／attempt 產生？ | 與服務端認證及固定 run manifest 比對，不能自報身分取得權限 |
| Inputs | 當時讀了哪些來源、版本與 evidence？ | 由可信 manifest 與 reference catalog 保留來源閉包；不能只留可變 URL |
| Batch boundary | 這是第幾批、是否最後一批？ | 順序與 attempt fencing；遲到訊息不可覆蓋新作業 |
| Outputs | 0..N 個 lessons／artifact refs | 每個 output 有穩定 ID；lesson 是完整 KLIP0.1 record，artifact 保留自身型別 |
| Report subjects | 這個評估究竟評哪個 revision／artifact？ | 精確版本與報告主體相符；不自動生成 supporting Assessment |
| Receipt | 接受了哪些候選、為什麼拒收？ | 一批原子驗證，回覆穩定 receipt；accepted submission 不等於 approved lesson |

### 5.1 共同規則

1. **來源完整性。** 可信 run manifest 應記錄 code／prompt／model／tool／policy、選取資料窗與篩選、快照版本。最小 reference 只檢查已提供的可信 manifest；不宣稱能憑 JSON 找出 producer 未報告的秘密輸入。
2. **身分與權限。** Workspace、目前作業 attempt、producer 委派、寫入 namespace、來源與政策檢查來自服務端。Project provenance 不產生跨專案分享權。
3. **只能提出候選。** 不接受 producer 直接夾帶 AdoptionBinding、active、批准者、偽造正式 Assessment。上游 report 留在 evidence／報告通道，獨立 evaluator 再評估。
4. **完整快照。** Native incremental patch、TAG／helpful counter 必須先被 source adapter 正確解析；本入口不盲目執行文字 diff 或增加全域分數。
5. **重送與原子性。** 相同身分＋submission ID＋相同 exact bytes 回同一結果；同一 ID 搭配不同內容衝突。整批通過才寫入；一筆錯誤不能先寫一半。
6. **版本不漂移。** 新 submission 不可重用 revision ID 改本文；revise 綁定 exact base。亂序及舊 attempt 不改目前作業或已有版本。這不是跨服務 exactly-once 保證。
7. **可為零。** 沒有足夠條件化經驗時，保留 artifact／report 或回零輸出，不能強迫每個 trace／iteration 產生一條 lesson。
8. **可保留負面經驗。** Rejected artifact 可支撐 pitfall 候選，但拒絕原因仍須分析。同分未改善通常只是未證實改善；格式不合格是工程 gate；同條件下退步才可能構成相應命題的反證。
9. **避免重複證據。** 同一 trace 同時被 Harness² 與 WikiSkill 引用，仍只有同一份原始觀察。證據事件的 lineage 去重與網路重送去重是兩件事。
10. **撤回與遺忘分開。** 上游把項目移出本地 working set，不等於 KP 應刪除所有衍生經驗。來源撤權／證據修正／artifact rollback 分別觸發相應重驗或供應阻擋，保留既定保存政策。

### 5.2 上游 evidence/report 的最小語義

Evidence catalog 應保留來源 ID、immutable snapshot ID／digest、時間、root execution／attempt、資料 split、原始 metric 定義、evaluator／gate policy 版本、baseline／candidate 主體、授權依據與來源 lineage。這些可由現有 trace／artifact／evaluation 服務持有，不強迫全部複製到 LessonRevision。

來源自報 `accepted`／`confidence`／`trigger_count`／`helpful` 不能共用一個分數欄位排序。即使能正確解析數字，也不代表可比較：人工票數、文字檢查通過數、任務成功率與 probe 偏好是不同量測。

evidence_refs 使用 immutable snapshot URI。相同 URI 不得重新綁定另一版本；上游資料修訂需要新 snapshot URI，catalog 保留原 entity/version 關係，再新增 Assessment 或觸發重評。不得悄悄修改舊版 lesson 的觀察事實。真正部署的 artifact 版本也需要 runtime 回報，不能拿 proposal 版本代替實際執行版本。

## 6. 與 Context Composer 的銜接

Producer profile 管理「如何把原生資料變成有語義的候選」；Composer 管理「目前的消費者可以使用哪些已採用內容，以及如何組裝」。兩者透過共用 LessonRevision 接合。

| 產物 | 典型消費者 | 組裝方式 |
| --- | --- | --- |
| 已核准且適用的操作經驗 | 任務 Agent | executor_guidance，符合 task_start／before_tool 等 trigger |
| Harness 比較經驗、失敗 intervention、wiki patterns | 進化器／curator | optimizer_input／curator_input，保留條件、比較主體及可授權展開的 evidence |
| 待審候選 | 審閱／評估流程 | 獨立授權的 review channel；不能透過變更 mode 繞過正式 resolve |
| 已發布 skill／harness | Runtime 的資產載入器 | 固定版本與能力／部署授權；不把可執行套件當一般 lesson 文字 |
| 原始 trace、標籤答案、evaluation report | 有權的 reviewer／evaluator | 按目的讀取，避免 holdout 或內部評分洩漏到任務 context |

因此，一個 lesson 可以來自不同方法，但消費端不需要讀懂三套 repository 的原生檔案布局。它依條件、依賴、目標採用、mode／trigger 與當前權限處理。方法特有且會影響適用性的資訊，須放進有版本的 profile 或 required extension；不能偷偷藏在 Composer 不會檢查的 optional metadata。

## 7. 可以怎麼組合使用

### A. 最小接入：先把 production traces 變成可用經驗

Agent Lake／既有 trace store → 固定 batch → reflector → LessonRevision candidate → 本地評估及 binding → Composer → runtime 使用回報。這條鏈先驗證 producer 與 consumer 共通契約，不必先導入完整技能演化。

### B. Harness² 使用經驗，也回寫新的經驗

Harness² 以 optimizer 身分讀取適用 lessons，對當前任務產生候選 harness；再以 producer 身分提交 experience、完整 harness snapshot 與 probe reports。Producer 與 consumer 是當次角色，同一系統可以同時扮演兩者。

### C. WikiSkill 累積知識並產生 skills

Wiki Maintainer 從授權 traces 與既有模式持續整理知識；Skill Proposer 使用這些知識產生技能；evaluation gate 決定技能是否留下。可交換的 patterns／失敗教訓另以 lessons 提交，之後可供其他進化器使用。

### D. 三者整合

Agent Lake 承接共同 traces；Harness² 與 WikiSkill 分別處理 harness 與 skill 改善；KP Registry 管理有條件的共用經驗、證據與採用；Composer 按角色把經驗送回進化器或任務 Agent。某次技能改進可以成為後續 harness 的一個組件，但「技能在來源驗證通過」不自動保證整個組合在目的專案有效。

第一個 pilot 先一個真實 producer＋一種 task profile＋一個真實 runtime。閉環可靠後，先加第二 runtime／target，再加第二 producer，分開驗證可攜性、方法互通與重疊 evidence。三種 profile 合成測試與三套真實 connectors 的完成狀態分開報告。

## 8. 對應的驗收，而不是只檢查能寫入 JSON

| 驗收題 | 預期結果 |
| --- | --- |
| 同一 submission 原樣重送（可換合法傳輸路徑） | 不重複新增 immutable lesson／事件；回同一 receipt |
| 多個 producer 引用同一原始執行 | 保留多種詮釋，但不把它們當多份獨立觀察 |
| 同一 Feedback ID 後來被修正 | 新 evidence snapshot＋重驗，不增加獨立支持票 |
| Harness 整個組合變好 | report 綁組合；個別 lesson 仍需自己可用的證據 |
| WikiSkill skill 被 rollback | 不部署失敗 skill；可保留有界失敗 lesson 候選 |
| 相同 ACCEPTED 字樣來自不同 evaluator | 保留 evaluator／policy，不自動轉成同等有效或 active |
| Evidence 自述無法解析到它聲稱的原始 run／artifact | 保留解析失敗原因，不捏造來源或 supporting Assessment，不進入正式採用 |
| Candidate 或 artifact ID 被替換 | 主體或 digest 不符即拒收，原內容不變 |
| Batch 最後一個 output 不合法 | 全批不寫入，不留下半套候選 |
| 研究 wiki 只允許 optimizer 使用 | Executor 的 Composer 不供應該 lesson |
| 改動基底、來源權限或工具契約 | 相應 revision／binding／packet 重新檢查；舊訊息不恢復啟用 |

本地 reference tests 覆蓋其中可確定性檢查的入口邊界。實際 extraction 品質、語義因果、真實平台權限與業務成效仍需 held-out tasks、等預算對照及跨方法消融；不能用單元測試通過替代這些結論。

## 9. 原始資料與驗證範圍

- [Agent Lake 官方架構](https://www.langchain.com/blog/the-agent-lake)；[LangSmith Run／Feedback 原碼](https://github.com/langchain-ai/langsmith-sdk/blob/290f06a628dffb2ca690e389dc48b629f5623312/python/langsmith/schemas.py)；[Feedback 修訂原碼](https://github.com/langchain-ai/langsmith-sdk/blob/290f06a628dffb2ca690e389dc48b629f5623312/python/langsmith/client.py#L8620-L8677)。本輪為文件與固定原碼查核，沒有真實帳號整合。
- [Harness² 論文](https://arxiv.org/abs/2610.14224)；[官方 experience library 原碼](https://github.com/google-research/harness2/blob/6868817518876de8fd170c6a8354daca273b6191/harness2/core/library.py)。沿用已固定來源與 shape-gate 實測，不重複計算為新 benchmark。
- [WikiSkill 論文](https://arxiv.org/html/2608.27454v1)；[GoogleCloudPlatform 下游 evaluator](https://github.com/GoogleCloudPlatform/knowledge-compiler/blob/ed9b6f137893aa6dbca294ed374799a4289f5bca/scripts/wikiskill_eval.py)。本輪原始函式實測對象是下游 helper，沒有宣稱重現作者完整實驗。
- [Producer profile audits](research_verification/producers/)；[本次驗證報告](VALIDATION_REPORT.md)；核心與 consumer 契約仍見 [完整提案](KP_Lessons_Protocol_Proposal.md)。

## 10. 全流程 review 補強：identity 與 provenance 不能只留在 wrapper

### 10.1 Immutable evidence identity

Core LessonRevision.evidence_refs 保存 URI，版本固定規則由 Evidence Catalog 承擔。ProducerInbox reference 以全 Inbox 的 evidence_pins 原子登錄 URI→version；跨 run／attempt 相同 URI 配新 version 拒收。正式服務需持久化與原始內容核對；pin 一致不證明來源真實。

`source_refs` 表示受治理來源；`evidence_refs` 表示固定觀察快照。來源仍可用不代表該 evidence 的 metadata 或派生使用權仍可用；resolve／consume 須一併核對。派生使用權與原始 trace 全文讀權可以不同，但政策必須有明確依據。

### 10.2 Required artifact provenance extension

Namespace：`urn:kp:extension:artifact-provenance:0.1`。Strict payload：

```json
{
  "artifact_refs": [{"id": "urn:example:artifact:1", "version": "1"}],
  "reports": [{
    "report_ref": {"id": "urn:example:report:1", "version": "1"},
    "subject": {
      "kind": "artifact",
      "output_id": "urn:example:output:artifact:1",
      "artifact_ref": {"id": "urn:example:artifact:1", "version": "1"}
    }
  }]
}
```

每個 wrapper artifact ref 必須保留在真正的 artifact dependency 或此 necessary extension；extension 不得加入未提交、未授權 references。相關 report refs 與 exact subjects 也要保留；不把 report 自述結論變成正式 Assessment。Payload 及 subject 的精確型別見 schema/producer-provenance.schema.json，standalone 合成例子見 examples/producer_provenance.json。

Historical／supporting／rejected artifacts 是比較來源，通常不應變成「當前必須部署這個版本」的 dependencies。確實影響執行有效性的 artifact 才作依賴；兩種關係不可混同。

`make_provenance_handler(fetch_artifact, fetch_report, authorize_metadata)` 以 keyword arguments 接 trusted callbacks；fetch 接 `(id, version)`，metadata authorization 接 `(target, kind, versioned_ref)`。Handler 核對 exact historical snapshots／subjects 及目前派生使用、metadata 可見權；不要求 historical=latest，不批准安裝或 activation。Unknown required extension、無法查明或無權時不供應。

### 10.3 本輪實測範圍

Producer suite 29 項；Harness² 與 WikiSkill 合成資料均走 admission→RevisionStore→獨立合成 review/binding→optimizer rendering，確認 artifact/report 不會在交接時消失，缺 handler／metadata 撤權不供應。這不是 native connectors 或語義成效驗證。

另外的 trace_reflection 整合示範見 reference/vertical_slice.py 與 IMPLEMENTATION_REVIEW.md：從固定本地 trace 產生候選，接到同一 canonical revision，再一路走到 runtime context 及回報。全套實測結果以 VALIDATION_REPORT.md 為準。
