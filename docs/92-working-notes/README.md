# 92 — Working Notes & Open Questions

> Source: https://app.notion.com/p/4252cf37e09d813b969bf9112307d9ce  
> Notion ID: `4252cf37e09d813b969bf9112307d9ce` — Notion is authoritative.


## 目的

保存進行中的討論、按卷整理的未決問題、待驗證事項與下一步。

## 歸檔原則

保留來源與討論脈絡。可維護的內容整理到對應 Volume；一旦涉及架構變更，建立或更新 [91 — Architecture Decisions (ADR)](../91-architecture-decisions/README.md)，並由正式文件引用。工作稿本身不代表已定案。

## v0.5 未決事項的維護位置

- **試點選擇、正式驗收及各工作包入口：** [v0.5｜Wiki 可讀與 Agent 取用](../02-product-definition/pages/v0.5-wiki-可讀與-agent-取用.md)。各 WP 的 User Stories、設計與交接由該 WP 子頁維護。
- **Canonical 品質規則、門檻及異常處置：** [05 — Knowledge Processing & Transformation](../05-knowledge-processing/README.md)；權限見 [09 — Security & Governance](../09-security-governance/README.md)。
- **Wiki 品質與人審的正式流程：** [07 — Knowledge Evolution](../07-knowledge-evolution/README.md)、[ADR（草案）｜依風險分流的知識發布 Gating Policy](../91-architecture-decisions/pages/adr-依風險分流的知識發布-gating-policy.md)。
- **上傳範圍、試點群組失權與停供、既有 Agent 唯讀取用：** [09 — Security & Governance](../09-security-governance/README.md)、[08 — Agent & Knowledge Services](../08-agent-knowledge-services/README.md)；試點取證看 [12 — Engineering & Implementation](../12-engineering-implementation/README.md)。
- **PEP／公司 SpiceDB 整合：** 入口與資源操作的檢查點、公司 PDP 如何取得權威來源授權及群組異動（接入外部 KM 時含其 ACL）、決策新鮮度與故障行為，見 [09.1 — 身分驗證與授權執行](../09-security-governance/pages/09.1-身分驗證與授權執行.md)；決策記錄見 [ADR（草案）｜Workspace 資源授權與 Application／Agent 身分](../91-architecture-decisions/pages/adr-workspace-資源授權與-application-agent-身分.md)。

這裡只放索引，不另維護一份提案或狀態，也不改寫歷史稿。

## 歷史原稿索引

- Volume 01：[Knowledge Platform — DIKW & Knowledge Compounding](pages/knowledge-platform-dikw-knowledge-compounding.md)、[Platform Foundation v0.1](pages/platform-foundation-v0.1.md)。正式內容已整併至 [01 — Platform Strategy & Foundation](../01-platform-strategy/README.md)。
- Volume 02：[Volume 2 — Product Architecture & Capability Map v0.1](pages/volume-2-product-architecture-capability-map-v0.1.md)。正式產品情境維護於 [02 — Product Definition & Capability Architecture](../02-product-definition/README.md)，能力細目維護於 [02.1 — Overall Feature Map｜產品能力地圖](../02-product-definition/pages/02.1-overall-feature-map-產品能力地圖.md)，發布範圍與驗收只看 [02.2 — Release Roadmap｜版本與交付範圍](../02-product-definition/pages/02.2-release-roadmap-版本與交付範圍.md)。舊稿中的 P0–P2 不是現行版本承諾。

下列原始頁面保留當時的文字與圖表，供追溯早期假設。舊稿曾將 Tenant、Workspace 和 KB 並列。現行資源模型以 [03.2 — Workspace 與知識資源綁定](../03-knowledge-architecture/pages/03.2-workspace-與知識資源綁定.md) 為準。

## 工作稿與盤點紀錄

- [Knowledge Platform — Architecture & Capability Consolidation v0.1](pages/knowledge-platform-architecture-capability-consolidation-v0.1.md)

- [KP Blueprint — Volume Boundary Audit v0.1](pages/kp-blueprint-volume-boundary-audit-v0.1.md)

- [應用場景原始記錄｜Agent 維護、LLM Wiki 客製與 Gating Policy](pages/應用場景原始記錄-agent-維護-llm-wiki-客製與-gating-policy.md)

- [Knowledge Platform — DIKW & Knowledge Compounding](pages/knowledge-platform-dikw-knowledge-compounding.md)

- [Platform Foundation v0.1](pages/platform-foundation-v0.1.md)

- [Volume 2 — Product Architecture & Capability Map v0.1](pages/volume-2-product-architecture-capability-map-v0.1.md)

- [v0.5 團隊工作包｜User Stories 與交接](pages/v0.5-團隊工作包-user-stories-與交接.md)

- [v1 團隊說明｜工作包、User Stories 與目標覆蓋](pages/v1-團隊說明-工作包-user-stories-與目標覆蓋.md)

- [v2 規劃草案｜候選工作包、User Stories 與目標覆蓋](pages/v2-規劃草案-候選工作包-user-stories-與目標覆蓋.md)

- [KP 交付文件審查｜v0.5–v2 的需求覆蓋、授權與驗收](pages/kp-交付文件審查-v0.5-v2-需求覆蓋授權與驗收.md)

- [Knowledge Platform 主管報告｜系統規劃與交付路線](pages/knowledge-platform-主管報告-系統規劃與交付路線.md)

