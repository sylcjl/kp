# Notion → GitHub 文件鏡像狀態

**來源**：[Knowledge Platform on Notion](https://app.notion.com/p/4252cf37e09d8157a41ecf215e60da38)（唯一正式來源）  
**目標**：本 Private Repository，`main`  
**同步日期**：2026-11-29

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

檔案 [`.notion-mirror-map.json`](../.notion-mirror-map.json) 保存 Notion page ID 與 GitHub 可讀路徑的對照。後續同步應按 ID 對應，不得因標題修改而重複建立文件，且需檢查 Private 狀態。
