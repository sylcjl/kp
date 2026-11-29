# KP 交付文件審查｜v0.5–v2 的需求覆蓋、授權與驗收

> Source: https://app.notion.com/p/4262cf37e09d81b39963ed602b38a67a  
> Notion ID: `4262cf37e09d81b39963ed602b38a67a` — Notion is authoritative.


審查日期 <date start="2026-11-28" />。本頁記錄本次在現行文件中查到的差距。下列修正建議均為 Proposed，供產品負責人討論。正式範圍與驗收由各 Release 維護，架構決策由 91 維護。

## Workspace KB 定義複核

<date start="2026-11-28" />　從 Knowledge Platform 根頁沿子頁逐層核對 **97 頁**：01–12 卷及其子頁 70 頁，90–93 卷及其子頁 25 頁，另含專案首頁與專案說明 2 頁。本輪修正並讀回 **33 頁**。另核對 19 個工作包、15 個原生 Mermaid 圖，以及兩個內嵌檔案（v0.5 流程 SVG、11.4 互動線框 HTML）。歷史稿中的原話、已被取代的方案與外部產品術語按照各自標示的時點與產品解讀。

**現行定義。** Workspace 是隔離與管理邊界，每個 Workspace 可擁有多個 KB。Resource Binding 將來源納入指定 KB。App 可從所屬 Workspace 的多個 KB 選用來源，於一次查詢中涵蓋多個 KB。所選的 KB 與來源範圍形成該 App 的 Knowledge Scope。背景作業另查委派，代人查詢另查當事人對相關文件的現行來源讀權。[ADR｜Workspace Knowledge Base 歸屬、來源綁定與 App 使用範圍](../../91-architecture-decisions/pages/adr-workspace-knowledge-base-歸屬來源綁定與-app-使用範圍.md)　[03.2 — Workspace 與知識資源綁定](../../03-knowledge-architecture/pages/03.2-workspace-與知識資源綁定.md)　[09.2 — Workspace 隔離、資源角色與委派](../../09-security-governance/pages/09.2-workspace-隔離資源角色與委派.md)

| 本輪發現 | 已核對及修正的具體效果 |
| --- | --- |
| App 設定與 Workspace KB 納管混稱「綁定」 | v0.5 的設定頁儲存 App 選用的固定來源。v1 可從同一 KM 已納入 KB 的 Space 中加選或移除。從 App 移除 B 只縮小該 App 的範圍。設定畫面、工作包及 0.5-B／1-G 的取證文字對齊。[11.4 — Sitemap 與 Wireframe｜平台導覽與畫面原型](../../11-ui-ux-applications/pages/11.4-sitemap-與-wireframe-平台導覽與畫面原型.md)　[12.2 — 契約測試、整合驗證與證據](../../12-engineering-implementation/pages/12.2-契約測試整合驗證與證據.md) |
| 配置、來源讀權與實際處理混用 | Workspace KB 來源成員、App 選用關係、個人文件 ACL 分別處理。配置單位可為 Space，仍依實際文件查讀權。Schema 綁定指定 Wiki 的生成結構，Serving Binding 指定對外供應的正式版本。[09.3 — 來源 ACL 與衍生資料可見性](../../09-security-governance/pages/09.3-來源-acl-與衍生資料可見性.md)　[08.3 — Serving Binding、回饋與版本端點](../../08-agent-knowledge-services/pages/08.3-serving-binding-回饋與版本端點.md) |
| 七步架構的導言與編號表不同 | 第 3 步 Canonical 到第 4 步 Projection 之間檢查標準化文件品質。第 5 步 Wiki 候選到第 6 步 Serving 之間檢查候選品質、適用人審與發布決策。第 7 步是人員介面。[04.2 — 七步邏輯架構與元件交接](../../04-platform-technical-architecture/pages/04.2-七步邏輯架構與元件交接.md) |
| v2 重試範例對「同一任務」的解讀互相牴觸 | 在同一筆點檢任務中更正機型後，Agent 可依當前權限改用另一份適用的 SOP。兩次實際引用的來源版本各自可回溯。[v2｜Knowledge Feedback 與 WKID 小循環](../../02-product-definition/pages/v2-knowledge-feedback-與-wkid-小循環.md) |

**保留的待決項。** 本輪複核後已確認 Workspace 可有多個 KB，App 可在同一 Workspace 內跨 KB 查詢。跨 KB 查詢的交付版與正式驗收時點、KB 的識別方式、實體表與鍵值、KB 管理介面與 API，仍待後續評審。v0.5 A–H 與 v1 1-A～1-N 的產品通過狀態繼續由各 Release 依實測證據判定。

## 使用者需求複核結果

本次依使用者交接逐頁核對 KP 根目錄及下層頁面。文件、UI 規劃與版本準備度已完成複核。v0.5 以獲准的實際資料透過 API 上傳驗收；完整操作結果仍待取證。正式驗收由各 Release 維護。

前次需求覆蓋複核從 KP 首頁逐層檢查 94 頁，包含各版工作包、設計圖、欄位、授權範例、決策紀錄及歷史原稿。[01 — Platform Strategy & Foundation](../../01-platform-strategy/README.md) 維護平台責任與術語，[02 — Product Definition & Capability Architecture](../../02-product-definition/README.md) 維護跨版本情境。[03.2 — Workspace 與知識資源綁定](../../03-knowledge-architecture/pages/03.2-workspace-與知識資源綁定.md) 與 [09.2 — Workspace 隔離、資源角色與委派](../../09-security-governance/pages/09.2-workspace-隔離資源角色與委派.md) 當時已對齊 Workspace 的隔離邊界。後續決策進一步區分 Workspace KB 的來源與各 App 選用的範圍，見本頁「Workspace KB 定義複核」。舊雙層授權圖已移入 92 的歷史記錄。Wiki 試點 A–H 與 v1 檢索引擎的選型結果分開取證，兩者的交接見 [v0.5｜Wiki 可讀與 Agent 取用](../../02-product-definition/pages/v0.5-wiki-可讀與-agent-取用.md)。

| 項目 | 核對結果 | 主要維護位置 |
| --- | --- | --- |
| 平台定位與雙循環 | 01 說明企業 DIKW 知識累積、WKID 任務逆向取用，以及僅 Knowledge／Wisdom 可於任務中調整。Data 與 Information 唯讀，任務觸發 Data 重新匯入須先人工核准。03.1 補上 SOP、Skill 等資產的責任歸屬。 | [01 — Platform Strategy & Foundation](../../01-platform-strategy/README.md)、[03.1 — 知識領域模型與 DIKW](../../03-knowledge-architecture/pages/03.1-知識領域模型與-dikw.md)、[ADR｜KM 至知識服務的七步邏輯流程與介面邊界](../../91-architecture-decisions/pages/adr-km-至知識服務的七步邏輯流程與介面邊界.md) |
| 筆記本與 Agent | 01–12 與 90–93 都由根頁可達。03–12 以主題子頁放設計；KP 專用的 Agent 指示與繁中規範已連在根頁開頭。 | [Knowledge Platform](../../00-kp-index.md)、[KP Project Agent Instructions](../../93-writing-guidelines/project-agent-instructions.md)、[93 — KP Agent 書寫規範（中文版）](../../93-writing-guidelines/README.md) |
| 參照系統與 UI | WeKnora 為系統及 UI 主參照。Wiki 亦核對 Nashsu 的增量維護與人工待辦、OpenWiki 的版本證據與離線評估；來源更新、Reader／Reference、編寫與審核的 UI 行為均有設計頁。 | [WeKnora 設計對照｜租戶權限、Wiki 版本與知識發布](../../90-research/pages/weknora-設計對照-租戶權限-wiki-版本與知識發布.md)、[WeKnora、Nashsu、OpenWiki 與 GitBook 對照｜Wiki 維護、檢索與編修](../../90-research/pages/weknora-nashsu-openwiki-與-gitbook-對照.md)、[11 — UI/UX & Applications](../../11-ui-ux-applications/README.md) |
| 能力、版本與 Stories | 本次後續決策已對回各 Release 與直屬工作包。v0.5 沿用 A–H 及 14 條 Stories，補上人端基本搜尋與設定 App 固定選用來源的獨立頁面。v1 已列 1-A 至 1-N 共 14 項驗收及 16 條 Stories，涵蓋同一 KM 多 Space 自助配置、OPS-01／02 上線條件、最小 Chat／Knowledge API 與多種 Wiki schema 客製化。v2 的目標定為 Knowledge Feedback 與 WKID 小循環；詳細驗收及候選增量的狀態見 v2 正式頁。 | [02.1 — Overall Feature Map｜產品能力地圖](../../02-product-definition/pages/02.1-overall-feature-map-產品能力地圖.md)、[02.2 — Release Roadmap｜版本與交付範圍](../../02-product-definition/pages/02.2-release-roadmap-版本與交付範圍.md) |
| v0.5 唯讀 MVP | 正式條件從平台 API 收件開始；將同一來源第二次上傳的新版本、Canonical 版本，連到同一輪發布及人／Agent 讀回的新內容與 Reference。單一來源群組的讀取、失權阻擋或整份停供，以及同版品質、治理及資產切版，仍須用真實試點取證。 | [v0.5｜Wiki 可讀與 Agent 取用](../../02-product-definition/pages/v0.5-wiki-可讀與-agent-取用.md)、[WP0｜試點與整合](../../02-product-definition/pages/v0.5-wp0-試點與整合.md) |
| v1 與 v2 | v1 文件 Hybrid 與可實際編寫的 Wiki 各自驗收，整合 Story 已連到品質與治理兩項 Feature。v2 將 Knowledge Feedback 用於同一任務內的 WKID 調整及效果核對；進階編修與跨入口回饋另依候選狀態評估。 | [v1｜文字＋向量 Hybrid RAG 與可編修 LLM Wiki](../../02-product-definition/pages/v1-文字向量-hybrid-rag-與可編修-llm-wiki.md)、[v2｜Knowledge Feedback 與 WKID 小循環](../../02-product-definition/pages/v2-knowledge-feedback-與-wkid-小循環.md) |

## 審查結論與範圍

初次審查時的盤點如下；最新版本決策及 v0.5／v1 的數量見上方「使用者需求複核結果」。當時 v0.5 有 7 個工作包、12 條 Stories，v1 有 7 個工作包、13 條，v2 有 5 個候選工作包、5 條。30 個 Story ID 各自唯一，Story 引用的 Feature ID 都能對回 02.1。每個 WP 都可自該版主頁直接進入，92 的三份舊工作總表已標明歷史用途。

本次從 KP 根目錄盤點 93 個頁面，逐一對照 19 個 WP，並就下列發現追查對應設計、ADR 與歷史原稿。重點是團隊能否按文件證明交付。真實 KM、既有 Agent 和權限異動的執行結果仍待試點取證。[02.1 — Overall Feature Map｜產品能力地圖](../../02-product-definition/pages/02.1-overall-feature-map-產品能力地圖.md) · [02.2 — Release Roadmap｜版本與交付範圍](../../02-product-definition/pages/02.2-release-roadmap-版本與交付範圍.md) · [v0.5｜Wiki 可讀與 Agent 取用](../../02-product-definition/pages/v0.5-wiki-可讀與-agent-取用.md) · [v1｜文字＋向量 Hybrid RAG 與可編修 LLM Wiki](../../02-product-definition/pages/v1-文字向量-hybrid-rag-與可編修-llm-wiki.md) · [v2｜Knowledge Feedback 與 WKID 小循環](../../02-product-definition/pages/v2-knowledge-feedback-與-wkid-小循環.md)

## 優先處理的驗收缺口

以下保留審查當時的發現。產品負責人其後已確認權限分期，原 0.5-B 的綁定與委派組合、C 的逐人可見性及 D 的個別撤權，由 v1 的 1-G、1-H、1-I 在同一既有 KM 的多個 Space 與文件間驗證。v0.5 現行入口為有權呼叫者向平台 API 上傳固定範圍的資料，讀者限共同群組，失權後不等重建即可阻擋或整份停供。舊有外部來源綁定及 KM 連線測試屬當時建議。最新依據見 [ADR（草案）｜Workspace 資源授權與 Application／Agent 身分](../../91-architecture-decisions/pages/adr-workspace-資源授權與-application-agent-身分.md)。

### v0.5｜0.5-B 無法分辨哪一層限制了背景讀取

目前 App 綁 A、B，背景身分也只獲委派 A、B，檢查未讀 C。即使實作只檢查 App 或只檢查委派，仍會得到相同結果。05-1-01 要求實際可處理的範圍是兩者交集。

建議由 WP1、WP5 對同一組來源驗三種情況：兩邊皆允許時可處理、只有 App 綁定時不得處理、只有背景身分獲委派時也不得處理。證據回到 0.5-B，代人查詢的原 KM ACL 另由 0.5-C／D 驗證。這項補測不依賴 PDP 的遠端呼叫策略。[v0.5｜Wiki 可讀與 Agent 取用](../../02-product-definition/pages/v0.5-wiki-可讀與-agent-取用.md) · [WP1｜平台骨架、API 上傳與 Canonical](../../02-product-definition/pages/v0.5-wp1-平台骨架-api-上傳與-canonical.md) · [WP5｜來源授權與撤權](../../02-product-definition/pages/v0.5-wp5-來源授權與撤權.md) · [09.3 — 來源 ACL 與衍生資料可見性](../../09-security-governance/pages/09.3-來源-acl-與衍生資料可見性.md)

### v1｜Wiki 寫入成功後，來源 ACL 還要跟到讀者端

1-3-02、1-5-02、1-6-03 分別涵蓋實際寫入、委派範圍與受控入口。現有例子能攔下沒有寫權的 Agent，但少了一個已獲寫權、且內容涉及不同來源權限的完整案例。編輯者能讀 B，不代表只可讀 A 的讀者能看見修訂中的 B。畫面上列出的 Reference 也可能少於實際來源依賴。

建議沿用 A／B 測試資料，讓獲授權的 Agent 使用受限來源 B 修訂原先 A 讀者可見的 Wiki，再以 A-only 與 A+B 兩個身分讀回。核對實際開放的頁面、引用與 Agent 回答；有開放修訂預覽時亦納入。允許何種安全呈現由設計決定，驗證重點是受限內容的可見性。證據由 WP3、WP5、WP6 交 WP0。[WP3｜Wiki 編寫與資產版本](../../02-product-definition/pages/v1-wp3-wiki-編寫與資產版本.md) · [WP5｜RAG ACL 與人員／Agent 編寫授權](../../02-product-definition/pages/v1-wp5-rag-acl-與人員-agent-編寫授權.md) · [WP6｜檢索、Wiki 取用與 Agent 編寫入口](../../02-product-definition/pages/v1-wp6-檢索-wiki-取用與-agent-編寫入口.md) · [03.3 — 來源 Lineage、版本與 Reference](../../03-knowledge-architecture/pages/03.3-來源-lineage-版本與-reference.md) · [09.4 — Agent 執行身分與撤權](../../09-security-governance/pages/09.4-agent-執行身分與撤權.md)

### v0.5｜手動更新成功與 Wiki 品質檢查都需要正式取證位置

- **手動更新（SRC-02）。** Roadmap 已列入，Story 05-1-02 要求可更新並知道是否成功。0.5-A 可用首次匯入通過，0.5-F 驗手動重跑失敗。建議 WP1 在同一真實來源更新一次，記下新來源版本、對應的 Canonical 版本與作業結果，將證據掛回 Release 正式條件。[02.2 — Release Roadmap｜版本與交付範圍](../../02-product-definition/pages/02.2-release-roadmap-版本與交付範圍.md) · [WP1｜平台骨架、API 上傳與 Canonical](../../02-product-definition/pages/v0.5-wp1-平台骨架-api-上傳與-canonical.md) · [v0.5｜Wiki 可讀與 Agent 取用](../../02-product-definition/pages/v0.5-wiki-可讀與-agent-取用.md)
- **Wiki 品質檢查（QLT-02）。** 七步 ADR 已確認 Wiki 正式供應前要經過品質檢查。0.5-E 檢 Canonical，0.5-F 看待審或重跑失敗。WP2 有同版品質結果，Release 未明確要求將該結果對回實際供應的 Wiki。建議在 A 或 F 連起受檢候選、品質結果、治理決策與發布版。規則、數值門檻及例外處置各自維持既有狀態。[ADR｜KM 至知識服務的七步邏輯流程與介面邊界](../../91-architecture-decisions/pages/adr-km-至知識服務的七步邏輯流程與介面邊界.md) · [WP2｜Quality](../../02-product-definition/pages/v0.5-wp2-quality.md) · [WP3｜Wiki Generate、資產與 Reference](../../02-product-definition/pages/v0.5-wp3-wiki-generate-資產與-reference.md) · [WP4｜Governance](../../02-product-definition/pages/v0.5-wp4-governance.md)

### v1｜整合驗收需要收到發布決策，文件檢索需要能回查同版來源

- **Wiki 整合。** WP0 的 Story 要整合人員與 Agent 編寫、未審不供應，頁首及 Release 的對照卻未把 WP0 列入人員編寫 1-C 或治理 1-E。WP0 的交接點名 WP1、2、3、5、6，漏列 WP4 的決策紀錄。建議補齊雙向對照，並以一次實際修訂串起同版品質證據、適用的治理決策、資產切版與讀回。[v1｜文字＋向量 Hybrid RAG 與可編修 LLM Wiki](../../02-product-definition/pages/v1-文字向量-hybrid-rag-與可編修-llm-wiki.md) · [WP0｜整合驗收](../../02-product-definition/pages/v1-wp0-整合驗收.md) · [WP4｜編寫後的審核與發布](../../02-product-definition/pages/v1-wp4-編寫後的審核與發布.md)
- **文件檢索與引用。** WP1 要提供文字與向量索引，08.1 要求文件結果可核對來源，03.3 的 Evidence Reference 範例目前只示範 Wiki 段落。建議在 03.3 補一個文件命中如何回到相同來源版本與 Canonical 位置的例子，再用來源換版、其中一路索引尚未更新來驗證引用。Hybrid 融合與 fallback 可另外決定。[WP1｜文件索引與來源處理](../../02-product-definition/pages/v1-wp1-文件索引與來源處理.md) · [WP6｜檢索、Wiki 取用與 Agent 編寫入口](../../02-product-definition/pages/v1-wp6-檢索-wiki-取用與-agent-編寫入口.md) · [08.1 — Knowledge Serving、Retrieval 與 Reference](../../08-agent-knowledge-services/pages/08.1-knowledge-serving-retrieval-與-reference.md) · [03.3 — 來源 Lineage、版本與 Reference](../../03-knowledge-architecture/pages/03.3-來源-lineage-版本與-reference.md)

## 能力地圖、Roadmap 與候選範圍

- **FIND-01 的 Layer。** 02.1 定義 L4 負責搜尋能力、L5 呈現；02.2 只在 v0.5 的 L5 格列「人端基本搜尋」。建議在交付圖表達 L4 主歸屬與 L5 的使用關係，保留候選標記及單一 Feature ID。[02.1 — Overall Feature Map｜產品能力地圖](../../02-product-definition/pages/02.1-overall-feature-map-產品能力地圖.md) · [02.2 — Release Roadmap｜版本與交付範圍](../../02-product-definition/pages/02.2-release-roadmap-版本與交付範圍.md)
- **ASSET-02 的動詞。** 02.1 使用「Agent 協助」，只看字典可能把回傳建議文字也算成編寫。建議字典寫明「獲授權的人員與 Agent 能在 KP 寫入實際 Wiki 內容變更」，版本承諾維持由 Release 管理。[02.1 — Overall Feature Map｜產品能力地圖](../../02-product-definition/pages/02.1-overall-feature-map-產品能力地圖.md) · [06.3 — Wiki 編修與人員／Agent 協作](../../06-knowledge-management/pages/06.3-wiki-編修與人員-agent-協作.md) · [v1｜文字＋向量 Hybrid RAG 與可編修 LLM Wiki](../../02-product-definition/pages/v1-文字向量-hybrid-rag-與可編修-llm-wiki.md)
- **v2 的分流。** Roadmap 在 Quality 欄寫「品質分流深化」，WP2 的交付是品質證據，送人審與回復決策在 WP4。建議分別寫清楚證據與決策，兩者均保留候選。另外，WP6 的回饋歸因可直接連到 08.3，減少繞經 Release 查設計。[02.2 — Release Roadmap｜版本與交付範圍](../../02-product-definition/pages/02.2-release-roadmap-版本與交付範圍.md) · [WP2｜進階品質證據](../../02-product-definition/pages/v2-wp2-進階品質證據.md) · [WP4｜人審分流與回復治理](../../02-product-definition/pages/v2-wp4-人審分流與回復治理.md) · [WP6｜進階 Agent 協作與回饋](../../02-product-definition/pages/v2-wp6-進階-agent-協作與回饋.md) · [08.3 — Serving Binding、回饋與版本端點](../../08-agent-knowledge-services/pages/08.3-serving-binding-回饋與版本端點.md)

## 平台原意與版本文件的兩個邊界

- **任務觸發的 Data 重新匯入。** 最初的 WKID 說明要求任務中的 Data／Information 唯讀，Agent 若因任務需要重新匯入 Data，須有人核准。01 把「所有重新匯入一律人工核准」列為 Open，07.1 只說來源更新經受治理的流程。兩個命題的適用範圍不同。建議 01 明確區分任務內 Agent、受委派的 Wiki 編寫，以及 Connector 例行同步。若有後續決策改變最初的限制，應連到對應 ADR。[01 — Platform Strategy & Foundation](../../01-platform-strategy/README.md) · [07.1 — 評估證據與改善候選](../../07-knowledge-evolution/pages/07.1-評估證據與改善候選.md) · [06.3 — Wiki 編修與人員／Agent 協作](../../06-knowledge-management/pages/06.3-wiki-編修與人員-agent-協作.md) · [05.1 — 來源 Connector、匯入與同步](../../05-knowledge-processing/pages/05.1-來源-connector-匯入與同步.md)
- **企業知識累積在能力地圖的定位。** 01 定義跨任務複用，07.1 列有 SOP、Playbook、Skill 與 Workflow 的候選、評估和升級。02.1 現有條目涵蓋回饋歸因與 Wiki 發布，但讀者無法由地圖直接追到這段企業循環。建議先釐清 02.1 是全平台長程地圖，還是只收已具體化的能力。若涵蓋長程，可先標示策略方向、連回 07.1；列入哪個版本另由產品決定。[01 — Platform Strategy & Foundation](../../01-platform-strategy/README.md) · [02.1 — Overall Feature Map｜產品能力地圖](../../02-product-definition/pages/02.1-overall-feature-map-產品能力地圖.md) · [07.1 — 評估證據與改善候選](../../07-knowledge-evolution/pages/07.1-評估證據與改善候選.md)

## 已核對的邊界

v0.5 是唯讀試點。v1 的文件 Hybrid RAG 與人員／Agent 真實編寫 Wiki 各自驗收。v2 的五個 WP 都是待選增量。KP 的 PEP 與公司 SpiceDB 作為外接 PDP 的分工已確認，授權 ADR 其餘提案、遠端重驗方式及實際撤權時效按原狀態判讀。Agent 觸發、能否新增頁、寫入狀態、再生成衝突、審核與發布角色，以及 Hybrid 融合、fallback 和門檻均留待討論。[v0.5｜Wiki 可讀與 Agent 取用](../../02-product-definition/pages/v0.5-wiki-可讀與-agent-取用.md) · [v1｜文字＋向量 Hybrid RAG 與可編修 LLM Wiki](../../02-product-definition/pages/v1-文字向量-hybrid-rag-與可編修-llm-wiki.md) · [v2｜Knowledge Feedback 與 WKID 小循環](../../02-product-definition/pages/v2-knowledge-feedback-與-wkid-小循環.md) · [ADR（草案）｜Workspace 資源授權與 Application／Agent 身分](../../91-architecture-decisions/pages/adr-workspace-資源授權與-application-agent-身分.md)

## 審查後的文件更新

<date start="2026-11-28" /> 已核對 WeKnora 的系統與 UI，Wiki 同步參照 Nashsu 與 OpenWiki。外部研究見 [WeKnora 設計對照｜租戶權限、Wiki 版本與知識發布](../../90-research/pages/weknora-設計對照-租戶權限-wiki-版本與知識發布.md)、[WeKnora、Nashsu、OpenWiki 與 GitBook 對照｜Wiki 維護、檢索與編修](../../90-research/pages/weknora-nashsu-openwiki-與-gitbook-對照.md)。上述發現保留為審查當時的紀錄；現況查 [02.1 — Overall Feature Map｜產品能力地圖](../../02-product-definition/pages/02.1-overall-feature-map-產品能力地圖.md)、[02.2 — Release Roadmap｜版本與交付範圍](../../02-product-definition/pages/02.2-release-roadmap-版本與交付範圍.md)、[v0.5｜Wiki 可讀與 Agent 取用](../../02-product-definition/pages/v0.5-wiki-可讀與-agent-取用.md)、[v1｜文字＋向量 Hybrid RAG 與可編修 LLM Wiki](../../02-product-definition/pages/v1-文字向量-hybrid-rag-與可編修-llm-wiki.md)。兩版主頁分別載明 MVP 範圍或 v1 增量、已補正的驗收與待取證事項；UI 設計從 [11.1 — Console 導覽與管理體驗](../../11-ui-ux-applications/pages/11.1-console-導覽與管理體驗.md)、[11.2 — Wiki Reader、搜尋、Reference 與 Chat](../../11-ui-ux-applications/pages/11.2-wiki-reader-搜尋-reference-與-chat.md)、[11.3 — Wiki 設定、編修與審核介面](../../11-ui-ux-applications/pages/11.3-wiki-設定編修與審核介面.md) 進入。正式試點仍待真實資料與帳號驗證。

