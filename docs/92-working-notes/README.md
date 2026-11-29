# 92 — Working Notes & Open Questions

> Source: https://app.notion.com/p/4252cf37e09d813b969bf9112307d9ce  
> Notion ID: `4252cf37e09d813b969bf9112307d9ce` — Notion is authoritative.


## 目的

保存進行中的討論、按卷整理的未決問題、待驗證事項與下一步。

## 歸檔原則

保留來源與討論脈絡。可維護的內容整理到對應 Volume；一旦涉及架構變更，建立或更新 [91 — Architecture Decisions (ADR)](https://app.notion.com/p/4252cf37e09d81ed8574f4ffbb24df38)，並由正式文件引用。工作稿本身不代表已定案。

## v0.5 未決事項的維護位置

- **試點選擇、正式驗收及各工作包入口：** [v0.5｜Wiki 可讀與 Agent 取用](https://app.notion.com/p/4252cf37e09d819397a2d5279a56302f)。各 WP 的 User Stories、設計與交接由該 WP 子頁維護。
- **Canonical 品質規則、門檻及異常處置：** [05 — Knowledge Processing & Transformation](https://app.notion.com/p/4252cf37e09d81deb467f3c546c84802)；權限見 [09 — Security & Governance](https://app.notion.com/p/4252cf37e09d8172849adbc6dc0c520c)。
- **Wiki 品質與人審的正式流程：** [07 — Knowledge Evolution](https://app.notion.com/p/4252cf37e09d8166b20debf2bad43f72)、[ADR（草案）｜依風險分流的知識發布 Gating Policy](https://app.notion.com/p/4252cf37e09d81a9ab22e3589a6312ae)。
- **上傳範圍、試點群組失權與停供、既有 Agent 唯讀取用：** [09 — Security & Governance](https://app.notion.com/p/4252cf37e09d8172849adbc6dc0c520c)、[08 — Agent & Knowledge Services](https://app.notion.com/p/4252cf37e09d81808c70f08f4e2b4b95)；試點取證看 [12 — Engineering & Implementation](https://app.notion.com/p/4252cf37e09d8189bfcdc7f985b2127f)。
- **PEP／公司 SpiceDB 整合：** 入口與資源操作的檢查點、公司 PDP 如何取得權威來源授權及群組異動（接入外部 KM 時含其 ACL）、決策新鮮度與故障行為，見 [09.1 — 身分驗證與授權執行](https://app.notion.com/p/4252cf37e09d8128911fe7a91b64e801)；決策記錄見 [ADR（草案）｜Workspace 資源授權與 Application／Agent 身分](https://app.notion.com/p/4252cf37e09d81c3b173ca1d4d02ed41)。

這裡只放索引，不另維護一份提案或狀態，也不改寫歷史稿。

## 歷史原稿索引

- Volume 01：[Knowledge Platform — DIKW & Knowledge Compounding](https://app.notion.com/p/4252cf37e09d8119aaa5fc50b4de27c2)、[Platform Foundation v0.1](https://app.notion.com/p/4252cf37e09d81f1bd6fc1b5113f12d5)。正式內容已整併至 [01 — Platform Strategy & Foundation](https://app.notion.com/p/4252cf37e09d81c9821fde2f170548a5)。
- Volume 02：[Volume 2 — Product Architecture & Capability Map v0.1](https://app.notion.com/p/4252cf37e09d81988951fa984730cbac)。正式產品情境維護於 [02 — Product Definition & Capability Architecture](https://app.notion.com/p/4252cf37e09d8163bbf9fc2e737a87ba)，能力細目維護於 [02.1 — Overall Feature Map｜產品能力地圖](https://app.notion.com/p/4252cf37e09d815a96a8d60457bf1597)，發布範圍與驗收只看 [02.2 — Release Roadmap｜版本與交付範圍](https://app.notion.com/p/4252cf37e09d81138f80df295808b3bc)。舊稿中的 P0–P2 不是現行版本承諾。

下列原始頁面保留當時的文字與圖表，供追溯早期假設。舊稿曾將 Tenant、Workspace 和 KB 並列。現行資源模型以 [03.2 — Workspace 與知識資源綁定](https://app.notion.com/p/4252cf37e09d81cf9013cd05f093cdb2) 為準。

## 工作稿與盤點紀錄

- [Knowledge Platform — Architecture & Capability Consolidation v0.1](https://app.notion.com/p/4252cf37e09d81d39d5ac90665eec868)

- [KP Blueprint — Volume Boundary Audit v0.1](https://app.notion.com/p/4252cf37e09d813bba79dee4434f4edf)

- [應用場景原始記錄｜Agent 維護、LLM Wiki 客製與 Gating Policy](https://app.notion.com/p/4252cf37e09d81a19168dfea357d0382)

- [Knowledge Platform — DIKW & Knowledge Compounding](https://app.notion.com/p/4252cf37e09d8119aaa5fc50b4de27c2)

- [Platform Foundation v0.1](https://app.notion.com/p/4252cf37e09d81f1bd6fc1b5113f12d5)

- [Volume 2 — Product Architecture & Capability Map v0.1](https://app.notion.com/p/4252cf37e09d81988951fa984730cbac)

- [v0.5 團隊工作包｜User Stories 與交接](https://app.notion.com/p/4252cf37e09d81e7864fe5093d69de22)

- [v1 團隊說明｜工作包、User Stories 與目標覆蓋](https://app.notion.com/p/4252cf37e09d81558071fc80224960d1)

- [v2 規劃草案｜候選工作包、User Stories 與目標覆蓋](https://app.notion.com/p/4252cf37e09d8170ab32fc2921636cd2)

- [KP 交付文件審查｜v0.5–v2 的需求覆蓋、授權與驗收](https://app.notion.com/p/4262cf37e09d81b39963ed602b38a67a)

- [Knowledge Platform 主管報告｜系統規劃與交付路線](https://app.notion.com/p/4262cf37e09d81448017d2c617c321f3)

