# 90 — Research & Reference

> Source: https://app.notion.com/p/4252cf37e09d81dc86dadefe2dfbe2e9  
> Notion ID: `4252cf37e09d81dc86dadefe2dfbe2e9` — Notion is authoritative.


## 目的

整理外部研究、參考實作與比較結果，供 KP 設計和評審引用。

## 範圍與責任邊界

本卷保存外部資料、適用條件、分析與限制，不將參考系統的設計直接當成 KP 決策。

## 參考主題

WeKnora 是 KP 產品流程、架構與 UI 的主要參照。來源接入、Wiki Reader、既有 Agent、編寫及文件 Hybrid 的對照見 [WeKnora 設計對照｜租戶權限、Wiki 版本與知識發布](pages/weknora-設計對照-租戶權限-wiki-版本與知識發布.md)；Wiki 部分同步對照 Nashsu 的增量維護與人工待辦、OpenWiki 的版本證據與離線評估，見 [WeKnora、Nashsu、OpenWiki 與 GitBook 對照｜Wiki 維護、檢索與編修](pages/weknora-nashsu-openwiki-與-gitbook-對照.md)。兩頁分別標出官方資料、適用限制與 KP 的採用範圍。

### Agent 維護與 Wiki 客製化的參考

- [WeKnora Wiki 官方文件](https://github.com/Tencent/WeKnora/blob/main/website-docs/03-features/14-wiki.md)：文件列出人員直接編輯、版本回復、Agent 工具與可調抽取粒度。可參考其操作分工；不把它的權限或 Pipeline 直接移植至 KP。
- [Nashsu LLM Wiki 專案](https://github.com/nashsu/llm_wiki)：桌面實作以來源增量維護持久 Wiki。可用來思考可維護的生成規約；它不驗證 KP 的企業多租戶與權限需求。
- [SpiceDB Schema Language Reference](https://authzed.com/docs/spicedb/concepts/schema)：可參考以物件關係推導操作權限。公司的 PDP 契約與資料模型，仍以內部可用能力為準。

相關文件：[06 — Knowledge Management](../06-knowledge-management/README.md)、[09 — Security & Governance](../09-security-governance/README.md)。

### AgentCore Runtime 版本端點

AWS 將不可變版本與具名端點分離；DEFAULT 自動跟隨最新版本，正式自訂端點可持續綁舊版直到顯式改指向。KP 只借鑑版本參照、環境路由與受控切版，不將 AWS 選型或自動跟最新版本定為事實。來源：[AgentCore Runtime 版本與 Endpoint](https://docs.aws.amazon.com/bedrock-agentcore/latest/devguide/agent-runtime-versioning.html)；對照提案見 [ADR（草案）｜Workspace／Application／Wiki 的服務綁定與統一回饋](../91-architecture-decisions/pages/adr-workspace-application-wiki-的服務綁定與統一回饋.md)。

### OpenWiki Ledger 與 Wiki 品質評估

[Ledger](https://github.com/langchain-ai/openwiki/blob/main/evals/ledger/README.md) 是以版本化來源及固定產物重播、評估 Wiki grounding 的離線工具。KP 可參考其以「主張、證據版本與更新後的新鮮度」驗證產物，但不將它視為企業 KM 的正式審核流程或 Canonical Gate。[Grounded Claims 的範圍](https://github.com/langchain-ai/openwiki/blob/main/openwiki/concepts/grounded-claims.md) 限於 repository evidence；KM 的識別、版本、權限及人工審核仍待自身驗證。

### 研究與 v0.5 設計的界線

外部案例留在 90。引用與沿革的應用方式看 [03 — Knowledge Architecture](../03-knowledge-architecture/README.md)，品質結果及審核的具體設計分別在 [05 — Knowledge Processing & Transformation](../05-knowledge-processing/README.md)、[07 — Knowledge Evolution](../07-knowledge-evolution/README.md)。WeKnora、OpenWiki Ledger 與 AgentCore 是參考，不把外部流程改成 v0.5 的交付條件；相關選擇依 ADR。

## 研究論文庫與每日研究累積

[90.1 — Research Paper Library｜研究論文庫](papers/README.md) 是外部論文的集中索引與研究筆記。首批匯入 2026-10-21 的兩份專題研究、可回查的歷史研究對話與 2026-11-28 每日摘要，共 80 筆（74 筆論文／綜述／Benchmark，6 筆研究線索）。歷史每日摘要目前只可取得部分內容，並非歷史全集；以 Origin 與 Digest Date 保存已知出處，未知日期不補造。

分類以主要被研究或修改的對象為準，另以 Secondary Topics 交叉索引。KP Relevance 與 KP Volumes 表示研究價值和責任範圍，不是功能採用或交付承諾。原文摘要已核對、全文審查、歷史待驗證及書目未定位分開標記。

維護流程：每日科技摘要 → 核對原始論文、作者、版本與日期 → 以 arXiv ID（去除版本後綴）、DOI 或正規化原始 URL 去重 → 更新／新增對應研究頁 → 紀錄方法、實驗條件、主要結論、限制及 KP 可驗證方向。只更新本庫與研究筆記；涉及已定案的架構／Release 範圍，須另依 ADR 與既有產品治理流程確認。不能取得原文或連線失敗時，應標示待驗證並回報實際寫入結果。

## 業界情報與主題研究

- [90.2 — Industry & Engineering Intelligence｜業界與工程情報庫](industry/README.md)：官方工程文章、產品更新、開源實作、實際案例及高價值論壇訊號。每筆保存來源、證據等級、限制、KP 關聯及待驗證方向。初次匯入 9 筆。官方自述與其公布的實驗皆不等同獨立重現；論壇意見不得當成已證實事實或社群共識。
- [90.3 — Research Synthesis｜主題研究與綜合分析](pages/90.3-research-synthesis-主題研究與綜合分析.md)：依主題累積跨來源研究結論，附引用、反例、限制、變更理由與驗證建議。首篇 [Knowledge Factory × KP｜企業知識生產、Curator 與演進閉環](pages/knowledge-factory-kp-企業知識生產-curator-與演進閉環.md) 比較 LangChain、Agent Lake、OpenWiki、Context Hub 與 KP DIKW/WKID。

每日研究先去重與維護 90.1／90.2 來源，再判斷是否實質更新 90.3 的主題研究；不要把每日摘要全文複製到多頁，不以外部研究自動更動 KP 正式設計。

**每日研究先參考 Notion 再搜尋（2026-11-29）：** 研究時須以現有主題結論、相關論文及最新 KP 設計為背景，判斷 Contribution、Research Impact、KP Impact 及驗證建議。完整分析與判斷規則由 [90.3 — Research Synthesis｜主題研究與綜合分析](pages/90.3-research-synthesis-主題研究與綜合分析.md) 維護；來源與研究結論分別回寫 90.1／90.2 及 90.3，避免重複。

## 如何引用

研究結論連到對應 Volume 或 [91 — Architecture Decisions (ADR)](../91-architecture-decisions/README.md)。Benchmark 應附工作負載、版本、資料規模、指標與適用範圍，區分原始觀測與對 KP 的推論。

- [WeKnora 設計對照｜租戶權限、Wiki 版本與知識發布](pages/weknora-設計對照-租戶權限-wiki-版本與知識發布.md)

- [WeKnora、Nashsu、OpenWiki 與 GitBook 對照｜Wiki 維護、檢索與編修](pages/weknora-nashsu-openwiki-與-gitbook-對照.md)

- [90.1 — Research Paper Library｜研究論文庫](papers/README.md)

- [90.2 — Industry & Engineering Intelligence｜業界與工程情報庫](industry/README.md)

- [90.3 — Research Synthesis｜主題研究與綜合分析](pages/90.3-research-synthesis-主題研究與綜合分析.md)

### RAG Storage & Retrieval（Proposed）

- [完整候選與 Executive Summary](pages/rag-storage-retrieval-candidates.md)
- [候選架構圖集](assets/rag-architecture-atlas.svg)
- [Proposed ADR](../91-architecture-decisions/pages/adr-rag-source-aware-partitioning.md)

### 成熟平台架構哲學（Proposed）

- [Splunk、Palantir Foundry 與其他系統｜Executive Summary、架構圖及研究](pages/platform-design-philosophies-splunk-palantir.md)


### Lessons 協議與精簡實作驗證（Proposed，2026-12-10 同步）

- [主管版說明](pages/lessons-executive-brief.md)
- [完整協議、研究與最新驗證](pages/lessons-protocol-context-composer.md)
- [精簡驗證套件](experiments/klip-minimal/README.md)
- [完整 reference 與 GitHub 原碼核對](experiments/klip-reference/README.md)
- [Proposed ADR](../91-architecture-decisions/pages/adr-lessons-context-consumption.md)

本地工程驗證與真實任務效益分開記錄；G16 原生 source identity／raw snapshot binding 仍僅部分完成。此同步不改既定 release 或 Accepted ADR。


### Harness² 原生 Lessons 轉換實驗（2026-12-10）

- [實跑報告、欄位映射與重跑入口](experiments/harness2-conversion/README.md)
- [實際轉換結果](experiments/harness2-conversion/results/converted/conversion_summary.json)
- [最終五階段重跑紀錄](experiments/harness2-conversion/reruns/20261210T120048920655Z/run_summary.json)

官方 scripted demo 執行真實 Python，產生原生 experience 後轉為 2 條候選、2 份 artifact 與 2 份 optimizer context。模型呼叫為 0；固定原生格式的來源快照進展、lab 採用與真實 Agent 效益分開記錄，G16 仍未全面完成。


### Harness² 轉換程式入口與附件

- [轉換程式閱讀指南](pages/harness2-conversion-code.md)
- [轉換主程式](experiments/harness2-conversion/bridge/run_conversion.py)
- [完整程式與證據套件](artifacts/Harness2_KLIP_Conversion_2026-12-10.zip)

Notion 第22.4節另附主程式、測試、一鍵重跑程式及完整 ZIP；與已驗證來源版本一致。


### Agent Evolution Governed Stages｜主管簡報（2026-12-17）

- [現行流程與三頁預覽](pages/agent-evolution-governed-stages.md)
- [Agent_Evolution_Governed_Stages.pptx](artifacts/Agent_Evolution_Governed_Stages.pptx)
- [Day 0–2 主圖](assets/knowledge-evolution/Agent_Evolution_Governed_Stages.png)

主維護位置為 [Agent Self-Evolution × Harness²](https://app.notion.com/p/42b2cf37e09d81c6a265c3573fe348a7) 的 Governed Stages 章節。本次是該章節的 derived view，包含 Improve、跨階段 Memory、Distill、Human Gating 與 Benchmark Datasets，未改變既有 KP Release 或 ADR。

