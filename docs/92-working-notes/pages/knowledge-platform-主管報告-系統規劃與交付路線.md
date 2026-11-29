# Knowledge Platform 主管報告｜系統規劃與交付路線

> Source: https://app.notion.com/p/4262cf37e09d81448017d2c617c321f3  
> Notion ID: `4262cf37e09d81448017d2c617c321f3` — Notion is authoritative.


<date start="2026-11-28" />　主管評審稿

**Knowledge Platform（KP）讓同仁與 Agent 能使用同一份已核准的企業知識，並說清楚答案用了哪一版文件、哪一段原文。** 第一個里程碑是用真實文件證明 Wiki 可讀、可查證、可撤權。第二個里程碑是讓同一 KM 的多個 Space 能自助配置，正式提供檢索、編修與維運。第三個里程碑才把使用回饋帶回同一筆任務，驗證下一次嘗試是否改善。

**本次請主管協調**一個願意提供核准資料的試點單位、一位業務驗收人，以及能確認公司代管搜尋能力的技術窗口。v0.5 已有驗收規劃，尚無正式試點通過紀錄。各版本以下用交付條件表示，日期仍待安排。[02.2 — Release Roadmap｜版本與交付範圍](../../02-product-definition/pages/02.2-release-roadmap-版本與交付範圍.md)　[v0.5｜Wiki 可讀與 Agent 取用](../../02-product-definition/pages/v0.5-wiki-可讀與-agent-取用.md)　[04.3 — 部署、儲存與可靠性](../../04-platform-technical-architecture/pages/04.3-部署儲存與可靠性.md)

## 系統目標與使用情境

假設維修同仁問「這台 B 型設備應採用哪份點檢程序？」。今天通常要自己區分機型、比對手冊版次，再向同事確認。KP 要讓讀者能從 Wiki 找到適用程序，點開引用直接核對支持這段答案的原文。既有 Agent 可以代同一名讀者查詢同一正式版，並提供相同的證據。設備點檢是說明範例，實際試點資料與問題仍待指定。[01 — Platform Strategy & Foundation](../../01-platform-strategy/README.md)　[02 — Product Definition & Capability Architecture](../../02-product-definition/README.md)　[v2｜Knowledge Feedback 與 WKID 小循環](../../02-product-definition/pages/v2-knowledge-feedback-與-wkid-小循環.md)

| 對象 | 平台提供的功能 | 看得到的結果 |
| --- | --- | --- |
| 來源與 App 維護者 | 設定資料範圍，透過 API 提交主檔與附件，用同一來源識別更新。 | 可辨認哪次提交、哪個來源版本已處理，以及哪一版 Wiki 正在供應。 |
| 讀者與應用開發者 | 搜尋或閱讀已發布 Wiki、查引用；v1 增加文件混合檢索、最小 Chat 與 Knowledge API。 | 人員與應用可核對同一問題使用的證據，結果依當事人權限提供。 |
| 知識維護與審核人員 | v1 可選 Wiki 內容結構，由有權者或受委派 Agent 編寫修訂，依品質與治理結果發布。 | 可辨認誰提出變更、改了什麼、哪個修訂獲准發布。 |
| 維運人員 | v1 可查看匯入及生成進度、定位失敗、在授權範圍重試或復原，以及接收告警。 | 能分辨作業完成與正式發布，並驗證恢復是否成功。 |

產品成效可先量測「從提出代表性問題到拿到可查證答案的時間」、任務完成率、引用覆蓋率、來源更新成功率與撤權生效時間。這些是候選指標，數值目標待試點建立基準。[02 — Product Definition & Capability Architecture](../../02-product-definition/README.md)　[02.1 — Overall Feature Map｜產品能力地圖](../../02-product-definition/pages/02.1-overall-feature-map-產品能力地圖.md)

## 系統邊界與責任

| 責任方 | 擁有的責任 | 和 KP 的交接 |
| --- | --- | --- |
| 原 KM／資料所有人 | 原始文件、版本與原始使用授權。 | 試點由授權呼叫者將核准的資料推送到平台 API。原 KM 寫入需另訂契約。 |
| 企業身分與政策服務 | 公司 SSO 驗證身分，公司政策引擎 SpiceDB 負責授權決策（PDP）。 | 提供可信身分與決策。KP 在受保護操作執行授權（PEP）。 |
| Knowledge Platform | 接收與正規化、產生 Wiki 及檢索表示、管理品質與發布、保存來源沿革與引用、依權限供應知識。 | 產出可查證的正式版、片段與引用，受理版本更新及受治理的改進。 |
| 業務 App／Agent Runtime | 受理業務問題、選擇與執行工作流程、把結果交給使用者。 | 在有效權限內取用知識，後續可回傳任務結果與相應證據。 |

Workspace 是 KP 的管理與資料隔離邊界。每個 Workspace 可擁有多個 **Knowledge Base（KB）**。有權者透過 **Resource Binding** 將來源納入指定 KB。App 可從同一 Workspace 的多個 KB 選用來源，形成 **App Knowledge Scope**，並在一次查詢中使用這些 KB 的授權資料。從 App 移除某個 KB 或來源，只改變該 App 的選用範圍。[01 — Platform Strategy & Foundation](../../01-platform-strategy/README.md)　[03.2 — Workspace 與知識資源綁定](../../03-knowledge-architecture/pages/03.2-workspace-與知識資源綁定.md)　[ADR｜Workspace Knowledge Base 歸屬、來源綁定與 App 使用範圍](../../91-architecture-decisions/pages/adr-workspace-knowledge-base-歸屬來源綁定與-app-使用範圍.md)　[04.1 — 系統邊界、Control Plane 與 Data Plane](../../04-platform-technical-architecture/pages/04.1-系統邊界-control-plane-與-data-plane.md)

**跨 KB 查詢範例。** 維修 Workspace 有「設備手冊 KB」與「維修紀錄 KB」。同仁問點檢助手「B 型設備的官方點檢程序是什麼？上次維修發現了什麼？」若 App 選用了兩個 KB 的相關來源，且當事人及代查身分均具備相應讀權，同一次回答可分別引用手冊和紀錄的文件版本與位置。若當事人只能讀手冊，回答與引用只能使用可讀的手冊證據，並避免透露受限紀錄的存在或內容。

## 產品 Roadmap

| 里程碑 | 使用者能完成什麼 | 驗收狀態與關鍵條件 |
| --- | --- | --- |
| **v0.5　Wiki 唯讀試點** | 一個 Workspace 內的固定 App、一個共同讀權群組、一份 Wiki、一個既有唯讀 Agent。維護者在獨立 App 設定頁中，為試點 App 從預配置的 Workspace KB 選取固定來源。主檔與附件按批提交，重送取回原作業。Reader 可用關鍵字找頁，人與 Agent 可追到實際上傳版本及段落。 | 以真實業務資料做 A–H 驗收，涵蓋同版讀回、拒絕、撤權、品質失敗與來源更新。同時完成 v1 全文／向量引擎選型（DP-01），兩者都是結案條件。 |
| **v1　多 Space、檢索與受控編修** | 維護者可在 App 設定頁自助增減選用的 Space，選項來自 Workspace KB 內同一 KM 的來源。每份 Wiki 可選擇及客製內容 Schema。人員與受委派 Agent 可寫入修訂。可用文件全文＋向量的 Hybrid RAG、Wiki 連結遍歷、最小 Chat 與 Knowledge API。 | 1-A 至 1-N 待整合實測。逐人逐文件讀權與個別撤權、NORMAL／HIGH／CRITICAL 三級攝入、OPS-01 作業進度與授權復原、OPS-02 服務指標與告警恢復均納入。 |
| **v2　Knowledge Feedback** | 回饋能追到原任務、回答與所用知識。使用者更正機型時，Agent 在本次任務改採合適 SOP 或調整先核對機型的策略，重試並比較結果。 | WKID 任務小循環已確認為版本目標。試點任務、責任人與通過門檻待定。任務內可調整所採用的 Knowledge／Wisdom，來源 Data 與 Information 維持唯讀。 |

同一 Workspace 內的跨 KB 查詢已確認為平台能力，交付版本與驗收時程待定。v1 已確認同一 KM 的多 Space 自助配置，以及**同一組授權來源可依不同 Schema 生成 SOP 與 FAQ**。另一個情境是共用手冊只登錄一次，維修 App 搭配受限資料生成 SOP，客服 App 只用共用資料生成 FAQ，兩者各自發布、服務及重建。這個跨 App 組合是 **v1 候選**，仍待版本評審。跨來源 Provider、個人場景、成本管理及原 KM 回寫仍在未指定版本的 backlog。將任務經驗升級為跨任務的正式 SOP、Skill 或 Workflow，另需評估、核准與版本化發布。[02.2 — Release Roadmap｜版本與交付範圍](../../02-product-definition/pages/02.2-release-roadmap-版本與交付範圍.md)　[v0.5｜Wiki 可讀與 Agent 取用](../../02-product-definition/pages/v0.5-wiki-可讀與-agent-取用.md)　[v1｜文字＋向量 Hybrid RAG 與可編修 LLM Wiki](../../02-product-definition/pages/v1-文字向量-hybrid-rag-與可編修-llm-wiki.md)　[v2｜Knowledge Feedback 與 WKID 小循環](../../02-product-definition/pages/v2-knowledge-feedback-與-wkid-小循環.md)

## 系統架構與技術決策

```mermaid
flowchart TD
  A["授權 API 上傳主檔與附件"] --> B["保存來源版本並解析為 Canonical"]
  B --> Q{"Canonical 品質檢查"}
  Q -->|未通過| X["記錄原因，停止該版處理"]
  Q -->|通過| W["生成 Wiki 候選"]
  Q -->|通過| R["建立文件全文與向量索引（v1）"]
  W --> G["候選品質檢查與適用人審"]
  G -->|核准| P["切換 Wiki 正式版"]
  P --> H["Wiki Reader 或既有 Agent 依權限讀頁及引用"]
  R --> F["依來源讀權進行文件檢索"]
  F --> C["最小 Chat 或 Knowledge API（v1）"]
```

Wiki Reader 和既有唯讀 Agent 以 Wiki 正式版取用；v1 文件檢索使用由合格 Canonical 衍生的索引。每次引用都應能查回實際使用的來源版本及位置。來源匯入成功後，Wiki 可能還在等待審核。候選失敗時維持原正式版指向；授權已失效時，舊版也受停供或拒讀約束。[04.2 — 七步邏輯架構與元件交接](../../04-platform-technical-architecture/pages/04.2-七步邏輯架構與元件交接.md)　[04.1 — 系統邊界、Control Plane 與 Data Plane](../../04-platform-technical-architecture/pages/04.1-系統邊界-control-plane-與-data-plane.md)

| 決策狀態 | 設計與影響 |
| --- | --- |
| 已確認 | 長時間後端作業由 Temporal 負責協調、重試與恢復。v0.5 採單一預設排程，基準部署無需 Redis。v1 才交付三級攝入及文件 Hybrid RAG。 |
| 邏輯與部署提案 | 控制面管理 Workspace 與其所屬 KB、各 KB 收錄的來源、各 App 選用的 KB 與來源範圍，以及作業、版本與治理決策。資料面負責來源、標準化內容、衍生表示及檢索。兩者屬同一 KP 系統，部署拓撲待評審。 |
| 儲存提案 | PostgreSQL 存控制面中繼資料，公司託管 MongoDB 存不可變的 Canonical／Wiki 正文，物件儲存保留原始檔與附件。尚待驗證公司的服務及還原能力。 |
| v0.5 須完成選型 | 確認公司是否能維運 MongoDB Search／Vector Search，以代表性資料對比 PostgreSQL 系列與 Elasticsearch 等候選。看授權過濾、中文全文、召回、延遲、HA／DR 與成本，再留下選擇及排除理由。 |

[04.3 — 部署、儲存與可靠性](../../04-platform-technical-architecture/pages/04.3-部署儲存與可靠性.md)　[v0.5｜Wiki 可讀與 Agent 取用](../../02-product-definition/pages/v0.5-wiki-可讀與-agent-取用.md)

## 權限與發布規劃

**公司驗身分與判定政策，KP 負責讓每一次實際取用都落在允許範圍內。** 在同一個 KP 邏輯系統內，目前提案由入口建立可信、有限範圍與效期的授權 Context，資源操作點驗證並套用；遇上決策過期、撤權或跨信任域時重驗。[09.1 — 身分驗證與授權執行](../../09-security-governance/pages/09.1-身分驗證與授權執行.md)　[04.1 — 系統邊界、Control Plane 與 Data Plane](../../04-platform-technical-architecture/pages/04.1-系統邊界-control-plane-與-data-plane.md)

| 情境 | v0.5 試點 | v1 正式服務 |
| --- | --- | --- |
| 來源與讀權 | 分別查核上傳者的提交權，以及全試點群組對每份文件、附件和衍生內容的共同讀權。可驗證等效行為時，可沿用既有入口控制。 | 在同一 KM 內按人、按文件檢查當前 ACL。管理者在 App 設定頁加選 Space，擴大的是該 App 選用的來源範圍。 |
| 人員與 Agent | Reader 與既有 Agent 唯讀。代人查詢時受當事人權限限制；背景處理限於明確委派。 | 代人查詢受 App 範圍、執行委派與當事人來源讀權共同限制。有寫權的人或受委派 Agent 才能建立修訂。 |
| 混合頁與撤權 | 失權後阻擋下次取用，或在可靠得知異動後整份 Wiki 停供；需涵蓋搜尋、舊版、引用、舊連結及既有 Agent。 | 只撤受影響者，其餘有權者可繼續使用。若頁面混用 A、B，僅能讀 A 的人只可取得安全分離的內容；無法分離時拒讀整頁。檢索亦須先限縮範圍。 |
| 審核及發布 | 發布前核對同一候選的品質證據及適用人審。 | 可追溯由誰編修、審核及發布。角色配置、審核與發布能否是同一人、撤權時效仍待定。讀者能否取用照現行授權判定。 |

[09.2 — Workspace 隔離、資源角色與委派](../../09-security-governance/pages/09.2-workspace-隔離資源角色與委派.md)　[09.3 — 來源 ACL 與衍生資料可見性](../../09-security-governance/pages/09.3-來源-acl-與衍生資料可見性.md)　[09.4 — Agent 執行身分與撤權](../../09-security-governance/pages/09.4-agent-執行身分與撤權.md)　[09.1 — 身分驗證與授權執行](../../09-security-governance/pages/09.1-身分驗證與授權執行.md)

## 本次需協調的事項

1. **選定試點與驗收人。** 業務與資料所有人確認真實問題、核准手冊及附件、有效版本、群組內外帳號、一個既有 Agent，並確認可可靠得知授權異動。正式演示須由人與實際 Agent 各走一次，留存同版引用及失權後的結果。
2. **安排檢索引擎選型。** 由平台團隊和公司代管服務窗口確認可用的搜尋、備援及還原能力，用代表資料完成比較。Wiki 試點與技術選型可並行，v0.5 結案時一起檢視。
3. **在 v1 上線前訂妥門檻。** 和 KM／資安窗口議定可驗證的撤權時效，和業務確認代表性檢索問題、品質及效能基準；由維運實際演練從告警定位到恢復。跨 App 組合另提版本評審。

[v0.5｜Wiki 可讀與 Agent 取用](../../02-product-definition/pages/v0.5-wiki-可讀與-agent-取用.md)　[v1｜文字＋向量 Hybrid RAG 與可編修 LLM Wiki](../../02-product-definition/pages/v1-文字向量-hybrid-rag-與可編修-llm-wiki.md)　[04.3 — 部署、儲存與可靠性](../../04-platform-technical-architecture/pages/04.3-部署儲存與可靠性.md)

- [企業知識平台｜高階主管報告（文字初稿）](企業知識平台-高階主管報告-文字初稿.md)

- [企業知識平台｜高階主管報告（系統定義版）](企業知識平台-高階主管報告-系統定義版.md)

