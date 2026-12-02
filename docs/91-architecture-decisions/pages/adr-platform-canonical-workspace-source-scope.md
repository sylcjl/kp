# ADR｜平台共用 Canonical 與 Workspace Source Scope 授權

> Source: https://app.notion.com/p/4282cf37e09d818abd7fc8e0fd94a329  
> Notion ID: `4282cf37e09d818abd7fc8e0fd94a329` — Notion is authoritative.  
> Synced: 2026-11-30 (Wiki asset decoupling / Source ACL strategy).

**補充決策（2026-11-30）：** [ADR｜Wiki 資產解耦與 Source ACL Serving Strategy](adr-wiki-asset-decoupling-source-acl-serving-strategy.md) 確認 Workspace Source Scope、Resource Binding 與 KB 選用原則不變；Wiki 為 Workspace 獨立資產，App 以 Serving Binding 選用。來源 ACL 為唯一來源讀權權威，User-level 預設、Application-level 共同讀權；不另設 Publication Grant。

**2026-12-02 後續決策（部分取代）。** [ADR｜Serving-first 資源綁定與 Derived App Knowledge Scope](adr-serving-first-derived-app-knowledge-scope.md) 已取代本頁中「App 必須先選 KB、App Scope 等於其 KB 選用來源」的語意。Virtual KB 只作生成與 RAG 檢索範圍；Wiki-only App 直接綁已發布 Wiki／核准來源 ceiling，RAG Binding 才選 KB／來源。Derived App Scope 為各 Binding ceiling 聯集（治理用），不是 runtime 授權。Workspace 來源核准、獨立 Binding、Canonical 共用、當前 ACL 與資料所有權原則仍有效。下方原決策、表格與圖保留作歷史脈絡，涉及 App→KB 的敘述依新 ADR 解讀。

## 決策（Confirmed｜2026-11-30）

Canonical 是來源資料同步、解析及正規化後由 KP 平台管理的共用資產，不屬於個別 Workspace、KB 或 Application。Workspace 建立時須申請來源使用範圍；完成核准後方可進行 Resource Binding，形成 Workspace Source Scope。後續建立的 KB 只能從該 Workspace 已核准且有效的 Source Scope 選用來源。Application 仍只能選用自身 Workspace 的 KB 及其中來源；App Scope 不得超過 KB 成員與 Workspace Source Scope。

本決策取代 [ADR｜Workspace Knowledge Base 歸屬、來源綁定與 App 使用範圍](adr-workspace-knowledge-base-歸屬來源綁定與-app-使用範圍.md) 中 Resource Binding 直接指向 KB 的定義，以及 [ADR（草案）｜跨 Workspace 處理結果重用與獨立授權](adr-跨-workspace-處理結果重用與獨立授權.md) 中 Canonical 必須各 Workspace 獨立持有、跨區 Canonical 重用僅是後續提案的前提。Workspace 仍是管理、配置及資料取用隔離邊界；KB 與 App 歸屬不變。其他 Workspace 的私有 Wiki、設定、Job 等不因 Canonical 共用而互通。

### 2026-12-02 決策補充｜Workspace 與 Virtual KB（Confirmed）

Workspace 保留為委派管理、協作、業務用途、配置與取用隔離邊界（Delegated Administration Boundary），而非每區複製資料的容器。Workspace 擁有 Application、Virtual KB、獨立 Wiki、設定與作業；KB 是可由同一 Workspace 的多 App 選用的邏輯 Source Selection，不擁有 Canonical 或因 KB 建立而複製 Chunk／Embedding。Source-owned Layer 表示按來源身分組織、由 KP 平台管理的資料資產；不是 KP 取得原始 KM 資料所有權。Canonical 平台共用已確認，Raw／Source Version 實體歸屬及跨 Workspace RAG 重用仍待評審。

Workspace 建立或擴充未核准 Space 前，必須取得可驗證的來源使用核准；核准結果對應目標 Workspace、來源範圍、用途及適用處理條件。只有有效核准才可建立或擴充 Resource Binding。已核准範圍內的 KB／App 選用不重複走來源審批，但仍驗操作、委派、用途及當前來源 ACL；用途或政策範圍改變依政策重驗／重新申請。Pending／Rejected 不擴大原 Scope。審批可引用公司既有核准流程；政策式自動核准、人審角色、期限、狀態機與自助 UI 是待評審落地方案，不新增另一套個人資料 ACL。

資源模型、使用範圍及全流程視圖統一見 [03.2 — Workspace 與知識資源綁定](../../03-knowledge-architecture/pages/03.2-workspace-與知識資源綁定.md)。Placement 與 Binding 的分離為設計原則；Registry／Planner 的選型、實體契約及跨 Workspace RAG 共用維持 [ADR（草案）｜RAG Source-aware Partitioning 與 Retrieval Backend 選型](adr-rag-source-aware-partitioning.md) 的 Proposed。落地分期由 [02.2 — Release Roadmap｜版本與交付範圍](../../02-product-definition/pages/02.2-release-roadmap-版本與交付範圍.md) 管理。

## 資源模型與授權上限

| 層級 | 責任 |
| --- | --- |
| Platform Source Registry / Canonical | 統一識別來源與版本，管理經授權同步的共用 Canonical；來源 ACL、版本和 Lineage 不能省略。 |
| Workspace Source Scope | 申請核准後對該 Workspace 生效的來源使用上限。Resource Binding 指 Workspace 與核准來源範圍的有效關係。 |
| KB Source Selection | KB 自已核准 Workspace Scope 選取來源；不是新的來源授權。 |
| App Knowledge Scope | 從同 Workspace 已選 KB 中限縮來源；不能擴張上限。 |
| Effective Authorization | 依公司 PDP 決策、當前來源 ACL、用途、主體、服務委派及完整 Lineage 核對操作。 |

```mermaid
flowchart TD
  S["外部 Source"] -->|授權同步| C["Platform Canonical Pool"]
  C -->|核准 Source Scope / Resource Binding| A["Workspace A"]
  C -->|獨立核准 Source Scope / Resource Binding| B["Workspace B"]
  A --> K1["KB A1：選取核准來源"]
  A --> K2["KB A2：選取核准來源"]
  B --> K3["KB B1：選取核准來源"]
  K1 --> X["App A1"]
  K2 --> X
  K3 --> Y["App B1"]
```

共用的是 Canonical 資產；不共用 Workspace 的使用授權。相同可共用來源被多 Workspace 核准時，允許引用同一 Canonical 版本，無須為每次 Binding 重做資料正規化。不得把內容相同但來源、授權或政策不同的資料僅按 hash 視為同一可授權資產。

## 設計推論（Proposed）

- 依 2026-12-02 確認原則，Workspace 建立與新增未核准來源均須取得有效核准。申請者、核准者、申請生命週期、是否可在核准前建立空 Workspace、授權粒度及是否允許動態子資源展開，以及既有公司審批流程整合，仍為落地候選。
- Platform ingestion / sync 服務必須獲准處理來源，不借用 Workspace 或讀者權限。Workspace Owner 不因管理權或核准 Binding 自動取得 Canonical 正文讀權。平台級 Canonical 更新、回復、刪除等管理操作應獨立授權，不由 Workspace 管理權隱式繼承。
- Workspace Scope 撤權時先阻斷該區受影響的 KB / App / Wiki / Reference / Agent 取用；其他仍具獨立有效授權的 Workspace 不受影響。撤除 Binding 不直接刪除平台 Canonical；來源全域撤銷或刪除義務則按來源政策處理所有受影響範圍。實際一致性與撤權時效待評審。
- Workspace 私有投影、含私有資料的處理結果以及其他 Artifact 的共用仍需另案政策與評審；平台共用 Canonical 不意味所有索引、原始檔、Wiki、Embedding 或跨組織資料都可自由重用。

## 版本與實作影響

不新增 Release 交付承諾。v0.5 仍採 API 上傳、預先核准的固定來源及單一群組試點；可先以既有審批／預配置證據滿足上限，不要求新申請 UI 或完整 Connector。v1 原有同一 KM 多 Space App 配置、個人來源 ACL 與撤權要求不變。正式 Workspace 自助申請審批流程、跨 Workspace Canonical 共用驗收、Source Version/Raw Storage 的實體歸屬及全域 Canonical 版本鍵、權限契約、DP-02 migration 另行評審。

相關：[03.2 — Workspace 與知識資源綁定](../../03-knowledge-architecture/pages/03.2-workspace-與知識資源綁定.md)、[09.2 — Workspace 隔離、資源角色與委派](../../09-security-governance/pages/09.2-workspace-隔離資源角色與委派.md)、[09.3 — 來源 ACL 與衍生資料可見性](../../09-security-governance/pages/09.3-來源-acl-與衍生資料可見性.md)、[02.2 — Release Roadmap｜版本與交付範圍](../../02-product-definition/pages/02.2-release-roadmap-版本與交付範圍.md)。
