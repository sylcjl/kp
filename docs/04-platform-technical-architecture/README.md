# 04 — Platform Technical Architecture

> Source: https://app.notion.com/p/4252cf37e09d81f6b788dc164b09e6ed  
> Notion ID: `4252cf37e09d81f6b788dc164b09e6ed` — Read-only mirror; Notion is canonical.


## 目的

描述 KP 的系統邊界、內部元件、部署選項及技術取捨。

## 範圍與責任邊界

本卷規範邏輯／實體架構、內部 API 與事件契約、儲存及可靠性。領域規格由 03、05–07 維護；外部服務契約由 08 維護；營運程序由 10 維護。

## 主題總覽

本卷從平台邊界、邏輯架構和實體部署三個視角說明設計。已確認的七步邏輯流程不等於七個服務；部署和儲存選型另行評估。

## 子頁導覽

- [04.1 — 系統邊界、Control Plane 與 Data Plane](pages/04.1-系統邊界-control-plane-與-data-plane.md)

界定平台對內、對外及兩個 Plane 的責任。

- [04.2 — 七步邏輯架構與元件交接](pages/04.2-七步邏輯架構與元件交接.md)

說明從來源到 Serving 的資料流、品質節點及元件交界。

- [04.3 — 部署、儲存與可靠性](pages/04.3-部署儲存與可靠性.md)

比較部署、處理復原、儲存與搜尋的候選方案。

## 跨卷依賴

[03 — Knowledge Architecture](../03-knowledge-architecture/README.md)、[05 — Knowledge Processing & Transformation](../05-knowledge-processing/README.md)、[08 — Agent & Knowledge Services](../08-agent-knowledge-services/README.md)、[09 — Security & Governance](../09-security-governance/README.md)、[10 — Operations & Administration](../10-operations/README.md)、[12 — Engineering & Implementation](../12-engineering-implementation/README.md)。

## 決策與待確認事項

**Confirmed。** Temporal 統一執行長時間後端作業。v0.5 採單一預設排程，基準部署無須 Redis；v1 再交付三級攝入排程及文件 Hybrid RAG。v0.5 結案須完成 v1 全文／向量引擎選型。**Open。** 實際引擎、PG／MongoDB／物件儲存分工、實體拓撲及恢復目標仍待驗證。詳見 [04.3 — 部署、儲存與可靠性](pages/04.3-部署儲存與可靠性.md)。

相關決策：[ADR（草案）｜跨 Workspace 處理結果重用與獨立授權](../91-architecture-decisions/pages/adr-跨-workspace-處理結果重用與獨立授權.md)（Proposed）；正式變更記錄於 [91 — Architecture Decisions (ADR)](../91-architecture-decisions/README.md)。

## 參考資料

[Knowledge Platform — Architecture & Capability Consolidation v0.1](../92-working-notes/pages/knowledge-platform-architecture-capability-consolidation-v0.1.md)、[KP Blueprint — Volume Boundary Audit v0.1](../92-working-notes/pages/kp-blueprint-volume-boundary-audit-v0.1.md)。

