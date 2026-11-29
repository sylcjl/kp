# 91 — Architecture Decisions (ADR)

> Source: https://app.notion.com/p/4252cf37e09d81ed8574f4ffbb24df38  
> Notion ID: `4252cf37e09d81ed8574f4ffbb24df38` — Notion is authoritative.


## 目的

保存所有 KP 架構變更及其決策脈絡。政策只適用於 [Knowledge Platform](https://app.notion.com/p/4252cf37e09d8157a41ecf215e60da38)。

## 記錄時機

凡變更架構邊界、責任與所有權、核心資料模型、介面契約、部署與儲存選型、授權或可靠性語意，須先建立或更新 ADR，再將設計標為已定案或落地。純編輯與排版不需 ADR。受影響的 Volume 必須連回決策；替換已接受的決策時保留舊 ADR 並互相連結。完整規則見 [93 — KP Agent 書寫規範（中文版）](https://app.notion.com/p/4252cf37e09d818db7b4ef50494ad1fc)。

## ADR 範本

- 編號、標題、日期與負責人；未知者標待定。
- 狀態：Proposed（待決）、Accepted（已接受）、Rejected（未採用）、Superseded（已被取代）。
- 背景、限制與變更前後的行為。
- 考量方案、決策或建議方案、採用理由及代價。
- 影響、驗證方式、遷移與回復安排（如適用）。
- 受影響的 Volume、前置或被取代的 ADR。

## 決策紀錄

- [ADR｜Python 後端、FastAPI 與 Deep Agents](https://app.notion.com/p/4262cf37e09d818d8fd7f0d8b59d5c1f)　Accepted。Python 與 FastAPI 承擔平台後端，KP 自建 Agent 採 Deep Agents，長作業沿用 Temporal。
- [ADR｜KM 至知識服務的七步邏輯流程與介面邊界](https://app.notion.com/p/4252cf37e09d812abe7be59ba4f62879)　Accepted。七步為邏輯架構；v0.5 由 client 上傳，正式 Wiki 供 Reader 與既有唯讀 Agent 取用。
- [ADR（草案）｜Workspace／Application／Wiki 的服務綁定與統一回饋](https://app.notion.com/p/4252cf37e09d817ab743c84fb7c65522)　Workspace 隔離已確認。舊版將 App Knowledge Scope 稱為 KB 的定義已被取代。一鍵開通、多版本 Serving 與共用回饋仍為提案。
- [ADR｜Workspace Knowledge Base 歸屬、來源綁定與 App 使用範圍](https://app.notion.com/p/4262cf37e09d81569409f4168eefb8ea)　已確認每個 Workspace 可擁有多個 KB。Resource Binding 將來源納入指定 KB，App 可一次查詢同 Workspace 多個已選 KB。實體識別方式、跨 KB 查詢交付版本與正式驗收時點待定。
- [ADR（草案）｜Workspace 資源授權與 Application／Agent 身分](https://app.notion.com/p/4252cf37e09d81c3b173ca1d4d02ed41)　公司 SSO、KP PEP、公司 SpiceDB PDP 的分工及分期已確認。角色、委派與撤權整合契約待評審。
- [ADR（草案）｜v0.5 來源、Canonical、Wiki 版本與 Reference 模型](https://app.notion.com/p/4252cf37e09d811ab591e7d0fdf2ba97)　上傳整批受理、Canonical 回復追加版本與正式 Wiki 共同切版已確認。實體 schema 仍為提案。
- [ADR（草案）｜LLM Wiki 生成設定的作用範圍與版本](https://app.notion.com/p/4252cf37e09d81e2bea3e3d0b6d0ca76)　先處理 Generate 設定版本與分階段釋出，具體 Profile 作用範圍及欄位待評審。
- [ADR（草案）｜依風險分流的知識發布 Gating Policy](https://app.notion.com/p/4252cf37e09d81a9ab22e3589a6312ae)　品質與適用人審為流程要求。自動放行規則、門檻與角色仍為提案。
- [ADR（草案）｜跨 Workspace 處理結果重用與獨立授權](https://app.notion.com/p/4252cf37e09d815aba3fd0d64a2dc63f)　跨 Workspace 重用 Artifact 為後續提案。v0.5 各 Workspace 獨立保存版本、授權與處理參照。

- [ADR（草案）｜跨 Workspace 處理結果重用與獨立授權](https://app.notion.com/p/4252cf37e09d815aba3fd0d64a2dc63f)

- [ADR（草案）｜Workspace 資源授權與 Application／Agent 身分](https://app.notion.com/p/4252cf37e09d81c3b173ca1d4d02ed41)

- [ADR（草案）｜LLM Wiki 生成設定的作用範圍與版本](https://app.notion.com/p/4252cf37e09d81e2bea3e3d0b6d0ca76)

- [ADR（草案）｜依風險分流的知識發布 Gating Policy](https://app.notion.com/p/4252cf37e09d81a9ab22e3589a6312ae)

- [ADR｜KM 至知識服務的七步邏輯流程與介面邊界](https://app.notion.com/p/4252cf37e09d812abe7be59ba4f62879)

- [ADR（草案）｜Workspace／Application／Wiki 的服務綁定與統一回饋](https://app.notion.com/p/4252cf37e09d817ab743c84fb7c65522)

- [ADR（草案）｜v0.5 來源、Canonical、Wiki 版本與 Reference 模型](https://app.notion.com/p/4252cf37e09d811ab591e7d0fdf2ba97)

- [ADR｜Workspace Knowledge Base 歸屬、來源綁定與 App 使用範圍](https://app.notion.com/p/4262cf37e09d81569409f4168eefb8ea)

- [ADR｜Python 後端、FastAPI 與 Deep Agents](https://app.notion.com/p/4262cf37e09d818d8fd7f0d8b59d5c1f)

