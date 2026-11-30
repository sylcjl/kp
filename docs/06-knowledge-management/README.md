# 06 — Knowledge Management

> Source: https://app.notion.com/p/4252cf37e09d810e9d29ee31e44764b6  
> Notion ID: `4252cf37e09d810e9d29ee31e44764b6` — Notion is authoritative.  
> Synced: 2026-11-30 (Wiki asset decoupling / Source ACL strategy).

## 目的

定義知識資產從建立、使用到封存或刪除的管理行為。

## 範圍與責任邊界

本卷維護資產盤點、編修、生命週期、版本及影響處理。每個 Workspace 可有多個 KB。KB 從核准 Workspace Source Scope 選用來源；Wiki 為 Workspace 獨立資產，App 經 Serving Binding 選用符合 App Knowledge Scope 的 Wiki。[ADR｜Wiki 資產解耦與 Source ACL Serving Strategy](../91-architecture-decisions/pages/adr-wiki-asset-decoupling-source-acl-serving-strategy.md)。03 維護 Schema，09 定義保留與授權政策，11 定義 UI。

## 主題總覽

本卷按資產生命週期組織：先定義所管理的資產，再說明 Wiki 如何切換正式版本，以及人員與 Agent 如何提出修訂。

## 子頁導覽

- [06.1 — 知識資產與生命週期](pages/06.1-知識資產與生命週期.md)

定義資產盤點、版本歷程、保鮮、封存與刪除。

- [06.2 — Wiki 候選、發布與回復](pages/06.2-wiki-候選發布與回復.md)

說明候選、正式版、切換責任與失敗時的行為。

- [06.3 — Wiki 編修與人員／Agent 協作](pages/06.3-wiki-編修與人員-agent-協作.md)

界定人員與 Agent 作業、候選差異與修改衝突。

## 跨卷依賴

[03 — Knowledge Architecture](../03-knowledge-architecture/README.md)、[05 — Knowledge Processing & Transformation](../05-knowledge-processing/README.md)、[07 — Knowledge Evolution](../07-knowledge-evolution/README.md)、[09 — Security & Governance](../09-security-governance/README.md)、[11 — UI/UX & Applications](../11-ui-ux-applications/README.md)。

## 決策與待確認事項

**Open：** v1 編修衝突處置、Freshness 指標與衍生物清理責任。v0.5 已確認 Canonical 回復會新增修訂，Wiki 按同一候選的品質與有效治理決策發布。跨 Workspace 的處理結果參照與回收仍是提案。

相關決策：[ADR（草案）｜跨 Workspace 處理結果重用與獨立授權](../91-architecture-decisions/pages/adr-跨-workspace-處理結果重用與獨立授權.md)（Proposed）；正式變更記錄於 [91 — Architecture Decisions (ADR)](../91-architecture-decisions/README.md)。

## 參考資料

應用場景來源：[應用場景原始記錄｜Agent 維護、LLM Wiki 客製與 Gating Policy](../92-working-notes/pages/應用場景原始記錄-agent-維護-llm-wiki-客製與-gating-policy.md)。

[Knowledge Platform — Architecture & Capability Consolidation v0.1](../92-working-notes/pages/knowledge-platform-architecture-capability-consolidation-v0.1.md)、[KP Blueprint — Volume Boundary Audit v0.1](../92-working-notes/pages/kp-blueprint-volume-boundary-audit-v0.1.md)。
