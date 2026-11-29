# 11 — UI/UX & Applications

> Source: https://app.notion.com/p/4252cf37e09d81d4b7b3f65165c751f6  
> Notion ID: `4252cf37e09d81d4b7b3f65165c751f6` — Notion is authoritative.


## 目的

定義 Console 與知識應用的資訊架構、互動與畫面責任。

## 範圍與責任邊界

本卷維護導航、介面流程、狀態與 Design System；02 維護產品能力，05、06、08、09、10 維護後端語意或政策。

## 主題總覽

本卷按使用者工作入口拆分：Console 管理、Wiki Reader 與 Chat、Wiki 編修與審核。介面呈現依後端授權結果，不能以隱藏操作取代驗權。

## 子頁導覽

- [11.1 — Console 導覽與管理體驗](pages/11.1-console-導覽與管理體驗.md)

v0.5 由維護者在 App 專用設定頁，從預配置的 Workspace KB 選取並核對試點 App 的固定來源。上傳結果可從既有 API 查詢。v1 在同一設定頁開放多選同一既有 KM 的 Space。管理者可增減該 App 選用的來源，儲存後重開核對。v1 上線時，有權操作人員可透過攝入與生成進度畫面診斷個別作業、執行獲准的復原，也能從營運指標與告警找到受影響的作業並核對恢復結果。

- [11.2 — Wiki Reader、搜尋、Reference 與 Chat](pages/11.2-wiki-reader-搜尋-reference-與-chat.md)

v0.5 讀者用關鍵字搜尋有權的已發布 Wiki，再開啟頁面核對引用。v1 的最小 Chat 與 Knowledge API 共用檢索、授權及引用規則。

- [11.3 — Wiki 設定、編修與審核介面](pages/11.3-wiki-設定編修與審核介面.md)

v1 可逐 Wiki 選擇及自訂內容結構（Schema）。維護者查看依指定 Schema 版本生成的候選，審核者核對同版證據並留下決策。

- [11.4 — Sitemap 與 Wireframe｜平台導覽與畫面原型](pages/11.4-sitemap-與-wireframe-平台導覽與畫面原型.md)

v0.5 的 App 設定、Wiki 搜尋與查證路徑，以及 v1 的多 Space 自助設定、Wiki Schema 選擇與自訂、作業進度、Chat 與 Knowledge API 入口。

## 跨卷依賴

[02 — Product Definition & Capability Architecture](../02-product-definition/README.md)、[05 — Knowledge Processing & Transformation](../05-knowledge-processing/README.md)、[06 — Knowledge Management](../06-knowledge-management/README.md)、[08 — Agent & Knowledge Services](../08-agent-knowledge-services/README.md)、[09 — Security & Governance](../09-security-governance/README.md)、[10 — Operations & Administration](../10-operations/README.md)。

## 決策與待確認事項

**Open：** 各既有入口與原文檢視器在試點的適用性、Console 導覽及操作可用性。各版必備與候選介面由對應 Release 維護。

## 參考資料

應用場景來源：[應用場景原始記錄｜Agent 維護、LLM Wiki 客製與 Gating Policy](../92-working-notes/pages/應用場景原始記錄-agent-維護-llm-wiki-客製與-gating-policy.md)。

[Volume 2 — Product Architecture & Capability Map v0.1](../92-working-notes/pages/volume-2-product-architecture-capability-map-v0.1.md)、[Knowledge Platform — Architecture & Capability Consolidation v0.1](../92-working-notes/pages/knowledge-platform-architecture-capability-consolidation-v0.1.md)。

