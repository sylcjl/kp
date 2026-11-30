# ADR（草案）｜Workspace／Application／Wiki 的服務綁定與統一回饋

> Source: https://app.notion.com/p/4252cf37e09d817ab743c84fb7c65522  
> Notion ID: `4252cf37e09d817ab743c84fb7c65522` — Notion is authoritative.  
> Synced: 2026-11-30 (Wiki asset decoupling / Source ACL strategy).

**2026-11-30｜部分取代：** [ADR｜Wiki 資產解耦與 Source ACL Serving Strategy](adr-wiki-asset-decoupling-source-acl-serving-strategy.md) 確認 Wiki 由 Workspace 獨立管理、不永久隸屬 App；App 經 Serving Binding 選用符合自身 Knowledge Scope 的資產。User-level 預設、Application-level 共同讀權，不新增 Publication Grant。舊有 App 專屬 Wiki／所有權、生成必經 App 等假設不再適用。其餘回饋、版本端點及實體基數仍為原提案。

**2026-11-30｜模型更新：** [ADR｜平台共用 Canonical 與 Workspace Source Scope 授權](adr-platform-canonical-workspace-source-scope.md) 取代 Resource Binding 直接指向 KB 的定義，改為 Workspace 申請核准來源範圍後建立 Binding，KB 只能從有效 Workspace Source Scope 選取。Canonical 為平台共用資產。App 仍從同 Workspace KB 選用；Wiki / Serving 配置、版本與回饋提案狀態不變。

## 決策更新（Confirmed｜2026-11-28）

Workspace 即 Tenant：單一管理隔離實體，UI 稱 Workspace。每個 Workspace 可擁有多個 Knowledge Base。Resource Binding 是把來源納入指定 KB 的配置動作。App 可從同一 Workspace 的多個 KB 選用來源，形成自己的 Knowledge Scope，並在一次查詢中跨所選 KB 取用授權內容。原先把 App Knowledge Scope 稱為 KB、並據此排除 KB 身分的定義已被取代（Superseded）。歸屬與待決的實體模型見 [ADR｜Workspace Knowledge Base 歸屬、來源綁定與 App 使用範圍](adr-workspace-knowledge-base-歸屬來源綁定與-app-使用範圍.md)。保留 Workspace → App → Wiki／RAG 的配置體驗，來源與處理結果透過參照連結；不因此授予跨 Workspace 讀權。具體模型見 [03.2 — Workspace 與知識資源綁定](../../03-knowledge-architecture/pages/03.2-workspace-與知識資源綁定.md)。

**已確認｜v1 App 配置。** 維護者可在 App 設定頁自助從 Workspace KB 選用同一既有 KM 已納管的多個 Space，加選或移除後儲存，再次開啟可核對該 App 生效的 Space 集合。跨獨立來源與其他 Provider 的綁定擴充列入 backlog。各資源角色、服務綁定基數及實體資料模型仍待評審。

## 背景與建議方案

產品假設：一個 Workspace 可有多個 Application；一個 Application 可有多個 Wiki。Workspace 有資料使用上限；App 只能從上限選取 Data Scope，並在被委派的管理權限內設定自己的應用。來源 KM Space 是外部授權範圍，不等同 KP Workspace。Wiki 亦可限制使用的來源，不得擴大 App 範圍。

後續產品提案可從 Wiki 快速啟用預設的 Agent 配置、Knowledge API 路由／綁定與 Chat 入口。v0.5 以固定 Serving Binding、Reader 與一個既有唯讀 Agent 驗收。「一鍵開通」是後續產品提案，固定綁定用於試點，不強制四種物件永久 1:1，也不複製 Wiki 內容或切成三套服務。Serving Binding 標明 App、可用 Wiki／RAG、受治理的發布版本及允許的操作；不同介面可用同一權限語意，API 不須必經 Agent。MVP 可先用固定預設；跨 App 服務重用與跨 Workspace 分享另議。

## 權限的決策面

- Workspace 界定管理與隔離邊界。App Knowledge Scope 限於所屬 Workspace 中該 App 選用的 KB 與來源，Wiki 可再限縮該 App 的選用範圍。App 管理、App 使用、資料讀取、候選修改、審核與發布彼此獨立。
- 人員互動時有效讀取為 Workspace 允許範圍、App／目標綁定範圍、執行身分授權及終端使用者來源 ACL 的交集，並受介面操作授權限制。背景 Agent 只用明確委派，不替無權使用者輸出全範圍資料。
- 來源授權是必要條件，Wiki Editor／Reviewer、App Owner 或服務憑證不能代替。GUI、Agent、API 須一致，且版本／來源撤權後仍需重驗。

## 正式回饋與知識變更

建議一條共用 Feedback 管線，入口只標記 channel。回饋目標可為回答／查詢 ID，或 Wiki 頁面與版本；若能定位就附來源證據，Hybrid 答案可有多個證據目標。建議最小欄位：Workspace、App、入口、目標 ID 與版本、問題類型、提報身分及授權 Scope。可先收「回答不佳／找不到／內容有誤／已過時」，將檢索／生成問題與知識錯誤分派；只有知識錯誤才可建立 Change Candidate。回饋不等於修改權；評審證據與回饋本身都需按 Scope 保護，查不到證據時不自動升級成候選。

## Tuning 的版本端點與發布路由（後續提案，不含於第一階段）

**外部參考：** AWS 將不可變 Runtime Version 與可改指向的具名 Endpoint 分開。自動建立的 DEFAULT 會跟隨最新版本，自訂端點必須顯式更新；呼叫時的 qualifier 是端點名。這不是每次更新都自動建立獨立端點的機制，也不是已確認 AWS 有替 KP 代做的流量分流。來源：[AgentCore Runtime 版本與 Endpoint](https://docs.aws.amazon.com/bedrock-agentcore/latest/devguide/agent-runtime-versioning.html)、[InvokeAgentRuntime：qualifier](https://docs.aws.amazon.com/bedrock-agentcore/latest/APIReference/API_InvokeAgentRuntime.html)。

**KP 建議採兩類邏輯路由，不複製 Wiki，也不要求每版部署一組 API／Chat：**

- **固定位址的版本端點**，例如 `/apps/{app}/serving/versions/17`，固定綁定不可變 Serving Release。為被保留且需測試、比較或回溯的版本開通；候選版預設僅授權驗證者可呼叫，不對一般使用者開放。
- **固定名稱的環境端點**，例如 `/apps/{app}/serving/prod`、`/apps/{app}/serving/staging`，可顯式切換目標。Prod 不跟 latest 自動前進；候選先以版本端點或 Staging 驗證，通過評估與核准才調整 Prod。回滾是把 Prod 切回仍符合現行政策的上一版，不回滾來源 ACL；本草案不預設首版 Canary 或加權分流。

Serving Release 記錄有效的 Agent/Harness 配置版本（模型、Prompt、工具與檢索設定），以及用於回歸比較的 Wiki 與索引版本／快照識別。不要求每次 Wiki 修訂都重建 Runtime、複製資料或永久凍結整庫。**知識發布與 Runtime 發布分開**；線上可解析當前已發布知識，但必須記錄每次實際取用的版本。無法釘住指定測試快照時，不得把比較當成同一語料的可重現評估。

共用回饋增加 endpoint、resolved release ID、Agent/Harness 與實際證據版本、request/session ID。Tuning 候選與基線用相同獲准語料及授權條件比較。端點切換權與呼叫權分離；任何版本仍受 App Scope、來源撤權及現行政策限制。新會話解到新版本；既有會話建議固定 Runtime 版本到結束，重大撤回或失去授權例外，仍需即時阻止受影響內容。回退不得讓舊 Wiki 重新暴露已撤權證據。

**驗收：** Prod 在 16 時，驗證者可用 17 的版本端點測試，一般呼叫仍落在 16；拒絕的版本不得切到 Prod。核准後新請求可到 17，回退能選回 16，回饋能區分兩版且撤權對所有端點生效。Runtime 平台與 KP 的實際配置／會話／路由契約、版本保留與指標門檻仍待評審。

## 替代方案與驗收

固定一 Wiki 一 Agent／API／Chat 設計易懂，但會讓版本、權限與回饋被複製，且難表達一個 App 的 Hybrid 查詢。統一綁定提高追溯能力，但多一個設定與授權檢查點。驗證同一發布版從 GUI、Agent、API 查詢時結果維持相同 ACL；三入口的回饋能進同一佇列，且不以入口或 App Owner 身分擴權。統一回饋的交付版本、試行入口、佇列責任人及服務基數待評審。

參見 [ADR（草案）｜Workspace 資源授權與 Application／Agent 身分](adr-workspace-資源授權與-application-agent-身分.md)、[ADR（草案）｜LLM Wiki 生成設定的作用範圍與版本](adr-llm-wiki-生成設定的作用範圍與版本.md)、[ADR（草案）｜依風險分流的知識發布 Gating Policy](adr-依風險分流的知識發布-gating-policy.md)、[WeKnora、Nashsu、OpenWiki 與 GitBook 對照｜Wiki 維護、檢索與編修](../../90-research/pages/weknora-nashsu-openwiki-與-gitbook-對照.md)。

## Resource Management & Knowledge Scope（Proposed｜2026-11-28）

保留 Workspace → App → Wiki／RAG 的產品導覽與配置關係，但不以此作底層資料複製或強制所有權階層。Workspace 構成管理隔離邊界。App 從所屬 Workspace 的一個或多個 KB 選用來源，形成 App Knowledge Scope。Wiki Generate Profile、Retrieval Profile、Serving Binding 可在其中再限縮。Wiki 是可獨立版本化的資產，RAG Representation 可受控重用，Retrieval Profile 則是應用設定。Binding 不授予來源讀權。Named Scope、跨 App 資產共享及動態個人 Scope 不納入 MVP 承諾。

來源異質性由 Source Resource Descriptor 與 Resource Selection 契約吸收，不強制所有來源映射成 Space 或 Dataset。詳見 [03.2 — Workspace 與知識資源綁定](../../03-knowledge-architecture/pages/03.2-workspace-與知識資源綁定.md)、[05.1 — 來源 Connector、匯入與同步](../../05-knowledge-processing/pages/05.1-來源-connector-匯入與同步.md)、[11.1 — Console 導覽與管理體驗](../../11-ui-ux-applications/pages/11.1-console-導覽與管理體驗.md)、[09.2 — Workspace 隔離、資源角色與委派](../../09-security-governance/pages/09.2-workspace-隔離資源角色與委派.md)。沿用 SRC-01、SRC-02、PLAT-01、PLAT-02、SEC-01；不改 Release Roadmap。
