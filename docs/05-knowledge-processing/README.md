# 05 — Knowledge Processing & Transformation

> Source: https://app.notion.com/p/4252cf37e09d81deb467f3c546c84802  
> Notion ID: `4252cf37e09d81deb467f3c546c84802` — Notion is authoritative.


## 目的

規範來源如何持續轉換成可管理、可檢索的資訊。

## 範圍與責任邊界

涵蓋來源上傳、Connector 與同步、解析、衍生結果產出及管線執行。v0.5 先由授權呼叫者將資料送入 KP 的上傳 API（Upload API）。產出模型由 03 定義，資產操作由 06 維護，演進驗證由 07 維護。

## 主題總覽

本卷描述來源進入平台後如何接入、轉換、檢查與生成。Quality 提供檢查結果；是否發布及如何審核由 07／09 負責。

## 子頁導覽

- [05.1 — 來源 Connector、匯入與同步](https://app.notion.com/p/4252cf37e09d81399400dac238dffa8e)

說明上傳 API 如何接收首版與新版、如何辨別作業結果，以及後續 Connector 的來源識別與權限訊號。

- [05.2 — Data Pipeline、Projection 與重跑](https://app.notion.com/p/4252cf37e09d81adb62fe158e2b93342)

說明正規化、衍生表示、Job 與失敗復原。

- [05.3 — Canonical 與 Wiki Quality Gate](https://app.notion.com/p/4252cf37e09d81daba98deefe0a13091)

定義兩道檢查的輸出契約和失敗行為。

- [05.4 — LLM Wiki Generate Profile 與重建](https://app.notion.com/p/4252cf37e09d81e6914ceca03d2f79a2)

說明預設、Preset、自訂、生成設定版控及候選產出。

## 跨卷依賴

[02 — Product Definition & Capability Architecture](https://app.notion.com/p/4252cf37e09d8163bbf9fc2e737a87ba)、[03 — Knowledge Architecture](https://app.notion.com/p/4252cf37e09d814bbf27fad82e84b3a4)、[04 — Platform Technical Architecture](https://app.notion.com/p/4252cf37e09d81f6b788dc164b09e6ed)、[06 — Knowledge Management](https://app.notion.com/p/4252cf37e09d810e9d29ee31e44764b6)、[09 — Security & Governance](https://app.notion.com/p/4252cf37e09d8172849adbc6dc0c520c)、[10 — Operations & Administration](https://app.notion.com/p/4252cf37e09d81ebaeeff87ec8dbc339)。

## 決策與待確認事項

**Open：** Connector 順序、可重用階段、處理狀態儲存與增量重建規則。跨 Workspace 的處理結果重用仍是提案。

相關決策：[ADR（草案）｜跨 Workspace 處理結果重用與獨立授權](https://app.notion.com/p/4252cf37e09d815aba3fd0d64a2dc63f)（Proposed）；正式變更記錄於 [91 — Architecture Decisions (ADR)](https://app.notion.com/p/4252cf37e09d81ed8574f4ffbb24df38)。

## 參考資料

應用場景來源：[應用場景原始記錄｜Agent 維護、LLM Wiki 客製與 Gating Policy](https://app.notion.com/p/4252cf37e09d81a19168dfea357d0382)。

[Knowledge Platform — Architecture & Capability Consolidation v0.1](https://app.notion.com/p/4252cf37e09d81d39d5ac90665eec868)、[KP Blueprint — Volume Boundary Audit v0.1](https://app.notion.com/p/4252cf37e09d813bba79dee4434f4edf)。

