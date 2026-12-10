# Lessons 標準協議與 Context Composer｜KLIP 0.1 落地提案

> Source: https://app.notion.com/p/4312cf37e09d81af91c1da3663ac955a?pvs=204
> Notion ID: `4312cf37e09d81af91c1da3663ac955a` — Notion is authoritative.
> Synced: 2026-12-10. Research status remains Proposed.

日期：2026-12-09（Asia/Taipei）  
狀態：**Proposed／可實作的協議草案與本地 reference kit**  
適用專案：KnowledgePlatform  
簡稱：**KLIP — KP Lesson Interchange Protocol**。這是本提案定義的協議，並非既有產業標準。協議 0.1 與 KP 產品 v1／v2 的版號無關。

## 1. Executive Summary

本提案將 lessons 定位為「帶有適用條件、來源證據及版本的可重用行動經驗」。KP 管理經驗的身分、證據、採用與撤回；Context Composer 在執行當下，把可使用的經驗與其他授權資料組成適合該 Agent 的 Context Pack；Agent Runtime 負責實際執行與回報。

最重要的設計是：**共享 lesson 本文，獨立管理每個目標專案的採用。** 在 Project A 有效，不能自動推定在 Project B 有效或獲得授權。同一份 LessonRevision 可以在 A 啟用，在 B 待驗證；B 停用不會改壞 A 的版本。

第一版設計範圍收斂為：四種結構化紀錄、共同 producer submission 與 consumer contract、一套宣告式適用判斷、一個 Registry API 模組及背景整理／評估工作。Reference kit 提供兩種 runtime state 轉換範例與三種 producer profile 的合成案例；它們不是已完成的上游服務 connectors。不需要先建六個微服務、圖資料庫、模型訓練平台或全域效用分數。

前次全流程 review 保留為完整 reference 基線：95項測試全部通過，含10項ASGI整合；另實際跑過11個連續HTTP階段，確認來源run與consumer run分離，同一admitted revision到runtime context，評估撤回後停止供應。詳見第18節。

最新精簡驗證另實作獨立的 SQLite Lessons 模組：19個相同service情境在兩版各跑一次，38/38通過；獨立持久性／反例19/19、adapter測試6/6通過，並修復同一service instance的runtime並行空隙。結果支持固定profile的中央模組方向，但G16僅完成mapping擴充，原生source identity／raw snapshot binding未完成；沒有模型效益或長期維護成本證據。每個DB只支援一個active runtime-owning instance/process。完整結果及未支援項目見第19節，提案仍為Proposed。

本次研究檢查已延伸到官方 GitHub 的固定 commit 與原始函式測試。結果支持「把研究策略做成可替換 policy，把治理守門做成確定性程式」。實際測試與限制集中在 本次本地驗證報告（Markdown）（見本頁末尾附件 本次本地驗證報告（Markdown））；它們不等於論文效能重現。

## 2. 這次實質修正了什麼

| 原提案容易產生的理解 | 重整後的決定 | 原因 |
| --- | --- | --- |
| 寫入經驗庫就能供所有 Agent 使用 | 提案接收、內容驗證、目標採用、當次供應分開 | JSON 合法、證據可信、跨域有效是不同條件 |
| 一條 lesson 有一個全域 validated／active | 啟用狀態放在每個 AdoptionBinding | 同一版本在不同模型、工具或專案的效用不同 |
| 相似度高即可合併 | 相似度只產生候選；合併成新 revision 並保留來源 | 相似文字可能有相反條件、不同例外或重疊證據 |
| 依 usage\_count 或時間刪除 | 分清機會、曝光、採用、行為與結果 | 未使用可能只是沒有適用機會或檢索漏掉 |
| confidence／helpful 分數可跨系統比較 | 保存量測定義、評估器版本、分母與對照 | 研究中的票數、LLM 判斷、reward 並不等價 |
| lesson 就是 prompt 文字 | 本體是結構化資產；Composer 產生有界的消費表示 | 不能為省 token 丟掉條件、例外與來源 |
| 累積經驗等於進化成功 | 另設等預算、保留任務、跨專案與漂移測試 | 檢索與寫入正常不代表任務表現改善 |
| 跨專案共享等於跨 tenant 開放 | 先同 Workspace、不同 App／Project；跨 Workspace 另核准 | 協議可攜性不產生權限 |

## 3. 與 KP 現行設計的對齊

本次已對照 [03.2 — Workspace 與知識資源綁定](../../03-knowledge-architecture/pages/03.2-workspace-與知識資源綁定.md)、[08.3 — Serving Binding、回饋與版本端點](../../08-agent-knowledge-services/pages/08.3-serving-binding-回饋與版本端點.md)、[07.1 — 評估證據與改善候選](../../07-knowledge-evolution/pages/07.1-評估證據與改善候選.md)、[04.3 — 部署、儲存與可靠性](../../04-platform-technical-architecture/pages/04.3-部署儲存與可靠性.md)、[02.1 — Overall Feature Map｜產品能力地圖](../../02-product-definition/pages/02.1-overall-feature-map-產品能力地圖.md) 與 [02.2 — Release Roadmap｜版本與交付範圍](../../02-product-definition/pages/02.2-release-roadmap-版本與交付範圍.md)。

- Workspace 是租戶及治理邊界；Project 是整合時的業務分組，不新增另一層 tenant。正式的 App 資源關係仍以 Workspace／App 為準。
- App 已採 typed Serving Binding；Wiki-only App 不必綁 KB。本提案的 AdoptionBinding 是未來 Lesson Serving Binding 的候選模型，不能恢復早期強制 App→KB 設計。
- User-level 為預設；現行 Application-level 依共同讀權。具有獨立 Knowledge Serving Grant 的 Application-authorized 模式仍為 Proposed，這份協議不提前假設它已生效。
- Python／FastAPI 與長工作 Temporal 已有正式依據；PG control＋Mongo data 是適合本提案的部署 profile 建議，尚不把儲存選型寫成已定案或協議依賴。
- v2 仍聚焦既定同任務 WKID；跨任務 Knowledge Factory 是未來方向。這份協議及實驗沒有自動增列到任何 KP release。

## 4. Lesson 的精確邊界

一條 lesson 是一個可獨立檢驗的命題：**在某些條件下，採取某種做法，預期改善某種結果；在某些條件下不適用。** 初次產生可只是待驗證假說，因此「有 evidence ref」不代表已證實。

| 資產 | 用途 | 與 lesson 的關係 |
| --- | --- | --- |
| 原始 trace／事件／工具輸出 | 記錄發生的事 | 外部 Trace／Agent Lake 持有；Registry 保存授權引用 |
| Task checkpoint／working state | 恢復目前任務進度 | 由 Runtime 管理，不能直接升格成跨任務經驗 |
| 事實／偏好／企業規則 | 描述世界、個人或強制業務要求 | 有各自來源與治理；強制規則不得被經驗覆蓋 |
| Lesson | 條件化、可重用的經驗與行動建議 | KLIP 的主體 |
| Skill／tool／harness patch | 可執行能力或設定 | lesson 可建議它、引用它；部署走獨立變更流程 |
| Wiki／playbook | 人或 Agent 的閱讀投影 | 可以展示 lessons，但 Markdown 不是完整交換契約 |

例如「每次查詢前都讀 schema」太粗。可檢驗的 lesson 應寫成：「當 structured-data query 使用 dynamic contract，且 contract 缺失或過期時，先取得目前獲授權的 contract；固定版本 contract 走既有 migration／repair 流程。」這保留可遷移的行為，同時避免對固定 contract 場景增加無效工作。

## 5. 整合研究：採用機制，保留各自的證據邊界

| 研究／官方成果 | 主要可借鑑內容 | 對 KLIP 的具體影響 | 不直接外推的部分 |
| --- | --- | --- | --- |
| [ExpeL](https://github.com/LeapLabTHU/ExpeL) | 從經驗抽取、編修及移除規則 | 原子命題、結構化 change proposal、證據去重 | 規則票數不是實際任務效用；文字包含不等於語義等價 |
| [ACE：Agentic Context Engineering](https://arxiv.org/abs/2510.04618)／[作者程式](https://github.com/ace-agent/ace) | 生成、反思、整理與增量 playbook | Curator 提議 delta；服務端驗證版本、合併及來源 | LLM merge fallback 不應直接覆寫正式資產 |
| [ReasoningBank](https://github.com/google-research/reasoning-bank) | 成功與失敗經驗的推理策略重用 | 正反證、task split、來源排除與檢索 adapter | 相似度檢索沒有自動完成授權、當前適用性或資料污染檢查 |
| [Harness²](https://arxiv.org/abs/2610.14224)／[程式](https://github.com/google-research/harness2) | Propose–Probe–Compose 與跨任務經驗 | origin.method 與 evidence refs；不同進化流程共用輸出協議 | 其 shape gate 不代表 evidence 可信或企業發布核准 |
| [TokenEconomizer](https://arxiv.org/html/2610.22732v1)／[程式](https://github.com/microsoft/TokenEconomizer) | 確認、需要程度、反證退休 | opportunity／need／contradiction 分開；策略版本化 | 研究超參數不是跨專案通用門檻 |
| [EvoLib](https://github.com/microsoft/EvoLib) | 技能與 insight 合併、IG／Future IG | 留下 derivation lineage 與延遲效用資料 | IG 並非本提案已建立的因果度量；完整 lineage 是我們的補強 |
| [Sico](https://github.com/microsoft/Sico) | DeltaBatch、feedback、去重及 retention | 確定性 mutation guard、事件去重、退役與刪除分離 | prompt 保護不等於 hard guard；各移除路徑語義不同 |
| [NoteTaker](https://arxiv.org/abs/2612.06319)／[程式](https://github.com/chentong0/notetaker) | notebook 更新的後續任務 reward | 支援延遲評估，不只看下一題 | 訓練更新的 reward 不等於單條 lesson 的因果功勞 |
| [DejaVuBench](https://arxiv.org/abs/2612.10884) | 長 task stream、政策變化與記憶不穩定性 | 多 seed、漂移、等預算 retry 與負遷移評估 | 不把任一 memory backend 的成績泛化成所有方案 |
| [Demystifying the Autoresearch Harness](https://arxiv.org/html/2611.28244v1) | task-local active set 與逐次歷史分離 | working set 與 evidence retention 分離 | 五輪未選取是特定 task-local 設計，不是企業全域刪除規則 |
| [Agent Lake](https://www.langchain.com/blog/the-agent-lake)／[LangSmith SDK](https://github.com/langchain-ai/langsmith-sdk) | 執行 trace／feedback 與分析運算底座 | 固定 evidence 快照、具體 extractor 身分、重疊 lineage | Agent Lake 本身不等於 lesson 演算法；SDK 可讀不代表 server 內部已重現 |
| [WikiSkill](https://arxiv.org/html/2608.27454v1)／[GoogleCloudPlatform 下游實作](https://github.com/GoogleCloudPlatform/knowledge-compiler) | raw／wiki／skill 分層及演化回滾 | pattern→lesson；skill／report 分流；optimizer 與 executor 消費分開 | 下游 offline helper 與論文 rollout gate 分開；ACCEPTED 不等於 KP active |
| [Salesforce Context Assembly](https://engineering.salesforce.com/how-data-360-builds-trusted-context-the-enduring-layer-for-enterprise-ai/) | 任務當下組裝授權 context，回收 typed interactions | 新增 Context Pack 消費契約及回饋閉環 | 官方工程／產品設計不是公開 lessons interchange 標準，也未在此重現其產品 benchmark |

**注意名稱碰撞：** ACE 論文指 Agentic Context Engineering；Salesforce 的 Agent Context Engine 也曾簡稱 ACE。兩者是不同成果，本文分開引用。

近一週納入 NoteTaker（12/03）、DejaVuBench（12/07）與 Salesforce 的 12/03 官方說明。日期分別指論文首次提交或官方發布，不把 repository 更新日期混作論文發表日期。[NoteTaker](https://arxiv.org/abs/2612.06319)、[DejaVuBench](https://arxiv.org/abs/2612.10884)、[Salesforce 官方公告](https://www.salesforce.com/news/stories/agent-identity-business-context/)。

SOMem 指定條目本輪未取得可確認的一手全文，列入追蹤，不作強制設計依據。論文、程式與本地測試的精確差異見 research\_verification，不以「知名機構」取代驗證。

## 6. 標準協議的四種紀錄

| Record | 保存的事實 | 可變性 | 權威來源 |
| --- | --- | --- | --- |
| LessonRevision | 命題、建議、適用條件、限制、來源、依賴、消費方式 | 不可變；內容改動產生新 revision | Registry 核對提交者後保存的 exact revision |
| Assessment | 對特定 revision、target、environment 的支持／反駁／不確定評估 | 本體不可變；更正／撤回由 Registry validity log 關聯新評估 | 已驗證身分的 evaluator／reviewer |
| AdoptionBinding | 目標 Workspace／Project／App 是否採用這個固定 revision | 帶 generation 的版本化狀態 | 目的端的 Serving Binding 與政策 |
| UsageEvent | 某 run 在哪個階段接觸／採用／使用了哪些 lessons | 追加，source＋event\_id 去重 | 已認證的 runtime／觀測服務 |

Assessment 同時承載單次觀察、review 與受控評估的描述，避免第一版拆太多資料型別；原始 evidence 仍由 evidence\_refs 連回。型別不代表四個微服務，也不限制只有四張資料表。實作另需Evidence Catalog、ProducerRun／Inbox、AssessmentValidity、ServingSlot、packet/runtime receipts、TaskOutcome及outbox等營運資料。核心Assessment schema目前沒有通用更正關係欄位，不能當成已實作。

### 6.1 LessonRevision 必備欄位

| 欄位 | 格式／語義 | 必須遵守的規則 |
| --- | --- | --- |
| protocol\_version、type | 本版精確為 0.1、LessonRevision | 0.x 草案不假定次版相容 |
| lesson\_id、revision\_id | 全域唯一 opaque URI／URN | 同一 revision\_id 不得配不同內容 |
| created\_at | UTC RFC3339 | 不是權限、順序或同時寫入判定 |
| title、content\_language、kind | 名稱、語言、procedure／pitfall／decision\_heuristic／optimization\_insight | 一條紀錄只承載可獨立檢驗的核心命題 |
| statement、recommendation | 可檢驗主張與可採取行動 | 不把觀察到相關性寫成確定因果 |
| rationale、limitations | 理由可選；已知限制陣列必填，可空 | 無限制紀錄不代表已證明無例外 |
| targets | prompt、context、memory、tool、skill、harness、knowledge、model、evaluator | 說明可改善的標的，不指定唯一產生演算法 |
| origin | producer／agent／project／task／run 與 method name/version | 來源 project 不自動成為適用 scope 或讀權 |
| applicability | profile、requires、excludes、required\_capabilities | 三值語義，不容許 arbitrary code predicate |
| consumption | modes、triggers | 指定哪類消費者在哪個階段使用；見第 9 節 |
| dependencies | id、version、purpose | 版本有變或不可查時先阻擋／待驗 |
| source\_refs、evidence\_refs | 受治理來源與immutable evidence snapshot URI | 同evidence URI不得改綁另一版本；上游修訂產生新snapshot URI；格式合法不代表真實或足夠 |
| policy\_ref | 當前治理政策的引用 | 只是可解析 metadata，不是隨包附送的授權 |
| relations | derived\_from、supersedes、conflicts\_with 等 typed reference | 不把祖先存在當成有效；相衝突需看 scope |
| required\_extensions、extensions | 有 namespace 的擴充 | 不認得 required extension 就不得自動使用 |

詳細型別、必填與 enum 以 schema/klip.schema.json 為準。核心欄位嚴格驗證；未知可選資訊放 extensions。consumption 的兩個陣列採各自符合；如需限制 mode／trigger 配對，由有版本的 local recipe 定義。protocol、lesson revision、context profile、producer、evaluator、policy、composer recipe、adapter、model/tool 版本各自獨立。

### 6.2 精確身分、變更與合併

- 修改命題、建議、條件、限制、依賴或 consumption 都建立新 revision，不原地覆寫。
- 新 evidence 可新增 Assessment，不必重寫 lesson 本文。
- B 不修改內容就引用同一 revision，建立 B 的 binding；不能複製 A 的 active 或權限。
- 抽象化、去識別、翻譯有語義改動或跨 registry fork，建立有 derived\_from 的新資產／revision，再驗證。刪掉專案名稱不自動獲得外傳權。
- 合併建立新 revision，保存多個來源與 distinct evidence lineage；同一 run 被兩次轉述不能加成兩份獨立證據。
- 合併失敗、缺條件、ID 被 LLM 改掉或格式不合法，整個 proposal 拒收，原本內容與 bindings 維持；不能採用「留下第一條並刪掉其餘」的 fallback。
- supersedes 只在明確 scope 內成立。新 API v3 經驗不會使仍使用 v2 的專案自動失效。
- 引用的 revision 必須由可信 Registry 載入；只核對相同 ID、卻採用 client 自帶本文，仍然是不安全且不可互通的實作。

### 6.3 完整可驗證例子

以下為合成 fixture，沒有宣稱真實成效。原始 JSON 可在 examples/lesson.json 取得。

```json
{
  "protocol_version": "0.1",
  "type": "LessonRevision",
  "lesson_id": "urn:example:lesson:inspect-contract",
  "revision_id": "urn:example:lesson:inspect-contract:rev:1",
  "created_at": "2026-12-09T08:00:00Z",
  "title": "Inspect missing or stale dynamic data contracts",
  "content_language": "en",
  "kind": "procedure",
  "statement": "For a structured-data query using a dynamic contract, missing or stale schema information can invalidate otherwise plausible queries.",
  "recommendation": "Resolve the current authorized contract before constructing the query; if it cannot be resolved, defer or ask for required information.",
  "rationale": "The synthetic fixture contrasts an outdated field reference with a query built from the current contract.",
  "limitations": [
    "Synthetic demonstration; no measured effectiveness is claimed.",
    "Pinned contracts require their own migration or repair workflow."
  ],
  "targets": [
    "tool",
    "skill",
    "knowledge"
  ],
  "origin": {
    "producer_id": "urn:example:producer:curator",
    "agent_id": "urn:example:agent:a",
    "project_id": "urn:example:project:a",
    "task_id": "urn:example:task:101",
    "run_id": "urn:example:run:101",
    "method": {
      "name": "contrastive_trace_review",
      "version": "demo-1"
    }
  },
  "consumption": {
    "modes": [
      "executor_guidance",
      "optimizer_input"
    ],
    "triggers": [
      "before_tool",
      "offline"
    ]
  },
  "applicability": {
    "profile": "urn:kp:context-profile:structured-query:1",
    "requires": [
      {
        "field": "task.family",
        "op": "eq",
        "value": "structured_data_query"
      },
      {
        "field": "schema.contract_status",
        "op": "in",
        "value": [
          "missing",
          "stale"
        ]
      }
    ],
    "excludes": [
      {
        "field": "schema.contract_mode",
        "op": "eq",
        "value": "pinned"
      }
    ],
    "required_capabilities": [
      "urn:kp:capability:inspect-contract:1"
    ]
  },
  "dependencies": [
    {
      "id": "urn:example:contract:structured-query",
      "version": "1",
      "purpose": "validity"
    }
  ],
  "source_refs": [
    "urn:example:source:query-contract"
  ],
  "evidence_refs": [
    "urn:example:evidence:before",
    "urn:example:evidence:after"
  ],
  "policy_ref": "urn:example:policy:lessons",
  "required_extensions": [],
  "extensions": {}
}
```

## 7. Applicability：跨場景的語義契約

第一版採 versioned Context Profile，限定平坦 predicates：

- requires：全部必須成立。
- excludes：任一成立即排除。
- eq：相同型別 scalar 的精確值比較。
- in：context scalar 是否在指定 scalar 清單中。
- contains：context 陣列是否包含指定 scalar。
- 結果為 match、no\_match、unknown。缺欄位、型別錯誤、不認得 profile 或必要 capability 未知，不得假設 match。

如果有一個必備條件確定為 false，或一個排除條件確定為 true，結果為 no\_match；如果沒有這種確定否決但仍有未知，結果為 unknown；全部 required 成立且排除條件確定不成立才是 match。未知代表先取得必要資訊或正常不注入，不一定要中止整個使用者任務。

Profile urn\:kp\:context-profile\:structured-query\:1 定義：

| Attribute／capability | 型別／值 | 正規化意義 |
| --- | --- | --- |
| [task.family](http://task.family) | string：structured\_data\_query | 查詢具結構契約的資料，不限定 SQL 或 API |
| schema.contract\_status | missing／stale／current | 由已知來源版本與 freshness policy 判定 |
| schema.contract\_mode | dynamic／pinned | 可動態解析，或須經版本切換管理 |
| inspect-contract capability | urn\:kp\:capability\:inspect-contract\:1 | 能取得獲授權的契約；不能因此擴大權限 |
| capabilities\_complete | boolean | 是否為這個 runtime 可用能力的完整盤點 |

不完整能力清單中缺少某 capability 是 unknown；完整盤點明確沒有則 no\_match。Boolean true 不得被當成數值 1。第一版不做任意字串版本大小比較；依賴採精確版本或先由 adapter 對已登錄的 compatibility profile 做判定。

同一 SQL lesson 遷到 API，不是把 sql 改成 api 字樣就完成：須確認 task family 語義、capability、契約狀態與目標評估。程式碼 fixture 展示兩種不同 state shape 對齊同一 profile，尚非實際 LangGraph／ADK 的整合實測。

### 7.1 四種「跨」如何成立

| 跨越維度 | 協議共同點 | 仍須目標端處理 |
| --- | --- | --- |
| 跨 Agent／framework | 相同 revision、profile、consumer modes、事件語義 | Adapter 對應工具、角色、訊息插入位置 |
| 跨 Project／App | 不變的內容與可解析 evidence lineage | 新 binding、當前權限、當地 assessment |
| 跨進化方式 | origin.method 可為 reflector／比較搜尋／人審／訓練摘要 | 各引擎內部搜尋與 reward 不必相同 |
| 跨 task instance／family | 條件與能力契約；task\_id 留在來源 | 新 family 是 transfer hypothesis，依風險補測 |
| 跨進化標的 | targets 可為 prompt／skill／harness／knowledge 等 | 改變執行資產仍須該資產的變更與部署 gate |

任務內 checkpoint 不進跨任務 lesson collection；只對某 task 有用的提示可以用 task\_id 條件限制，但不能宣稱可遷移。通用經驗也可能因來源機密而只能在同一 Workspace 使用。

## 8. AdoptionBinding 與生命週期

資料模型刻意分開 decision 與 serving\_state：

| 維度 | 值 | 意義 |
| --- | --- | --- |
| decision | candidate／approved／rejected | 目標端是否批准採用 |
| serving\_state | inactive／active／dormant／suspended／retired | 是否參與正常供應 |
| current authorization | 由 PEP／PDP／來源權威每次判定 | 無論 active 與否，撤權都不得供應 |
| evidence validity | 不可變Assessment＋目前validity log、來源／證據catalog | 每次供應查目前有效性，不以全域confidence或當初activation代替 |
| retention／purge | 獨立保存政策 | 汰除 working set 不等於永久刪除資料 |

只有 approved＋active 仍不足以供應，還要通過本次 target、environment、applicability、dependencies、current authorization 與版本核對。任何狀態都不能跳過這些 gate。


![klip_lifecycle](../experiments/klip-reference/diagrams/klip_lifecycle.svg)

[互動／原始 HTML](../experiments/klip-reference/diagrams/klip_lifecycle.html)


Mermaid Source：

```mermaid
flowchart TD
    subgraph Approval["Approval decision：由目的 Project / App 決定"]
        C["candidate"]
        A["approved"]
        J["rejected"]
        C -->|本地決策通過| A
        C -->|不通過| J
    end
    subgraph Serving["Serving state：與 Approval 分開儲存"]
        I["inactive"]
        G["啟用檢查：已批准、當前授權、有效依賴、相容版本"]
        X["active"]
        D["dormant"]
        S["suspended"]
        T["retired"]
        I --> G
        G -->|通過| X
        X -->|暫停主動供應| D
        X -->|反證或依賴失效| S
        X -->|核准退役| T
        D -.->|重新評估| G
        S -.->|問題解決後重驗| G
    end
    A -->|批准不是自動啟用| G
    subgraph Access["Effective access：每次取用重新判定"]
        P["當前授權：ACL 撤銷立即優先阻擋"]
        R["Resolve：狀態、權限、適用條件、依賴、精確版本"]
        OK["供應指定 Revision"]
        NO["Deny / No lesson"]
        P --> R
        R -->|全部通過| OK
        R -->|任何條件不符| NO
    end
    X -->|每次取用| R
    classDef control fill:#EAF2FD,stroke:#99B9DF,color:#18354B
    classDef data fill:#E6F4EC,stroke:#8CBBA3,color:#18354B
    classDef retrieval fill:#EFE9F9,stroke:#B9A4D7,color:#18354B
    classDef gate fill:#FFF2DD,stroke:#D7AC66,color:#18354B
    classDef external fill:#F0F2F5,stroke:#B8C1CB,color:#18354B
    class C,D,P control
    class A,X data
    class OK retrieval
    class G,R,S gate
    class J,I,T,NO external
```

候選可經 review／evaluation 批准；反證或依賴不相容先 suspended；有機會但成本高、效用不足可 dormant；被取代或撤回可 retired。retired binding 不被延遲事件復活；若要重新採用，建立新的受審決策／binding，而非改寫歷史。精確恢復策略由版本化政策規定。

### 8.1 Microsoft 淘汰機制整合方式

TokenEconomizer 的研究配置確實有 3 次不重疊編輯檔案確認、至少 4 次 exercised 與 need≥0.4、γ=0.8、反證權重5，以及 confirmed 後 q\<0 的退休判斷；低 need 是 withheld。原碼 replay 顯示，單純長期沒有 exercise 不會讓正支持自行變負。因此把它列為可選 policy preset，不當成普遍 stale／TTL 規則。[論文](https://arxiv.org/html/2610.22732v1)；[固定程式](https://github.com/microsoft/TokenEconomizer/blob/7993da53b42288263e2837c96707a2fc30f90066/tokeneconomizer/microskills/lifecycle.py)。

Sico 的容量 pruning、curator REMOVE 及 consolidation 有不同實作語義；本次測試確認 prompt 保護並非全部寫入程式。KLIP 因此把「反證隔離」、「成本／容量下線」、「來源撤權」、「版本替換」與「實體清除」分開。詳細常數與函式結果保留在 research\_verification，而非複製為協議 MUST。[固定原碼](https://github.com/microsoft/Sico/blob/10b3805cc757ef19731e23f92840a13665e3ce9e/core/app/experiences/playbook/model.py)。

第一版政策建議：

| 訊號 | 決策 |
| --- | --- |
| 來源撤權或必要依賴不符 | 立即阻擋；不等批次 Curator |
| 有可信反證且適用 scope 明確 | 對受影響 bindings suspended，追加 Assessment |
| 相符機會很多且有曝光，仍缺乏效益 | 提出 dormant；先檢查檢索、renderer 與 runtime 遵循 |
| 只有長時間沒被用 | 不直接判定無價值；按依賴與 freshness 重新檢查 |
| 較新替代版通過同範圍評估 | 目標端原子切 binding，保留可依法回復的舊版 |
| 法定／企業保存政策要求清除 | purge 內容、索引與快取；依法保留最小 tombstone，必要時連 tombstone 也清除 |

## 9. Context Composer 與 Agent 消費契約

### 9.1 與 Salesforce Context Assembly 的對應

Salesforce 官方工程資料把 context assembly 描述為 resolve、plan、reconcile、govern、compile、learn selectively，輸出有界且含來源的 Context Pack，並區分 working context、short-term memory、approved long-term memory 與 validated learnings。這是本提案的重要產品架構參照。[官方工程文章](https://engineering.salesforce.com/how-data-360-builds-trusted-context-the-enduring-layer-for-enterprise-ai/)；[Agent Memory 官方頁](https://www.salesforce.com/data/agent-memory/)。

**KP 的對應：Experience Registry 管持久 lesson；Context Composer 是它的主要讀取客戶，也是多來源 context 的組裝服務。** Runtime 接收當次 Context Pack，不能直接把整份 registry dump 塞進 prompt。以下的 KLIP 欄位、gate 與 API 是我們的設計，沒有聲稱 Salesforce 公開相同內部協議或演算法。

官方開發文件直接連結 [Agent Context SDK](https://github.com/salesforce-misc/agent-context-sdk)。本次另核對 commit 63973edc49f9f5374ba6976decd0e00fe789e4be 的 retrieval client、LangGraph normalizer、OpenAI adapter 與上游測試。Default GetContext 只傳 conversation\_id、owner\_id、agent\_id、owner\_type，dataspace 走 header；不是我們提出的 generic task＋capability＋budget API。LangGraph 以穩定 context message ID 替換舊內容；OpenAI adapter 提供 instruction assembly 與 mid-turn recall。這些是可核對的 SDK 消費端行為；本次沒有執行 Salesforce server 或其測試，也未驗證內部組裝演算法。詳細契約、授權條款與固定路徑見 SDK audit（見本頁末尾附件 官方研究與 GitHub 核對總表（Markdown））。

| 組裝步驟 | 本提案要做的事 |
| --- | --- |
| Resolve | 取得已認證 agent／代表的 user、target binding、purpose、task phase 與預算 |
| Plan | 決定需要 Canonical／Wiki／RAG、working state、memory 或 lessons 哪些來源 |
| Reconcile | 比對適用條件、來源版本與已知衝突；不以相似度掩蓋矛盾 |
| Govern | 檢索前套資料範圍，輸出前重查權威狀態；證據展開另授權 |
| Compile | 以 recipe 與 tokenizer 版本產生原子片段，保留條件、限制、來源與 exact IDs |
| Learn | 回收 typed usage/outcome，變成 Assessment 候選；不直接更新正式 lesson |

上述步驟是邏輯責任，授權是前置及全程檢查，不能先把未授權內容交給模型再遮罩。

### 9.2 誰在什麼時間消費

consumption.modes 是消費角色；targets 是可改善標的，兩者不能混用。

| mode | 使用者 | 消費方式 |
| --- | --- | --- |
| executor\_guidance | 正在解任務的 Agent | 接收條件完整、精簡的 advisory guidance |
| optimizer\_input | prompt／tool／skill／harness 進化器 | 接收經驗及可授權展開的 evidence，產生 change proposal |
| curator\_input | 整理／歸納器 | 比對同類候選、反證、lineage，提出 merge／split／withdraw |
| evaluator\_input | 評估流程設計者 | 設計候選測例或回歸測試；不能自行更改目前驗收 evaluator |

trigger 採 task\_start、before\_tool、on\_failure、before\_output、offline。相同 lesson 不必每回合重送；例如契約經驗在 before\_tool 供應，harness 改進經驗在 offline 提供 optimizer。宣告的 consumption 不符此次 mode／trigger 就不注入。

候選審查是另一條有獨立權限的 review 路徑：curator／evaluator 可在受控審查 context 讀取標為 candidate 的資料，但不能靠切換 consumption.mode 把它送入正式任務。reference resolve／compose 只供應 approved＋active；candidate review API 尚未實作。

Adapter 應給 lessons 一個穩定的 context slot，新 packet 替換該 slot 的舊內容，避免每回合累加。empty、not\_ready、unauthorized、transient\_error 必須在內部觀測上分開；降級可繼續使用合法 baseline，但不能讓失敗的 retrieval 保留不再合法的舊 packet。穩定 slot 與錯誤映射是實際 framework adapter 的下一階段工作，reference kit 沒有聲稱已完成這些 SDK 整合。

對終端 Agent，lesson 永遠是有來源的建議；不能提升成 system policy、工具權限或 business rule。對 optimizer，lesson 是改動依據，沒有直接部署權。Evaluator 的既定準則不能被待驗證候選改寫。

### 9.3 Context Pack 與 LessonContextPacket

完整 Context Pack 可含：任務與角色、已授權事實、working state、memory、lessons、可用動作契約、引用與組裝收據。KLIP reference kit 只實作其中 lessons slice，命名 LessonContextPacket；這是暫態輸出，不是第五種持久知識紀錄。

| Packet 欄位 | 用途 |
| --- | --- |
| packet\_id、run\_id、target | 固定當次消費者與任務 |
| consumer\_mode、trigger | 固定這次使用目的與時點 |
| recipe\_version、tokenizer\_version | 可重現 renderer 與 token 計量 |
| created\_at、expires\_at | 限制使用期間；不取代當前授權 |
| context\_fingerprint、permission\_epoch | 偵測 context／scope 變更；來源必須可信 |
| token\_budget、tokens\_used | 有界輸出與記帳 |
| items | exact revision、binding generation、完整 rendered advice 與 token 數 |
| omissions | 只對已獲讀權的候選記錄 budget／conflict 等原因；不得透露未授權資產 ID |

Composer 的確定性規則：

1. 一條 lesson 作為原子單位。超過 budget 就整條省略，不能截掉「僅當」「除非」或反例。
2. 先從可信 Registry 載入內容；每條都經 resolve。Client 自帶 active 或相同 revision\_id 的替換文字不能被採用。
3. recommendation、applicability、limitations、dependencies、exact revision／binding 都保留在 renderer 或結構化 companion metadata，不能只給 headline。
4. 已知適用範圍重疊且矛盾的候選先 withheld；不可把互斥指示同時送入 prompt。自然語言衝突偵測不在 reference kit 的已驗證範圍內。
5. 已編譯的 packet 再次使用時，先比對可信發行者的 immutable ephemeral packet 快照，防止 TTL／ID／本文被改寫；再檢查 expiry、target、context、binding generation、來源及當前權限。TTL 不代表授權在有效期內不變。
6. 工具動作仍經 Runtime PEP；Context Pack 不是 action authorization token。
7. 跨模型使用不同 tokenizer／renderer profile，保留同一 revision 與語義；不把字元數當真實 token 數。示範程式的測試計數器明標為 mock。

完整 fixture 如下；測試計數器明標為 mock，不代表真實模型的 token 數。

```json
{
  "protocol_version": "0.1",
  "type": "LessonContextPacket",
  "packet_id": "urn:example:packet:202",
  "target": {
    "workspace_id": "urn:example:workspace:shared",
    "project_id": "urn:example:project:a",
    "app_id": "urn:example:app:a"
  },
  "run_id": "urn:example:run:202",
  "consumer_mode": "executor_guidance",
  "trigger": "before_tool",
  "recipe_version": "demo-recipe-1",
  "created_at": "2026-12-09T10:00:00+00:00",
  "expires_at": "2026-12-09T10:01:00+00:00",
  "context_fingerprint": "sha256:9ea5f19b3dbd57db3f0550926a7e677d3f089ebdfee89d65f72545e84a699fdf",
  "permission_epoch": "demo-permissions-1",
  "tokenizer_version": "mock-whitespace-v1-NOT-MODEL-TOKENS",
  "token_budget": 2000,
  "tokens_used": 188,
  "items": [
    {
      "revision_id": "urn:example:lesson:inspect-contract:rev:1",
      "binding_id": "urn:example:binding:a",
      "binding_generation": 1,
      "rendered": "{\n  \"revision_id\": \"urn:example:lesson:inspect-contract:rev:1\",\n  \"binding_id\": \"urn:example:binding:a\",\n  \"binding_generation\": 1,\n  \"consumer_mode\": \"executor_guidance\",\n  \"trigger\": \"before_tool\",\n  \"title\": \"Inspect missing or stale dynamic data contracts\",\n  \"content_language\": \"en\",\n  \"statement\": \"For a structured-data query using a dynamic contract, missing or stale schema information can invalidate otherwise plausible queries.\",\n  \"recommendation\": \"Resolve the current authorized contract before constructing the query; if it cannot be resolved, defer or ask for required information.\",\n  \"applicability\": {\n    \"profile\": \"urn:kp:context-profile:structured-query:1\",\n    \"requires\": [\n      {\n        \"field\": \"task.family\",\n        \"op\": \"eq\",\n        \"value\": \"structured_data_query\"\n      },\n      {\n        \"field\": \"schema.contract_status\",\n        \"op\": \"in\",\n        \"value\": [\n          \"missing\",\n          \"stale\"\n        ]\n      }\n    ],\n    \"excludes\": [\n      {\n        \"field\": \"schema.contract_mode\",\n        \"op\": \"eq\",\n        \"value\": \"pinned\"\n      }\n    ],\n    \"required_capabilities\": [\n      \"urn:kp:capability:inspect-contract:1\"\n    ]\n  },\n  \"limitations\": [\n    \"Synthetic demonstration; no measured effectiveness is claimed.\",\n    \"Pinned contracts require their own migration or repair workflow.\"\n  ],\n  \"dependencies\": [\n    {\n      \"id\": \"urn:example:contract:structured-query\",\n      \"version\": \"1\",\n      \"purpose\": \"validity\"\n    }\n  ],\n  \"consumption\": {\n    \"modes\": [\n      \"executor_guidance\",\n      \"optimizer_input\"\n    ],\n    \"triggers\": [\n      \"before_tool\",\n      \"offline\"\n    ]\n  },\n  \"targets\": [\n    \"tool\",\n    \"skill\",\n    \"knowledge\"\n  ],\n  \"origin\": {\n    \"producer_id\": \"urn:example:producer:curator\",\n    \"agent_id\": \"urn:example:agent:a\",\n    \"project_id\": \"urn:example:project:a\",\n    \"task_id\": \"urn:example:task:101\",\n    \"run_id\": \"urn:example:run:101\",\n    \"method\": {\n      \"name\": \"contrastive_trace_review\",\n      \"version\": \"demo-1\"\n    }\n  },\n  \"source_refs\": [\n    \"urn:example:source:query-contract\"\n  ],\n  \"evidence_refs\": [\n    \"urn:example:evidence:before\",\n    \"urn:example:evidence:after\"\n  ],\n  \"policy_ref\": \"urn:example:policy:lessons\",\n  \"required_extensions\": [],\n  \"extensions\": {}\n}",
      "tokens": 188
    }
  ],
  "omissions": []
}
```

### 9.4 怎麼知道 Agent 真的消費

UsageEvent 分開記錄 eligible → exposed → selected → applied → outcome。這是語義上的漏斗，不承諾每個 runtime 都能觀測每一階段。

| 階段 | 代表的事實 | 不能推論 |
| --- | --- | --- |
| eligible | 在已知條件下有使用機會 | 一定被檢索到 |
| exposed | Runtime將exact bytes納入該次有效input／request manifest，附receipt與observation basis | 模型服務已收到、看懂或採用；僅compose／consume返回文字不足以成立 |
| selected | runtime／optimizer 選擇採用 | 行為已執行 |
| applied | observer 偵測相符行為，記 observation\_basis | 改善是由該 lesson 造成 |
| outcome | 記錄 bundle 的任務結果、成本、副作用及 verifier | 把成功分數平均或完整分給每條 lesson |

同時使用多條 lessons 時，先記 selection\_set／packet 的 bundle outcome。重要條目再做 paired ablation。若模型沒有可觀測的採用行為，只在確認實際input提交後記exposed，不捏造applied。沒有lesson的baseline／空packet結果另寫TaskOutcome／ExperimentRun，不製造虛構UsageEvent。退役機制不得把「被 budget 擠掉」當成「被反證」。

## 10. 端到端架構與最小部署


![klip_architecture](../experiments/klip-reference/diagrams/klip_architecture.svg)

[互動／原始 HTML](../experiments/klip-reference/diagrams/klip_architecture.html)


Mermaid Source：

```mermaid
flowchart TD
    E["External Runtime / Trace Store：授權執行證據"]
    P1["Producer A：事後反思器"]
    P2["Producer B：Harness 比較器"]
    L["LessonRevision：共享不可變內容"]
    A["Assessment：精確版本的獨立評估"]
    B1["Project A Binding：approved / active"]
    B2["Project B Binding：candidate / inactive"]
    G["Resolve + Context Composer：授權、適用、依賴、版本、觸發點與使用模式"]
    C["LessonContextPacket：Token 預算、整條保留、TTL、Provenance"]
    R["Runtime A / B：Adapter 消費前重驗並載入精確版本"]
    D["Blocked / No lesson：不供應"]
    U["UsageEvent：曝光、選取、實際採用、結果"]
    E --> P1
    E --> P2
    P1 -->|只能提案| L
    P2 -->|只能提案| L
    L --> A
    L -->|同一 Revision| B1
    L -->|同一 Revision| B2
    A -.->|各自決策| B1
    A -.->|各自決策| B2
    B1 --> G
    B2 --> G
    G -->|通過且符合預算| C
    C -->|期限內且重驗通過| R
    G -->|任何條件不符| D
    R --> U
    U -->|後續證據| A
    classDef control fill:#EAF2FD,stroke:#99B9DF,color:#18354B
    classDef data fill:#E6F4EC,stroke:#8CBBA3,color:#18354B
    classDef retrieval fill:#EFE9F9,stroke:#B9A4D7,color:#18354B
    classDef gate fill:#FFF2DD,stroke:#D7AC66,color:#18354B
    classDef external fill:#F0F2F5,stroke:#B8C1CB,color:#18354B
    class P1,P2,B1,B2 control
    class L,A,U data
    class C,R retrieval
    class G gate
    class E,D external
```

一個 FastAPI 模組可同時實作 registry 與 composer 邊界；curation 與 evaluation 可是同一組 worker 的不同工作類型。邏輯獨立不代表第一天就拆微服務。

| 部件 | 責任 | 第一版取捨 |
| --- | --- | --- |
| External Runtime／Trace | 執行任務、原始事件、工具權限 | 透過 adapter 接口，KP 不接管完整 agent loop |
| Registry API | 建立／讀取 exact revisions、binding、assessment、usage | 先作一個服務模組 |
| Context Composer | 多來源計畫、核對、budget、renderer、receipt | 先完成 lessons slice，對其他來源留 adapter 邊界 |
| Curation Worker | 擷取、比對、提出 merge／rewrite／retire | LLM 只提議；schema、idempotency、權限與狀態由程式守門 |
| Evaluation Worker | 固定 evaluator／候選／資料 split、執行比較 | 不由候選自行改驗收 |
| Metadata／Content Store | binding／policy／idempotency 與不可變本文／report | 可用 PG＋Mongo profile，無 Graph DB 前提 |
| Search Index | 給出候選 IDs | 非權限或啟用狀態權威；初期可用 metadata＋keyword |

### 10.1 跨資料庫寫入

首個 pilot 在既有平台允許時，優先以單一 metadata store 保存小型 records、validity、slots、receipts 及 outbox，大型原文／artifact 重用既有 storage；這是降低交易範圍的建議，不變更儲存決策。

若採 PG＋Mongo：先以穩定 operation ID 寫入 immutable body，核對 digest；再在 PG transaction 發布 pointer、狀態及 outbox；索引用 idempotent worker 更新。允許 orphan blob 後續清理；發布前確認內容持久寫入，GC 不得刪除已發布或待發布的內容，讀取缺失時拒用並告警。這是不變式及故障處理責任，不是跨 DB 原子或遠端 storage 永不失效保證。reply 遺失、outbox 重送、index 亂序、GC 與發布競爭、purge 另見實作審查的 failure matrix。

Serving 即使從舊索引命中，也要讀當前 ServingSlot、binding、AssessmentValidity、來源／evidence 使用權及 dependency。撤權或 suspended 不等索引重建。若權威授權服務不可用，依既定 fail-closed policy 不供應 lessons；任務是否能用其他合法資料繼續由 Runtime 決定。

### 10.2 目前採用版本與有效性

ServingSlot 以 target／environment／lesson lineage（或經審查的替代群）為鍵，保存 binding\_id 與 generation。新 revision 先建新 binding、取得有效評估，再用 CAS 切 slot；不同 lessons 仍可並存，不能以整個 task family 作唯一 slot。Rollback 重新核對當前權限／依賴／評估，舊事件不得回復過期狀態。

Assessment 本體不可變，Registry 的 validity projection／log 管理撤回、可信反證與政策失效。每次 resolve／consume 重新查目前有效採用。核心 trusted callbacks 是整合介面；本輪本地示範接上權威狀態，不代表企業服務已提供它。

### 10.3 最小 API 契約

| Operation | 要求 |
| --- | --- |
| POST /v1/producer-submissions | ProducerSubmission；固定 run／attempt、來源閉包、原子批次及候選 receipt |
| POST /v1/lessons | 單筆候選的快捷入口；仍經相同 producer admission 與認證，不提供繞過路徑 |
| POST /v1/lessons/\{id\}/revisions | 新 immutable revision，保存 previous／derived relation |
| GET /v1/revisions/\{id\} | 權限後讀 exact revision，不自動 latest |
| POST /v1/assessments | evaluator 權限、exact revision、target／environment 檢查 |
| POST /v1/bindings | 目的端建立 candidate，不匯入來源 active |
| PATCH /v1/bindings/\{id\} | If-Match／generation，服務端採用政策與明確狀態管理權 |
| PUT /v1/serving-slots/\{id\} | 目前 slot generation 的 CAS；切換前核對 exact binding 與有效評估 |
| POST /v1/assessments/\{id\}:invalidate | 可信 reviewer／policy authority，追加原因並更新有效性 |
| POST /v1/lessons:resolve | 已認證 target/context，回傳可用 revision 與 reason／receipt |
| POST /v1/context:assemble | consumer mode、trigger、budget、purpose → Context Pack |
| POST /v1/usage-events | 可信 runtime／run／packet／injection receipt 核對；source＋event\_id 去重 |
| TaskOutcome evidence ingestion | 所有 task 含零 lesson baseline；固定 verifier、arm、成本及對照關係 |
| POST /v1/packages:export／import | 經授權的交換；目的端重建 binding與權限 |
| invalidation feed | 版本／來源／binding 變動；consumer 回讀權威，不能按舊事件復活 |

此表是正式 API 的實作契約提案；reference kit 另提供 /demo、/review、/runtime 等明示 demo endpoints，以 FastAPI ASGI TestClient 在單行程內驗證交接，未部署 HTTP service，也不提供 production authentication。匯出含來源與證據識別資訊本身也要授權，不能將私有 ID 透過 omissions／logs 洩漏。

Mutation 的 Idempotency-Key 需綁 authenticated workspace、operation 及 request digest；相同 key/body 回原結果，相同 key 不同 body 回 409。Binding 寫入採 If-Match，不相符回 412。底層事件採至少一次＋去重，不聲稱跨服務 exactly-once。時間戳不取代 generation。

## 11. 內容、權限與來源撤回

所有 profile／policy\_ref／project\_id 都是待核對的 metadata。真正讀寫權來自已認證 principal、委派、Serving Binding 與當前來源政策。Generality 與 visibility 是獨立維度：很通用的經驗也可能是機密；公開經驗也可能只對舊版工具有效。

保守預設，來自來源 A+B 的 lesson 受必要來源限制；來源無法解析、分享依據未知或新專案尚未核准時，可保存待審候選，但不得正常供應。外部 trace 原文與 lesson 的讀取角色可不同，仍須有可驗證的派生使用依據；不因「已摘要」就免除現行政策。需要更寬發布權時回到 KP 正式授權決策，不在 Composer 內偷加 grant。

撤權後停止後續 retrieval／packet 使用；已進模型 context 的內容無法藉由刪除 registry entry 抹除。Runtime 必須依撤回事件中止、重建 context 或阻擋後續輸出／動作。歷史 trace、索引、derived lesson 的處理跟隨 retention 與來源權限，並非永久保存。

本文中「刪除保留 lineage」不是無條件承諾：若保存政策要求連識別資訊也清除，就必須清除。依法可保留時才保存最小 tombstone 及刪除理由。

## 12. 相容性、既有標準與交換

- JSON UTF-8；以 [JSON Schema 2020-12](https://json-schema.org/draft/2020-12) 驗證結構。本草案只接受精確 protocol\_version 0.1；未來 1.x 的相容規則須另公布。
- 事件可用 [CloudEvents 1.0.2](https://github.com/cloudevents/spec/blob/v1.0.2/cloudevents/spec.md) 包裝，保持 source＋id 與內文 source＋event\_id 一致。核心使用事件語義不依賴某種 broker。
- Provenance 借用 [W3C PROV-DM](https://www.w3.org/TR/prov-dm/) 的 entity／activity／agent／derivation 概念，不要求 RDF 或 Graph DB。
- MCP 可包裝讀取／提案工具，A2A 可搬運 task artifact；它們不替代 lesson 的適用性、證據或採用狀態。首版以 HTTP／JSON 與檔案交換即可。
- Integrity envelope 的 SHA-256 計算 payload 字串 UTF-8 的 exact bytes；不要 JSON parse 再任意 serialize 後宣稱 hash 相同。這不是 JSON canonicalization，也不是來源簽章或真實性保證。
- 匯入不能信任來源 active、owner 字串或權限。Receiver 驗證來源、版本與識別衝突，重新建立 candidate binding。
- 未知 required extension、profile 或必要能力不得自動解讀；未知 optional extension 可保留，不得覆蓋核心欄位。

## 13. 反覆驗證：研究、程式、機制、效益四層

本次不把「論文說有效」直接翻成產品承諾。建立四個獨立證據欄位：

| 層級 | 檢查 | 本次及後續交付 |
| --- | --- | --- |
| L1 原始研究 | 方法、環境、對照、限制、版本 | primary source matrix |
| L2 官方實作 | pin commit、實際函式、default、測試、license | source manifests／permalinks |
| L3 機制正確 | 原始函式反例、協議邊界、重放、亂序、撤權 | 可重跑測試與 JSON results |
| L4 任務效益 | 真實 Agent、held-out、等預算、多 seed、負遷移 | 需接入模型／任務環境後完成，不以 L3 替代 |

有些本地測試「通過」正是重現不適合企業直接採用的行為，例如 prompt 保護未成為 hard guard、merge fallback 丟失條件、同一 TAG 重送增加票數。這些結果用來修訂 protocol gate，不包裝成上游產品已通過企業治理驗收。

### 13.1 持續實驗不是反覆調到測試集變好

每次 loop 依序：

1. 從失敗、反例或效用不明的案例提出一個明確假說。
2. 固定 baseline、task split、model／tool／evaluator、context budget、policy與 code commit。
3. 只改一個研究因素；複合方案必須有必要消融。
4. 在 development tasks 修正；將看過的失敗納入 regression，而不是繼續叫它 unseen holdout。
5. 候選與 evaluator 鎖定後，用未參與生成／調整的 task stream 做 acceptance。
6. 報告平均、分布、worst seed、負遷移、成本與不可接受失敗；不只報成功案例。
7. 先 shadow／小流量，記錄 drift／撤權／rollback，再決定是否擴大目標 bindings。

完整實驗設計見 反覆實驗與效益驗證計畫（Markdown）（見本頁末尾附件 反覆實驗與效益驗證計畫（Markdown））。不需要等大規模 benchmark 才檢查格式與撤權；也不能用格式測試替代成效驗證。

## 14. 第一個可落地 Pilot

**先一個 producer＋一種 task profile＋一個真實 runtime，再擴充。** 原先兩週同時完成兩 producer、兩 runtime、完整治理與效益驗證的安排不作交付承諾。本輪 review 已把範圍、技術接口與尚未驗證處分開。

以下為工程估算，前提為 KP identity／PDP、trace/runtime access、部署管線及 task/evaluator owner 已到位；不是已實測工時：

| 階段 | 工作與退出條件 | 建議時間 |
| --- | --- | --- |
| M0 接口鎖定 | 一個 source、profile、runtime、派生使用權、採用政策、資料 split、成本上限 | 2–3 個工作天 |
| M1 真實閉環 | Producer→持久 candidate→review/eval→ServingSlot→真實 runtime→outcome；重啟可追蹤 | 2 位工程師約 2–3 週 |
| M2 受限 pilot | 撤權／反證、CAS／outbox 故障、baseline／空 packet、等預算 A/B/C | 再約 1–2 週 |
| M3 可攜性擴充 | 先第二 runtime／target，再第二 producer；驗證獨立採用、drift 與重疊 evidence | 每項另估，先保留各 1–2 週驗證窗口 |

首例可用動態契約的 structured-data query：來源 run 查舊欄位失敗，inspect current contract 後成功；reflector 提出有條件的 lesson，獨立核准後供後續 Agent 使用。固定契約、資訊不足、來源撤回及無 lesson baseline 都要驗證。當前本地示範使用確定性 template extractor 與 scripted runtime；它不是上述真實 pilot 的完成結果。

M3 才加入 Project B／另一框架及 harness comparer。另一 target 即使可讀同一 revision，也要獨立評估／採用；B 不適用或停用不改動 A 的採用狀態。

20–30 組代表性 task pairs、數個 task families 及多 seed 只先探索失敗模式；不足以自動宣稱統計顯著。最低品質、負遷移與成本門檻由 owner 事前定義，不設定跨場景通用提高百分比。完整工作拆分與 failure matrix 見 本頁第18節與附件「全流程實作審查」。

## 15. 治理與維護責任

| 角色 | 主要責任 |
| --- | --- |
| Producer／reflector owner | 提案來源與 evidence 完整性 |
| Registry／platform owner | 身分、不可變版本、授權、可靠性與交換相容 |
| Project／App owner | 本地 adoption、scope、成本及 rollback |
| Evaluator owner | 指標、測試集、版本與評估公正性 |
| Composer owner | 選取、衝突、渲染、budget、receipt與cache失效 |
| Runtime／adapter owner | context 對應、工具執行權、usage 真實性 |
| Source owner | 可使用及分享的來源邊界、撤回與保存政策 |

技術護城河應先以四件事證明：來源可追溯、跨場景適用判斷可解釋、組裝與實際使用可觀測、錯誤／撤權經驗可及時停止供應。專利式新分數或複雜 graph 並非第一版必要條件。

## 16. 交付狀態與剩餘決策

已交付的是 Proposed 設計、JSON Schema、synthetic examples、本地 reference validator／resolver／composer／producer、單行程 FastAPI ASGI 整合示範、官方原碼機制測試與可重跑結果。當前實測數量見 VALIDATION\_REPORT；它們不是已部署 API、正式 PDP／持久 DB 整合、真實 LangGraph／ADK Adapter 或已證明的業務成功率。

採納前仍需決定：首個 task profile與 owner、目標 evidence resolver、binding approval policy、真實模型及環境、pilot 成本上限、代表性 task streams 與受保護 holdout。這些不阻擋目前協議檢查與工程原型。

正式採納需經 Proposed ADR 與既有 Feature／Release 流程。本研究頁作為 lessons 協議的主要維護位置，Knowledge Factory 綜整頁保留摘要連結，避免平行維護多份規格。

## 17. Producer 場景、共同入口與組合方式

本節於 2026-12-09 補入；為 Proposed 接入設計，維持四種核心紀錄與既定 consumer gate。

### 17.1 設計決定

**三者的架構角色分開，lessons 的交換、治理與消費契約統一。**

Agent Lake 是執行資料及其分析運算的底座；Harness² 與 WikiSkill 是兩種可運用這些資料的進化方法。KP 用方法專屬的 producer profile 接住各自產物，再把符合 lesson 定義的內容送入共用 Registry。Harness／skill 的可執行產物、wiki 投影、原始 trace 與評估報告繼續保持各自型別。

這三者可以組合，也可以獨立接入；沒有規定每個專案必須依序安裝三套系統。共用 Registry 不要求共用模型、演算法、reward、資料庫或一個全域 active 狀態。

### 17.2 原版涵蓋程度與本次補強

| 部分 | 原版實際狀態 | 本次補強 |
| --- | --- | --- |
| Harness² | 已列研究矩陣，核對固定原碼，支援 origin.method／evidence refs；尚無獨立 ingress contract | 定義 experience、harness tree、probe report 的分流及映射 |
| Agent Lake | 只列為 trace／evidence 的外部持有者 | 核對官方架構、LangSmith Run／Feedback、快照與修訂語義；補 trace producer profile |
| WikiSkill | targets=skill 與 optimizer\_input 可承接概念，但未完成專屬映射 | 核對論文三層模型、演化 gate 與 Google 組織下游實作；補 wiki／skill／report 分流 |
| 共用入口 | POST /v1/lessons 的概念契約 | 新增 ProducerSubmission envelope、來源 manifest、批次／重送／產物主體檢查與合成案例 |

因此，原版可以說「格式留有接入空間」，不能說「三種 producer 已完整支援」。本次的 reference kit 仍是本地接入機制示範；真正 LangSmith、Harness² runner 與 WikiSkill workspace connectors 尚待整合。

### 17.3 同一張架構圖中，三者放在哪裡


![klip_producers](../experiments/klip-reference/diagrams/klip_producers.svg)

[互動／原始 HTML](../experiments/klip-reference/diagrams/klip_producers.html)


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

#### 17.3.1 執行節奏與變更衝突

KP 建議共用 orchestration 基礎設施，分別定義工作流程與預算：

| 工作 | 建議節奏 | 決策重點 |
| --- | --- | --- |
| Trace 收集／feedback 修訂 | 隨執行持續進入，分析可非同步 | 快照完整性、延遲結果及來源去重 |
| Harness² task-level 改善 | 可能位於當次任務關鍵路徑 | 明確限制 probe／token／時間預算，記錄未改善也消耗的成本 |
| Harness² 跨任務經驗整理 | 可於任務後進行 | 保留領域與模型／工具相容範圍 |
| WikiSkill 演化 | 通常作為獨立迭代工作 | 固定 task split、skill-set baseline、evaluator 與 gate |

這是 KP 部署建議，不將上游研究鎖定成唯一同步或非同步模式。共用 Temporal 等執行基礎設施也不代表要把三者串成每次請求必經的長流程。

Harness² 與 WikiSkill 若同時修改同一 skill／harness asset，應各自在 pinned parent 上產生候選分支，經資產的 CAS／合併／驗證與發布流程序列化採用。Lesson Registry 只接收經驗，不替兩個 optimizer 裁決程式合併；不能以最後寫入者直接覆蓋技能。這是後續 artifact deployment integration 的 gate，未宣稱本地 ingress 已實作真正部署。

#### 17.3.2 三個維度必須獨立

| 維度 | 回答的問題 | 例子 |
| --- | --- | --- |
| Production method | 怎麼得到這項結果？ | trace reflection、Propose–Probe–Compose、wiki-guided skill evolution |
| Output asset type | 結果到底是什麼？ | lesson、trace、skill、harness patch、wiki page、evaluation report |
| Consumption purpose | 誰在什麼情況下使用？ | executor\_guidance、optimizer\_input、curator\_input、evaluator\_input |

例如，同一個 WikiSkill 流程可以產生供 optimizer 使用的 lesson，也可以產生供任務 Agent 執行的 skill。Producer 名稱不直接決定所有結果的消費模式；每個產物需要自己的語義與規則。

### 17.4 方法專屬的 producer profiles

| Profile | 來源／觸發 | 原生產物 | 適合成為 LessonRevision 的部分 | 必須另外保存 |
| --- | --- | --- | --- | --- |
| trace\_reflection | 已結束或明確標記不完整的 trace batch；新 feedback、反覆失敗、人工修正 | Run、Feedback、issue cluster、分析摘要 | 有條件的失敗模式、成功策略、下一次可採取的做法 | 原始 trace／feedback 快照、查詢篩選、未解決根因、獨立事件關係 |
| harness\_comparison | task-level／harnessing-level 搜尋完成，候選選擇或不採用 | cue／lesson／evidence／confidence、選中 harness tree、probe／比較資料 | 何時選哪類 harness 改變，以及可檢驗的適用邊界 | baseline／candidate 完整樹版本、組合關係、probe 條件、未選中方案與理由 |
| wiki\_skill\_evolution | wiki pattern 更新、技能 proposal、validation gate 結束 | pattern pages、logs、skill-impact、[SKILL.md](http://SKILL.md)／[PURPOSE.md](http://PURPOSE.md)、skill-set snapshot | pattern 中可獨立檢驗的經驗；失敗嘗試得到的有界教訓 | wiki 修訂、技能套件、來源 pattern 關係、整個被評估 skill set、gate report |

這三個 profile 名稱由 KP 提案定義，不冒稱為上游標準。每個 profile 可以有不同 extractor、prompt、模型與 evaluator 版本，但需要滿足相同接入邊界。

#### 17.4.1 Agent Lake：資料與分析底座，具體 extractor 才是 lesson producer

[LangChain 官方 Agent Lake 說明](https://www.langchain.com/blog/the-agent-lake)將執行 traces、outcomes 與分析運算放在同一架構。KP 的合理接法是先取得授權 evidence snapshots，再由特定版本的 extractor 提出 lessons。

本次核對 [LangSmith SDK 固定版本](https://github.com/langchain-ai/langsmith-sdk/tree/290f06a628dffb2ca690e389dc48b629f5623312)發現：

- `Run.outputs` 是任意輸出資料，不能直接當作標準 lesson。
- `Run.session_id`／`Feedback.session_id` 在此 SDK 指 project ID。Adapter 不得將其誤映射為 conversation／thread；來源缺失時記 unknown。
- 同一 Feedback ID 可以被更新。抽取時要固定 payload、digest、observed\_at、上游 modified\_at；內容改變是 evidence 修訂，不是多一次獨立成功。
- root trace、child span、feedback 可能描述同一次執行。不能靠筆數堆高 confidence。

`producer_id` 應指具體 extractor 的身分；Agent Lake／LangSmith 是 source system，傳輸 adapter 又是另一個身分。這三者都保留，不能用 publisher 的名字覆蓋實際 producer。

延遲 feedback 可啟動新的 extraction／assessment 作業，仍固定讀新快照；不能悄悄改寫既有 LessonRevision 的 evidence。抽不出可用 lesson 時，可以合法輸出零條 lesson，保存未能歸納的原因。

原碼與快照映射詳見 Agent Lake audit（見本頁附件或交付套件）。

#### 17.4.2 Harness²：經驗與可執行 harness 同時保留

[論文](https://arxiv.org/abs/2610.14224)區分 task-level 與 harnessing-level recursion；[固定 library.py](https://github.com/google-research/harness2/blob/6868817518876de8fd170c6a8354daca273b6191/harness2/core/library.py)保存 adopted harness 的完整 component tree 與 [EXPERIENCE.md](http://EXPERIENCE.md)。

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

#### 17.4.3 WikiSkill：wiki 知識、lesson 與 skill 有不同生命週期

[WikiSkill 論文](https://arxiv.org/html/2608.27454v1)區分 immutable raw traces、持續累積的 wiki 與 executable skills。Wiki patterns 是 lesson 的可能來源，整頁 wiki 不保證只包含一個可交換命題。

KP 的映射：

- `wiki/patterns/*`：抽取或核對 0..N 個原子 lessons；保留 page revision 與原始 trace lineage。
- `wiki/logs.md`：演化歷史，不把每段迭代摘要自動當 lesson。
- `SKILL.md`／`PURPOSE.md`：技能資產及 motivating patterns 關係，獨立版本與部署。
- `skill-impact.md`：來源 gate 的歷史報告；評估對象是候選 skill-set snapshot，而非自動證明所有 motivating patterns。
- wiki 的 patch：adapter 先對 pinned base 重建完整頁面／候選，再提出完整 immutable LessonRevision。Ingress 不直接執行任意 Markdown patch。

**技能被拒絕或回滾，仍可能留下有用的失敗經驗。** 同樣地，wiki 繼續保留，並不代表裡面所有推論已經通過驗證。來源 gate、lesson assessment 與目的端 adoption 是三個不同判斷。

論文在演化過程限制 inference agent 直接讀 wiki，並讓 optimizer 使用累積知識。因此 WikiSkill profile 的研究筆記通常先走 `optimizer_input`／`curator_input`；轉成 `executor_guidance` 需要另行整理適用條件與驗證。不能由 Composer 把整個研究 wiki 塞入任務 prompt。

**對應 GitHub 的驗證邊界**

本輪沒有確認到論文作者的完整實驗 repository。已確認並執行的是 **GoogleCloudPlatform/knowledge-compiler 的 WikiSkill 下游實作**，固定 [commit ed9b6f1](https://github.com/GoogleCloudPlatform/knowledge-compiler/tree/ed9b6f137893aa6dbca294ed374799a4289f5bca)。這兩者分開標示。

其 [wikiskill\_eval.py](https://github.com/GoogleCloudPlatform/knowledge-compiler/blob/ed9b6f137893aa6dbca294ed374799a4289f5bca/scripts/wikiskill_eval.py)做的是文字 required／forbidden pattern、frontmatter、大小與 isolation 檢查。本次 8 個原始函式案例重複 3 次，共 24 次得到一致結果；包含同分且全數通過仍 ACCEPTED、總分增加卻出現舊案例 regression 時 REJECTED。這與論文的 task rollout validation gate 有實質差異。

這正是協議要記錄 evaluator 與 gate policy 的原因：`ACCEPTED` 只是該 evaluator 的結果，不能轉成 KP 的 active。實測沒有呼叫模型，沒有重現論文 benchmark，也沒有部署 skill。完整結果見 WikiSkill audit（見本頁附件或交付套件）。

### 17.5 統一的是 ProducerSubmission，不是所有上游演算法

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

#### 17.5.1 共同規則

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

#### 17.5.2 上游 evidence/report 的最小語義

Evidence catalog 應保留來源 ID、immutable snapshot ID／digest、時間、root execution／attempt、資料 split、原始 metric 定義、evaluator／gate policy 版本、baseline／candidate 主體、授權依據與來源 lineage。這些可由現有 trace／artifact／evaluation 服務持有，不強迫全部複製到 LessonRevision。

來源自報 `accepted`／`confidence`／`trigger_count`／`helpful` 不能共用一個分數欄位排序。即使能正確解析數字，也不代表可比較：人工票數、文字檢查通過數、任務成功率與 probe 偏好是不同量測。

evidence\_refs使用immutable snapshot URI；同URI不得重新綁定另一版本。上游feedback／report修訂需要新snapshot URI，catalog保留原entity/version關係，再新增Assessment或觸發重評；不得悄悄改變舊版lesson的觀察事實。真正部署的 artifact 版本也需要 runtime 回報，不能拿 proposal 版本代替實際執行版本。

### 17.6 與 Context Composer 的銜接

Producer profile 管理「如何把原生資料變成有語義的候選」；Composer 管理「目前的消費者可以使用哪些已採用內容，以及如何組裝」。兩者透過共用 LessonRevision 接合。

| 產物 | 典型消費者 | 組裝方式 |
| --- | --- | --- |
| 已核准且適用的操作經驗 | 任務 Agent | executor\_guidance，符合 task\_start／before\_tool 等 trigger |
| Harness 比較經驗、失敗 intervention、wiki patterns | 進化器／curator | optimizer\_input／curator\_input，保留條件、比較主體及可授權展開的 evidence |
| 待審候選 | 審閱／評估流程 | 獨立授權的 review channel；不能透過變更 mode 繞過正式 resolve |
| 已發布 skill／harness | Runtime 的資產載入器 | 固定版本與能力／部署授權；不把可執行套件當一般 lesson 文字 |
| 原始 trace、標籤答案、evaluation report | 有權的 reviewer／evaluator | 按目的讀取，避免 holdout 或內部評分洩漏到任務 context |

因此，一個 lesson 可以來自不同方法，但消費端不需要讀懂三套 repository 的原生檔案布局。它依條件、依賴、目標採用、mode／trigger 與當前權限處理。方法特有且會影響適用性的資訊，須放進有版本的 profile 或 required extension；不能偷偷藏在 Composer 不會檢查的 optional metadata。

### 17.7 可以怎麼組合使用

**A. 最小接入：先把 production traces 變成可用經驗**

Agent Lake／既有 trace store → 固定 batch → reflector → LessonRevision candidate → 本地評估及 binding → Composer → runtime 使用回報。這條鏈先驗證 producer 與 consumer 共通契約，不必先導入完整技能演化。

**B. Harness² 使用經驗，也回寫新的經驗**

Harness² 以 optimizer 身分讀取適用 lessons，對當前任務產生候選 harness；再以 producer 身分提交 experience、完整 harness snapshot 與 probe reports。Producer 與 consumer 是當次角色，同一系統可以同時扮演兩者。

**C. WikiSkill 累積知識並產生 skills**

Wiki Maintainer 從授權 traces 與既有模式持續整理知識；Skill Proposer 使用這些知識產生技能；evaluation gate 決定技能是否留下。可交換的 patterns／失敗教訓另以 lessons 提交，之後可供其他進化器使用。

**D. 三者整合**

Agent Lake 承接共同 traces；Harness² 與 WikiSkill 分別處理 harness 與 skill 改善；KP Registry 管理有條件的共用經驗、證據與採用；Composer 按角色把經驗送回進化器或任務 Agent。某次技能改進可以成為後續 harness 的一個組件，但「技能在來源驗證通過」不自動保證整個組合在目的專案有效。

第一個pilot先一個真實producer＋一種task profile＋一個真實runtime。閉環可靠後，先加第二runtime／target，再加第二producer，分開驗證可攜性、方法互通及重疊證據。三種合成profile的完成狀態不代表三套真實connectors已完成。

### 17.8 對應的驗收，而不是只檢查能寫入 JSON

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

### 17.9 原始資料與驗證範圍

- [Agent Lake 官方架構](https://www.langchain.com/blog/the-agent-lake)；[LangSmith Run／Feedback 原碼](https://github.com/langchain-ai/langsmith-sdk/blob/290f06a628dffb2ca690e389dc48b629f5623312/python/langsmith/schemas.py)；[Feedback 修訂原碼](https://github.com/langchain-ai/langsmith-sdk/blob/290f06a628dffb2ca690e389dc48b629f5623312/python/langsmith/client.py#L8620-L8677)。本輪為文件與固定原碼查核，沒有真實帳號整合。
- [Harness² 論文](https://arxiv.org/abs/2610.14224)；[官方 experience library 原碼](https://github.com/google-research/harness2/blob/6868817518876de8fd170c6a8354daca273b6191/harness2/core/library.py)。沿用已固定來源與 shape-gate 實測，不重複計算為新 benchmark。
- [WikiSkill 論文](https://arxiv.org/html/2608.27454v1)；[GoogleCloudPlatform 下游 evaluator](https://github.com/GoogleCloudPlatform/knowledge-compiler/blob/ed9b6f137893aa6dbca294ed374799a4289f5bca/scripts/wikiskill_eval.py)。本輪原始函式實測對象是下游 helper，沒有宣稱重現作者完整實驗。
- Producer profile audits（見本頁附件或交付套件）；本次驗證報告（見本頁附件或交付套件）；核心與 consumer 契約仍見 完整提案（見本頁附件或交付套件）。

### 17.10 Producer 補充附件與已執行結果

最新完整reference測試95／95通過：35 core、21 consumer、29 producer、10 ASGI integration；四份JSON Schema與20份JSON examples的對應檢查通過。H²與WikiSkill合成案例另確認artifact/report經ingress→core→optimizer保留。WikiSkill下游helper先前8個案例各跑3次的24次結果仍獨立保存，沒有當作本輪重跑或Agent效益。單行程整合使用demo principals、memory state及scripted context-slot probe；真實connectors、PDP／DB、模型效果尚待驗證。


[Producer共同契約與必要provenance擴充](../experiments/klip-reference/PRODUCER_CONTRACT.md)



[ProducerSubmission JSON Schema](../experiments/klip-reference/schema/producer-submission.schema.json)



[Producer入口已執行29項結果](../experiments/klip-reference/producer_test_results.json)


## 18. 全流程實作 review：從來源到 Agent Consume

**審查結論：架構可實作，第一個交付以單一真實閉環驗收。** 保留四種交換紀錄、方法專屬producer與共同Registry／Composer；補齊模組間的來源身分、目前有效性、發布指標、實際runtime輸入及可信回報。

本輪完整reference為95／95 PASS（35 core＋21 consumer＋29 producer＋10 ASGI integration）。另外用run\_[walkthrough.py](http://walkthrough.py)實際走過11個HTTP階段：來源run固定為urn\:demo\:source-run:1，已入庫revision為urn\:demo\:revision:1，消費run另為urn\:demo\:run:1。Candidate不供應；獨立demo review後同一revision進runtime slot；支持撤回後舊packet拒用、舊slot清空。11階段不是11個任務效益樣本。

本地示範使用真實FastAPI request handling，但principal、policy、memory stores、時間、tokenizer及runtime均明示demo。Template extractor與scripted dictionary tool不理解lesson語言，沒有LLM呼叫；TaskOutcome目前保存工具觀察，不是企業task verifier已完成。真實PDP、持久DB、框架hook及業務成效仍待接入。


![klip_walkthrough](../experiments/klip-reference/diagrams/klip_walkthrough.svg)

[互動／原始 HTML](../experiments/klip-reference/diagrams/klip_walkthrough.html)


### 18.1 每一站的輸入、輸出、責任與失敗處理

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

### 18.2 已修正的跨模組缺口

| 問題 | 實際影響 | 本輪處理 | 正式部署仍需完成 |
| --- | --- | --- | --- |
| 入庫有 evidence 版本，核心 `evidence_refs` 卻只有 URI | 同 URI 在下一次 run 換版本後，舊 lesson 的觀察基礎可能被換掉 | URI 定義為 immutable snapshot ID；Inbox 原子保存 URI→version pin，混用版本拒收 | 持久 Evidence Catalog、原文取得／digest 核對、來源修訂及撤回事件 |
| `resolve` 原先漏查 evidence 引用授權 | 來源仍可讀時，證據引用已撤權也可能繼續出現在 context | 把 evidence\_refs 納入目前派生使用及 metadata 授權檢查 | PDP 明確區分派生使用權、metadata 可見權、原文讀權 |
| wrapper 的 artifact／report 在入核心後可能遺失 | optimizer 只拿到文字，無法知道評估的是哪個 harness／skill 組合 | 必要的 `artifact-provenance` extension 保留固定產物、報告及 subject，支援可信解析 handler | 各原生 connector 的 artifact/report catalog 與權限串接 |
| Python 結構比較把 `true` 與 `1` 視為相等 | 同 ID 內容替換可能改變 applicability，卻被當作同一 revision／packet | 嚴格 JSON 比對，區分布林與數值；拒絕非有限數值 | 其他語言用同一套 conformance cases，不能直接用語言預設 equality |
| 非核准者仍可能操作停用狀態 | 可讀某 App 的呼叫者可能改變他人採用狀態 | 新增 server-owned `can_manage_state`，狀態變更明確授權 | 接到實際身分、委派及 App owner 權限 |
| Assessment 只在第一次 activation 時核對 | 評估撤回後，舊 active binding 仍可能被供應 | 整合示範加入目前有效性權威，resolve／consume 查有效採用 | 持久 validity log、可信反證／政策變更規則、影響範圍 |
| 新舊 binding 沒有單一「目前採用」指標 | 同一 lesson 的互斥版本可能並存；舊 packet 難以失效 | 整合示範加入 lineage 範圍的 ServingSlot 與 generation／CAS | 資料庫交易、競爭發布測試、重新核對後的 rollback |
| `compose`／`consume` 回文字就可能被當作已使用 | 無法證明文字進到實際 runtime input，也可能殘留上一個 step | 明確 context slot、先清除再驗證、實際提交後才產生 exposure receipt | 真實框架的 request interception、thread 重建及模型 dispatch 邊界 |
| 零 lesson 的 baseline 無法放入 UsageEvent | A/B/C 比較會漏掉沒有 lesson 的失敗或成本 | TaskOutcome／ExperimentRun 另外保存零 lesson 結果 | 統一 task verifier、成本與實驗資料管線 |

串接審查另重現並修正：較早的baseline／前一個injection結果可被錯掛到目前packet、failure可自報success；以及略過refresh直接走tool時可能殘留舊文字。現在outcome綁實際injection／packet／step並核對server觀察，tool boundary先清slot再重驗；工具執行權另外核對。

### 18.3 四種交換紀錄外的營運資料

| 營運資料 | 主要責任 | 是否變成新的通用 lesson record |
| --- | --- | --- |
| ProducerRun／Inbox receipt | 固定來源 batch、extractor 版本、attempt、重送結果 | 否；工作及接入狀態 |
| Evidence Catalog | immutable snapshot、原始 entity/version、digest、授權及有效性 | 否；引用解析與來源權威 |
| AssessmentValidity | 當前可接受性、撤回／更正原因、generation | 否；不可變評估外的治理狀態 |
| ServingSlot | 某 target／environment／lesson lineage 目前選中的 binding | 否；採用發布指標 |
| Packet issuance／runtime receipt | 封包原始快照、實際 context bytes、run／invocation、觀測基礎 | 否；短期交付及稽核資料 |
| TaskOutcome／ExperimentRun | 包括零 lesson 在內的任務結果、成本、arm、verifier | 否；評估證據，必要時被 Assessment 引用 |
| Outbox／invalidation jobs | 可靠事件發布、投影更新、撤回與清除進度 | 否；執行基礎設施 |

這些是服務的狀態與證據，不代表必須各建一個微服務。核心Assessment schema尚無通用更正關係欄位；以Registry validity log關聯撤回／更正。ServingSlot的adoption group應為同lesson lineage／明確替代群，不能把整個task family限制成只能使用一條lesson。

Evidence URI固定一個快照版本；資料修訂用新URI。Harness／skill的歷史比較產物保留於required artifact-provenance extension，不能一律當作必須安裝的dependencies。Unknown handler或當前metadata／derived-use權限不足時拒用。

### 18.4 真實整合與排程

先鎖定一個producer、一種profile、一個runtime；再加入第二runtime／target，最後第二producer。第14節已取代原本兩週雙producer、雙runtime的過度安排。有既定identity／PDP、部署及任務owner的前提下，M0約2–3工作天、M1兩位工程師約2–3週、M2再約1–2週；這是估算而非已驗證工時。

抽取品質、contract conformance、真實runtime/service integration、task effectiveness分四個gate。Baseline／空packet也保存TaskOutcome與全部成本；實際模型採用及效益另做等預算A/B/C。來源撤回無法抹除模型已接收的文字，需要真實runtime的取消／重建context或tool/output gate策略。

### 18.5 可重跑交付

```bash
python -m pip install -r requirements-integration.txt
python run_validation.py
python run_walkthrough.py
```


[全流程實作審查：完整責任、失敗矩陣與驗收](../experiments/klip-reference/IMPLEMENTATION_REVIEW.md)



[必要Artifact與Report Provenance擴充Schema](../experiments/klip-reference/schema/producer-provenance.schema.json)



[95項測試、四份Schema與Examples檢查結果](../experiments/klip-reference/conformance_results.json)



[10項ASGI整合案例與精確限制](../experiments/klip-reference/walkthrough_results.json)



[11個連續HTTP階段、固定Revision與Runtime Receipt](../experiments/klip-reference/walkthrough_trace.json)


## 19. 精簡方案驗證：可行範圍、實際修復與維護缺口

日期：2026-12-09（Asia/Taipei）。狀態：Proposed／本地可行性驗證，不改動KP release scope或正式資料庫選型。

### 19.1 判定與實體收斂

一個中央Lessons模組可保留必要生命週期，不需把Registry、Evidence、Validity、ServingSlot及Composer各自部署成微服務。本次B版本獨立使用SQLite，未import舊Python engine，只重用核心及submission兩份JSON Schema。四張表為records、runs、adoptions、receipts；評估／採用相關寫入同一交易，runtime清除則另行commit，後續失敗不能復原舊context。

精簡來源是固定structured-query profile、固定trace template與executor guidance，並暫不支援portable packet、artifact／optimizer profiles、任意語義合併及自動汰除。舊DemoService本來已集中policy，不能把新增facade或減少caller callbacks當成維護改善證據。

### 19.2 已執行與未執行

| 驗證 | 結果 | 可支持的範圍 |
| --- | --- | --- |
| 完整reference回歸 | 95/95；4 schemas、20 examples | 原baseline保持不變 |
| 19個相同service情境，A/B各執行一次 | 38/38 | 未採用不供應、撤回、版本CAS、清slot、run／step／receipt關聯、tool grant、outcome去重 |
| 獨立SQLite及反例suite | 19/19 | 5次新Python process、F1/F2/F3、兩connection CAS、receipt DB failure、同instance並行修正 |
| Adapter擴充suite | 6/6；4組正向source×runtime、2組missing context | 同一固定profile下不同資料shape的管線相容 |
| 原生producer identity／raw snapshot binding | UNSUPPORTED，G16僅部分完成 | 目前只保存canonical trace，不能當作原生connector |
| 真實Agent SDK、LLM、任務提升、長期維護工時 | NOT EXECUTED | 不宣稱production ready或成本下降 |

所有執行命令通過，不代表16個gate全部通過。Required artifact／未知extension／optimizer輸入的「拒絕行為」通過，這些功能本身仍未支援。

### 19.3 實際發現及修正

- 初版Assessment宣稱3個checks卻未執行，已改為真的執行正反案例並保存immutable evaluation evidence；此為contract test，不是任務收益。
- 加入target-scoped reviewer與局部assessment撤回，另一target不受影響。
- 支援同profile的多個lesson lineage，更新一條只切換其自己的current adoption。
- 每次最多4條完整lesson、8,192 UTF-8 bytes；cached delivery重查限制。這不是模型token budget，排序亦不是relevance ranking。
- 受控反例發現clear與後續work之間可被同instance concurrent refresh插入。以既有RLock涵蓋完整runtime call修正，保存600行舊source、before/after結果、獨立反例及18行實際diff。
- 每個DB仍只能有一個active runtime-owning service instance/process；跨instance／多程序runtime ownership未支援。兩connection的adoption CAS不能外推為分散式runtime鎖。

### 19.4 維護演練與G16缺口

原始擴充實際新增source\_[b.py](http://b.py) 38行、runtime\_[b.py](http://b.py) 30行，保留完整diff；當時既有adapter及核心未改，未增加dependency、資料庫或部署單位。後續audit確實修改核心，因此「零核心改動」僅描述該次mapping擴充，不能套用到整輪驗證。最終核心另重跑全部案例。

最終service為618行（另5行package export），原reference四個模組1,340行；功能及transport／持久性不同，不能換算維護成本百分比。沒有測量工程工時。

兩個source mapping都呼叫produce(trace=normalized\_trace)，使用共同demo source ID。原始native source identity、每次raw snapshot及其到canonical input的持久綁定未完成。Agent Lake／Harness²／WikiSkill保留各自producer profile／adapter責任；artifact語義不能去掉metadata後假裝共用。G16因此維持部分完成。

### 19.5 真實pilot前的下一個驗收

1. 接一個真實trace producer：固定native source、raw snapshot／版本／digest、抽取方法與canonical evidence，驗證重送及撤回。
2. 接一個真實runtime hook：實際model/tool dispatch的context替換、真實tokenizer、checkpoint／取消與單run ownership。
3. 用保留任務與相同預算比較無lessons與精簡lessons，包含零lesson失敗及成本；再判定是否需要自動consolidation／淘汰。

Retention／compaction、資料庫遷移與備份、正式PDP、吞吐量與多程序協調仍未驗證。優先採用單一backend模組的受限integration spike，完整企業上線及長期成本判斷保留。

最終核心SHA-256：`17d92f828c75972d47f5604e92ea52097af068845d3bcb697e6a595e9b0dab66`。可重跑kit提供`python run_validation.py`，在臨時副本執行，保留原baseline與歷史失敗。


[精簡方案完整驗證報告：結果、修正、維護判斷與未完成項目](../experiments/klip-minimal/KP_Lessons_Minimal_Validation_Report.md)



[16個驗收Gate的分項狀態；未支援與未執行不計為成功](../experiments/klip-minimal/gate_status.json)


## 20. 主管版說明：把 Agent 執行經驗累積成可治理的企業資產

主管說明｜2026-12-10  
依據：2026-12-09 本地實作與驗證結果。提案狀態：Proposed。

### 建議決策

**以單一 Lessons 模組，針對一個企業任務啟動受限試點；依實際任務收益與維護成本，再決定擴大範圍。** 第一階段接一個真實經驗來源及一個 Agent，納入既有 KP 架構。這項建議尚未改動既定產品 release。

### 為什麼值得做

KP 已規劃讓人與 Agent 使用企業知識；Lessons 再把執行過程中有效的做法、失敗原因及適用條件保存下來，讓後續任務有機會重用。目標是減少重複試錯與人工修正，並留下可追溯的改善紀錄；這些效益需由真實任務量測。

核心原則是：**經驗可以共享，各專案分別決定是否採用。** 在 A 專案有效，不會自動成為 B 專案可用的規則；來源失效或評估撤回後，後續供應必須停止。

### 第一階段做什麼

| 能力 | 管理上的作用 |
| --- | --- |
| 經驗收集與評估 | 保存來源、版本及適用條件，區分待驗證建議與已採用經驗 |
| 執行時供應 | Context Composer 在任務當下選取有權限、仍有效且適用的經驗，控制輸入量 |
| 結果回收與撤回 | 記錄實際供應及執行結果，錯誤或過期經驗可停止使用 |

這些責任先由同一模組集中實作。Agent Lake、Harness²、WikiSkill 後續可沿用共同的經驗管理契約；它們各自產生的 trace、harness 或 skill 仍需要專屬接入處理，本次未完成其原生接入。

### 已驗證到哪裡

本地原型已走通產生候選、獨立採用、執行時供應、結果關聯與撤回，並通過版本隔離、權限邊界、故障重送及持久性檢查。新增第二種資料與 runtime 格式的演練，也能沿用中央規則。過程中找到並修正評估未實際執行、權限過寬及並行空隙等問題。

目前足以支持「受限範圍可用精簡實作承接」的判斷。真實來源證據接入、Agent SDK／模型消費、任務收益及長期維護工時仍待驗證；原型也尚不支援多個 runtime 執行實例同時共用資料庫。自動合併與淘汰策略留待後續實驗。

### 試點如何決定是否擴大

選一個可重複、能明確判定成敗的企業任務，由任務負責人先定義驗收門檻，再以相同模型與預算比較有、無 Lessons 的結果：

- **有效：** 任務成功率、重試次數、人工修正量是否改善。
- **划算：** 執行成本、時間及維護工時是否在可接受範圍。
- **可控：** 來源可追溯、跨專案不誤用、失效經驗能及時停止供應。

通過後再擴第二個任務或來源；若收益不足，先修正經驗品質與供應方式。投入範圍與擴張依據因此保持清楚，不以測試通過數推定商業成效。

### 45–60 秒口頭說明

> 我們希望讓 KP 除了提供企業知識，也能累積 Agent 執行任務得到的經驗，讓後續任務減少重複試錯。這次已把方案縮成一個中央模組，並驗證候選產生、專案採用、執行時供應及失效撤回的本地流程可以運作。關鍵是經驗可以共享，但各專案要獨立決定是否採用。目前還沒證明真實任務收益或長期維護成本，因此建議下一階段只選一個企業任務，接一個真實來源與一個 Agent，在相同預算下比較成功率、人工修正和成本，再決定是否擴大。

依據：第19節精簡方案驗證、完整驗證報告與16個gate分項結果。主管版為既有Proposed研究的衍生摘要，沒有新增release承諾。

## 21. 2026-12-10 研究增量｜Evidence-aware Context Pack（Proposed）

原結論：第19節的固定 profile、4 lessons / 8,192 UTF-8 bytes 是本地上限，非真實 tokenizer 或 relevance ranking；G16 native identity/raw snapshot 仍未完成。維持四核心紀錄、中央模組及一個真實來源＋一個 runtime hook 的先行試點。

新證據：[Can Your Agent's Memory Find the Answer? Introducing recall-eval](https://app.notion.com/p/4312cf37e09d8122a389fbb7c84fa989) 的 coding trace 中，BM25 top30 漏失19–33%答案，exchange framing 增加15–30 pp found@8；工具針對該集調校。[HarnessTax: How Much Does the Harness Matter for Coding Agents?](https://app.notion.com/p/4312cf37e09d81a685f7c49d7e1a847f) 顯示反覆輸入的工具／context 成本不可忽略。[Introducing LangSmith Managed Agents](https://app.notion.com/p/4312cf37e09d81ba9690e5abcd810c31) 將 Deep Agents、Agent Server、Context Hub、memory、auth、tracing 與改善候選產品化；仍屬官方主張。這些證據補強 Composer 需分離檢索單位、實際消費單位及成本觀測，不新增協議欄位或產品 Feature。

### Proposed Design & Visual Research Assets


[互動 HTML 附件（保留於 Notion；同節 Mermaid 原始碼見下方）](https://app.notion.com/p/4312cf37e09d81af91c1da3663ac955a?pvs=204)


Mermaid Source

```mermaid
flowchart TD
 S["Native snapshot: source ID/version/digest"] --> A["A: single-message BM25"]
 S --> B["B: hybrid typed block"]
 S --> C["C: hybrid + exchange expansion"]
 A --> G["Per-block ACL/version/scope; same payload token budget"]
 B --> G
 C --> G
 G -->|authorized| D["Composer / real dispatch + per-call cost receipt"]
 G -->|denied or unresolved| X["Exclude expansion / recheck"]
 D --> E["Independent recall, citation, task utility, full cost, ACL regression"]
```

PoC：固定同一 lesson revision、source corpus、模型、topK 與 payload token budget，避免把 evidence recall 改善算成 lesson utility。比較 A single-message BM25、B hybrid typed block、C B+exchange expansion；每個展開 block 重新執行來源 ACL／版本核對，無權不展開，不丟掉必要適用條件與例外。量測 pre-rerank Recall@30、found@8、MRR、payload tokens、citation accuracy、Pass@1、全成本/成功、scope mismatch、過期誤用與 ACL regression。相同 token budget 不代表相同候選數；記錄截斷及拒絕原因。先驗證 native evidence binding、dispatch hook、真實 tokenizer，再決定是否需要 typed block retrieval 或 exchange expansion。此實驗不在現階段增加服務或 schema。

外部產品責任：Managed Agents 的 dreaming 或 Engine PR 是來源／改善候選，不能直接當成已採用 lesson；需要確認目標專案、evidence identity、實際 dispatch 及採用治理。持續追蹤 runtime 的 durable state、隔離、撤權、成本，尚未接入，不假設 Temporal 等價。首輪實驗範圍不變。

## 22. Harness² 原生 demo → KLIP：實跑轉換與反例修復

日期：2026-12-10（Asia/Taipei）。狀態：研究實驗／Proposed。完整程式、原始輸出與重跑入口：[Harness² 原生 Lessons 轉換實驗](https://github.com/sylcjl/kp/tree/main/docs/90-research/experiments/harness2-conversion)。

本次實際執行官方固定 commit `6868817518876de8fd170c6a8354daca273b6191` 的 credential-free demo，使用 `--k 1 --mode parallel`。42 份上游檔案逐一核對 Git blob SHA，未修改原碼。2 個預設帳本任務、8 次真實 Python 執行、8 次 scripted editor／reflection calls、0 次模型呼叫；兩筆 signed sum 分別由 base 的 105.25、35.50 修正為 85.15、20.25。

產出並轉換 2 份原生 experience，保存 2 條候選 LessonRevision、2 份完整 harness artifact、2 份 optimizer context packet。兩條候選有不同來源 lineage，但只有 1 種 recommendation；未自動合併或累加可信度。

### 22.1 實際要轉換的內容

| Harness² 欄位／產物 | 本次轉換 |
| --- | --- |
| cue | 保留原文；新增受限 ledger profile，對應 task.family、signed_all 語義、has_mixed_signs=true 與指定 component。混合正負號條件由 CSV 計算，false／unknown 不供應。 |
| lesson | 原文成為 recommendation，cue＋lesson 成為 statement；kind=optimization_insight、用途 optimizer_input/offline。 |
| evidence | 原文視為 producer 陳述；每 task 另固定 9 個 evidence refs：1 份 CSV、4 份實際答案、4 份 trajectory，對應 4 次執行。 |
| confidence | 原始自評字串留 source snapshot，未轉成平台信任或採用資格。 |
| edits、why、候選／run 身分 | 解析並驗證原生改動所指候選 inv1，與採用的 agg1 分別保存。k=1 是單一 final 的直接採用，沒有 selector 比較。 |
| harness tree | 每份保存完整 5 個原生 component 的固定 artifact；使用既有 provenance extension 保存 report／artifact 關聯。 |
| 採用與消費狀態 | admission 為 candidate_only；另外執行本地算術 verifier，採用限定 lab target。consume 只回傳 context 與未提交 exposure event template，event_committed=false。 |

### 22.2 已執行的驗證與修復

原始資料稽核 58/58、轉換邊界測試 15/15、獨立 bridge 稽核 39/39 通過。三者是不同檢查範圍，不合併成效益分數。最終 bridge SHA256 為 `c69ea93259bd3bb561f200fddd54010a2d2dde7f10bdbce25a9ffebe884096c4`。

實際反例曾發現：library 少了 systemprompt.md 仍被當成完整 artifact，以及 summary/task 身分錯配仍被接受。已補上完整 component 集合及 task／mode／rollout 身分核對，兩個原反例重跑後均拒絕；另補上原生 cue 的混合正負號條件。保留真實修正前反例紀錄；修正前 source 是依工具修改紀錄反向重建，明示不是事前保存的快照。

[一鍵重跑最終紀錄](https://github.com/sylcjl/kp/blob/main/docs/90-research/experiments/harness2-conversion/reruns/20261210T120048920655Z/run_summary.json)完成官方 demo、raw audit、轉換、15 項邊界測試及 39 項獨立 bridge audit 五階段，保存執行時程式副本、hash 與 logs。

### 22.3 判定與限制

原 full reference 的 resolver 只支援 structured-query；本次在獨立實驗副本加入 ledger profile，保留既有 profile，核心 schema、producer 與 composer 未改寫。既有精簡服務沒有新增 optimizer／artifact 支援。

本次完成的是「官方原生 demo 產物的固定、轉換與受限 context 返回」。來源權威、reviewer 與授權為受控本地 lab 配置，尚未驗證遠端 producer 身分或企業 PDP。官方 DemoProposer 使用預設改動與反思文字，且不依 lesson 內容改變編輯策略；第二個任務成功不能歸因於經驗學習。一般模型產生的 cue／lesson、其他 Harness² mode／版本、真實 Agent 注入與應用、業務效益仍待驗證。G16 僅取得此固定原生格式的實驗進展，沒有升格為全面完成。

### 22.4 轉換程式、工程入口與可下載套件

本節直接附上已驗證的轉換原始碼與完整 ZIP，並提供 GitHub 程式入口。[工程閱讀指南](https://github.com/sylcjl/kp/blob/main/docs/90-research/pages/harness2-conversion-code.md)列出函數責任、依賴與版本。

| 程式 | 主要用途 |
| --- | --- |
| [run_conversion.py](https://github.com/sylcjl/kp/blob/fd0325023f99e1a2975722c70fdc222a4615a5bf/docs/90-research/experiments/harness2-conversion/bridge/run_conversion.py) | 主轉換器：固定來源快照、解析原生 experience、核對 task／run／完整 harness，產生 lesson、artifact、report，經候選接入後返回受限 optimizer context。 |
| [test_conversion.py](https://github.com/sylcjl/kp/blob/fd0325023f99e1a2975722c70fdc222a4615a5bf/docs/90-research/experiments/harness2-conversion/bridge/test_conversion.py) | 15 項轉換邊界測試，包含來源／內容變更、重送、缺件、身分錯配與適用範圍。 |
| [run_trial.py](https://github.com/sylcjl/kp/blob/fd0325023f99e1a2975722c70fdc222a4615a5bf/docs/90-research/experiments/harness2-conversion/run_trial.py) | 一鍵五階段重跑，保存新執行資料、程式快照、hash、logs 及結果。 |
| [ledger-profile.patch](https://github.com/sylcjl/kp/blob/fd0325023f99e1a2975722c70fdc222a4615a5bf/docs/90-research/experiments/harness2-conversion/reference_runtime/ledger-profile.patch) | ledger context profile 的精確變更；也包含於完整 ZIP。 |

**主轉換器**

[run_conversion.py](../experiments/harness2-conversion/bridge/run_conversion.py)

**轉換測試與一鍵重跑入口**

[test_conversion.py](../experiments/harness2-conversion/bridge/test_conversion.py)

[run_trial.py](../experiments/harness2-conversion/run_trial.py)

**完整可重跑套件**

[Harness2_KLIP_Conversion_2026-12-10.zip](../artifacts/Harness2_KLIP_Conversion_2026-12-10.zip)

ZIP 包含轉換器、測試、3 個 reference 模組、4 份 schema、固定官方上游原碼與授權、原始資料、轉換前後 JSON、稽核結果及歷史。單獨下載主程式適合閱讀；執行請使用完整套件。解壓後進入 `harness2_conversion_trial`，使用 Python 3.12 或 3.13：

```bash
python -m pip install -r requirements.txt
python run_trial.py
```

若已有本機產生的原生 demo bundle，可只跑轉換：

```bash
python bridge/run_conversion.py --raw-run raw_run --out results/new-conversion
```

版本核對：來源 commit `fd0325023f99e1a2975722c70fdc222a4615a5bf`；主轉換器 SHA-256 `c69ea93259bd3bb561f200fddd54010a2d2dde7f10bdbce25a9ffebe884096c4`，與最終五階段執行快照相同。ZIP SHA-256 `772a40befa33a317fcb736f86677c00df1b04a385d3f2cf966967dece7a81255`。本次交付未修改已驗證的轉換程式。

歷史原始資料保留當時的絕對執行路徑；移到新環境時使用 `run_trial.py` 產生當地的新資料再稽核，保持歷史證據原樣。此程式只涵蓋已知 signed-ledger demo，模型呼叫為 0；尚未宣稱任意 Harness² 語義轉換、真實 Agent 應用或企業授權整合。

## 規格與驗證附件


[klip.schema.json](../experiments/klip-reference/schema/klip.schema.json)



[context-packet.schema.json](../experiments/klip-reference/schema/context-packet.schema.json)



[lesson.json](../experiments/klip-reference/examples/lesson.json)



[本次完整驗證報告（95項與整合限制）](../experiments/klip-reference/VALIDATION_REPORT.md)



[分階段工程與真實效益實驗計畫](../experiments/klip-reference/EXPERIMENT_PROTOCOL.md)



[官方研究與 GitHub 核對總表（Markdown）](../experiments/klip-reference/GITHUB_AUDIT.md)


## 待決架構紀錄

[ADR（草案）｜Lesson Interchange Protocol 與 Context Composer 消費契約](https://app.notion.com/p/4312cf37e09d81d6a8d5c4827e2a0e0a)。狀態 Proposed；本研究頁維護完整規格，ADR 維護採納理由與決策狀態。
