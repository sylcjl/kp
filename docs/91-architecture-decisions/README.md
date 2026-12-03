# 91 — Architecture Decisions (ADR)

> Source: https://app.notion.com/p/4252cf37e09d81ed8574f4ffbb24df38  
> Notion ID: `4252cf37e09d81ed8574f4ffbb24df38` — Notion is authoritative.  
> Synced: 2026-11-30 (Wiki asset decoupling / Source ACL strategy).

## 目的

保存所有 KP 架構變更及其決策脈絡。政策只適用於 [Knowledge Platform](../00-kp-index.md)。

## 記錄時機

凡變更架構邊界、責任與所有權、核心資料模型、介面契約、部署與儲存選型、授權或可靠性語意，須先建立或更新 ADR，再將設計標為已定案或落地。純編輯與排版不需 ADR。受影響的 Volume 必須連回決策；替換已接受的決策時保留舊 ADR 並互相連結。完整規則見 [93 — KP Agent 書寫規範（中文版）](../93-writing-guidelines/README.md)。

## ADR 範本

- 編號、標題、日期與負責人；未知者標待定。
- 狀態：Proposed（待決）、Accepted（已接受）、Rejected（未採用）、Superseded（已被取代）。
- 背景、限制與變更前後的行為。
- 考量方案、決策或建議方案、採用理由及代價。
- 影響、驗證方式、遷移與回復安排（如適用）。
- 受影響的 Volume、前置或被取代的 ADR。

**2026-12-01 新增待評審：** [ADR（草案）｜RAG Source-aware Partitioning 與 Retrieval Backend 選型](pages/adr-rag-source-aware-partitioning.md)。來源共用 RAG 與 Workload-aware Placement、Backend 選型均維持 Proposed；詳細比較見 [RAG Storage & Retrieval｜Source-aware Partitioning 與資料庫選型](../90-research/pages/rag-storage-retrieval-candidates.md)。

## 決策紀錄

- [ADR（草案）｜雙授權模式、Serving Grant 與 Owner 治理視圖](pages/adr-dual-authorization-serving-grant-owner-governance.md)　Proposed（2026-12-03）。保留現行 User-level／共同讀權，評估具有獨立來源供應核准的 Application-authorized 模式；授權策略位於 Serving Binding，Create 選擇、Activate 重驗、Runtime 執行。Source Space Owner／Workspace Owner 需有使用現況、曝光與回收視圖。未取代現行不新增 Publication Grant 的 Confirmed ADR，交付未排。

- [ADR｜Serving-first 資源綁定與 Derived App Knowledge Scope](pages/adr-serving-first-derived-app-knowledge-scope.md)　Confirmed（2026-12-02）。App 經 typed Wiki／RAG Serving Binding 消費知識；Wiki-only 不必綁 KB，Derived App Scope 只用於治理；保留 Workspace 核准與 Source ACL。取代早期強制 App→KB 的部分，不修改實體選型或交付版次。

- [ADR｜Wiki 資產解耦與 Source ACL Serving Strategy](pages/adr-wiki-asset-decoupling-source-acl-serving-strategy.md)　Confirmed（2026-11-30）。KM Source ACL 為來源讀權權威，User-level 預設，Application-level 只支援共同讀權，不另設 Publication Grant。Wiki 為 Workspace 獨立資產，App 經 Serving Binding 選用，生成優先依 ACL 邊界分區；具體實體與交付另排。
- [ADR｜Python 後端、FastAPI 與 Deep Agents](pages/adr-python-後端-fastapi-與-deep-agents.md)　Accepted。Python 與 FastAPI 承擔平台後端，KP 自建 Agent 採 Deep Agents，長作業沿用 Temporal。
- [ADR｜KM 至知識服務的七步邏輯流程與介面邊界](pages/adr-km-至知識服務的七步邏輯流程與介面邊界.md)　Accepted。七步為邏輯架構；v0.5 由 client 上傳，正式 Wiki 供 Reader 與既有唯讀 Agent 取用。
- [ADR（草案）｜Workspace／Application／Wiki 的服務綁定與統一回饋](pages/adr-workspace-application-wiki-的服務綁定與統一回饋.md)　Workspace 隔離已確認。舊版將 App Knowledge Scope 稱為 KB 的定義已被取代。一鍵開通、多版本 Serving 與共用回饋仍為提案。
- [ADR｜Workspace Knowledge Base 歸屬、來源綁定與 App 使用範圍](pages/adr-workspace-knowledge-base-歸屬來源綁定與-app-使用範圍.md)　已確認每個 Workspace 可擁有多個 KB。App 可一次查詢同 Workspace 多個已選 KB。舊 Resource Binding 直接指向 KB 的定義已由 2026-11-30 平台共用 Canonical ADR 取代。實體識別方式、跨 KB 查詢交付版本與正式驗收時點待定。
- [ADR（草案）｜Workspace 資源授權與 Application／Agent 身分](pages/adr-workspace-資源授權與-application-agent-身分.md)　公司 SSO、KP PEP、公司 SpiceDB PDP 的分工及分期已確認。角色、委派與撤權整合契約待評審。
- [ADR（草案）｜v0.5 來源、Canonical、Wiki 版本與 Reference 模型](pages/adr-v0.5-來源-canonical-wiki-版本與-reference-模型.md)　上傳整批受理、Canonical 回復追加版本與正式 Wiki 共同切版已確認。實體 schema 仍為提案。
- [ADR（草案）｜LLM Wiki 生成設定的作用範圍與版本](pages/adr-llm-wiki-生成設定的作用範圍與版本.md)　先處理 Generate 設定版本與分階段釋出，具體 Profile 作用範圍及欄位待評審。
- [ADR（草案）｜依風險分流的知識發布 Gating Policy](pages/adr-依風險分流的知識發布-gating-policy.md)　品質與適用人審為流程要求。自動放行規則、門檻與角色仍為提案。
- [ADR（草案）｜跨 Workspace 處理結果重用與獨立授權](pages/adr-跨-workspace-處理結果重用與獨立授權.md)　平台共用 Canonical 已確認；其他 Artifact 跨 Workspace 重用為後續提案。Workspace 來源授權及私有資產獨立。

- [ADR（草案）｜跨 Workspace 處理結果重用與獨立授權](pages/adr-跨-workspace-處理結果重用與獨立授權.md)

- [ADR（草案）｜Workspace 資源授權與 Application／Agent 身分](pages/adr-workspace-資源授權與-application-agent-身分.md)

- [ADR（草案）｜LLM Wiki 生成設定的作用範圍與版本](pages/adr-llm-wiki-生成設定的作用範圍與版本.md)

- [ADR（草案）｜依風險分流的知識發布 Gating Policy](pages/adr-依風險分流的知識發布-gating-policy.md)

- [ADR｜KM 至知識服務的七步邏輯流程與介面邊界](pages/adr-km-至知識服務的七步邏輯流程與介面邊界.md)

- [ADR（草案）｜Workspace／Application／Wiki 的服務綁定與統一回饋](pages/adr-workspace-application-wiki-的服務綁定與統一回饋.md)

- [ADR（草案）｜v0.5 來源、Canonical、Wiki 版本與 Reference 模型](pages/adr-v0.5-來源-canonical-wiki-版本與-reference-模型.md)

- [ADR｜Workspace Knowledge Base 歸屬、來源綁定與 App 使用範圍](pages/adr-workspace-knowledge-base-歸屬來源綁定與-app-使用範圍.md)

- [ADR｜Python 後端、FastAPI 與 Deep Agents](pages/adr-python-後端-fastapi-與-deep-agents.md)

- [ADR｜平台共用 Canonical 與 Workspace Source Scope 授權](pages/adr-platform-canonical-workspace-source-scope.md)

- [ADR｜Wiki 資產解耦與 Source ACL Serving Strategy](pages/adr-wiki-asset-decoupling-source-acl-serving-strategy.md)
