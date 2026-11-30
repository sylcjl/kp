# 01 — Platform Strategy & Foundation

> Source: https://app.notion.com/p/4252cf37e09d81c9821fde2f170548a5  
> Notion ID: `4252cf37e09d81c9821fde2f170548a5` — Notion is authoritative.  
> Synced: 2026-11-30 (Wiki asset decoupling / Source ACL strategy).

## 目的

確立 Knowledge Platform（KP）的企業使命、治理原則與長期價值。本卷回答「為什麼需要平台、平台負責什麼」。產品使用情境與能力由 [02 — Product Definition & Capability Architecture](../02-product-definition/README.md) 維護。跨版本的交付分期見 [02.2 — Release Roadmap｜版本與交付範圍](../02-product-definition/pages/02.2-release-roadmap-版本與交付範圍.md)，各版的範圍、排除項與驗收條件由對應的 Release 頁維護。

## 範圍與責任邊界

- **來源系統：** 企業文件與 KM 等來源的管理方負責原始內容及其使用授權。KP 在獲准範圍內接收或擷取資料，保留來源、版本與授權關聯。同步或回寫依個別來源的整合契約辦理。
- **KP：** 負責資料擷取、正規化與多種知識表示、可追溯的取用、資產治理與知識演進。不要求先建立完整的企業 Ontology，也不限定所有內容採同一種表示。
- **外部系統：** KP 不取代企業 SSO／授權決策服務、原 KM 業務流程或通用 Agent Runtime；依其身分與政策提供知識，應用和 Agent 依各自責任使用。

## 核心內容

### 企業問題與平台使命

資料散落在文件、企業系統與個人經驗；原始內容未整理，使用者要重複搜尋與核對，Agent 也缺乏一致且受管控的上下文。任務經驗如果只留在對話，不會自然成為可再利用的企業資產。KP 的使命是把這些來源轉為可理解、可查證、可治理的知識，使人、應用和 Agent 都能在授權範圍內使用；有價值的經驗經驗證後再回到企業資產。

### DIKW：企業大循環

| 層級 | 定義與例子 |
| --- | --- |
| Data | 原始資料和來源資產，例如 KM 文件、企業系統、API 與多模態資料；保留來源、版本及權限關聯。 |
| Information | 標準化或衍生表示，例如 Canonical、檢索用的 RAG 表示、LLM Wiki 與 Knowledge Graph。同一來源可有多種表示。 |
| Knowledge | 經驗證、可跨任務重用的知識，例如規則、SOP、方法與 Playbook；要能識別來源、適用範圍及版本。 |
| Wisdom | 依 Goal 和 Context 選擇、組合及應用 Knowledge 的策略，例如 Skill、Workflow、工具選擇與決策邏輯。 |

**大循環：** 擷取與轉換來源 → 整理和驗證可用知識 → 以服務提供 → 收集任務成效、回饋與證據 → 產生候選、評估並按政策核准 → 版本化發布，再供其他任務重用。這是知識複利的路徑，不要求每份資料都走到 Wisdom，也不是四個部署層。

**後續產品目標（Confirmed，2026-11-29）：** 將 Knowledge Factory 納入 DIKW 大循環的長程方向，使平台能持續從實際工作與受授權來源中發現知識缺口，形成改善候選、驗證、治理及發布，讓後續獨立任務受益。這是既有知識複利目標的具體化，而非取代 DIKW/WKID 或新增部署層。版本與範圍以 [02.2 — Release Roadmap｜版本與交付範圍](../02-product-definition/pages/02.2-release-roadmap-版本與交付範圍.md) 為準；研究與待驗證機制見 [Knowledge Factory × KP｜企業知識生產、Curator 與演進閉環](../90-research/pages/knowledge-factory-kp-企業知識生產-curator-與演進閉環.md)。實作方案、Feature ID 與版本待評審。

### WKID 任務執行小循環（Task Execution Loop）與正式資產的界線

Agent 從 Goal 與當前問題出發，由 Wisdom 層的 Skill 或 Workflow 選擇解法，再按需要取用 Knowledge、Information 或 Data。WKID 描述由目標帶動的逆向取用路徑，各層可按任務需要選用。任務內可調整的範圍僅限 Knowledge 與 Wisdom；Data 與 Information 維持唯讀。若要將任務成果升級為可跨任務重用的企業資產，須走評估與適用的發布治理流程。編修、重建、回寫及正式發布走各自的授權與治理流程。任務若需要重新匯入 Data，須先經人工核准。來源管理者或 Connector 依授權執行例行更新，與任務內的重新匯入分開處理；例行更新的核准方式由來源契約決定。獲明確委派的 Agent 可另行執行 Wiki 資產維護，留下可追溯的內容變更，發布依治理流程。見 [ADR｜KM 至知識服務的七步邏輯流程與介面邊界](../91-architecture-decisions/pages/adr-km-至知識服務的七步邏輯流程與介面邊界.md)。

### 平台原則

- **先設計完整生命週期。** 涵蓋擷取、轉換、驗證、使用、回饋、治理及重用，不以個別畫面或一次性問答定義平台。
- **一個來源可有多種表示，且都可追溯。** 來源、衍生結果與人工編修責任分開；可重用不代表可跨權限分享。
- **任務調整與資產發布分開。** 回饋與證據可形成候選，正式發布取決於品質、適用的人審與來源授權。
- **同時服務人與 Agent。** 依情境取得知識，保留清楚的互通介面，不讓入口不同而改變來源權限。

### 交付型態與策略成效

PaaS 提供處理、資產和治理基礎；AaaS 提供 Agent／應用可使用的知識能力；SaaS 提供入口、搜尋與 Wiki 體驗。這是三種交付型態，不是三套 Runtime；API／SDK／MCP／A2A 屬互通面向，不代表同一版本交付。

策略成效看「多久取得可用且可查證的知識」、「知識品質與信任」及「驗證過的成果是否跨任務重用」。產品驗收與指標口徑由 02 維護，目標值待試點基準確認。

### 術語

Canonical 是經獲准同步與正規化後的平台共用資產。Workspace 是 KP 的管理、配置與資料取用隔離單位，也是租戶（Tenant）邊界。建立 Workspace 時須申請來源使用範圍（Source Scope），核准後才可 Resource Binding，形成 Workspace Source Scope。每個 Workspace 可擁有多個知識庫（Knowledge Base，KB），每個 KB 歸屬一個 Workspace，且只能從該區有效 Source Scope 選用來源。[ADR｜平台共用 Canonical 與 Workspace Source Scope 授權](../91-architecture-decisions/pages/adr-platform-canonical-workspace-source-scope.md)。應用程式可選用所屬 Workspace 的一個或多個 KB，並限定各 KB 的來源範圍，合稱 App Knowledge Scope。使用者可透過該 App 在一次查詢中取用多個已選 KB 的內容。Wiki 是 Workspace 下的獨立資產，App 經 Serving Binding 選用；預設 User-level 依當前來源 ACL 限縮，Application-level 僅為共同讀權策略。實際讀取仍須通過來源授權，KP 不另設 Publication Grant。[ADR｜Wiki 資產解耦與 Source ACL Serving Strategy](../91-architecture-decisions/pages/adr-wiki-asset-decoupling-source-acl-serving-strategy.md)。決策見 [ADR｜Workspace Knowledge Base 歸屬、來源綁定與 App 使用範圍](../91-architecture-decisions/pages/adr-workspace-knowledge-base-歸屬來源綁定與-app-使用範圍.md)。實體關係見 [03.2 — Workspace 與知識資源綁定](../03-knowledge-architecture/pages/03.2-workspace-與知識資源綁定.md)。

Knowledge Asset 是受治理的知識資產；Representation 是資料或知識的表示；Projection 是由來源或 Canonical 產出的用途特定表示。DIKW 是概念模型，正式實體與版本在 03 定義。Wiki 索引／連結遍歷與獨立實體關係 KG 不同，後者交付另看 Roadmap。

## 跨卷依賴

[02 — Product Definition & Capability Architecture](../02-product-definition/README.md) 定義產品情境；[03 — Knowledge Architecture](../03-knowledge-architecture/README.md) 定義實體；[07 — Knowledge Evolution](../07-knowledge-evolution/README.md) 定義正式演進；[09 — Security & Governance](../09-security-governance/README.md) 定義政策與授權。

## 決策與待確認事項

**Confirmed：** 優先服務企業知識管理情境，資料來源可擴充。轉換內容或更換取用介面後，仍遵守來源授權。**Open：** 各交付型態的首批採用者、成功指標與回寫治理。看 [02.2 — Release Roadmap｜版本與交付範圍](../02-product-definition/pages/02.2-release-roadmap-版本與交付範圍.md) 的對應版本，不在本卷另列一份 Release 承諾。

## 參考資料

原稿保留供追溯：[Knowledge Platform — DIKW & Knowledge Compounding](../92-working-notes/pages/knowledge-platform-dikw-knowledge-compounding.md)、[Platform Foundation v0.1](../92-working-notes/pages/platform-foundation-v0.1.md)；文件正文以本卷為準。
