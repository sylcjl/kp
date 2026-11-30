# 08 — Agent & Knowledge Services

> Source: https://app.notion.com/p/4252cf37e09d81808c70f08f4e2b4b95  
> Notion ID: `4252cf37e09d81808c70f08f4e2b4b95` — Notion is authoritative.  
> Synced: 2026-11-30 (Wiki asset decoupling / Source ACL strategy).

## 目的

定義人員、應用及 Agent 如何透過服務使用受治理的知識。

## 範圍與責任邊界

本卷維護外部服務契約及知識整合，不定義 Agent Runtime 的執行引擎。04 維護內部元件契約，09 維護授權政策。

## 主題總覽

Serving Binding 選用 Workspace 內獨立 Wiki 等知識資產；User-level 為預設，Application-level 僅為 App Audience 已具共同 KM Read Permission 的供應策略，不另設 Publication Grant。[ADR｜Wiki 資產解耦與 Source ACL Serving Strategy](../91-architecture-decisions/pages/adr-wiki-asset-decoupling-source-acl-serving-strategy.md)。

本卷描述知識如何被取用、由哪些介面提供，以及如何把使用回饋連回當時的知識版本及服務路由。

## 子頁導覽

- [08.1 — Knowledge Serving、Retrieval 與 Reference](pages/08.1-knowledge-serving-retrieval-與-reference.md)

說明正式版讀取、授權檢索、同 Workspace 跨 KB 查詢、上下文組裝與引用解析。

- [08.2 — 服務介面與呼叫者契約](pages/08.2-服務介面與呼叫者契約.md)

區分來源上傳與 Wiki 取用的呼叫者契約，說明 Agent、Knowledge API、GUI Chat、SDK、MCP 與 A2A。

- [08.3 — Serving Binding、回饋與版本端點](pages/08.3-serving-binding-回饋與版本端點.md)

說明各介面的版本綁定、回饋歸因與候選端點。

## 跨卷依賴

[02 — Product Definition & Capability Architecture](../02-product-definition/README.md)、[03 — Knowledge Architecture](../03-knowledge-architecture/README.md)、[04 — Platform Technical Architecture](../04-platform-technical-architecture/README.md)、[07 — Knowledge Evolution](../07-knowledge-evolution/README.md)、[09 — Security & Governance](../09-security-governance/README.md)、[10 — Operations & Administration](../10-operations/README.md)。

## 決策與待確認事項

**Open：** 服務契約、混合檢索與排序設定、Agent SDK 整合的最小面，以及介面撤權表現。

相關決策：[ADR（草案）｜跨 Workspace 處理結果重用與獨立授權](../91-architecture-decisions/pages/adr-跨-workspace-處理結果重用與獨立授權.md)（Proposed）；正式變更記錄於 [91 — Architecture Decisions (ADR)](../91-architecture-decisions/README.md)。

## 參考資料

應用場景來源：[應用場景原始記錄｜Agent 維護、LLM Wiki 客製與 Gating Policy](../92-working-notes/pages/應用場景原始記錄-agent-維護-llm-wiki-客製與-gating-policy.md)。

[Volume 2 — Product Architecture & Capability Map v0.1](../92-working-notes/pages/volume-2-product-architecture-capability-map-v0.1.md)、[Knowledge Platform — Architecture & Capability Consolidation v0.1](../92-working-notes/pages/knowledge-platform-architecture-capability-consolidation-v0.1.md)、[KP Blueprint — Volume Boundary Audit v0.1](../92-working-notes/pages/kp-blueprint-volume-boundary-audit-v0.1.md)。
