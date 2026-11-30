# Security & Governance — 架構視覺圖集

> 來源：[Notion 第 09 章](https://app.notion.com/p/4252cf37e09d8172849adbc6dc0c520c) · [2026-11-30 ADR](https://app.notion.com/p/4282cf37e09d818abd7fc8e0fd94a329)  
> Notion 是決策權威；此目錄為 SVG 視覺鏡像。示例為邏輯模型及候選執行設計；角色、審批、資料庫與撤權契約依正文決策狀態判定。

## 01 — 平台共用資產與 Workspace 隔離

![平台共用資產與 Workspace 隔離](01-canonical-workspace-model.svg)

## 02 — Workspace 建立與來源申請

![Workspace 建立與來源申請](02-workspace-approval-binding.svg)

## 03 — 權限範圍逐層收斂

![權限範圍逐層收斂](03-effective-authorization-scope.svg)

[第 09.2 章](../pages/09.2-workspace-隔離資源角色與委派.md) · [前三張圖的 HTML 合輯](kp-canonical-workspace-scope-diagrams.html)

## 04 — 身分驗證與授權執行

![身分驗證與授權執行](04-identity-authorization-execution.svg)

[第 09.1 章](../pages/09.1-身分驗證與授權執行.md)

## 05 — Canonical、Wiki Lineage 與可見性

![Canonical、Wiki Lineage 與可見性](05-canonical-lineage-visibility.svg)

[第 09.3 章](../pages/09.3-來源-acl-與衍生資料可見性.md)

## 06 — Agent 執行與撤權生命週期

![Agent 執行與撤權生命週期](06-agent-revocation-lifecycle.svg)

[第 09.4 章](../pages/09.4-agent-執行身分與撤權.md)

## 07 — 共用 Canonical 與 Workspace Wiki 的治理

![共用 Canonical 與 Workspace Wiki 的治理](07-canonical-wiki-governance.svg)

[第 09.5 章](../pages/09.5-治理權限稽核與保留.md)

## 08 — Source ACL 與兩種 Serving Strategy

![Source ACL 與兩種 Serving Strategy](08-source-acl-serving-strategy.svg)

[第 09.3 章](../pages/09.3-來源-acl-與衍生資料可見性.md)

## 09 — Wiki 資產與 Application 解耦

![Wiki 資產與 Application 解耦](09-wiki-asset-serving-decoupling.svg)

[第 08.3 章](../../08-agent-knowledge-services/pages/08.3-serving-binding-回饋與版本端點.md) · [新 ADR](../../91-architecture-decisions/pages/adr-wiki-asset-decoupling-source-acl-serving-strategy.md)

[返回第 09 章](../README.md)
