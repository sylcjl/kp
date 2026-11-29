# 11.4 — Sitemap 與 Wireframe｜平台導覽與畫面原型

> Source: https://app.notion.com/p/4262cf37e09d81a0bae6fbebdfda43e1  
> Notion ID: `4262cf37e09d81a0bae6fbebdfda43e1` — Notion is authoritative.


**評審稿 · v0.5 與 v1 操作入口。** 本頁維護導覽層級、畫面關係與可操作的線框。業務行為與交付優先級依 [v0.5｜Wiki 可讀與 Agent 取用](https://app.notion.com/p/4252cf37e09d819397a2d5279a56302f)與 [v1｜文字＋向量 Hybrid RAG 與可編修 LLM Wiki](https://app.notion.com/p/4252cf37e09d814b8c9cf47e8b0926be)。v0.5 提供 App 專用設定頁及人員基本 Wiki 搜尋，可沿用既有管理與閱讀介面。下方線框供團隊評審版面與操作。

## v0.5 Sitemap｜誰從哪裡進入

```mermaid
flowchart TD
  M["配置維護者"] --> W["Workspace · 廠務試點"]
  W --> R["Resources · 查看預置的 Workspace KB 來源"]
  W --> A["Applications · 點檢助手"]
  A --> K["App 專用設定 · 選用 KB 來源並儲存"]
  U["試點讀者"] --> F["基本 Wiki 搜尋"]
  F --> P["Wiki Reader · 已發布頁"]
  U --> P
  P --> C["Reference · 同版原文"]
  U --> G["既有唯讀 Agent"]
  G -. "回答附引用" .-> C
```

Resources 與 Applications 是 Workspace 下兩個同層入口。試點在既有入口確認「這個 Workspace KB 已收錄哪些來源」，再到 App 專用設定頁核對「點檢助手從中選了哪些」。讀者可用關鍵字搜尋已發布的 Wiki、從試點連結直接開頁，或從既有 Agent 取得附引用的回答。公司 SSO 處理身分，各入口另驗當前權限。

## Wireframe｜配置來源、讀頁與查證

下方五張互動線框示範兩條 v0.5 路徑。在「App 選用來源」勾選來源、儲存並重新開啟設定，核對生效範圍。在「Wiki 搜尋」輸入「設備點檢」，從結果開頁，點「核對來源」後返回原段落。也可試查無結果。原型使用模擬資料，實際授權、資料接收及發布行為依 Release 驗收。v1 的設定路徑見「v1｜KM Space 與 Wiki Schema 設定」。作業診斷與復原、營運指標與告警、Chat 及 Knowledge API 見「v1｜作業進度與知識取用入口」。

<embed source="notion-file-block://4262cf37-e09d-8113-bb93-ed05925ebe4e/7411c58e-744e-4185-8bf0-cb0e43d76b3d?space_id=87034d61-cb16-4a4e-ae6a-b8e5ba9f9c29&name=KnowledgePlatform-v0.5-wireframes.html" />

### 走查一｜讓點檢助手只使用核准來源

1. 在「廠務試點 › Resources」確認兩個已預先納入該 Workspace KB 的測試來源。「設備點檢」供 App 選用，「設備校正」作為該 App 未選用的對照。
2. 進入「Applications › 點檢助手 › Knowledge Scope」。在 App 專用設定頁確認目前 Workspace 與 App，從該 Workspace KB 的來源中勾選「設備點檢」、儲存並重開頁面，核對 App 已選用「設備點檢」，而「設備校正」只列在 KB 可選來源中。頁面可使用既有受控配置 API。技術模型見 [03.2 — Workspace 與知識資源綁定](https://app.notion.com/p/4252cf37e09d81cf9013cd05f093cdb2)。
3. 以同一個有提交權的呼叫者測試。對該 App 選用的來源完成一批有效提交，只受理一個 job。對 KB 已收錄但該 App 未選用的來源提交，則拒絕且沒有 job。提交權與讀者的內容讀權仍分別驗證。操作契約見 [11.1 — Console 導覽與管理體驗](https://app.notion.com/p/4252cf37e09d81d2b2d2d6636ebcec31)。

### 走查二｜從一項 Wiki 主張核對上傳原文

1. 以試點成員身分登入，在 Wiki 搜尋輸入「設備點檢」，從可見結果開啟已發布的《設備點檢 SOP》，在「交班核對」讀到「由 B 核對點檢表」。
2. 在該句旁點「核對來源」。來源檢視呈現實際檔案、上傳修訂 2、第 3 頁及對應段落。從來源檢視返回時，回到「交班核對」原段落。
3. 用同一成員在既有 Agent 提同一題，確認引用與 Reader 對回相同發布版。若點引用時已失權，一般畫面隱去檔名、標題與片段。若讀權仍有效但原文位置失效，保留當前可讀頁並提示「來源暫時無法核對」。其餘切版與首次發布狀態見 [11.2 — Wiki Reader、搜尋、Reference 與 Chat](https://app.notion.com/p/4252cf37e09d81e8a7c8f8db95568b12)。

## v1｜KM Space 與 Wiki Schema 設定

| 設定入口 | 操作位置與可核對的結果 |
| --- | --- |
| App › Knowledge Scope › KM Space | 有權管理者可增減該 App 從 Workspace KB 選用的 Space，儲存並重開核對生效範圍。 |
| Wiki › 設定 › 內容 Schema | 有權維護者查看至少兩種不同結構，選定目標 Wiki 的 Schema，編輯章節、欄位或範本，儲存後重開核對。 |
| Wiki › 生成候選 › 版本與來源 | 開啟實際候選，核對自訂結構、採用的 Schema 識別與版本、引用以及既有品質與治理狀態。 |

### 走查｜調整同一 KM 的 Space

有權管理者在 App 設定頁開啟「Knowledge Scope」，查到已納入當前 Workspace KB、且此管理者可配置給 App 的既有 KM 資源。以同一 KM 的 A、B 兩個空間為例，先核對原設定僅有 A，再加入 B 並儲存。重開確認 App 已選用 A 與 B。再移除 B、儲存並重開，核對該 App 只選用 A，而 Workspace KB 仍收錄 A 與 B。以無配置權的身分重測，確認不能修改 App 選用範圍或藉錯誤訊息得知受限 Space。配置能力與進一步的讀權驗證見 [11.1 — Console 導覽與管理體驗](https://app.notion.com/p/4252cf37e09d81d2b2d2d6636ebcec31)。

### 走查｜為目標 Wiki 自訂結構

在維護者介面比較「作業程序」與「問題排查」兩類示例 Schema。為目標 Wiki 選後者，新增「升級處理條件」章節、儲存並重新開啟，再生成候選。從候選核對自訂章節、同次生成使用的 Schema 識別與版本及來源引用。另一份使用前者的 Wiki 應保留原結構。若需人審，待取得同一候選的有效決策才發布。操作與編修邊界見 [11.3 — Wiki 設定、編修與審核介面](https://app.notion.com/p/4252cf37e09d81e5ac10cdf07a6369c6)。

## v1｜作業進度與知識取用入口

| 入口 | 可走查的最小操作 |
| --- | --- |
| 攝入與生成進度、失敗復原（OPS-01） | 以失敗作業走查：有權操作人員找到 job、階段及原因，從獲准入口實際執行復原，再查該次操作結果與作業狀態。候選與正式切版另行顯示。 |
| 營運指標與告警（OPS-02） | 值班人員從既有或平台的監控入口接到告警，核對指標，找到受影響的作業或階段，並追查處置後是否恢復。此路徑與作業復原均為 v1 上線必備。 |
| Chat | 以有權讀者身分送出問題，讀取回答，從引用核對來源版本與位置。 |
| Knowledge API | 以授權身分提交同一查詢，讀取允許的結果與 Reference；用失權身分確認兩端都不再提供受限內容。 |

## 既有入口如何接回流程

| 使用者與既有入口 | 需要辨認的結果 | 回到哪個正式設計 |
| --- | --- | --- |
| 上傳者 · API client／作業紀錄 | 附件待補、收齊待提交、收到 job 與正式發布是不同結果。 | [11.1 — Console 導覽與管理體驗](https://app.notion.com/p/4252cf37e09d81d2b2d2d6636ebcec31) |
| 適用人審者 · 既有審核管道 | 對候選與同版品質證據留下決策。讀者在正式切版後取用。 | [11.3 — Wiki 設定、編修與審核介面](https://app.notion.com/p/4252cf37e09d81e5ac10cdf07a6369c6) |
| 試點讀者 · 既有 Agent | 依發問者當前權限回答，附可回查的來源，與 Reader 共用同一正式版。 | [11.2 — Wiki Reader、搜尋、Reference 與 Chat](https://app.notion.com/p/4252cf37e09d81e8a7c8f8db95568b12) |

## WeKnora 的互動參照

WeKnora 的 Agent 設定先選知識庫範圍，儲存後用一次提問查驗使用了哪些來源。KP 將相同的操作順序套用到 App 的 Knowledge Scope。WeKnora 另提供可直接閱讀的 Wiki 頁籤，Chat 的引用可開啟右側來源面板並定位原件。KP 把原文查證放在 Wiki 主張旁。面板和獨立原文頁都是可評審的版型。 [Agent 設定](https://github.com/Tencent/WeKnora/blob/main/website-docs/03-features/07-agent.md) · [Wiki 閱讀](https://github.com/Tencent/WeKnora/blob/main/website-docs/03-features/14-wiki.md) · [Chat 引用與原文](https://github.com/Tencent/WeKnora/blob/main/website-docs/03-features/18-chat-experience.md)

## 評審時要做的兩個判斷

- **配置。** 用 Workspace KB 已收錄的兩個來源，請維護者指出目標 App 選用了哪一個，並在 App 專用設定頁儲存選擇、重開核對生效範圍。
- **查證。** 請一位讀者用關鍵字找頁，核對支持答案的原文，再返回剛才的句子；以未獲授權身分測試同一關鍵字及深層連結。用實際檢視器決定側欄或獨立頁，核對 PDF、投影片及 Markdown 能提供的有效定位。示例中的檔案、版本與人物均為模擬資料。

