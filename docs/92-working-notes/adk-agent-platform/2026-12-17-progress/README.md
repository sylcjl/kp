# ADK × Agent Platform｜兩個月推進成果與 Harness 客製化方向

日期：2026-12-17  
狀態：Experimental（整合實作及 benchmark 已完成）；Proposed / Open（後續整合與 v1 交接）。  
此頁為獨立專案階段報告，並非 KP 正式架構決策。

## 核心訊息

受訪 ADK 使用專案均提出客製化需求。以共用積木、彈性組裝為方向，持續與 Platform 團隊討論 Context 組成、Agent Loop 控制、Tools／Skills 擴充及共同執行底座。

## Slide 01｜兩個月的推進與成果

| 階段 | 工作及狀態 |
| --- | --- |
| 1 | ADK × Pydantic AI 整合可行性評估 |
| 2 | 使用專案訪談，受訪專案均提出客製化需求 |
| 3 | 參考 AWS AgentCore 提出 Profile 與 SDK／程式託管方案，當時未形成共同推進共識 |
| 4 | 提出 ADK × Temporal 方案；LangGraph／Deep Agents 有狀態、多步驟流程與 Temporal 編排具對接基礎，但兩者不是相同的執行模型 |
| 5 | 完成 Activity 粒度整合與 benchmark；實際數據待補入本報告 |
| 6 | 上述測試完成後，Platform 提出拆分及交接 Pydantic AI＋Temporal v1，後續透過 Agent artifacts 整合；尚未完成交接 |

## Slide 02｜共用積木，保留 Agent 客製化空間

| Harness 元件 | 客製化方向 |
| --- | --- |
| Context | 資訊選取、記憶、組裝策略 |
| Agent Loop | 規劃、分支、驗證及停止條件 |
| Tools／Skills | 共用能力與專案擴充 |

Profile 配置標準組合；SDK 支援替換元件、自訂邏輯及編排。共用 Platform／Temporal 底座是後續討論方向；Activity 邊界需同時考量效能、可靠性與維運。

## Slide 03｜後續整合方向

- 確認 v1 交接範圍、Agent 開發主責及既有成果承接。
- 討論 Profile 與 SDK 並存的客製化介面、共用 Harness 元件。
- 確認 Agent artifacts 契約、執行部署方式、相容性及效能驗收。

## 簡報附件與預覽

附件更新：2026-12-18。可編輯 PPTX 與原始 PNG 均已納入本目錄。

- [ADK_Platform_Editable.pptx](./ADK_Platform_Editable.pptx)：3 頁，文字、卡片、積木與圖形均為可編輯物件。
- [ADK_Platform_Slides_PNG.zip](./ADK_Platform_Slides_PNG.zip)：原始 3 張 PNG 打包下載。

### Slide 01｜兩個月的推進與成果

![兩個月的推進與成果](./ADK_Platform_01_Progress.png)

[ADK_Platform_01_Progress.png](./ADK_Platform_01_Progress.png)

### Slide 02｜共用積木，保留 Agent 客製化空間

![共用積木，保留 Agent 客製化空間](./ADK_Platform_02_Harness_Building_Blocks.png)

[ADK_Platform_02_Harness_Building_Blocks.png](./ADK_Platform_02_Harness_Building_Blocks.png)

### Slide 03｜後續整合方向

![後續整合方向](./ADK_Platform_03_Integration_Direction.png)

[ADK_Platform_03_Integration_Direction.png](./ADK_Platform_03_Integration_Direction.png)

[Notion 階段報告](https://app.notion.com/p/4392cf37e09d8102a321d4f9cbdab539)
