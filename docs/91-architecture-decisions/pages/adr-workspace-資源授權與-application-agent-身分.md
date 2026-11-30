# ADR（草案）｜Workspace 資源授權與 Application／Agent 身分

> Source: https://app.notion.com/p/4252cf37e09d81c3b173ca1d4d02ed41  
> Notion ID: `4252cf37e09d81c3b173ca1d4d02ed41` — Notion is authoritative.  
> Synced: 2026-11-30 (Wiki asset decoupling / Source ACL strategy).

**2026-11-30｜Serving Strategy 已確認：** [ADR｜Wiki 資產解耦與 Source ACL Serving Strategy](adr-wiki-asset-decoupling-source-acl-serving-strategy.md) 確認 KM Source Read ACL 為資料讀權權威；User-level 為預設，Application-level 只能在 App Audience 全員具服務選用來源的共同讀權時啟用。公司 PDP 仍主責 KP 資源操作，PEP 執行 Scope、來源 ACL、委派及強制政策。不另設 Publication Grant；配置與查詢最佳化不能替代來源授權，失效先阻斷。具體群組證明、新鮮度及策略 UI 未定。

**2026-11-30｜模型更新：** 依 [ADR｜平台共用 Canonical 與 Workspace Source Scope 授權](adr-platform-canonical-workspace-source-scope.md)，Canonical 為平台共用資產。Workspace 建立時申請 Source Scope，核准後 Resource Binding，KB 僅從該 Scope 選用；App 選用同區 KB。先前把 Resource Binding 定義為 KB 配置或 Canonical 歸屬 Workspace 的前提已取代。公司 PDP、來源 ACL、委派及撤權語意不變；執行時必須額外檢查有效 Workspace Binding。

## 領域決策更新（Confirmed）

Workspace 即平台 tenant，是單一管理隔離實體。每個 Workspace 可管理多個 KB。Resource Binding 將來源納入指定 KB。App 可在同一 Workspace 的多個 KB 中選用來源，並在一次查詢中取用其有權範圍。KB 的產品歸屬見 [ADR｜Workspace Knowledge Base 歸屬、來源綁定與 App 使用範圍](adr-workspace-knowledge-base-歸屬來源綁定與-app-使用範圍.md)。PEP 針對實際 Workspace、App、資產與操作取得授權判斷，並保留適用的來源 ACL。公司 SpiceDB 主責 KP 資源政策。Workspace KB 的來源成員與 App 選用範圍是配置資訊，讀取與操作另依當前授權判定。原題「Tenant 資源授權與 Application／Agent 身分」中的 tenant 指此 Workspace。早期獨立 KB 的 Owner 與 ACL 已被取代（Superseded）。詳 [03.2 — Workspace 與知識資源綁定](../../03-knowledge-architecture/pages/03.2-workspace-與知識資源綁定.md)。

**狀態｜授權模型 Proposed；整合邊界及 v0.5／v1 交付分期 Confirmed。**  
**編號與負責人：待指派**

## 背景與變更範圍

原提案以 tenant（現稱 Workspace）、Resource Owner 與 Resource Scope 描述隔離、管理責任與資源歸屬，但未說明誰發出請求、執行哪個動作，以及 App 或 Agent 代誰執行。本提案補上決策輸入，不新增隔離層，也不改動跨 Workspace 處理共用的既有草案。

## 已確認的整合邊界

**Confirmed｜架構邊界：** KP 的 PEP（Policy Enforcement Point）在受保護操作上執行授權；PDP（Policy Decision Point）外接公司的政策引擎 SpiceDB。企業 SSO 驗明身分，不能取代授權；政策判斷也必須同時滿足適用的來源授權。v0.5 核對上傳、背景處理與群組使用資料的依據，直接介接外部來源時才核對對應的原生 ACL。這項決定不等於已定案角色、資源關係、部署拓撲或每次檢查都必須遠端呼叫。

**Open：** 哪些資源操作要檢查、由哪個 PEP 執行、何時向外部 PDP 重取決策、資源關係由誰維護，以及各來源 ACL 的結合、撤權和故障行為。設計議題的維護入口見 [09.1 — 身分驗證與授權執行](../../09-security-governance/pages/09.1-身分驗證與授權執行.md)。交付分期另見本頁已確認決策；其餘授權模型仍為 Proposed。

## 建議方案

- **Workspace（隔離邊界）。** 請求必須解析到資源所屬的可信 Workspace。Workspace Owner 僅在企業政策允許範圍內管理委派，另受來源授權、分類及其他強制限制。
- **Resource Owner（關係）：** 擁有、管理或委派是特定資源關係；與一般 Reader、Editor、Reviewer、Publisher 分離。不要把 Owner 當成位於 Workspace 與知識範圍 之間的必經層。
- **Resource Scope（可授權的目標集合）：** 針對 Workspace、Wiki、Agent、Application 或來源資源判定操作權，另依 Workspace KB 收錄的來源與 App 實際選用的範圍限縮資料。繼承按資源型別及動作明定，不做全量傳遞。從哪裡取得知識，仍受來源可見性約束。
- **Principal ＋ Action：** Principal 可為人員或具獨立身分的 Application／Agent；支援至少 read、propose、edit\_draft、approve/publish、manage\_policy。API 是入口，不是另一個 Owner；憑證用於驗明呼叫者並限制 Scope，不自行授予資源權限。Application 的管理人不因擁有 App 就能讀取該 App 選用的全部來源資產。
- **呼叫模式：** 背景作業僅用自己的委派權限；使用者觸發的 App／Agent 呼叫取使用者與執行身分的有效權限交集，並受 API Scope、Workspace 與來源政策限制。資源 read／write／publish 各有授權執行點；長作業在提交或發布時重驗。每個執行點是否要即時重新呼叫公司 PDP，屬整合契約待決。無法確認則拒絕。應記錄發起人、執行身分、動作、資源與結果。

## v1 既有 KM 的來源配置、委派與讀權

來源：[應用場景原始記錄｜Agent 維護、LLM Wiki 客製與 Gating Policy](../../92-working-notes/pages/應用場景原始記錄-agent-維護-llm-wiki-客製與-gating-policy.md)；產品驗收見 [02 — Product Definition & Capability Architecture](../../02-product-definition/README.md)。

- **處理範圍：** 有目標 App 配置權的維護者可在設定頁自助調整同一既有 KM 的多個 Space，從 Workspace KB 中加選或移除該 App 使用的 Space 後儲存，並可重新開啟查閱 App 的生效集合。背景 Agent／Worker 可處理該 App 已選用且執行身分受明確委派的資源，不要求與任一終端使用者的權限相同。來源 Space 是原生資源，KP Workspace 另負責資產管理隔離。
- **人員可見範圍：** 直接 UI 與代使用者執行的 Agent，都只在 App 已授權範圍、執行身分範圍與使用者原 KM 授權交集內提供內容。互動式模型上下文、工具呼叫及快取也必須遵守此範圍。Wiki 編輯與發布仍另外驗 KP 權限。
- **衍生內容：** 對含多來源的產物檢查實際依賴，不以移除引用當作遮蔽。v1 若沒有可驗證的安全分離，以頁面為粒度保守限制；之後再比較按 Space 編排、區塊級來源依賴與分開生成等方案。標題、片段、摘要、連結、結果數、歷史與下載不得由旁路揭露。來源撤權處理與非同步重算分離。
- **v1 驗收與待確認的整合契約：** 測試同一 App 從 Workspace KB 選用 A／B 時，甲只讀 A，乙可讀 A／B；並在已暖快取和既有 Wiki 版本上撤銷乙對 B 的權限。確認來源身分如何映射、ACL 更新／撤權契約、在途工作重驗與混合頁最小安全粒度。

**授權設計與分版驗證入口：** [09 — Security & Governance](../../09-security-governance/README.md) 維護 ACL 與撤權分工；[12 — Engineering & Implementation](../../12-engineering-implementation/README.md) 維護試點取證方法。v0.5 的試點上傳資料、可信異動訊號與生效時效待驗證。

## 資源管理委派與 Wiki 頁面受眾（Proposed）

既有決策已將來源納入 KB、App 選用來源、服務處理委派及個人文件讀權分開。本提案補上兩個問題：誰可把指定 KB 提供給某個 App，以及生成的某一頁 Wiki 能提供給誰。產品上的 Wiki 是 KP 管理、可獨立版本化的資產，位於 Workspace 邊界內。App 提供生成與服務的配置情境，一頁可實際取材自數個所選 KB。

**管理與服務。** 建議公司政策可把特定 KB 的來源維護，以及將該 KB 提供給指定 App 的權限，委派給不同主體。設定 App 的人須具目標 App 配置權，且該 App 獲准使用所選 KB 與來源。KB 納管時應核對來源提供方允許的用途。實際生成與閱讀各自驗證執行身分及來源權限。具體操作見 [09.2 — Workspace 隔離、資源角色與委派](../../09-security-governance/pages/09.2-workspace-隔離資源角色與委派.md)。

**頁面可見性。** 建議由 Wiki 提供基準讀者範圍。若業務需要，可在穩定的 Wiki Page 上再指定較小的讀者群。每個 Page Version 分別保存實際使用的完整來源依賴。讀取時，平台核對這次的 App 與入口、當前 Wiki／頁面政策，以及該頁版每項必要依賴的範圍與現行授權。讀者可有全部來源讀權，但仍被頁面受眾限制。反之，列入受眾的人仍要符合每項來源限制。詳見 [09.3 — 來源 ACL 與衍生資料可見性](../../09-security-governance/pages/09.3-來源-acl-與衍生資料可見性.md)。

**取捨與待決。** 逐頁判定可見性可保留同一份正式 Wiki，讓不同讀者看到合法頁面。只採 Wiki 共用受眾較易維運；若「來源均可讀、業務整理頁仍限主管」是實際需求，再開放授權者逐頁限縮。逐頁受眾是否產品化、誰可調整、公司 PDP 的資源映射，以及 KB 是否另設終端讀者群，均待決。v0.5 與 v1 已確認的授權分期依後文。

## 替代方案與代價

只用 Workspace 角色容易上線，但仍須區別不同 App、綁定資源與操作權。完整多層繼承彈性高，但難以看清權限擴張。建議先做固定角色、明確的資源委派與最少繼承；代價是 App／Agent 開通流程及授權回歸測試會增加。

## Workspace、App 與服務入口補充（Proposed）

Workspace 管理 KB 內的來源，App 在 KB 中選用來源，Wiki／Serving 設定可再限縮該 App 的範圍。管理 App、使用 App、讀取來源與發布 Wiki 各自授權。是否同一 Wiki 自動建立獨立 Agent／API／Chat 不視為權限決策，服務映射及共用回饋見 [ADR（草案）｜Workspace／Application／Wiki 的服務綁定與統一回饋](adr-workspace-application-wiki-的服務綁定與統一回饋.md)。

## 驗證與待決

同一個 Agent 在知識範圍 A 內僅可對已授權資產執行 read 與 propose，在範圍 B 內沒有對應資產的操作權；不得因跨 API、背景作業或 App 的 Owner 權限而能讀 B。具 approve 權的 Agent 維護人也不能藉 Agent 自審高風險更新；已撤銷的委派不能在長作業提交時生效。待確認公司 PDP 支援的資源關係與撤權一致性，以及 App 與 Agent 的憑證配置。

關聯：[03 — Knowledge Architecture](../../03-knowledge-architecture/README.md)、[08 — Agent & Knowledge Services](../../08-agent-knowledge-services/README.md)、[09 — Security & Governance](../../09-security-governance/README.md) 與 [ADR（草案）｜跨 Workspace 處理結果重用與獨立授權](adr-跨-workspace-處理結果重用與獨立授權.md)（既有 Proposed）。

## 來源

[應用場景原始記錄｜Agent 維護、LLM Wiki 客製與 Gating Policy](../../92-working-notes/pages/應用場景原始記錄-agent-維護-llm-wiki-客製與-gating-policy.md)。

外部參考：[SpiceDB Schema Language Reference](https://authzed.com/docs/spicedb/concepts/schema)。該文件支持以關係推導權限的建模方式，不代表公司 PDP 已支援本草案。

## 設計子頁

[09.1 — 身分驗證與授權執行](../../09-security-governance/pages/09.1-身分驗證與授權執行.md)、[09.2 — Workspace 隔離、資源角色與委派](../../09-security-governance/pages/09.2-workspace-隔離資源角色與委派.md)、[09.3 — 來源 ACL 與衍生資料可見性](../../09-security-governance/pages/09.3-來源-acl-與衍生資料可見性.md)、[09.4 — Agent 執行身分與撤權](../../09-security-governance/pages/09.4-agent-執行身分與撤權.md)。此處只提供設計入口，不變更決策狀態。

## 已確認的交付分期｜單一群組唯讀 MVP 與 v1 細粒度授權

**Confirmed｜產品負責人已接受此分期。決策日期為 ****2026-11-28****。** v0.5 從獲授權呼叫者經 KP API 上傳的固定資料範圍開始，涵蓋一個共同群組、一份發布版 Wiki 與一個既有唯讀 Agent。每份上傳資料與附件須有允許平台處理、群組取用衍生內容的依據。來源接入決策見 [ADR｜KM 至知識服務的七步邏輯流程與介面邊界](adr-km-至知識服務的七步邏輯流程與介面邊界.md)。

- **v0.5 處理與讀取。** 確認上傳者身分、允許提交的來源範圍與平台的背景處理範圍，以一個不獲准提交的反例驗證拒絕。用群組內外帳號分別走 Reader、代查 Agent、Reference、舊連結與實際開放的會話。上傳權與背景處理權僅限制提交及處理範圍，提供衍生內容時仍須執行讀者的授權。
- **v0.5 失權。** 優先沿用與來源一致的既有控制，讓失權者下次取用即被阻擋，無須重新生成。若只能可靠得知變更並停供整份試點 Wiki，已同意暫停所有成員的取用。停供須涵蓋已發布的舊版及所有實際入口，重新確認共同讀權後才恢復。若兩條路徑皆無法驗證，僅以明確核准全群可持有及閱讀衍生內容的資料作工程驗證。對依賴即時外部 ACL 且無可信異動途徑的資料，延後納入。
- **v1 細粒度授權。** 驗證 App 已配置的既有 KM 資源與背景委派交集、逐人逐文件的原 KM ACL，以及同一 KM 內不同資源混合生成的內容；無法安全隔離時拒絕整頁。單人撤權不等重建，仍有權者可繼續使用。逐人檢查涵蓋實際開放的 UI、Agent、查詢、引用、舊連結及舊版、快取與會話。文件 Hybrid 與人員／Agent 的 Wiki 編寫、發布分權仍依 v1 驗收。
- **影響與待驗。** v0.5 的 B／C／D 分別驗證獲准的上傳與處理範圍、試點群組與失權阻擋或整份停供。F 所保留的舊版也受相同限制。原 B／C／D 的委派、逐人逐文件與個別撤權條件分別由 v1 的 1-G／1-H／1-I 驗收，可在同一既有 KM 內取證。沿用 KP PEP 與公司 SpiceDB PDP 的邊界；新增串接能否延後，取決於既有入口能否等效實施控制。獲准上傳的實際試點資料、測試帳號、可信權限異動與入口阻擋仍待實測。權限管理後台與撤權時效數值另行評估。

現行版本承諾見 [v0.5｜Wiki 可讀與 Agent 取用](../../02-product-definition/pages/v0.5-wiki-可讀與-agent-取用.md) 與 [v1｜文字＋向量 Hybrid RAG 與可編修 LLM Wiki](../../02-product-definition/pages/v1-文字向量-hybrid-rag-與可編修-llm-wiki.md)。

## 整合評審補充（Proposed）

各 Workspace 分別持有 KB 與資產參照。App 可從本 Workspace 的多個 KB 選用來源，形成 App Knowledge Scope。跨 KB 查詢逐一對來源套用當前有效授權，再提供可合法揭露的結果與引用。跨 Workspace 分享若獲採用，需要明確授權及接收方的獨立參照。內部處理結果重用另依 [ADR（草案）｜跨 Workspace 處理結果重用與獨立授權](adr-跨-workspace-處理結果重用與獨立授權.md) 評審。Organization 是後續重用政策域的候選，v0.5 各 Workspace 獨立處理。

公司 SpiceDB 是唯一 KP 資源關係決策權威；KP 定義領域角色及操作映射，不另建競爭 RBAC evaluator。公司政策派發、關係寫入權與一致性契約待確認。若 KP 獲准管理關係，可採 transactional outbox 同步，未完成授權不放行；撤權須先建立拒絕屏障，不能等待非同步同步完成。

Platform 與 Data Plane 視為同一邏輯信任域；入口 PEP 建立可信且限縮的 Authorization Context，內部操作驗證並執行 Scope，不要求每個模組重複呼叫 PDP。跨信任域、動作或資源改變、長作業提交及決策失效時重新取得足夠新鮮的決策。細節見 [09.1 — 身分驗證與授權執行](../../09-security-governance/pages/09.1-身分驗證與授權執行.md)、[09.2 — Workspace 隔離、資源角色與委派](../../09-security-governance/pages/09.2-workspace-隔離資源角色與委派.md)。既有 [ADR（草案）｜跨 Workspace 處理結果重用與獨立授權](adr-跨-workspace-處理結果重用與獨立授權.md) 的隔離與撤權要求不變；不新增 Release 承諾。

## 已被取代的場景前提（Superseded｜原部門級 KM 假設）

原提案的授權設計以公司部門級 KM 使用場景為主，不納入個人知識管理、私人 KB 或個人 Workspace。員工仍是授權及稽核 Principal；個人來源讀權仍須依公司 KM ACL 判斷，不因部門場景而取消。當時的 tenant 與部門的映射、跨部門資源及群組委派模型仍為 Proposed／Open，不預設一對一。

## 場景前提修正（Confirmed｜2026-11-28，取代前述部門級場景限制）

公司 KM 的主要來源授權粒度是 Space，可授權指定群組或個人。部門是目前業務場景，Workspace 隔離與來源授權分別按實際配置判斷。公司 Policy Engine（PDP）主責 Role、Policy 與授權決策；KP 負責資源／Action 映射及 PEP，不另建獨立角色政策權威。未來個人場景是依個人有效 KM 讀權取用知識，不等於私人 KB 或 Workspace。此需求方向已確認，交付版本未定。動態解析可讀 Space、來源更細 ACL、公司 PDP 契約及 Workspace 與部門的映射仍待評審。

## 多來源前提（Confirmed｜2026-11-28）

公司 KM 是外部來源的設計案例，平台還須能接入其他系統。v0.5 的實際入口是 client 上傳。KM Space-centric 僅描述 KM adapter，不是平台通用領域模型。公司 PDP 主責公司 Role／Policy；其他來源是否共用該 PDP 或有原生 ACL／授權權威尚未確認，不預設全部一致。Proposed：以 Source Resource、來源授權參照與 Lineage 抽象不同來源，KP PEP 同時執行公司政策及適用來源限制。個人 Serving 可跨已接入且獲授權的來源，不要求私人 KB。v1 的既有 KM 資料可透過受控 API 上傳，搭配可信的現行授權契約驗證來源權限。跨獨立來源或 Provider、新來源類型、多權威授權及 Connector 擴充列入 backlog。

## 具體實作方向（Proposed）

採來源無關的 Resource Authorization Contract，參考 [WeKnora 設計對照｜租戶權限、Wiki 版本與知識發布](../../90-research/pages/weknora-設計對照-租戶權限-wiki-版本與知識發布.md)。KP 領域分為 Source、Knowledge、Authorization、Serving；不要求各自獨立服務。Workspace 是資產的管理隔離邊界；配額、生命週期與成本如何對應該邊界仍待評審。角色權威仍為公司 PDP。來源權限同步與內容生成分離；固定 App／未來動態個人 Scope 共用檢索。詳細契約見 [09.1 — 身分驗證與授權執行](../../09-security-governance/pages/09.1-身分驗證與授權執行.md)、[09.3 — 來源 ACL 與衍生資料可見性](../../09-security-governance/pages/09.3-來源-acl-與衍生資料可見性.md)、[03.2 — Workspace 與知識資源綁定](../../03-knowledge-architecture/pages/03.2-workspace-與知識資源綁定.md)。不增加版本承諾。
