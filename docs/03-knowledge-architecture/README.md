# 03 — Knowledge Architecture

> Source: https://app.notion.com/p/4252cf37e09d814bbf27fad82e84b3a4  
> Notion ID: `4252cf37e09d814bbf27fad82e84b3a4` — Read-only mirror; Notion is canonical.


## 目的

定義 KP 的知識領域模型與各種表示之間的關係。

## 範圍與責任邊界

本卷維護身分、關聯、版本與 Lineage；處理流程由 05 維護，實體存放由 04 維護，授權政策由 09 維護。

## 主題總覽

本卷回答知識如何被辨識、表示與追溯。Canonical 是上游共用契約；RAG、LLM Wiki 與 KG 是衍生表示。顯示給讀者的 Reference 和用於授權的完整來源依賴分開。

## 子頁導覽

- [03.1 — 知識領域模型與 DIKW](https://app.notion.com/p/4252cf37e09d81b9a169ca01c636d46c)

界定 Canonical、Knowledge Type 和基礎知識物件。

- [03.2 — Workspace 與知識資源綁定](https://app.notion.com/p/4252cf37e09d81cf9013cd05f093cdb2)

說明 Workspace 如何透過資源綁定納管 KB 來源、App 如何選用其中的來源，以及來源版本與 Wiki 資產的關係。

- [03.3 — 來源 Lineage、版本與 Reference](https://app.notion.com/p/4252cf37e09d8125ad9bdb5b7f223fa3)

區分來源依賴與可呈現引用，說明如何解析到原始版本。

## 跨卷依賴

[01 — Platform Strategy & Foundation](https://app.notion.com/p/4252cf37e09d81c9821fde2f170548a5)、[04 — Platform Technical Architecture](https://app.notion.com/p/4252cf37e09d81f6b788dc164b09e6ed)、[05 — Knowledge Processing & Transformation](https://app.notion.com/p/4252cf37e09d81deb467f3c546c84802)、[06 — Knowledge Management](https://app.notion.com/p/4252cf37e09d810e9d29ee31e44764b6)、[09 — Security & Governance](https://app.notion.com/p/4252cf37e09d8172849adbc6dc0c520c)。

## 決策與待確認事項

**Confirmed。** Workspace 是平台管理及隔離單位。每個 Workspace 可擁有多個 Knowledge Base（KB）。來源綁定至指定 KB，App 可從同一 Workspace 的多個 KB 選用來源，並在一次查詢中取用各 KB 的授權內容。Canonical 獨立版控，回復會追加版本。[ADR｜Workspace Knowledge Base 歸屬、來源綁定與 App 使用範圍](https://app.notion.com/p/4262cf37e09d81569409f4168eefb8ea)。**Open。** 外部組織／來源對映、Wiki 與服務綁定基數、精確實體欄位、索引及跨庫一致性待評審。現行模型見 [03.2 — Workspace 與知識資源綁定](https://app.notion.com/p/4252cf37e09d81cf9013cd05f093cdb2)，引用與回復見 [03.3 — 來源 Lineage、版本與 Reference](https://app.notion.com/p/4252cf37e09d8125ad9bdb5b7f223fa3)。

來源跨 Workspace 共用處理結果僅屬後續候選設計，見 [ADR（草案）｜跨 Workspace 處理結果重用與獨立授權](https://app.notion.com/p/4252cf37e09d815aba3fd0d64a2dc63f)。決策狀態由 [91 — Architecture Decisions (ADR)](https://app.notion.com/p/4252cf37e09d81ed8574f4ffbb24df38) 維護。

## 參考資料

應用場景來源：[應用場景原始記錄｜Agent 維護、LLM Wiki 客製與 Gating Policy](https://app.notion.com/p/4252cf37e09d81a19168dfea357d0382)。

[Knowledge Platform — Architecture & Capability Consolidation v0.1](https://app.notion.com/p/4252cf37e09d81d39d5ac90665eec868)、[KP Blueprint — Volume Boundary Audit v0.1](https://app.notion.com/p/4252cf37e09d813bba79dee4434f4edf)。

