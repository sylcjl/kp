# ADR（草案）｜Lesson Interchange Protocol 與 Context Composer 消費契約

> Source: https://app.notion.com/p/4312cf37e09d81d6a8d5c4827e2a0e0a?pvs=204
> Notion ID: `4312cf37e09d81d6a8d5c4827e2a0e0a` — Notion is authoritative.
> Synced: 2026-12-10. Research status remains Proposed.

## 狀態與目的

狀態：**Proposed**。日期：2026-12-09。Owner：待指派。

本 ADR 記錄 lessons 交換及 Context Composer 消費契約的待決設計，尚未接受或加入正式交付。完整主要規格見 [Lessons 標準協議與 Context Composer｜KLIP 0.1 落地提案](../../90-research/pages/lessons-protocol-context-composer.md)；此處不平行維護 schema。

## 問題

原研究框架包含經驗擷取、整理、評估與淘汰，但尚未將內容、證據、本地採用及執行當下的消費契約分開。若以單一全域 active／confidence 控制，跨專案使用與版本撤回的語義不明確；context 組裝亦可能遺失適用條件或沿用過期權限。

## 建議決策

1. 採用不可變 LessonRevision、追加式 Assessment、目的端 AdoptionBinding、UsageEvent 四種邏輯 record。
2. 每個 target 獨立批准 exact revision；匯入／產生候選不帶入來源的 active 或權限。
3. 採 versioned Context Profile 與三值適用性；unknown 不自動供應。
4. 定義 consumption modes／triggers；Context Composer 產生短期 LessonContextPacket，保留條件、限制、依賴與來源，budget 不足省略整條。
5. 使用前同時核對可信revision／binding／packet、目前ServingSlot及Assessment有效性、來源／evidence派生使用權；packet不授予工具執行權。
6. 研究確認、need、反證、pruning 數值是可替換 policy，不是協議全域門檻。真實效益須另經等預算 held-out task stream 驗證。
7. Agent Lake 作為資料與分析運算底座，Harness²／WikiSkill 保留各自進化流程；共用 ProducerSubmission 入口，分流 lesson、artifact 與 report。Producer 只能提出候選，上游 gate 不轉成目的端 active。詳見主要研究規格第 17 節；不新增第五種知識 record。
8. 四種交換紀錄之外保存必要營運狀態：Evidence Catalog、ProducerRun／Inbox、AssessmentValidity、ServingSlot、runtime receipts、TaskOutcome及outbox。Slot以同lesson lineage／target／environment為粒度；CAS切換與rollback重驗。
9. Evidence URI固定快照版本；artifact/report provenance以必要擴充穿過核心至consumer，歷史比較產物不強制轉成runtime安裝依賴。
10. Compose／consume返回文字是prepared；實際runtime input提交後才記exposed。每個runtime boundary清除失效舊slot；usage綁實際injection／packet／step，零lesson結果另存TaskOutcome。

## 與已接受決策的關係

沿用 [ADR｜Serving-first 資源綁定與 Derived App Knowledge Scope](https://app.notion.com/p/42a2cf37e09d81fea4dee25f7bdb225c) 及 [ADR｜Wiki 資產解耦與 Source ACL Serving Strategy](https://app.notion.com/p/4282cf37e09d81c9a1f5cb72fba7c451)。Project 僅為業務分組；Workspace／App及既有Serving Binding為治理邊界。

本案不接受另一份仍 Proposed 的 Application-authorized／Knowledge Serving Grant，不改變 User-level 與共同讀權的現行語義。未變更 v0.5／v1／v2 scope。PG＋Mongo 為可選部署profile，沒有藉此確定儲存選型。

## 替代方案與取捨

- 單一 Markdown lessons：便於閱讀，但身分、適用性、證據與撤回難互通。
- 每個 agent framework 各自維護：初期整合成本低，跨專案重用與觀測分裂。
- 本提案：多一些schema、adapter與approval整合成本，換取可測試的交換與消費語義。

不新增圖資料庫或六個微服務；Registry／Composer可先是同一FastAPI模組，curation／evaluation用背景工作。

## 驗證與風險

最新本地reference完整執行95／95 PASS（35 core、21 consumer、29 producer、10 ASGI integration）；四份Schema及20份JSON examples對應檢查通過。另連續走過11個HTTP階段，來源run與consumer run分離，同一admitted revision進runtime input，支持撤回後舊packet拒用、slot清空。已修正evidence授權／版本、typed identity、狀態管理權、provenance交接、錯掛outcome及tool boundary殘留等問題。原始研究機制結果保持各自證據範圍。這是mock principals、memory state、template producer及scripted runtime的單行程示範，沒有真實模型、Agent SDK、企業PDP／DB或任務效益驗證。

待決：第一個source／task profile／runtime、PDP的派生使用權、evidence resolver、evaluator／adoption owner、成本上限、holdout與policy。先一個producer＋一種profile＋一個runtime，再擴第二runtime／target與第二producer。原兩週雙producer／雙runtime安排已改為分階段估算：M0約2–3工作天、M1兩位工程師約2–3週、M2再約1–2週，前提及退出條件詳主要規格第14、18節。狀態仍Proposed，不變更已接受release。

## 影響範圍

若接受，需在03.2、07.1、08.3與對應介面設計補正式規格連結，再依Feature／Release流程排交付。本次僅建立研究規格與Proposed ADR，不覆寫既有Confirmed內容。
