# Knowledge Factory × KP｜企業知識生產、Curator 與演進閉環

> Source: https://app.notion.com/p/4262cf37e09d8134b7f4c3c513d01aef  
> Notion ID: `4262cf37e09d8134b7f4c3c513d01aef` — Notion is authoritative.


**研究狀態：Proposed / Open（外部研究對照，非架構決策）**  
**基準日期：2026-11-29。** 對照 LangChain 2026-11-21 的 Knowledge Factory 概念、相關產品和工程實驗，以及當前 KP Notion Canonical 設計與 v2 已確認方向。KP 是規劃中的平台，以下能力指設計與目標，並非聲稱已上線。

## 1. Executive Summary

Knowledge Factory 是以任務所暴露的知識缺口為輸入，持續將分散來源與實際經驗整理成 Agent 可重用知識的運作模式。KP 是具明確資料、表示、資產、取用與治理邊界的企業級 Knowledge Platform。兩者在持久知識及回饋閉環的目的高度一致，Factory 提供值得實作驗證的「如何維護」，KP 提供「如何企業化管理與安全取用」的底座與規範。

Knowledge Factory 不應被當作一個與 KP 完全同層的獨立 SKU，也不應僅因概念一致就假設 LangChain 已完整實作 KP 的全部能力。比較時將 Knowledge Factory（運作模式）、OpenWiki（知識編譯器）、Context Hub（Context / Skill 檔案管理）、Agent Lake（執行證據分析平台）分開。

建議先驗證兩件事：以 v2 現有任務內 WKID 目標完成一次可重試的回饋閉環；另設不影響 Release 承諾的研究試點，檢驗 Curator 是否能把跨任務訊號產出可信的候選，通過既有品質與發布治理後改善未見過的後續任務。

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

