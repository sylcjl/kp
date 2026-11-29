# ADR（草案）｜依風險分流的知識發布 Gating Policy

> Source: https://app.notion.com/p/4252cf37e09d81a9ab22e3589a6312ae  
> Notion ID: `4252cf37e09d81a9ab22e3589a6312ae` — Notion is authoritative.


**狀態：Proposed（待評審，未定案）**  
**編號與負責人：待指派**

## 已確認的檢查點與本草案範圍

**Confirmed（流程要求）：** Canonical 在步驟 3 完成後、進入步驟 4 Projection 前，必須經過 Quality Gate。LLM Wiki 在步驟 5 產出候選版後、對步驟 6 正式供應前，必須有 Quality Gate 與 Human Review 機制。本次不將 Wiki 的 Human Review 要求擴張到 RAG、KG 或 Canonical。

本 ADR 只提議 Wiki 知識發布的分流方式，不定義 Canonical 的處置角色；風險分流、允許低風險自動放行的條件及必審類型尚待批准。見 [ADR｜KM 至知識服務的七步邏輯流程與介面邊界](adr-km-至知識服務的七步邏輯流程與介面邊界.md)。

## 背景與變更範圍

人與 Agent 都會產生知識變更；不應每次小編修都打擾審核人，也不能讓草稿或未驗證知識直接成為正式資產。以下只處理從候選至正式發布的治理，不改動來源授權。

## 建議方案

- **先驗證，違規即阻擋：** 自動檢查寫入及發布權限、來源可見性、敏感資料、證據可追溯、版本衝突及適用政策。缺少必要授權、未知可見性或違反硬性政策時，不發布；審核人不能跳過硬性限制，而應補正或交安全治理。
- **低風險自動：** 經明確列為可自動放行的格式／中繼資料修正或同一引用的機械性更新，在不改變內容語意、來源或可見範圍，且檢查全通過時可發布。驗證不足時不得把模型信心當放行依據。
- **重要變更人工審核：** 新增或改動 SOP／規則／重要主張、證據衝突、影響面大的重建、擴大可見性或具風險的政策調整，交有權 Reviewer 判斷；高風險不得由提案者自審。送一次可判讀的差異、引用、觸發原因及受影響範圍，性質相同的候選可批次審。
- **發布前再驗、可追溯可回復：** 審核綁定候選版本與目標範圍；發布前重驗來源、權限及政策版本。記錄作者、執行身分、政策版本、核准或自動放行理由、前後版本。超時不自動核准。來源被撤權時先停止相關曝光，不等人工審核；回復版本也要重新驗權。

## Wiki 編修的候選流程（Proposed）

v1 的人員與 Agent 在授權範圍編寫 Wiki，仍須遵守既有品質、適用人審與正式發布邊界。以下是候選流程提案；Agent 編寫能力已確認，送審／發布權與角色規則仍待決。候選先綁定基準版、差異、來源證據及提報人；通過 Quality Gate 後依規則分流。基準版已更新則先處理衝突；確認可見性、編輯與發布權後才發布新版本，並保留回復軌跡。任何修改都不隱含回寫 KM。借 WeKnora 的版本／問題清單、GitBook 的 Change Request／合併檢查與 Nashsu 的非同步佇列。參見 [WeKnora、Nashsu、OpenWiki 與 GitBook 對照｜Wiki 維護、檢索與編修](../../90-research/pages/weknora-nashsu-openwiki-與-gitbook-對照.md)。

## 研究參考（不構成流程決策）

[OpenWiki Ledger](https://github.com/langchain-ai/openwiki/blob/main/evals/ledger/README.md) 是離線評估，重播 Git Checkpoint 並檢查固定 Wiki 快照的主張與來源證據，可借鑑來源更新後辨識過時內容及保留品質證據。[Grounded Claims](https://github.com/langchain-ai/openwiki/blob/main/openwiki/concepts/grounded-claims.md) 的版本化證據目前限定 repository code wiki，不證明企業 KM Connector 或其 ACL 流程可直接套用。Wiki Quality Gate 與 Human Review 的程序、角色、門檻均待定；Canonical 處置不由本 ADR 決議。

**v0.5 設計位置：** [05 — Knowledge Processing & Transformation](../../05-knowledge-processing/README.md) 維護品質結果契約，[07 — Knowledge Evolution](../../07-knowledge-evolution/README.md) 維護發布決策，[06 — Knowledge Management](../../06-knowledge-management/README.md) 維護候選／正式版切換。本草案仍是 Proposed，未選定品質門檻、必審規則或角色。

## 替代方案與代價

全人工容易造成積壓；全自動降低品質控制。以風險分流需要維護放行清單、審核責任與稽核。低風險自動放行仍待批准。v0.5 先以同一生成候選的品質證據和適用的治理決策驗收，缺少有效決策即保留候選，品質門檻 TBD。

## 驗收與待決

若上述分流方案獲核准，可測試自動處理格式修正及 Agent 修改 SOP 的人審路徑。來源撤權則不得發布，若已發布須先限制曝光。觀測人工審核比例、等待時間、撤回率和放行錯誤；待確認政策維護者、審核 SLA、不同知識類型的風險分類及聲明級證據要求。

關聯：[06 — Knowledge Management](../../06-knowledge-management/README.md)、[07 — Knowledge Evolution](../../07-knowledge-evolution/README.md)、[09 — Security & Governance](../../09-security-governance/README.md)、[11 — UI/UX & Applications](../../11-ui-ux-applications/README.md)。

## 來源

[應用場景原始記錄｜Agent 維護、LLM Wiki 客製與 Gating Policy](../../92-working-notes/pages/應用場景原始記錄-agent-維護-llm-wiki-客製與-gating-policy.md)。

## 設計子頁

[05.3 — Canonical 與 Wiki Quality Gate](../../05-knowledge-processing/pages/05.3-canonical-與-wiki-quality-gate.md)、[07.2 — Wiki Human Review 與發布決策](../../07-knowledge-evolution/pages/07.2-wiki-human-review-與發布決策.md)、[09.5 — 治理權限、稽核與保留](../../09-security-governance/pages/09.5-治理權限稽核與保留.md)。此處只提供設計入口，不變更決策狀態。

