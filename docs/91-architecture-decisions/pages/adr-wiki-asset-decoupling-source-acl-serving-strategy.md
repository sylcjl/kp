# ADR｜Wiki 資產解耦與 Source ACL Serving Strategy

> Source: https://app.notion.com/p/4282cf37e09d81c9a1f5cb72fba7c451  
> Notion ID: `4282cf37e09d81c9a1f5cb72fba7c451` — Notion is authoritative.  
> Synced: 2026-11-30 (Wiki asset decoupling / Source ACL strategy).

**2026-12-02 後續決策（部分取代）。** [ADR｜Serving-first 資源綁定與 Derived App Knowledge Scope](adr-serving-first-derived-app-knowledge-scope.md) 確認 Wiki-only App 不需 App→KB 直接選用路徑。Wiki 仍從合法 KB／Source Selection、Profile 與版本快照生成，App 以 Wiki Serving Binding 選 release 與核准來源 ceiling；RAG Serving Binding 才選 KB／來源。Derived App Scope 是盤點用聯集，不得擴張任一服務。下方原先必須有 App 選用 KB／Source 路徑的條件已被取代；同 Workspace、有效來源核准、實際完整 Lineage、current source ACL、委派及政策仍必須驗證。新版增加來源不得自動擴張 ceiling；KB 移除後重新確認合法生成依據，未知即停止受影響供應。User-level／Application-level 與不設 Publication Grant 不變。

## 決策（Confirmed｜2026-11-30）

採單一來源資料授權模型。就既有 KM 而言，KM Space 的 Read Permission 是來源內容讀權的權威，Edit Permission 是獨立的來源修改權；公司 PDP 仍主責 KP 資源及操作授權，KP PEP 執行兩者、有效 Scope、委派與強制資料政策。KP 不另設 Publication Grant，不得以 App 使用權、Wiki 發布、人審或服務帳號擴張來源讀權。

Canonical 繼續作為平台共用資產，Workspace 須先申請並核准 Source Scope 才能 Resource Binding；KB 只從該區有效 Scope 選用來源。Wiki 是 Workspace 下獨立、可版本化的 Knowledge Asset，不永久隸屬單一 App 或單一 Space。App 選用同區 KB 來源，並透過 Serving Binding 選用符合其 Knowledge Scope 的已發布 Wiki 等知識資產與適用版本。生成策略優先依相同有效授權邊界及相容資料政策組織來源；支援單 Space 或多 Space 生成，不強制一 Space 一 Wiki。

本決策延續 [ADR｜平台共用 Canonical 與 Workspace Source Scope 授權](adr-platform-canonical-workspace-source-scope.md)，取代以 App 為 Wiki 永久所有權或另建 App 資料授權權威的假設。先前討論的獨立 Publication Grant 不採用（Rejected）；不取消 Wiki Quality Gate、Human Review、發布資格、App 使用權或公司資料政策。

### 2026-12-02 決策補充｜Virtual KB、Generation 與 Serving（Confirmed 原則）

KB 是 Workspace 的可重用邏輯資料範圍，不是 Wiki 或 RAG 的實體儲存容器。Wiki 仍屬 Workspace，基於合法 KB／Source Selection、Generate Profile 與實際來源版本派生，不永久隸屬 KB 或 Application。Application 可發起生成，但不因發起取得資產所有權；App 經 Serving Binding 選用相容 Wiki 與版本，且必須核對合法 KB／App／Serving 範圍及實際完整 Lineage。

每次生成保存明確的來源選用快照、Canonical Version、Schema／Profile 版本與授權參照。KB 新增來源不得自動擴大已發布 Wiki 或 App；移除／撤權則先核對合法路徑，阻斷受影響內容，不等待重建。不同用途可由同一來源組合生成不同 Wiki；相同 Wiki 可由同區符合 Scope 與 ACL 的 App 取用。刪除 App 不等同刪除 Wiki／KB。

Generation Binding 是此生成關係的候選名稱，是否需要獨立實體、跨 KB 生成流程、同區跨 App 共用的正式交付、跨 Workspace KB／Wiki 分享與重建策略均待評審，列入 [02.2 — Release Roadmap｜版本與交付範圍](../../02-product-definition/pages/02.2-release-roadmap-版本與交付範圍.md) Backlog。既有 User-level／Application-level 共同讀權策略及不採 Publication Grant 的決策不變。整合資源關係見 [03.2 — Workspace 與知識資源綁定](../../03-knowledge-architecture/pages/03.2-workspace-與知識資源綁定.md)。

**2026-12-03 後續提案（尚未取代本決策）。** [ADR（草案）｜雙授權模式、Serving Grant 與 Owner 治理視圖](adr-dual-authorization-serving-grant-owner-governance.md) 評估在 Serving Binding 新增 Application-authorized mode，須公司及來源權責方明確核准獨立 Knowledge Serving Grant；原 Application-level 共同讀權可候選改稱 Common Audience Optimization。正式評審前，本 ADR 的個人來源 ACL／共同讀權與不新增 Publication Grant 規則仍為現行權威。

## 兩種 Serving Strategy（Confirmed）

| 設計 | User-level（預設） | Application-level（共同讀權） |
| --- | --- | --- |
| 來源權威 | KM Source ACL | 同左 |
| 入口資格 | 具 App／Serving 操作權 | 具 App／Serving 操作權且屬核准配置的受眾 |
| 內容範圍 | 依查詢者當前來源讀權動態限縮 | App 受眾全員對服務選用的每項來源均具有效讀權，且用途與資料政策允許 |
| 來源組合 | 取可讀來源的聯集，逐資產驗完整 Lineage | 只有所有必要來源均對整個受眾可讀的資產才可供應 |
| 運行 | 依可信 Subject、Actor／委派及目前決策過濾 | 可在共同讀權及其新鮮度可證明時最佳化逐來源查驗；仍須驗受眾資格、Scope、決策有效性及政策 |

共同讀權模式不是資料 ACL 的另一條授權路徑。若 App 要開放給全公司員工或外部公眾，來源 Space 必須已具對應 Read Permission；兩類受眾不能混用。來源只允許維護者編輯不妨礙對較大讀者群開放，但原始 Read Permission 不足時，應回 KM 依公司程序調整，或另建立有權維護的可公開閱讀來源 Space，不由 KP 自行解除來源限制。外部匿名訪問能否表達及可信驗證，依 KM 與企業政策能力，未確認前不得啟用。

## 配置及啟用（Confirmed 原則；實作契約 Proposed）

建立 App 時預設 User-level；共同讀權策略在配置或啟用 Serving Binding 時核對 App Audience 是所有實際服務來源 Reader 集合的子集合。若選用 A、B、C，而 C 僅研發人員可讀，App 受眾為全公司，不能直接啟用 A+B+C 的共同讀權策略；有權配置者須縮小 Serving Scope、縮小受眾、透過 KM 合法調整讀權或保持 User-level。切換策略本身不授予來源權限。具體 UI、審批／啟用操作、群組包含判定及可信證明契約待評審。

啟用後仍須執行當前授權。App Audience、來源 ACL、Binding、KB／App 選用、Serving Scope、用途或政策變動後，須重驗共同讀權。若失效，先阻斷受影響的供應，無可信選擇性阻斷則停供，不能沿用舊證明或自動退回較寬鬆的路徑；恢復前確認有效授權。撤權不等待重建。每個 Wiki Page、RAG 命中、Reference 及送入模型的資料都受適用來源限制；無法證明完整依賴可讀時不提供。來源、服務及輸出權限不因 Wiki 發布而擴張。

## 知識生成與服務解耦

```mermaid
flowchart TD
  C["Platform Canonical Pool"] --> W["Workspace Source Scope / Binding"]
  W --> K["KB：選用核准來源"]
  K --> G["Generate Profile + Source Scope"]
  G --> A["Wiki AB：相同 ACL 邊界"]
  G --> B["Wiki C：獨立 ACL 邊界"]
  W --> X["App Knowledge Scope"]
  A --> S1["Serving Binding 1：共同讀權"]
  A --> S2["Serving Binding 2：User-level"]
  B --> S2
  X --> S1
  X --> S2
  S1 --> P["Enterprise App：同一有效受眾"]
  S2 --> U["Internal App：逐人限縮"]
```

示例：Space A、B 對全公司可讀，Space C 僅研發部門可讀。可依共同授權邊界生成 Wiki AB，另生成 Wiki C。全公司 App 的共同讀權 Binding 僅選 Wiki AB；內部 App 可選 AB、C，查詢者依自身 ACL 過濾。若跨 Space 生成的頁面依賴 A+B+C，使用者需同時擁有全部必要來源的讀權，除非可證明安全拆分。分區是生成最佳化策略，不是持久 ACL 權威；來源授權變更後仍按實際 Lineage 判斷。

Wiki 可依 Source Scope、Generate Profile、Schema 與治理政策獨立版控。App 與 Wiki 以 Serving Binding 連結，選用時仍核對同區、App 已選 KB 路徑及 Wiki 完整來源依賴。支援同區跨 App 使用 Wiki 的目標模型已確認，具體實體基數、版本路由、共享管理契約及交付時程待評審。初期可限制一 App 單一 Serving Strategy；多 Binding 的混合策略、跨 Workspace Wiki 共享不因此承諾。

## 版本與工程影響

v0.5 維持預核准固定來源、單一共同讀權群組、固定 App、唯讀 Wiki／Agent 的驗收；這是共同讀權策略的受控切片，並不意味 v0.5 已交付可切換模式或通用個人授權 UI。v1 維持同一既有 KM 多 Space App 選用、逐人逐文件 ACL、背景委派與個別撤權。多 Wiki / 跨 App 重用、共同讀權設定 UI、動態策略切換及外部公開入口的正式交付另排，不擴張已確認 Release。所有角色、操作、Scope、Audience 與權限證明的實體 Schema／SpiceDB 契約待工程評審。

相關：[03.2 — Workspace 與知識資源綁定](../../03-knowledge-architecture/pages/03.2-workspace-與知識資源綁定.md)、[05.4 — LLM Wiki Generate Profile 與重建](../../05-knowledge-processing/pages/05.4-llm-wiki-generate-profile-與重建.md)、[06.1 — 知識資產與生命週期](../../06-knowledge-management/pages/06.1-知識資產與生命週期.md)、[08.3 — Serving Binding、回饋與版本端點](../../08-agent-knowledge-services/pages/08.3-serving-binding-回饋與版本端點.md)、[09 — Security & Governance](../../09-security-governance/README.md)、[11.1 — Console 導覽與管理體驗](../../11-ui-ux-applications/pages/11.1-console-導覽與管理體驗.md)。
