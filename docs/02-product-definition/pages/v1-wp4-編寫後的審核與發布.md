# WP4｜編寫後的審核與發布

> Source: https://app.notion.com/p/4252cf37e09d81a6bf48e17a2421ea43  
> Notion ID: `4252cf37e09d81a6bf48e17a2421ea43` — Notion is authoritative.


**建議分工，User Stories 為草案。** 版本範圍與驗收見 [v1｜文字＋向量 Hybrid RAG 與可編修 LLM Wiki](v1-文字向量-hybrid-rag-與可編修-llm-wiki.md)。對照編號：1-C、1-E。

## User Stories 與工作交付

設計與驗收來源：[07.2 — Wiki Human Review 與發布決策](../../07-knowledge-evolution/pages/07.2-wiki-human-review-與發布決策.md)、[09.5 — 治理權限、稽核與保留](../../09-security-governance/pages/09.5-治理權限稽核與保留.md)、[ADR（草案）｜依風險分流的知識發布 Gating Policy](../../91-architecture-decisions/pages/adr-依風險分流的知識發布-gating-policy.md)。

**Story 1-4-01** · GOV-02／QLT-02／ASSET-02

身為Wiki 審核者，我希望對人員與 Agent 產出的同一版本看到證據並作決策，以便確保編寫權不會繞過發布治理。

- **驗證例：** 需要人審卻未核准者不供應；核准只適用對應變更，修改後不得偷沿用舊核准；不預設 Agent 有發布權。
- **邊界／待決：** 最低審核方式、必審分類／例外與人員角色待定；完整後台非承諾。

## 交接

收 WP2 同版品質結果與 WP5 驗權結果，將決策和修訂識別交 WP3 執行切版。把同一決策識別交 WP0 核對端到端證據，並供有權維護者查看適用的待審或已決狀態。具體介面與角色仍待確認。

