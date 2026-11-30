# 09 — Security & Governance

> Source: https://app.notion.com/p/4252cf37e09d8172849adbc6dc0c520c  
> Notion ID: `4252cf37e09d8172849adbc6dc0c520c` — Notion is authoritative.


## 目的

定義平台安全、身分、授權與資產治理政策。

## 範圍與責任邊界

本卷維護隔離、授權、來源權限、稽核、資料分類與保留政策。03 定義領域關聯；05、06、08 與 10 消費或執行政策，不自行定義另一套。

## 主題總覽

Canonical 為平台共用資產；Workspace 為管理與取用隔離邊界，須經 Source Scope 申請核准後 Resource Binding。KB 只能選取有效 Workspace Source Scope，App 再選用同區 KB。平台權限按身分、資源、來源資料、執行模式與治理操作拆分。下表是設計範圍導覽，不是已定案的角色矩陣。

| 權限範圍 | 需要分開判斷的操作 |
| --- | --- |
| 身分與入口 | 驗證人員或服務身分、呼叫 Agent／API；身分驗證成功不等於可用資源。 |
| Workspace 管理 | 管理 Workspace 內可配置的資源，設定 App 來源範圍，依公司政策分派角色或委派服務。 |
| 來源提交與知識讀取 | 驗證 v0.5 上傳呼叫者可提交的範圍。另依當前讀權取用已接收來源、查詢、讀 Wiki 或索引及解析 Reference；若已整合外部系統，保留其來源限制。 |
| 執行與知識變更 | 背景處理或代人取用、提案、編修草稿、撤權後重驗；需要各自授權。 |
| 品質及發布治理 | 檢視或處置品質異常、審核、例外、發布／回復、查閱稽核與配置保留政策。 |

## 架構視覺總覽

[三張架構圖與 HTML 合輯](diagrams/README.md) · [最新 ADR](../91-architecture-decisions/pages/adr-platform-canonical-workspace-source-scope.md)

![平台共用資產與 Workspace 隔離](diagrams/01-canonical-workspace-model.svg)

## 子頁導覽

- [09.1 — 身分驗證與授權執行](pages/09.1-身分驗證與授權執行.md)

說明企業 SSO、公司 PDP、平台 PEP 與 API 憑證。

- [09.2 — Workspace 隔離、資源角色與委派](pages/09.2-workspace-隔離資源角色與委派.md)

定義平台共用 Canonical、Workspace 來源申請與 Binding、KB / App 選用、隔離與授權判定。

- [09.3 — 來源 ACL 與衍生資料可見性](pages/09.3-來源-acl-與衍生資料可見性.md)

說明上傳與讀取的獨立授權、App 來源範圍及後續多來源可見性。

- [09.4 — Agent 執行身分與撤權](pages/09.4-agent-執行身分與撤權.md)

區分背景與代人執行，定義撤權與失效的責任。

- [09.5 — 治理權限、稽核與保留](pages/09.5-治理權限稽核與保留.md)

界定品質處置、人審、發布、例外及稽核的權限。

## 跨卷依賴

[03 — Knowledge Architecture](../03-knowledge-architecture/README.md)、[04 — Platform Technical Architecture](../04-platform-technical-architecture/README.md)、[06 — Knowledge Management](../06-knowledge-management/README.md)、[07 — Knowledge Evolution](../07-knowledge-evolution/README.md)、[08 — Agent & Knowledge Services](../08-agent-knowledge-services/README.md)、[10 — Operations & Administration](../10-operations/README.md)。

## 決策與待確認事項

**Open：** 公司 PDP／SpiceDB 契約、來源權限傳播、授權狀態一致性及資產分享政策。平台共用 Canonical 已確認；其他跨 Workspace 處理結果重用仍是提案。

相關決策：[ADR（草案）｜跨 Workspace 處理結果重用與獨立授權](../91-architecture-decisions/pages/adr-跨-workspace-處理結果重用與獨立授權.md)（Proposed）；正式變更記錄於 [91 — Architecture Decisions (ADR)](../91-architecture-decisions/README.md)。

## 參考資料

應用場景來源：[應用場景原始記錄｜Agent 維護、LLM Wiki 客製與 Gating Policy](../92-working-notes/pages/應用場景原始記錄-agent-維護-llm-wiki-客製與-gating-policy.md)。

[Knowledge Platform — Architecture & Capability Consolidation v0.1](../92-working-notes/pages/knowledge-platform-architecture-capability-consolidation-v0.1.md)、[KP Blueprint — Volume Boundary Audit v0.1](../92-working-notes/pages/kp-blueprint-volume-boundary-audit-v0.1.md)。

