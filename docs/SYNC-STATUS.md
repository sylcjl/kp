# Notion → GitHub 文件鏡像狀態

**來源**：[Knowledge Platform on Notion](https://app.notion.com/p/4252cf37e09d8157a41ecf215e60da38)（唯一正式來源）  
**目標**：`sylcjl/kp`，`main`（目前 Public；原則仍依文件發布授權）  
**初次同步日期**：2026-11-29
**增量同步日期**：2026-12-02

## 本次已建立

- 01–12、90–93 與專案說明：**102 份頁面**（含根頁、版本工作包、ADR、主管報告及研究綜合分析）。
- 90.1 Research Paper Library：**97 筆研究**，含資料庫欄位與頁面文字。
- 90.2 Industry & Engineering Intelligence：**11 筆研究**，含資料庫欄位與頁面文字。
- 兩份研究資料庫索引；每個頁面檔名使用標題，而不是 Notion ID。
- 站內導覽採 GitHub 相對路徑；Notion URL 保留在頁面頂部的來源資訊供追溯。

## 保留的限制

- GitHub 為**單向靜態鏡像**；Notion 編輯後不會自動更新，需要重新執行同步。
- Notion 特有的表格、欄位與排版可能需要額外轉換；本次未宣稱完全還原原生 Notion UI。
- Notion 的附件、嵌入圖像或互動元件尚未另外下載並納入版本控管；外部連結與來源參照仍保留。
- 原始 Notion 內容中的候選方案與 ADR 狀態不因同步而變更。

## 同步對照

檔案 [`.notion-mirror-map.json`](../.notion-mirror-map.json) 保存 Notion page ID 與 GitHub 可讀路徑的對照。後續同步應按 ID 對應，不得因標題修改而重複建立文件，且需檢查 repository visibility 與發布授權；本次公開同步僅限使用者明確核准的 12.4 文件、示意圖與相關導覽。

## 2026-12-01 增量同步

- 新增 [12.4 — Release Planning、Jira 與 Delivery Dashboard](12-engineering-implementation/pages/12.4-release-planning-jira-delivery-dashboard.md) 的完整 Markdown 正文。
- 同步三張 SVG 示意圖至 `12-engineering-implementation/diagrams/`，以相對路徑嵌入 Markdown。
- 更新 Volume 12 索引、v0.5 Release 交叉連結與 Notion ID 對照；未重新同步其他頁面的內容與歷史附件。
- 使用者已明確核准此批文件同步至目前 Public repository；未變更 repository visibility。Dashboard 數字均為示意，未連接 Jira 即時資料。

## 2026-12-02 增量同步｜L1–L5 Business View

- 新增 [02.1.A — L1–L5 功能堆疊圖｜Business View](02-product-definition/pages/02.1.a-l1-l5-functional-capability-stack-business-view.md)，保存三張 SVG 與三份 Mermaid 原始碼、Executive Summary 及讀圖說明。
- 新增獨立具名圖檔至 `02-product-definition/diagrams/`，保留既有架構圖和技術文件。
- 更新 02.1 Feature Map、02.2 Release Roadmap 的導覽與 Notion ID 對照。使用者明確要求本視圖同步至現有 Public repo；未變更 visibility、Feature ID、Release 範圍或 ADR。
