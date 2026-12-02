# ADR｜Serving-first 資源綁定與 Derived App Knowledge Scope

> Source: https://app.notion.com/p/42a2cf37e09d81fea4dee25f7bdb225c
> Notion ID: `42a2cf37e09d81fea4dee25f7bdb225c` — Notion is authoritative.

**狀態：Confirmed（邏輯架構與安全原則）｜2026-12-02。** 實體 Schema、版本解析、重驗實作、配置 UI 及交付版次另行評審。依本次使用者確認更新；不代表所有 Serving Type 已實作。

## Executive Summary

Application 以 Serving Binding 選用知識服務，不再強制先選 KB。Workspace 仍擁有 Application、Virtual KB 與獨立 Wiki。Virtual KB 是來源組合的邏輯範圍：Wiki 以它作生成輸入；文件 RAG 以它作檢索範圍。Wiki-only App 經 Wiki Binding 使用已發布版本，不須額外配置 App→KB；RAG-only App 經 RAG Binding 選 KB 及明確來源；混合 App 可同時配置兩種 Binding，互不擴張授權。App Knowledge Scope 是各服務 Binding 核准來源上限的衍生聯集，供盤點及治理，不是任一服務的讀取權限。可另評估 App-level ceiling 作附加限制，不強制重複配置。

完整卡片式架構、情境、有效授權及生命周期圖由 [03.2 — Workspace 與知識資源綁定](https://app.notion.com/p/4252cf37e09d81cf9013cd05f093cdb2) 維護。

## Context / Alternatives

原 [ADR｜平台共用 Canonical 與 Workspace Source Scope 授權](https://app.notion.com/p/4282cf37e09d818abd7fc8e0fd94a329) 與 [ADR｜Wiki 資產解耦與 Source ACL Serving Strategy](https://app.notion.com/p/4282cf37e09d81c9a1f5cb72fba7c451) 已確認 Workspace 所有權、核准來源、Virtual KB、獨立 Wiki、來源 ACL 與 Serving Binding。原模型要求 App 經自己的 KB 選用路徑，再選符合 App Scope 的 Wiki，Wiki-only 會重複配置上游資料。比較：A 保留所有 App 必選 KB（配置冗餘，Wiki-only 強耦合）；B 將 Wiki 隸屬 App（資產生命週期與分享耦合，已拒絕）；C Serving-first（本次採用）。保留資料使用上限及來源授權，不因移除 App→KB 的強制關係而放寬安全。

## Decision

| 概念 | Confirmed 邏輯語意 |
| --- | --- |
| Workspace | 委派治理及隔離；建立或新增未核准 Space 須有效 Source Scope Approval，Resource Binding 生效後可供合法選用。 |
| Virtual KB | 可重用 Source Selection，不存放 Canonical／Chunk／Embedding 副本；供 Wiki 生成及 RAG 檢索。 |
| Wiki | Workspace-owned、獨立版本化；生成需合法 KB／Source Selection、Profile、版本快照與完整 Lineage。 |
| Application | 知識消費者，透過 typed Serving Binding 選服務。Wiki-only 無 App→KB 必要關係。 |
| Wiki Binding | 目標為同區 Wiki／正式 release；核准 source ceiling 與適用供應策略，按實際頁面 Lineage 驗權。 |
| RAG Binding | 目標為同區 Virtual KB／明確來源選用及 Retrieval Profile；有效 KB 成員限縮檢索。可多 KB，但完整跨 KB 查詢交付另排。 |
| Derived App Knowledge Scope | 各 Binding 的來源配置上限聯集；盤點、治理、影響分析，不是服務查詢授權。可另設 App-level 硬上限只作限縮（實作候選）。 |
| Source Placement | 仍由 Source / profile / policy → physical search target / active generation 的 Proposed Registry、Planner 處理，不與 Wiki / App / KB 所有權耦合。 |

```mermaid
flowchart TD
 subgraph WS["Workspace — owns independent resources"]
  APP["Application"]
  WB["Wiki Serving Binding: released Wiki + ceiling"]
  RB["RAG Serving Binding: KB + source selection / profile"]
  W["Independent Wiki / release / lineage"]
  KB["Virtual KB"]
  APP --> WB --> W
  APP --> RB --> KB
  KB -->|"Generation inputs / profile / snapshot"| W
  WB -. inventory .-> DS["Derived App Scope = union of binding ceilings"]
  RB -. inventory .-> DS
 end
 WB --> AUTH["PEP: selected binding / workspace scope / current ACL / operation / delegation / policy"]
 RB --> AUTH
 DS -. "not an authorization grant" .-> AUTH
 AUTH --> OUT["Authorized knowledge / reference"]
```

## Authorization and lifecycle

- **每 Binding 獨立驗權。** 對目標操作、同 Workspace、有效核准來源、Binding 自身來源上限、當前原生來源 ACL、委派與強制政策取交集。Wiki 逐內容核對正式 release、實際完整 Lineage 與合法生成／來源依據；RAG 另驗當前 KB 成員及該 Binding 明確 source selection，才解析 Placement、預過濾及逐候選驗證。禁止用 App Derived Scope 聯集擴張任一 Binding。User-level 預設；Application-level 需可證明全受眾共同讀權，無 Publication Grant。
- **生成與供應獨立。** Wiki 的輸入快照不因 KB 增員改寫；Wiki 新版增加來源時不因 latest 自動擴張服務上限。須以既有有效授權核對新 release 與核准 ceiling；若擴張，明確重新配置、適用政策重審及供應生效。可保留舊合法版本或阻斷受影響內容，禁止自動旁路。
- **移除與撤權。** Workspace Binding、原始 ACL、委派、服務 Binding 或適用政策撤銷，先停止受影響取用，不等待重建、索引同步或快取清理。KB 移除來源須立即限縮 RAG；對 Wiki，生成快照保留歷史，重驗現行合法生成／來源依據及該 Binding 的 Lineage。不能證明仍有合法依據時暫停受影響供應；是否可沿其他合法路徑繼續供應、何時重建或退役仍屬 Proposed，不能把 KB 編輯一律視為來源 ACL 撤權，也不能沿用舊快照豁免當前治理。
- **多服務組裝。** 不同服務各自查詢與驗權，僅合格結果可融合、重排或送入 LLM。Wiki+RAG 聯合檢索與策略自動路由仍為待排能力；不將 v1 文件文字＋向量 Hybrid RAG 等同跨 Wiki/RAG 檢索。

## Impact / Landing / Open

本 ADR 取代上述舊 ADR 中「所有 App 必須先綁 KB、App Knowledge Scope 等於 App 已選 KB 成員、Wiki 供應必須存在 App→KB 路徑」的部分；原 Workspace、KB、Wiki 所有權、Canonical 共用、來源核准、權限及品質治理等決策仍有效。涉及 03.2、08.1、08.3、09.2、09.3、02.1、02.2 及相關 UI / Release 驗收解讀。

v0.5 固定來源預配置、獨立 App 設定頁、唯讀 Wiki / Agent、原文查證不變：透過預配置 KB 生成 Wiki，App 設定選 Wiki Binding、核對來源範圍；不要求 RAG 或完整 Binding 管理 UI。v1 原有多 Space 配置、文件 Hybrid RAG、Wiki Schema／編修、個別 ACL／撤權及營運不變：RAG 的 Space 選用落在 RAG Binding；若 App 發起 Wiki 生成，以其合法來源選用／適用委派限制生成，不將 KB 配置變成 Wiki-only 必要前置。保持原驗收目的，對應操作契約待工程確認。v2 WKID 不變。完整 typed Binding 管理、跨 KB 生成、跨 App 資產共享、跨服務聯合檢索、Derived Scope 物化／版本一致性、latest scope expansion、KB 移除時的 Wiki 重驗策略與影響分析、KG／Skill Serving 均按 [02.2 — Release Roadmap｜版本與交付範圍](https://app.notion.com/p/4252cf37e09d81138f80df295808b3bc) Backlog 評估；未指定交付版次。

**待評審：** typed binding 實體欄位及 cardinality、固定版／追蹤最新版的策略、scope revision／批准憑據及失效時效、KB 移除或刪除後的替代合法依據、API／GUI 與既有 Release case 對應、Backend／Registry 選型。不新增 Feature ID、獨立服務或資料庫承諾。