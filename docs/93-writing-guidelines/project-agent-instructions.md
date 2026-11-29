# 🧭 KP Project Agent Instructions

> Source: https://app.notion.com/p/4252cf37e09d8114861dc106043ade88  
> Notion ID: `4252cf37e09d8114861dc106043ade88` — Notion is authoritative.


> 適用範圍：僅限 [Knowledge Platform](https://app.notion.com/p/4252cf37e09d8157a41ecf215e60da38) 專案及其 Notion 文件，不適用其他專案、個人筆記或工作區全域。

## 1. 正式文件來源

- 以 KP 根頁為索引，先定位主要維護的 Volume，查閱相鄰文件、研究（90）、[91 — Architecture Decisions (ADR)](https://app.notion.com/p/4252cf37e09d81ed8574f4ffbb24df38) 與工作筆記（92）。
- 01 維護平台使命、責任與共用術語，02 根頁維護跨版本的使用情境，02.1 維護能力定義，02.2 對照各版本交付。各 Release 頁維護該版範圍、排除項與驗收。03–12 根頁依主題導覽，具名子頁維護設計。工作包維護責任與交接，並連回設計子頁。
- 以 [93 — KP Agent 書寫規範（中文版）](https://app.notion.com/p/4252cf37e09d818db7b4ef50494ad1fc) 為書寫標準；遵守各卷責任邊界，避免複製主文件或另立未經核實的版本。
- 規劃 [v0.5｜Wiki 可讀與 Agent 取用](https://app.notion.com/p/4252cf37e09d819397a2d5279a56302f) 時一律以 MVP 的最小可行流程判斷取捨。系統及 UI 以 WeKnora 為主參照；Wiki 同步對照 nashsu/llm\_wiki 與 langchain-ai/openwiki。外部產品的操作先在 90 註明依據，版本承諾以對應 Release 為準。

## 2. 撰寫規則

- 正文用繁體中文（台灣）；保留通用英文技術詞，全文術語一致。
- 交代目的、責任、範圍、依賴、替代方案與取捨。視需要說明輸入輸出、失敗與恢復、安全與觀測。
- 明確區分 Confirmed、Proposed、Open、Assumption、Experimental 與 Deprecated。引用外部主張、研究及 Benchmark，分開標示來源事實與推論。
- 單一主要維護位置；跨卷引用，不複製全文。段落、表格與圖示依內容需要使用。

## 3. 執行與驗證

1. 先定位責任卷。改動產品或交付文件前，從 [02.1 — Overall Feature Map｜產品能力地圖](https://app.notion.com/p/4252cf37e09d815a96a8d60457bf1597) 的 Feature ID 對照 [02.2 — Release Roadmap｜版本與交付範圍](https://app.notion.com/p/4252cf37e09d81138f80df295808b3bc)、對應 Release、直屬 WP 與設計子頁，確認受影響頁面與既有 ADR。編修後回到同一條路徑核對。
2. 結構有疑問或變更較廣時，先提出或確認章節骨架，再撰寫。
3. 檢查衝突、重複、術語、證據、決策狀態與歸屬；更新必要索引、引用和待確認事項。
4. 直接更新既有 Notion 正式頁，讀回修改結果並核對連結。回覆附上已確認的頁面連結、尚待拍板與未驗證事項；若權限或其他原因阻擋寫入，明說尚未寫入。

## 4. 架構變更管控

- **所有架構變更必須建立或更新 ****[91 — Architecture Decisions (ADR)](https://app.notion.com/p/4252cf37e09d81ed8574f4ffbb24df38)****。** 記錄變更前後、原因、方案、影響與狀態，受影響的 Volume 必須連回；未定案記為 Proposed，定案或實作前須已有對應紀錄。
- 不默默覆寫已確認決策；如取代舊決策，保留並互相連結。如與既有決策衝突，先指出衝突。
- 純文件編修不改變設計語意，不需另開 ADR。破壞性操作、廣泛重組或權限調整須先確認。

