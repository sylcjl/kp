# Knowledge Factory × KP｜企業知識生產、Curator 與演進閉環

> Source: https://app.notion.com/p/4262cf37e09d8134b7f4c3c513d01aef  
> Notion ID: `4262cf37e09d8134b7f4c3c513d01aef` — Notion is authoritative.


**研究狀態：Proposed / Open（外部研究對照，非架構決策）**  
**基準日期：2026-11-29。** 對照 LangChain 2026-11-21 的 Knowledge Factory 概念、相關產品和工程實驗，以及當前 KP Notion Canonical 設計與 v2 已確認方向。KP 是規劃中的平台，以下能力指設計與目標，並非聲稱已上線。

## 1. Executive Summary

Knowledge Factory 是以任務所暴露的知識缺口為輸入，持續將分散來源與實際經驗整理成 Agent 可重用知識的運作模式。KP 是具明確資料、表示、資產、取用與治理邊界的企業級 Knowledge Platform。兩者在持久知識及回饋閉環的目的高度一致，Factory 提供值得實作驗證的「如何維護」，KP 提供「如何企業化管理與安全取用」的底座與規範。

Knowledge Factory 不應被當作一個與 KP 完全同層的獨立 SKU，也不應僅因概念一致就假設 LangChain 已完整實作 KP 的全部能力。比較時將 Knowledge Factory（運作模式）、OpenWiki（知識編譯器）、Context Hub（Context / Skill 檔案管理）、Agent Lake（執行證據分析平台）分開。

建議先驗證兩件事：以 v2 現有任務內 WKID 目標完成一次可重試的回饋閉環；另設不影響 Release 承諾的研究試點，檢驗 Curator 是否能把跨任務訊號產出可信的候選，通過既有品質與發布治理後改善未見過的後續任務。

## 最新外部 Agent Evolution 主管簡報

2026-12-17 更新：[Agent Self-Evolution × Harness²](https://app.notion.com/p/42b2cf37e09d81c6a265c3573fe348a7) 的「Agent Evolution Governed Stages」章節維護最新流程與三頁投影片，包含可編輯 PPTX 和逐頁預覽。Day 0 Improve、Day 1 Human Gating、Day 2 任務執行與 Distill 分工明確，Memory 跨階段運作，Benchmark Datasets 回饋改善與品質驗證。狀態維持 Proposed / Experimental，不改變 KP 內知識演進的責任與 Release 承諾。

[GitHub 主管說明、PPTX 與三頁預覽](agent-evolution-governed-stages.md)。

以下保留 2026-12-02 的歷史整合框架；其中 Collect／Memorize 用語與排列反映當時研究版本，最新外部 Agent Evolution 敘事以上述主維護頁為準。

## 歷史整合框架｜Knowledge & Agent Evolution（2026-12-02）

**Executive Summary（Proposed / Open）。** 以 Harness² 的 Improve → Human Gating → Memorize → Collect 為外部 Agent Evolution lifecycle，結合 Checkpoint-guided Failure Attribution、Experience Compiler／Evidence-aware Curator、Dual-Gate 獨立驗收，以及 KP 的受治理知識資產供應。任務執行中的 WKID 回饋與跨任務 DIKW 發布分開；Knowledge、Skill、Routing、Harness、Model 可各自演進，不能將所有失敗都歸為知識缺口。此圖為 2026-12-02 討論的整合研究框架，非外部論文原圖、已上線架構或新交付承諾。

![Knowledge & Agent Evolution Framework](../assets/knowledge-evolution/knowledge-agent-evolution-framework-2026-12-02.svg)

**Mermaid Source（可維護原稿）**

```mermaid
flowchart TD
 subgraph RT["External Agent Platform / Runtime — WKID"]
  A["Task goal / capability need"] --> B["On-demand knowledge / skill discovery"]
  B --> C["Execute: model / tools / workflow"]
  C --> D["Checkpoint verification"]
  D --> E["Outcome / feedback"]
  E -. "same-task K/W adjustment; D/I read-only" .-> A
 end
 E --> COL["Collect: Agent Lake / authorized evidence reference"]
 COL --> F["Failure Attribution / Experience Compiler"]
 subgraph KP["Knowledge Platform — DIKW cross-task"]
  S["Authoritative D / I: source / Canonical / Wiki / RAG"] --> K["Delegated Curator: Knowledge / procedural Skill candidate"]
  K --> G1["Gate 1: development and candidate search"]
  G1 --> G2["Gate 2: held-out independent acceptance / regression / ACL"]
  G2 --> HR["Applicable Human Review / governance"]
  HR --> PUB["Versioned K/W asset publication / rollback"]
 end
 subgraph EX["External Agent Evolution — Harness²"]
  IMP["Improve: propose / probe / compose"] --> EV["Independent candidate evaluation"]
  EV --> HG["Human Gating"]
  HG --> MEM["Memorize: Asset Registry / Improvement Memory"]
  MEM --> DEP["Deploy through Agent Platform"]
 end
 F -->|knowledge-related| K
 F -->|runtime routing / harness / tool / model| IMP
 PUB --> L["Independent subsequent task evaluation"]
 DEP --> L
 L -. "new task feedback / Collect" .-> A
 L --> COL
 PUB -. "authorized L4 serving" .-> B
 classDef runtime fill:#e7f0fa,stroke:#99b5d1,color:#1c344c
 classDef knowledge fill:#e5f3e9,stroke:#91c0a3,color:#1c344c
 classDef evolve fill:#ede8f8,stroke:#b8a6d8,color:#1c344c
 classDef gate fill:#fff0da,stroke:#dfb17a,color:#1c344c
 class A,B,C,D,E,COL,F,L runtime
 class S,K,G1,G2,PUB knowledge
 class IMP,EV,MEM,DEP evolve
 class HR,HG gate
```

### 四個演進循環：責任與驗證邊界

| Loop | 核心責任 | 驗證與限制 |
| --- | --- | --- |
| WKID｜任務內 | Goal／Task State → 需求與按需取用 → Checkpoint → Feedback；同任務調整 K／W 並重試。 | v2 已確認方向；Data、Information（含 Canonical、Wiki、RAG）任務內唯讀；不得直接覆寫正式資產。 |
| DIKW｜跨任務知識 | 受授權來源與實際經驗經 Evidence-aware Curator 歸因、分群、抽象為 K／W 候選；Gate 1 → Gate 2 → 適用人審與版本化發布。 | Knowledge Factory 為已確認長程方向；完整自動化、Skill 資產擴充及發布細節 Proposed。後續獨立任務證明複利，非同任務重試即算成功。 |
| Harnessing｜外部 Agent Evolution | Harness² Improve（Propose／Probe／Compose）、獨立候選評估、Human Gating、Memorize（版本與改善記憶）、Collect（實際執行證據）。 | 外部 Agent Platform 擁有執行、部署、Trace；獨立 Evolution Engine 與 runtime assets 為候選設計。固定外層安全與治理，內層策略可受控調整。 |
| Meta-Evolution｜外部研究 | 對改善程序、候選生成策略及評估器本身比較、驗證、迭代。 | 不以同一開發集自我驗收；獨立任務、回歸、安全及成本約束，沒有核准不得自動改正式政策。 |

### 五類演進對象與 Experience Compiler

![Five Evolution Targets · Evidence & Ownership](../assets/knowledge-evolution/five-evolution-targets-2026-12-02.svg)

**Mermaid Source（可維護原稿）**

```mermaid
flowchart TD
 EM["Episodic Memory / task context"] --> EC["Experience Compiler / Curator"]
 ES["Experience Store: observed evidence"] --> EC
 REF["Authorized evidence / source / asset version"] --> EC
 FA["Failure Attribution: verify hypothesis"] --> EC
 EC --> K["Knowledge: KP governed rules / Wiki / SOP"]
 EC --> S["Skill: KP procedural knowledge or external execution asset"]
 EC --> R["Routing: KP retrieval or external runtime routing"]
 EC --> H["Harness: external prompt / memory / tool / workflow"]
 EC --> M["Model: external owner / internalization"]
 K --> G["Owner-specific candidate evaluation"]
 S --> G
 R --> G
 H --> G
 M --> G
 G --> G1["Gate 1: development"]
 G1 --> G2["Gate 2: independent acceptance"]
 G2 --> HR["Applicable human approval / policy"]
 HR --> V["Versioned asset / rollback"]
 V --> N["Independent next-task evaluation"]
 N -. "new evidence" .-> EC
```

| Target | 可調整對象 | 責任邊界 |
| --- | --- | --- |
| Knowledge | 領域事實、Wiki、SOP、Playbook、Data Access Guidance | KP 受委派維護；保留來源權威、Lineage、ACL、版本及發布治理。 |
| Skill | 程序性知識、SKILL.md、工作流程或情境策略 | KP 可研究供應有治理的知識／程序資產；實際 Skill 選擇、執行及 runtime 專屬 skill 由 Agent Platform 負責。找到 Skill 不等於取得工具權限。 |
| Routing | Knowledge／Skill discovery、檢索或工具／任務選擇 | KP 只負責知識檢索契約及有權資產供應；外部 Runtime 決定何時取用、工具及工作流程路由。 |
| Harness | Prompt、Memory Policy、Tool Policy、Workflow、外層 harness 配置 | 外部 Agent Evolution；版本化、獨立驗收及適用核准。不允許 KP 任意修改 runtime。 |
| Model | 策略內化、訓練／蒸餾、模型行為 | 外部 Model／Agent Evolution 研究；獨立成本、授權、測試，非 KP 訓練能力承諾。 |

Experience Compiler 是架構研究候選，並非要求新微服務。Episodic Memory（任務狀態）與 Experience Store／Agent Lake（執行證據）由外部 Runtime／Telemetry 系統管理；KP 只接收必要且有授權的 Evidence Reference 與知識相關 Feedback。經過歸因、分群、去重及來源核實後，可形成 Knowledge Wiki／Domain Knowledge、Skill Library 與 Improvement Memory 的候選，分別交由實際擁有者審查、版控與發布。觀察到的 action／outcome 與合成 explanation 分開，checkpoint 僅是歸因線索，不是因果證明。

### 評估與 PoC 順序（研究提案）

| 優先順序 | PoC | 對照及核心指標 |
| --- | --- | --- |
| 1 | B — Checkpoint Evidence | final-only vs checkpoint-based：歸因準確率、獨立任務 pass@1、回歸、授權及成本。 |
| 2 | A — Skill Discovery | 初始檢索 vs 按需 vs utility-aware：實際採用效用、Recall@K、search calls、成功率與成本。 |
| 3 | C — Model Internalization | 外部 Playbook vs 外部模型訓練：未見任務、回歸及完整訓練成本；不歸入 KP 交付。 |

Harness² 外部研究另以 baseline、等預算 retry-control、Harness² optimizer 做比較；不與上表 A/B/C 研究編號混淆。Gate 1 可用 development tasks 與候選搜尋；Gate 2 必須隔離未見驗收、檢查舊任務回歸、事實與證據、權限、適用性及每成功任務總成本。通過評估不等於自動獲准發布，失敗須保留可回復的版本。

正式對照：[07.1 — 評估證據與改善候選](https://app.notion.com/p/4252cf37e09d81ea92bff31211c26a17)、[v2｜Knowledge Feedback 與 WKID 小循環](https://app.notion.com/p/4252cf37e09d81e89971cdbc2274a34e)、[02.1 — Overall Feature Map｜產品能力地圖](https://app.notion.com/p/4252cf37e09d815a96a8d60457bf1597)、[02.1.A — L1–L5 功能堆疊圖｜Business View](https://app.notion.com/p/42a2cf37e09d81ee92e5c3ee647aa495)。L1–L5 Product Capability Map 仍為既有功能分類，這兩張圖是跨 KP 與外部 Agent Platform 的研究視圖；不新增 L6、Feature ID、ADR 或 Release 承諾。下方 11-30、12-01、12-02 的研究增量及原圖保留為歷史；本節是截至 12-02 的主要閱讀入口。

### 產品目標與追蹤決策（2026-11-29）

**Confirmed（方向）：** 使用者確認 Knowledge Factory 的發現具有產品價值，納入 KP 後續產品目標及持續研究追蹤。其核心是落實 DIKW 大循環的跨任務知識複利；[02.2 — Release Roadmap｜版本與交付範圍](../../02-product-definition/pages/02.2-release-roadmap-版本與交付範圍.md) 維護正式產品目標及未指定版本的邊界。下列架構、Curator 具體實作、證據契約、實驗及優先級仍屬 Proposed / Open，不能把方向確認當成方案定案。

**持續追蹤矩陣（研究候選）：**

| 主題 | 持續追蹤的關鍵問題 | 設計關聯及可能產出 |
| --- | --- | --- |
| Knowledge Gap Reporting & Attribution | 如何區分知識缺失、過期、矛盾、適用錯誤與 retrieval／model／tool／harness 故障？ | 07、08；回饋分類、可追溯證據、分流假設 |
| Curator & Knowledge Maintenance | 如何從跨任務 evidence 抽象、去重、修訂、合併、淘汰與提出候選？ | 05、06、07；受委派維護流程、差異與來源證據 |
| Data Access Guidance | 如何維護來源權威性、資料字典、查詢規約及 schema 變更而不複製即時資料？ | 03、05、08、09；內容 schema 與安全取用研究 |
| Evidence Lineage & Freshness | 來源變更後，如何找出受影響主張、舊版本及衍生內容，防止過期知識回流？ | 03、05、06、07；可遍歷引用、影響分析、失效及回歸 |
| Agent Lake & Experience Management | 如何從 Trace、Outcome、Feedback 取得最小且受授權的知識相關證據，避免接管全量遙測？ | 07、08、10 與外部 Agent Platform；證據交換、責任邊界 |
| Knowledge & Skill Compounding | 如何證明後續獨立任務從核准資產受益，而不是只增加記錄或改善同一次重試？ | 07、08；pass@1、跨任務重用、回歸與每成功任務總成本 |
| Evaluation & Governance | 如何結合來源追溯、Quality Gate、Human Review、權限與版本回復？ | 06、07、09；候選驗證與發布政策研究 |

所有研究來源集中於 90.1／90.2，實質發現、支持或反駁既有結論的證據及研究價值判斷回到本頁與 [90.3 — Research Synthesis｜主題研究與綜合分析](90.3-research-synthesis-主題研究與綜合分析.md)。持續追蹤不代表每天必須新增資料；只有實質更新才改動研究結論。

## 2. LangChain 原始設計

[How to build a knowledge factory](../industry/how-to-build-a-knowledge-factory.md) 是 Harrison Chase 發布的概念與經驗文章。它描述三種長期可重用內容：Domain Knowledge、Skills、Data Access Guidance。實際需要即時更新的業務資料留在既有權威系統；知識庫維護足夠的指引，讓 Agent 查得正確資料，而非必然另存完整資料。Knowledge 是 Context 的子集，Context 也包含任務當前狀態、即時資料及其他輸入。

原始運作模式：

```txt
Task Agent → 回報錯誤／缺口（Flag，可附建議）
                    ↓
原始來源 + 具關聯的 Agent Trace / 人員更正
                    ↓
            定期 Curator Agent
                    ↓
  Domain Knowledge | Skills | Data Access Guidance
                    ↓
            後續任務的 Context
                    └──→ 新問題與回饋
```

重點是將一般 Task Agent 的任務目標與知識維護責任分開。執行者最容易發現缺口，但未必有足夠跨任務觀點、來源權威及編修授權；Curator 統整不同訊號後提出較穩定的更新。文章的報表情境涉及資料庫欄位改名及主管修正報表格式，後續維護者據此修正資料取用與報表技能。文章稱已用於 LangChain 內部 GTM、內容工作室 Agent 及 LangSmith Engine，沒有發布完整系統契約或獨立成效評估。

## 3. DIKW 與 Knowledge Factory 不是完全一對一

| Factory 概念 | KP 層級或機制 | 關鍵差異 |
| --- | --- | --- |
| Raw sources（Notion、Slack、業務資料） | D | KP 保留 source identity、version、Resource Binding、授權。即時事實可由原系統取得，不必複製。 |
| Domain Knowledge（文件化事實、定義、政策） | I / K | 整理後 Wiki、Canonical、RAG、KG 屬 I；已驗證的規則／SOP 或可重用方法屬 K。依實際語意及狀態判定，不能把所有 Wiki page 都視為 K。 |
| Skills（程序、指令、腳本） | K / W | SOP、程序性知識是 K；根據 Goal、Context 選擇與組合 SOP、工具、工作流的是 W。[SKILL.md](http://SKILL.md) 可能同時承載 K 與 W；格式不決定層級。 |
| Data Access Guidance | K / W；描述 D / I | 資料字典、來源權威性、指標定義、查詢規約屬知識；情境化查詢／工具選擇可屬 Wisdom。即時資料值仍在來源。 |
| Agent Trace、Outcome、Flag | 任務證據／Feedback | 它們是改善輸入，不直接是 Verified Knowledge。 |
| Curator | 05 Processing 與 07 Evolution 的維護角色 | 受委派的處理者；不是資料管理或發布權限的同義詞。 |
| Context 供應 | 08 Serving；外部 Agent Runtime 組裝 | Knowledge Service 負責受授權的版本化知識取用；當前 Thread、工具結果與 runtime state 由應用或 Agent Runtime 管理。 |

基準：[01 — Platform Strategy & Foundation](../../01-platform-strategy/README.md)、[03 — Knowledge Architecture](../../03-knowledge-architecture/README.md)、[05 — Knowledge Processing & Transformation](../../05-knowledge-processing/README.md)、[07.1 — 評估證據與改善候選](../../07-knowledge-evolution/pages/07.1-評估證據與改善候選.md)、[08.3 — Serving Binding、回饋與版本端點](../../08-agent-knowledge-services/pages/08.3-serving-binding-回饋與版本端點.md)。

## 4. 功能與系統責任比較

| 比較維度 | Knowledge Factory（公開文章與已核對相關產品） | KP（設計） |
| --- | --- | --- |
| 系統目的 | 將工作中發現的缺口整理成後續 Agent 可用知識 | 企業資料到可驗證、可治理、可服務與可演進的知識資產 |
| 主要使用者 | Task Agent、Curator、Subject Matter Expert | 人員、應用、Agent、Workspace 管理者、Reviewer |
| 來源接入 | Curator 可查閱原始資料；來源策略依場景 | Upload API、來源版本、Resource Binding；KM Connector 依 Roadmap |
| 資料／表示 | 儲存格式保持彈性；Wiki、檔案、Graph 或外部系統 | Canonical 為共用契約，可派生 RAG、LLM Wiki、KG；交付依版本 |
| 構建知識 | 由缺口及工作流程需求主導，主動 curation | 來源匯入與 Projection 生產；Wiki Generate Profile／Schema；品質檢查 |
| 修訂觸發 | Agent 主動 Flag、Curator 定期掃描 Trace 及來源 | 來源更新、受委派編修、使用回饋；跨任務候選另走治理 |
| 任務內回饋 | 原例包含當場修正；未明確規定完整同任務驗證契約 | WKID 小循環：D/I 唯讀；K/W 本次調整、同任務重試、留驗證證據（v2 目標） |
| 跨任務改善 | 背景 Curator 更新後續可重用內容 | 證據 → 候選 → 評估 → 適用核准 → 版本化發布／回復；完整自動化未排定 |
| 版本與發布 | Context Hub 具有版本、tag、comments；文章未定義統一的所有儲存型態發布治理 | 03 資產／來源 Lineage、06 正式版切換、07 品質與人審、09 權限與政策；具體門檻待定 |
| 授權隔離 | 不代表無安全能力，但 Factory 概念文章未明述跨來源 ACL、撤權、Workspace 或發布契約 | Workspace / KB / App Knowledge Scope、企業授權政策與來源依賴；部分實作契約 Open |
| 評估 | 文章主張從真實工作觀察；無 Factory 整體 benchmark | 可追溯證據、Quality Gate、候選比較、同任務前後驗證與跨任務回歸（指標／門檻待確認） |
| Runtime 與 Trace | Agent 取用內容；相關 LangSmith 提供 Agent Lifecycle 能力 | 不取代通用 Runtime、Agent Lake 或 Model Training；接收必要且獲授權的知識回饋與證據 |
| 資料新鮮度 | 長期知識與快速變動資料分離，維護 access guidance | Source identity / version / freshness、查詢時取用權威資料；外部工具執行需另授權 |

不可從公開概念文章的缺漏推論 LangChain 產品沒有對應能力。Context Hub 已具有檔案管理能力；完整企業治理對照需要查核其產品文件、部署模式與實際契約。

## 5. 四項 LangChain 能力如何互補

| 外部概念／產品 | 核心責任 | KP 對應與邊界 |
| --- | --- | --- |
| Knowledge Factory | 知識生產、回饋缺口與持續維護的模式 | DIKW 大循環中的跨任務資產演進；不是獨立資料庫 |
| OpenWiki / Brains | 將資料整理成可讀 Wiki、證據關聯及來源變更後修訂 | 03、05、06 的參考實作；KP 的來源契約及治理須獨立驗證 |
| LangSmith Context Hub | 可版本化、標籤、協作的 context/skill 檔案 | 06 資產生命週期與 08 取用的比較對象；不預設成為唯一儲存或替代 KP |
| Agent Lake / LangSmith | Trace、Outcome、Evals 的保存及分析，改善 Agent | 外部 Agent Platform / Collect 的參照；KP 使用被授權的知識相關證據，不接管所有 trace 或模型訓練 |

來源：[The Agent Lake](../industry/the-agent-lake.md)、[Introducing LangSmith Context Hub](../industry/introducing-langsmith-context-hub.md)、[Introducing OpenWiki Brains, general-purpose wiki memory for agents](../industry/introducing-openwiki-brains,-general-purpose-wiki-memory-for-agents.md)、[Wiki Memory](../industry/wiki-memory.md)。圖示為本次提出的責任分工，不是 LangChain 公布的四產品部署圖：

```txt
     Agent Applications / Runtime (外部)
              │      ↑ knowledge / scope / version
         trace│      │
              ↓      │
     Agent Lake / Telemetry (外部)
          │     │  Harness / Model 問題 → 外部 Agent Evolution
          │     └─ 工具與環境故障 → 原責任系統
          │
          └─ 知識相關 Feedback + 授權 Evidence Reference
                         ↓
     KP：08 回饋接收與歸因 → 07 維護候選
                         ↑
                   有權的來源（05 / 03）
                         ↓
              Quality Gate + 適用 Human Review（07 / 09）
                         ↓
                 正式 Asset Version（06）
                         ↓
                 Knowledge Serving（08）
```

需注意 Trace 可能含企業或個人敏感資訊。不可因 Trace 被蒐集即推定 KP 有權讀取或保存；應考慮必要證據最小化、來源 ACL、Retention、Evidence Reference 的失效行為及審核時可見性。

## 6. 對 KP 最有價值的四個設計研究問題

### A. 明確化知識缺口回報語意（高優先）

既有 [08.3 — Serving Binding、回饋與版本端點](../../08-agent-knowledge-services/pages/08.3-serving-binding-回饋與版本端點.md) 已有回饋、任務識別、知識版本與授權的設計；[v2｜Knowledge Feedback 與 WKID 小循環](../../02-product-definition/pages/v2-knowledge-feedback-與-wkid-小循環.md) 確認 v2 的方向，但欄位與跨入口方式待定。建議試點比較：單一 Feedback 記錄能否區分 Knowledge Missing、Outdated、Conflicting、Wrong Applicability、Retrieval Miss、Model/Harness/Tool Failure。前四類可進入知識候選評估，後三類先送各自責任方。這是分析分類，不是新增正式 API schema。

候選證據契約（Proposed）：feedback ID、task/run ID、實際 knowledge asset / source 及版本、問題類型、可授權的 evidence reference、觀察與期望差異、建議修訂（可空）、適用範圍、提交者、驗證結果。欄位與識別機制仍須依 v2 評審決定，不複製完整原始 Trace。

### B. 把 Curator 視為受委派維護者，而非全權自主 Agent（高優先）

KP 已有 [07.1 — 評估證據與改善候選](../../07-knowledge-evolution/pages/07.1-評估證據與改善候選.md) 的候選流程、[07.2 — Wiki Human Review 與發布決策](../../07-knowledge-evolution/pages/07.2-wiki-human-review-與發布決策.md) 的品質與人審、[06 — Knowledge Management](../../06-knowledge-management/README.md) 的資產發布責任。需要驗證的主要是責任如何落實：是否由既有處理流程加上受委派的 curator job，或由多種 maintenance worker 共享同一候選／證據契約；觸發方式可先手動或批次，再依實際量評估排程或事件驅動。毋須一開始新增獨立微服務或允許 Task Agent 自動覆寫已發布 Wiki。人審與硬性政策不因 Curator 輸出而跳過。

### C. 把 Data Access Guidance 作為可重用內容類型研究（高優先）

KP DIKW 已能表達此概念；建議驗證 Wiki Schema 或具版本的 Knowledge / Skill 資產能否描述 data source、business definitions、authoritative view、schema reference、適用條件、query patterns 與 freshness。資料本身在既有 KM、DB 或企業系統，Agent 透過授權工具現查。不得將 guidance 當成存取憑證，不得在知識庫保存 secrets，不可藉指引繞過 PDP／PEP。此項可先測 Wiki 內容 schema 能否表達，不新增資料查詢引擎或 v1 Connector 範圍。

### D. 以 Evidence Graph 與真實任務衡量知識複利（中高優先）

[Building Evidence-Grounded Agent Memory with OpenWiki and Graphs](../industry/building-evidence-grounded-agent-memory-with-openwiki-and-graphs.md) 報告合成保險資料集（111 份文件、972 個事實）的跨來源 QA：search-only accuracy 0.10、compiled wiki 0.52；加入 evidence graph 相對 Wiki 提升 27% accuracy，citation consistency 約加倍。單一段落查詢沒有相同收益，成本分析亦不含初次編譯及更新。此結果支持進行針對跨文件重用的本地實驗，而非直接選定 Graph Database。可先用 Lineage、Reference 和顯式關聯驗證 evidence navigation；[Building Self-Correcting Memory in OpenWiki](../industry/building-self-correcting-memory-in-openwiki.md) 補充來源變動時的失效處理。社群來源 [What are you using so you don't re-explain your project to agents every session, and which workaround did you give up on?](../industry/what-are-you-using-so-you-don't-re-explain-your-project-to-agents-every-session,-and-which-workaroun.md) 則僅提供 freshness 與舊決策退出的待驗證問題，不能證明普遍性。

## 7. 建議試點：先分開驗證小循環與大循環

| 階段 | 工作 | 驗證重點 | 狀態與範圍 |
| --- | --- | --- | --- |
| 1. 建立基線 | 選定一個有重複任務、權威 SOP/資料及可判定結果的流程；固定模型、來源及評估條件 | 原任務成功、引用正確、成本與問題類型 | 研究建議，使用現有 v0.5/v1 目標基線（交付狀態須另核） |
| 2. 任務小循環 | 一筆可歸因回饋 → K/W 本次調整 → 同任務再試 | 修正前後結果、授權、實際來源版本；D/I 保持唯讀 | v2 已確認方向；欄位和驗收待評審 |
| 3. 跨任務維護試驗 | 收集多筆問題及來源 → Curator 提議變更、保留 diff 及理由 | 來源一致性、候選適用範圍、重複與矛盾 | Proposed，非 v2 自動交付 |
| 4. 核准後跨任務測試 | 按既有資產治理，對候選版及正式版進行受控比較 | 未見過任務的 pass@1、舊任務 regression、過期知識率、每次成功的成本及人工負擔 | 研究試驗；未通過不得切版 |

不將重試本身當作 Knowledge Compounding；真正要證明的是後續獨立任務從經核准知識受益，且不損害正確性、授權及既有能力。需計入 curation、評估、人審、編譯與維護成本。[Migrating our Messages API to Rust](../industry/migrating-our-messages-api-to-rust.md) 的工程案例提供快迴圈、慢迴圈與記憶迴圈的類比；其 verifier 有現存系統可比對，不能假設企業自然語言知識有同等確定性。

## 8. 結論與研究優先序

- **應先驗證：** 具體的 Knowledge Gap Flag、可歸因證據、同任務 K/W 調整與重試；把資料取用指引納入 Wiki／知識表達的試驗。
- **應列研究候選：** 受委派的 Curator 跨任務批次整理、候選評估及核准後重用；以現有 05、06、07、08、09 職責組合，不預設需要新的服務。
- **保持邊界：** 不建議 KP 成為全量 Agent Trace Data Lake、模型訓練或通用 Runtime；透過現有 Agent Platform / SDK 合約提供必要證據即可。

建議主管敘事：「KP 是企業級、受治理的知識供應與演進平台；Knowledge Factory 是其可驗證的持續維護模式之一。」這是定位建議，而非改名或定案。

## 9. 來源與不確定性

主來源：[LangChain Knowledge Factory（2026-11-21）](https://www.langchain.com/blog/knowledge-factory)。其他原始資料已整理至 90.2：[How to build a knowledge factory](../industry/how-to-build-a-knowledge-factory.md)、[The Agent Lake](../industry/the-agent-lake.md)、[Introducing LangSmith Context Hub](../industry/introducing-langsmith-context-hub.md)、[Building Evidence-Grounded Agent Memory with OpenWiki and Graphs](../industry/building-evidence-grounded-agent-memory-with-openwiki-and-graphs.md)、[Building Self-Correcting Memory in OpenWiki](../industry/building-self-correcting-memory-in-openwiki.md)、[Introducing OpenWiki Brains, general-purpose wiki memory for agents](../industry/introducing-openwiki-brains,-general-purpose-wiki-memory-for-agents.md)、[Wiki Memory](../industry/wiki-memory.md)、[Migrating our Messages API to Rust](../industry/migrating-our-messages-api-to-rust.md)、[What are you using so you don't re-explain your project to agents every session, and which workaround did you give up on?](../industry/what-are-you-using-so-you-don't-re-explain-your-project-to-agents-every-session,-and-which-workaroun.md)。官方概念、產品自述、供應商控制實驗與單一社群訊號的證據等級不同。未執行本地 benchmark、未核對全部產品的企業部署功能，亦未聲稱 KP 目前已實作相關能力。

## 10. 變更紀錄

<columns>
<column ratio="50">
- **保持版本承諾：** v0.5/v1 不因外部概念新增交付，v2 仍以 WKID 任務小循環為主。完整自動跨任務 curation、正式資產升級與 data-access serving 的具體範圍待評審。見 [02.2 — Release Roadmap｜版本與交付範圍](../../02-product-definition/pages/02.2-release-roadmap-版本與交付範圍.md)、[v2｜Knowledge Feedback 與 WKID 小循環](../../02-product-definition/pages/v2-knowledge-feedback-與-wkid-小循環.md)。有架構變更需求才另提 [91 — Architecture Decisions (ADR)](../../91-architecture-decisions/README.md)。
</column>
<column ratio="50">
2026-11-29：初版。建立外部證據與 KP DIKW／WKID、版本責任和候選治理的對照；新增 Curator、Data Access Guidance、Evidence Contract 及試點建議。未變更正式架構或 Release。



</column>
</columns>

## 研究結論增量｜2026-11-29（第二次修訂）

狀態：Proposed / Open。保留初版的任務內 WKID 與跨任務 DIKW 責任邊界，未變更產品目標、Feature ID、Release 或 ADR。

### A. Curator 的經驗歸納需要先做失敗分群

原結論：從跨任務 evidence 歸因、抽象、去重後形成候選，並驗證未見任務的重用成效。

新增證據：[Revisiting LLMs as Context Engineers](../papers/revisiting-llms-as-context-engineers.md) 的作者實驗在 15 組模型／任務中僅 7 組較最佳 baseline 提升逾 1 個百分點，5 組達顯著；失敗多樣性與增益呈負相關（r=-0.5）。結果未證明因果或企業 Wiki 的效益。

修訂理由及研究假設：除了既有 Knowledge Gap Attribution（知識缺失、過期、矛盾、適用錯誤及非知識故障），Curator 也應驗證同類失敗是否具有共通修正條件；將異質任務的教訓全部抽象成一份全域規則可能降低適用性。比較不更新、全域抽象、依領域／失敗類型／適用條件分群三組，保留 source/asset version、evidence reference 與 scope，評估未見任務 pass@1、既有任務 regression、引用正確率及每次成功總成本。此為 Proposed，並非 FB-01 新契約。

### B. Evidence Graph 的評估增加廣度及深度

原結論：以跨文件 QA、citation consistency、獨立任務成功率與成本檢驗知識複利。

新增證據：[DRBench Pro: A Knowledge-Centric Benchmark for Professional Deep Research Agents](../papers/drbench-pro-a-knowledge-centric-benchmark-for-professional-deep-research-agents.md) 將參考知識圖的分支及鏈路拆成 evidence rubrics，分別量測研究廣度及深度；替代模型建構的敏感性試驗亦揭示分數受 benchmark 構造影響。

修訂理由及研究假設：在具備可界定必備證據的研究任務中，增加 breadth/depth coverage，與事實正確率、引用、freshness、授權及任務成果分開計量。以有權的權威來源與人工審核問題集驗證；不能由低覆蓋率直接推定知識缺失，也不以圖拓撲指標代替既有 QLT-02/GOV-02 或選定 Graph DB。

### C. 可攜知識表示與執行安全

[How the Open Knowledge Format can improve data sharing](../industry/how-the-open-knowledge-format-can-improve-data-sharing.md)（2026-06-12 前期遺漏補收）提供 Markdown 目錄、類型及連結的交換格式候選，補充原本的 OpenWiki/Context Hub 對照。可研究 import/export projection 的 round-trip 與來源引用保留；不能推定具備 KP 的 canonical identity、ACL、版本與失效治理。未修改 Wiki schema。

[Markdown Is Not a Firewall: four coding agents, one rules file, four boundaries](../papers/markdown-is-not-a-firewall-four-coding-agents,-one-rules-file,-four-boundaries.md) 與 [When an AI agent makes a mistake in a database, what decides the damage?](../papers/when-an-ai-agent-makes-a-mistake-in-a-database,-what-decides-the-damage.md) 提供有限的控制實驗，支持現行 Data Access Guidance 不可代替執行層權限的結論。前者存在 gate 實驗腳本混淆，後者僅 3/7 預註冊假設符合規則，不作普遍安全或資料庫排名結論。建議另驗證規則改版的任務回歸、安全阻擋與外部來源恢復，執行控制不由知識檔案承擔。

對照 [07.1 — 評估證據與改善候選](../../07-knowledge-evolution/pages/07.1-評估證據與改善候選.md)、[02.1 — Overall Feature Map｜產品能力地圖](../../02-product-definition/pages/02.1-overall-feature-map-產品能力地圖.md)、[02.2 — Release Roadmap｜版本與交付範圍](../../02-product-definition/pages/02.2-release-roadmap-版本與交付範圍.md)。以上只調整研究假設與實驗設計，所有實作選型、核准門檻及版次仍待評審。

## 研究結論增量｜2026-11-30

狀態：Proposed / Open。原結論維持先歸因、依條件分群、獨立任務驗證及既有治理，新增表示結構候選與雙層評估假設。

### A. 知識演進不只改內容，也可研究表示結構

[Knowledge-Base Gradient Descent: Self-Structuring Learning through Question Answering](https://app.notion.com/p/4282cf37e09d81dfa3c9e2de4a6ee43d)：作者實驗中 schema 與 cards 在生成題皆改善，但 cards 在人類題下降 2.89 F1 points；schema 只增加 1.10。人類題的 passage baseline 仍優於兩種更新後表示。題目及參考答案來源皆不同。這補強前日 [Revisiting LLMs as Context Engineers](https://app.notion.com/p/4262cf37e09d816d8f86e5bb6d8d2c53) 的適用性限制：不能將合成問題增益當成企業任務驗收。增列 Wiki schema / link / card organization 作為研究候選，並保留原始 passage baseline；不是改動正式 Canonical Schema。

### B. 評估可省成本，但候選搜尋與發布驗收必須分離

[HoMe: Toward Practical Harness Optimization of Memory Systems for AI Assistants](https://app.notion.com/p/4282cf37e09d81a8ac58fb90ad05d477) 以 session snapshot、trace 歸因、適應性抽樣及等價建構重用提升 ReMe 測試表現、降低 query tokens；仍有類別回歸及跨 benchmark 轉移損失。研究假設：Gate 1 可優先測失敗、同時保留正常案例覆蓋，依共同題目作配對比較；只有建構指紋、來源版本、權限 scope 等價才重用快照。Gate 2 使用固定未見人員題目及舊任務 regression、來源及授權檢查。不得用正式測試集選候選；適用人審與治理後才發布。

### C. 知識複利的價值不只 accuracy

[What Is a Theory Worth to an LLM Solver? Measuring, Inducing, and Merging Theories in Context](https://app.notion.com/p/4282cf37e09d81569b33cf7a58cb529a) 的等長控制實驗支持正確理論能節省推理，誘導理論則可能缺少必要條件而失效。補強既有每成功任務總成本指標；應計入整理、評估、重建與人工成本，以及 token、延遲與錯誤適用率。[REE: A Scientific Research Entrance Exam for AI Agents](https://app.notion.com/p/4282cf37e09d8178b351f9c1e7fb27a8) 的長流程研究評估僅支持任務內改進的驗證方法，不能視為跨任務知識複利的證據。

### Proposed Design & Visual Research Assets

![Dual-Gate Curator · 2026-11-30](../assets/knowledge-evolution/curator-dual-gate-2026-11-30.svg)

*Historical snapshot: SVG 重繪依 Notion 當日研究內容；原始 HTML 保存在 Notion，非逐像素相同。*

**Mermaid Source（依歷史設計重建）**

```mermaid
flowchart LR
 E["Authorized evidence / versions"] --> C["Curator: content or structure candidate"]
 C --> G1["Gate 1: development probes"]
 G1 --> G2["Gate 2: independent acceptance and regression"]
 G2 --> H["Applicable review"]
 H --> P["Versioned publication / rollback"]
 P --> N["Future task observation"]
```

圖：Curator 雙層驗證；綜合本日三篇研究及前日研究，並非作者原圖。可修訂 HTML/CSS。內容與表示結構候選進入受委派維護流程；通用 Harness／Model／Tool 問題分流至外部責任系統。拒絕、核准、後續成效監測分開。實驗比較原始 passage、content-only、結構修訂；固定來源、檢索、模型、預算，開發集與人工盲測／未見任務隔離。指標：F1/pass@1、evidence coverage、引用及權限、舊題回歸、重建及每成功任務總成本。可另外對開發階段全量與自適應抽樣做配對比較。適用門檻待評審，不預設 schema 或 graph storage 選型。

正式對照：[02.1 — Overall Feature Map｜產品能力地圖](https://app.notion.com/p/4252cf37e09d815a96a8d60457bf1597) 的 FB-01／QLT-02／GOV-02 與 [02.2 — Release Roadmap｜版本與交付範圍](https://app.notion.com/p/4252cf37e09d81138f80df295808b3bc)；v2 仍為任務內 WKID，跨任務研究不等於交付承諾。沒有變更 Canonical Volumes、ADR 或 Feature。

## 研究結論增量｜2026-12-01

狀態：Proposed / Open。保留 11-30 Dual-Gate Curator、既有治理與責任邊界；新增三項評估及證據品質假設，不修改正式 Feature 或 Release。

### A. Gate 1：增加評估呼叫不必然增加價值

原結論：使用適應性抽樣及等價快照降低候選搜尋成本。新增 [A Single Pass Captures the Gain of Document Assessment in Retrieval-Augmented Generation](https://app.notion.com/p/4292cf37e09d81a98576fd47491567dd) 的固定候選池實驗；在英語短答設定中，單次 relevance 評估大致取得收益，重複判斷沒有可靠增益。研究候選：先比較無評估與一次評估，再按實測增益決定是否追加；固定模型、top-k、資料版本、授權 scope，衡量 answer correctness、evidence recall、p95 latency、tokens 與 cost per success。不將短答結果外推至長文研究或多 Agent 迭代檢索。

### B. Gate 2：驗收資料集獨立不代表評估器可靠

原結論：固定人工題與未見題、舊任務 regression、來源與授權檢查。新增 [Disentangling and Mitigating Biases in LLM-as-a-Judge Evaluation of Summaries](https://app.notion.com/p/4292cf37e09d814ab701c89b2deaa2db)，Equal + reflection 在八種配置下降低順序不一致 44–65%，但無人工標註。研究候選：控制候選篇幅及證據，AB/BA 盲測、允許 Equal，與人工／確定性 rubric 校準；記錄 swap-flip rate、tie rate、winner coverage、human agreement、成本。不一致或證據不足送審；不能以一致性取代事實、引用、ACL 和適用人審。

### C. Evidence Lineage：合成理由不是觀察證據

原結論：只收受授權的 task/run/asset version 與 evidence reference。新增 [CoT-Factory: Synthesizing the Missing Reasoning in Agent Trajectories](https://app.notion.com/p/4292cf37e09d810585d1ef6e9a70fa45) 的 action-conditioned reasoning synthesis，提供 action-only trace 重用的方法，但其模型訓練結果不證明理由為當時真實推理。研究候選：分開 observed action/outcome 與 synthesized explanation，記錄產生器版本及驗證狀態，後者僅作故障歸因假設，經實際來源驗證才可產生知識候選。模型訓練與完整 trace 仍屬外部 Agent Platform。

### Proposed Design & Visual Research Assets

![Evidence-aware Curator · 2026-12-01](../assets/knowledge-evolution/evidence-aware-curator-2026-12-01.svg)

*Historical snapshot: SVG 重繪依 Notion 當日研究內容；原始 HTML 保存在 Notion，非逐像素相同。*

**Mermaid Source（依歷史設計重建）**

```mermaid
flowchart LR
 O["Observed evidence"] --> C["Evidence-aware Curator"]
 I["Synthesized explanation: hypothesis only"] -. verify .-> C
 C --> G1["Gate 1: effective candidate assessment"]
 G1 --> G2["Gate 2: independent / calibrated rubric"]
 G2 --> H["Evidence / ACL / human review"]
 H --> P["Versioned publication and monitoring"]
```

圖：Evidence-aware Curator，跨三篇來源的 Proposed 綜合設計，非論文原圖。以現有 07.1、QLT-02、GOV-02、RAG-01／HYB-01 作研究對照；不新增版本承諾。個別實驗方案保存於上述三筆 90.1 記錄。

## 研究結論增量｜2026-12-02

狀態：Proposed / Open。保留 11-30 Dual-Gate Curator、12-01 Evidence-aware Curator、候選權限及獨立驗收。新增任務內能力需求與 checkpoint 的研究，不修改 Feature Map、Canonical Volumes 或 Release。

### A. Skill Compounding 不只生產，也要驗證取用效用

原結論：核准知識及 Skill 經服務取用，由外部 Agent Runtime 組裝 Context。新增 [Skill-Venus: Towards Agent-Oriented Skill Search](https://app.notion.com/p/4292cf37e09d81708600e641ff459d13)：依執行中需求與實際效用訓練 Skill 檢索模型，報告平均任務分數相對 +6.3%、search calls -26.4%。實驗含已知 gold skills，不代表跨企業任務或 ACL 驗證。修訂假設：固定庫及資產版本比較初始需求檢索、按需檢索、utility-aware 按需檢索；將實際採用、相關性、下游效用分開紀錄。KP 只供應有權且符合發布治理的內容與版本；外部 Runtime 負責何時取得與執行。不能因 Skill 被找到而取得額外工具授權。

### B. Failure Attribution 增加 checkpoint 級可觀察證據

原結論：從任務結果及具來源的 Trace 歸因，依類型與適用條件形成候選。新增 [Bowerbird: Evolving and Internalizing Behavioral Strategies for Long-Horizon Visual Coding](https://app.notion.com/p/4292cf37e09d81f5a55efa38471b1cb4) 的功能／視覺 step-level checks，以及 [Pushing the Error Frontier: Recursive Self-Improvement of Long-Horizon Agents via Frontier-Aligned Self-Distillation](https://app.notion.com/p/4292cf37e09d81a8bfdfcef87bb83288) 的局部自蒸餾實驗。前者累積配置由 65.8→78.2 overall，後者以小型模型及可模擬環境驗證 policy 改善；不能將效益全歸因於 checkpoint 或外推企業知識。研究假設：先定位最早可驗證的關鍵失敗 checkpoint，再經來源、反事實重試或人工確認是否屬知識故障；熵、合成理由及最早錯誤不是因果證據。保持昨日觀察證據與衍生推論分離。通用 Harness／Model／Tool 問題交由外部責任方。

### Proposed Design & Visual Research Assets

**Checkpoint-guided Knowledge & Skill Evolution**：跨三篇研究的 Proposed 綜合設計，非原始論文架構。保留任務內 K/W 調整與跨任務發布邊界；D/I 任務內唯讀。以下主圖與 Mermaid Source 表達相同責任及資料流。

![Checkpoint-guided Evolution · 2026-12-02](../assets/knowledge-evolution/checkpoint-guided-evolution-2026-12-02.svg)

*Historical snapshot: SVG 重繪依 Notion 當日研究內容；原始 HTML 保存在 Notion，非逐像素相同。*

Mermaid Source

```mermaid
flowchart TD
 subgraph R[外部 Agent Runtime — 任務內]
  A[Task state / Capability need] --> B[On-demand Skill Search / 授權與版本]
  B --> C[Checkpoint Verification / 進展與回歸]
  C -->|未完成且預算允許| A
 end
 C --> D[Failure Attribution / Evidence Reference]
 subgraph K[KP — 受委派知識維護]
  E[知識或程序候選 / 來源版本與ACL] --> F[Gate 1 / Development]
  F --> G[Gate 2 / Independent Acceptance]
  G --> H[適用人審與版本發布]
 end
 subgraph X[外部 Agent Evolution]
  I[Harness / Model / Tool 故障分流] --> J[獨立候選評估]
 end
 D -->|知識相關| E
 D -->|非知識故障| I
 H --> L[後續獨立任務驗證]
 J --> L
 L -->|新增授權回饋| D
```

| PoC | 對照 | 指標與限制 |
| --- | --- | --- |
| A. Skill Discovery | 初始檢索／按需／utility-aware | pass@1、Recall@K、實際採用效用、search calls、總成本、未授權取得率 |
| B. Checkpoint Evidence | final-only／checkpoint-based | 歸因準確率、獨立任務成功率、回歸、成本；A/B 固定模型、來源、版本、ACL、預算 |
| C. 外部模型內化 | 外部 Playbook／模型訓練 | 獨立任務表現及完整訓練成本；僅外部研究，先隔離外部策略效果 |

正式文件對照：[07.1 — 評估證據與改善候選](https://app.notion.com/p/4252cf37e09d81ea92bff31211c26a17)、[02.1 — Overall Feature Map｜產品能力地圖](https://app.notion.com/p/4252cf37e09d815a96a8d60457bf1597) 的 FB-01、SRV-01、QLT-02、GOV-02、SEC-01，以及 [02.2 — Release Roadmap｜版本與交付範圍](https://app.notion.com/p/4252cf37e09d81138f80df295808b3bc)。研究候選不擴張 v2 任務內 WKID 承諾；未指定 Feature、實作或交付版次。

