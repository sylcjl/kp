# Notion → GitHub 文件鏡像狀態

**來源**：[Knowledge Platform on Notion](https://app.notion.com/p/4252cf37e09d8157a41ecf215e60da38)（唯一正式來源）  
**目標**：`sylcjl/kp`，`main`（目前 Public；原則仍依文件發布授權）  
**初次同步日期**：2026-11-29
**增量同步日期**：2026-12-17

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


## 2026-12-10 增量同步｜Lessons 提案、驗證與主管版

- 依使用者本輪「也更新到 GitHub」指示，同步本次 Lessons 研究內容至現有 `sylcjl/kp`。同步前確認為 Public；未改動 repository visibility。
- 新增完整 Notion 提案鏡像（含第19節精簡驗證、第20節主管版）、Proposed ADR 與主管閱讀入口；保持 Notion 決策權威。
- 新增兩份研究實驗套件：完整 reference／上游原碼核對，以及獨立 SQLite 精簡實作／對照與故障測試。包含來源 license、固定版本、歷史失敗與實際 diff；不是正式 KP platform runtime。
- 既有本地驗證：完整reference 95/95、共同情境38/38、獨立audit 19/19、adapter suite 6/6。這些是不同測試單位，不合併宣稱商業效益。
- G16 原生來源證據綁定、真實 SDK／LLM 效益、多程序 runtime ownership 及長期維護成本仍未驗證。
- 保留兩份套件內容及 checksum；Notion 圖片／HTML 附件在主鏡像改成 repository 內 SVG／檔案連結。更新 README、研究索引及 Notion page-ID 對照，未刪除原檔。


## 2026-12-10 增量同步｜Harness² 原生 demo Lessons 轉換

- 同步 Notion 研究提案第22節與完整可重跑套件；保留第21節後續研究增量。狀態仍 Proposed，既有 release／Accepted ADR 未更動。
- 保留官方固定 commit、Apache-2.0 license、原始執行檔、轉換前後 JSON、local lab 限定評估／binding、context packet、真實反例與修復紀錄。
- 2 task／8 Python execution／0 LLM call；58項raw audit、15項boundary test、39項independent audit分別通過。最終五階段一鍵重跑及當時程式快照已保存。
- 第21節的既有互動HTML附件下載工具暫時不可用；GitHub保留該Notion附件入口及同節完整Mermaid原始碼。本次轉換套件與證據檔均完整同步。
- 原來源及runtime採用只涵蓋受控本地demo，未宣稱遠端producer認證、企業PDP、真實Agent注入、模型效益或生產可用。


## 2026-12-10 交付補強｜Harness² 轉換程式與可下載套件

- 按使用者明確要求，在 Notion 第22.4節新增4個原生附件：轉換主程式、測試、一鍵重跑入口及完整 ZIP。
- GitHub 新增工程程式索引、同一完整 ZIP 與套件 manifest，更新研究入口與主提案鏡像。
- 已驗證的轉換程式保持原 bytes，SHA-256 為 c69ea93259bd3bb561f200fddd54010a2d2dde7f10bdbce25a9ffebe884096c4；來源基準 commit fd0325023f99e1a2975722c70fdc222a4615a5bf。
- Notion 不接受 .patch 作為獨立附件，該差異檔完整保留於 ZIP 與 GitHub 原碼；其他4個附件均完成上傳。
- 本次為交付與導覽更新，沿用既有五階段實跑結果；未修改程式或重複宣稱新增模型實驗。


## 2026-12-17 增量同步｜Agent Evolution Governed Stages 與三頁簡報

- 依本輪「更新到 Notion and GitHub」及「include slide」要求，同步本次 Agent Evolution 說明與投影片。同步前確認 repo 目前為 Public，沿用既有逐次授權的限定範圍同步方式。
- Notion 主維護位於 Agent Self-Evolution × Harness²（`42b2cf37e09d81c6a265c3573fe348a7`）的 Governed Stages 章節。GitHub 新增該章節的 [derived view](90-research/pages/agent-evolution-governed-stages.md)，並非整頁研究鏡像，因此不新增完整頁面 mapping。
- 納入實際可編輯 PPTX、三張 PNG 及 SHA-256 manifest。補明 Human Gating 的品質與人工核准責任、Benchmark Datasets 回饋，以及 Memory 的兩個取用與兩個回寫關係。
- 更新研究與根目錄入口，並在 Research Synthesis、Knowledge Factory 增加新版導覽，將 2026-12-02 整合框架標示為歷史版本。舊圖及研究內容保留。
- 狀態維持 Proposed / Experimental；本次未新增模型或 Runtime 效益實驗，未修改 repository visibility、一般同步政策、正式 Feature、Release 或 ADR。其他未涉及研究增量維持原鏡像狀態。

