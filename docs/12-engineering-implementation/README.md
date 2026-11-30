# 12 — Engineering & Implementation

> Source: https://app.notion.com/p/4252cf37e09d8189bfcdc7f985b2127f  
> Notion ID: `4252cf37e09d8189bfcdc7f985b2127f` — Notion is authoritative.


## 目的

將產品與架構規格轉成可驗證的工程交付。

## 範圍與責任邊界

本卷維護 Repository、模組映射、里程碑、測試、CI/CD、環境與技術債；不重定產品優先順序或已定義的領域契約。

## 主題總覽

本卷維護工程組織、驗證方法與環境操作。產品發布範圍與通過條件由 Release 文件維護。

## 子頁導覽

- [12.1 — Repository、模組與工程相依](pages/12.1-repository-模組與工程相依.md)

將領域與契約映射到程式碼及建置責任。

- [12.2 — 契約測試、整合驗證與證據](pages/12.2-契約測試整合驗證與證據.md)

說明整合、版本對照、ACL 與撤權的取證方式。

- [12.3 — 環境、CI/CD 與部署回退](pages/12.3-環境-ci-cd-與部署回退.md)

說明開發、測試及部署環境、CI/CD 與回退責任。

- [12.4 — Release Planning、Jira 與 Delivery Dashboard](pages/12.4-release-planning-jira-delivery-dashboard.md)

維護跨版本 Release Planning、Jira 工作分類、Delivery Dashboard 與團隊評審節奏；版本範圍、驗收與工作包仍由各 Release 維護。

## 跨卷依賴

[02 — Product Definition & Capability Architecture](../02-product-definition/README.md)、[04 — Platform Technical Architecture](../04-platform-technical-architecture/README.md)、[05 — Knowledge Processing & Transformation](../05-knowledge-processing/README.md)、[08 — Agent & Knowledge Services](../08-agent-knowledge-services/README.md)、[09 — Security & Governance](../09-security-governance/README.md)、[10 — Operations & Administration](../10-operations/README.md)。

## 決策與待確認事項

**Open：** Repository 與模組結構、首批交付依賴、發布門檻及環境策略。

相關決策：[ADR（草案）｜跨 Workspace 處理結果重用與獨立授權](../91-architecture-decisions/pages/adr-跨-workspace-處理結果重用與獨立授權.md)（Proposed）；正式變更記錄於 [91 — Architecture Decisions (ADR)](../91-architecture-decisions/README.md)。

## 參考資料

[Volume 2 — Product Architecture & Capability Map v0.1](../92-working-notes/pages/volume-2-product-architecture-capability-map-v0.1.md)、[KP Blueprint — Volume Boundary Audit v0.1](../92-working-notes/pages/kp-blueprint-volume-boundary-audit-v0.1.md)。

