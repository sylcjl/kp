# 08 — Agent & Knowledge Services

> Source: https://app.notion.com/p/4252cf37e09d81808c70f08f4e2b4b95  
> Notion ID: `4252cf37e09d81808c70f08f4e2b4b95` — Notion is authoritative.


## 目的

定義人員、應用及 Agent 如何透過服務使用受治理的知識。

## 範圍與責任邊界

本卷維護外部服務契約及知識整合，不定義 Agent Runtime 的執行引擎。04 維護內部元件契約，09 維護授權政策。

## 主題總覽

本卷描述知識如何被取用、由哪些介面提供，以及如何把使用回饋連回當時的知識版本及服務路由。

## 子頁導覽

- [08.1 — Knowledge Serving、Retrieval 與 Reference](https://app.notion.com/p/4252cf37e09d8103829df65250fddf18)

說明正式版讀取、授權檢索、同 Workspace 跨 KB 查詢、上下文組裝與引用解析。

- [08.2 — 服務介面與呼叫者契約](https://app.notion.com/p/4252cf37e09d81729aaad895eef4d147)

區分來源上傳與 Wiki 取用的呼叫者契約，說明 Agent、Knowledge API、GUI Chat、SDK、MCP 與 A2A。

- [08.3 — Serving Binding、回饋與版本端點](https://app.notion.com/p/4252cf37e09d81deb2eacdc1313d0157)

說明各介面的版本綁定、回饋歸因與候選端點。

## 跨卷依賴

[02 — Product Definition & Capability Architecture](https://app.notion.com/p/4252cf37e09d8163bbf9fc2e737a87ba)、[03 — Knowledge Architecture](https://app.notion.com/p/4252cf37e09d814bbf27fad82e84b3a4)、[04 — Platform Technical Architecture](https://app.notion.com/p/4252cf37e09d81f6b788dc164b09e6ed)、[07 — Knowledge Evolution](https://app.notion.com/p/4252cf37e09d8166b20debf2bad43f72)、[09 — Security & Governance](https://app.notion.com/p/4252cf37e09d8172849adbc6dc0c520c)、[10 — Operations & Administration](https://app.notion.com/p/4252cf37e09d81ebaeeff87ec8dbc339)。

## 決策與待確認事項

**Open：** 服務契約、混合檢索與排序設定、Agent SDK 整合的最小面，以及介面撤權表現。

相關決策：[ADR（草案）｜跨 Workspace 處理結果重用與獨立授權](https://app.notion.com/p/4252cf37e09d815aba3fd0d64a2dc63f)（Proposed）；正式變更記錄於 [91 — Architecture Decisions (ADR)](https://app.notion.com/p/4252cf37e09d81ed8574f4ffbb24df38)。

## 參考資料

應用場景來源：[應用場景原始記錄｜Agent 維護、LLM Wiki 客製與 Gating Policy](https://app.notion.com/p/4252cf37e09d81a19168dfea357d0382)。

[Volume 2 — Product Architecture & Capability Map v0.1](https://app.notion.com/p/4252cf37e09d81988951fa984730cbac)、[Knowledge Platform — Architecture & Capability Consolidation v0.1](https://app.notion.com/p/4252cf37e09d81d39d5ac90665eec868)、[KP Blueprint — Volume Boundary Audit v0.1](https://app.notion.com/p/4252cf37e09d813bba79dee4434f4edf)。

