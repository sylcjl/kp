# 05 — Knowledge Processing & Transformation

> Source: https://app.notion.com/p/4252cf37e09d81deb467f3c546c84802  
> Notion ID: `4252cf37e09d81deb467f3c546c84802` — Notion is authoritative.  
> Synced: 2026-11-30 (Wiki asset decoupling / Source ACL strategy).

## 目的

規範來源如何持續轉換成可管理、可檢索的資訊。

## 範圍與責任邊界

涵蓋來源上傳、Connector 與同步、解析、衍生結果產出及管線執行。v0.5 先由授權呼叫者將資料送入 KP 的上傳 API（Upload API）。產出模型由 03 定義，資產操作由 06 維護，演進驗證由 07 維護。

## 主題總覽

本卷描述來源進入平台後如何接入、轉換、檢查與生成。Quality 提供檢查結果；是否發布及如何審核由 07／09 負責。

## 子頁導覽

- [05.1 — 來源 Connector、匯入與同步](pages/05.1-來源-connector-匯入與同步.md)

說明上傳 API 如何接收首版與新版、如何辨別作業結果，以及後續 Connector 的來源識別與權限訊號。

- [05.2 — Data Pipeline、Projection 與重跑](pages/05.2-data-pipeline-projection-與重跑.md)

說明正規化、衍生表示、Job 與失敗復原。

- [05.3 — Canonical 與 Wiki Quality Gate](pages/05.3-canonical-與-wiki-quality-gate.md)

定義兩道檢查的輸出契約和失敗行為。

- [05.4 — LLM Wiki Generate Profile 與重建](pages/05.4-llm-wiki-generate-profile-與重建.md)

說明預設、Preset、自訂、生成設定版控及候選產出。

## 跨卷依賴

[02 — Product Definition & Capability Architecture](../02-product-definition/README.md)、[03 — Knowledge Architecture](../03-knowledge-architecture/README.md)、[04 — Platform Technical Architecture](../04-platform-technical-architecture/README.md)、[06 — Knowledge Management](../06-knowledge-management/README.md)、[09 — Security & Governance](../09-security-governance/README.md)、[10 — Operations & Administration](../10-operations/README.md)。

## 決策與待確認事項

**Open：** Connector 順序、可重用階段、處理狀態儲存與增量重建規則。平台共用 Canonical 已確認，其他跨 Workspace 處理結果重用仍為提案。Wiki 生成優先依相同有效來源 ACL 邊界及相容政策分區，不強制一 Space 一 Wiki；資產與 App 解耦，詳 [ADR｜Wiki 資產解耦與 Source ACL Serving Strategy](../91-architecture-decisions/pages/adr-wiki-asset-decoupling-source-acl-serving-strategy.md)。

相關決策：[ADR（草案）｜跨 Workspace 處理結果重用與獨立授權](../91-architecture-decisions/pages/adr-跨-workspace-處理結果重用與獨立授權.md)（Proposed）；正式變更記錄於 [91 — Architecture Decisions (ADR)](../91-architecture-decisions/README.md)。

## 參考資料

應用場景來源：[應用場景原始記錄｜Agent 維護、LLM Wiki 客製與 Gating Policy](../92-working-notes/pages/應用場景原始記錄-agent-維護-llm-wiki-客製與-gating-policy.md)。

[Knowledge Platform — Architecture & Capability Consolidation v0.1](../92-working-notes/pages/knowledge-platform-architecture-capability-consolidation-v0.1.md)、[KP Blueprint — Volume Boundary Audit v0.1](../92-working-notes/pages/kp-blueprint-volume-boundary-audit-v0.1.md)。
