# KP Blueprint — Volume Boundary Audit v0.1

> Source: https://app.notion.com/p/4252cf37e09d813bba79dee4434f4edf  
> Notion ID: `4252cf37e09d813bba79dee4434f4edf` — Notion is authoritative.


> **文件定位：本輪整理的盤點來源。** 正式章節與決策狀態請從 KP 根頁與各 Volume 查閱；下列責任矩陣為 Proposed，文件歸屬的整理未核准任何 Runtime 架構變更。

**狀態：Proposed（文件結構審查；非架構決策）**

## 目的與範圍

審查 KP Root 與 01–12 主頁的章節骨架及責任邊界。此次未逐一審查所有子文件、技術規格或 ADR，亦未確認技術選型。

## 審查結論

保留 01–12 編號與既有頁面。建議 Root 依五組呈現：01–02 Strategy & Product；03–04 Core Architecture；05–08 Knowledge Lifecycle & Services；09–10 Enterprise Controls & Operations；11–12 Experience & Delivery。90–93 與 Project Agent Instructions 維持跨領域文件。分類僅為文件導覽，不代表 runtime 分層。

## Volume 責任矩陣

| Volume | 主要維護內容 | 不應重複維護 |
| --- | --- | --- |
| 01 | 願景、定位、DIKW 概念、原則、策略成效 | 產品需求、實體 schema |
| 02 | Persona、JTBD、Capability Map、產品需求、MVP 與產品指標 | 技術設計、畫面規格 |
| 03 | Knowledge Asset、Source、Version、Chunk、Collection、Canonical Model、representation、lineage 資料模型 | 處理流程、實體 DB 選型、授權規則 |
| 04 | 系統邊界、Control/Data Plane、元件、部署、儲存選型、內部介面、可靠性設計 | 各 domain 詳細行為、對外服務契約 |
| 05 | Connector、同步、解析、正規化、chunking、embedding、索引、Graph/Wiki 生成、pipeline 執行與重試 | Asset 管理操作、演化評估 |
| 06 | Asset inventory、curation、版本操作、freshness、生命週期、archive/delete 執行 | Canonical schema、保留政策、畫面細節 |
| 07 | Evidence、candidate、evaluation、human gating 流程、promotion、演化成效 | 一般 ingestion、全域治理政策、Agent runtime 自身演化 |
| 08 | Retrieval、context assembly、API/SDK/MCP、Agent integration、feedback 介面 | 內部服務拓撲、授權政策 |
| 09 | SSO、授權、PEP/PDP、SpiceDB 整合、隔離、資料分類、audit、approval/retention policy | 資產管理與管理介面操作細節 |
| 10 | Admin、job operations、SLO、成本、監控、incident、backup/recovery 操作 | 系統拓撲、產品 roadmap、UI 規格 |
| 11 | Console IA、畫面、interaction、design system、使用者操作流程 | Capability taxonomy、後端規格 |
| 12 | Repository、module mapping、test、CI/CD、環境、工程里程碑 | 產品優先級、已定義的 domain contract |

## 高優先級重疊與歸屬

| 主題 | Authoritative location | 其他 Volume 的角色 |
| --- | --- | --- |
| DIKW | 01 概念；03 operational model | 05–08 引用並實現 |
| Tenant/Org/Workspace/Collection | 03 domain identity/relationships；09 security isolation/policy | 02 使用者語意；10 管理操作 |
| Graph/Wiki | 03 representation model | 05 生成；06 管理；07 改進；08 查詢；11 UI |
| Version/Lineage | 03 資料模型；06 lifecycle 操作 | 05 產生 provenance；07 promotion；11 呈現 |
| API/Contract | 04 內部架構契約；08 對外服務契約 | 05–07 domain-specific contract；12 implementation mapping |
| Approval/Retention | 09 政策與授權 | 06 lifecycle 執行；07 promotion gating；10 管理；11 UI |
| Reliability | 04 系統設計；05 pipeline recovery | 10 SLO 與操作；12 驗證 |
| Roadmap | 02 產品優先級 | 12 工程排程及依賴 |
| Metrics | 02 產品成效；07 演化成效；10 營運指標 | 01 策略目標；08 feedback instrumentation |

## 缺口與待確認

- 03 尚未明確區分 logical identity、source identity、content identity 與 representation identity；跨 tenant 去重和授權需共同設計，不能預設內容可共享。
- 04 應明確區分 logical plane 與 physical deployment，技術選型保留 Proposed/Open。
- 07 應限定 KP 管理的知識與智慧資產演化，避免與獨立 Agent Evolution 專案責任混淆。
- 08 應明確定義 retrieval/service contract 與外部 Agent SDK/runtime 邊界。
- 01、02 的舊版子文件仍需逐一 reconciliation；不應直接刪除。
- Root 的狀態詞彙應與 93 一致；03–12 主頁應補齊 Purpose、Scope & Boundaries、Dependencies、Decisions & Open Questions、References。

## 建議執行順序

1. 確認責任矩陣與 Root 分組。
2. 對齊 03、04 的章節骨架與跨領域契約。
3. 對齊 05–08 的知識生命週期與服務邊界。
4. 對齊 09–10 的政策、控制與營運責任。
5. 對齊 11–12 的體驗及交付規格。
6. 將既有研究、討論及舊版子文件逐步整合到 canonical location，保留來源及決策狀態。

## 來源

[Knowledge Platform](../../00-kp-index.md) 與其 01–12 主頁；[93 — KP Agent 書寫規範（中文版）](../../93-writing-guidelines/README.md)。

