# v2 規劃草案｜候選工作包、User Stories 與目標覆蓋

> Source: https://app.notion.com/p/4252cf37e09d8170ab32fc2921636cd2  
> Notion ID: `4252cf37e09d8170ab32fc2921636cd2` — Notion is authoritative.


**歷史彙整稿。** 每個工作包已拆成 Release 的直屬子頁；閱讀與維護請進 [v2｜Knowledge Feedback 與 WKID 小循環](../../02-product-definition/pages/v2-knowledge-feedback-與-wkid-小循環.md) 的「工作包一覽」。下文保留先前「Wiki 維護深化」的候選盤點。現行 v2 以 Knowledge Feedback 實現 WKID 任務執行小循環，請以上述 Release 為準。

## 目的與維護邊界

**候選，未承諾交付。** 基礎人員和 Agent 編寫均已列入 v1；v2 未確認增量、驗收、團隊或日期。暫無新來源／索引（WP1）或獨立新授權產品（WP5）；若選進階工作線，驗既有權限與安全邊界。

能力定義：[02.1 — Overall Feature Map｜產品能力地圖](../../02-product-definition/pages/02.1-overall-feature-map-產品能力地圖.md)；跨版對照：[02.2 — Release Roadmap｜版本與交付範圍](../../02-product-definition/pages/02.2-release-roadmap-版本與交付範圍.md)；正式版本範圍與驗收只看 [v2｜Knowledge Feedback 與 WKID 小循環](../../02-product-definition/pages/v2-knowledge-feedback-與-wkid-小循環.md)。本頁維護工作包與驗證例，不另立版本承諾。

## 各工作包的 User Stories

### v2 候選 WP0｜增量定義（未承諾）

設計與驗收來源：[v2｜Knowledge Feedback 與 WKID 小循環](../../02-product-definition/pages/v2-knowledge-feedback-與-wkid-小循環.md)、[12.2 — 契約測試、整合驗證與證據](../../12-engineering-implementation/pages/12.2-契約測試整合驗證與證據.md)。

**Story 2-0-01** · ASSET-02／QLT-02／GOV-02／FB-01

身為產品負責人，我希望把 v2 候選逐一和 v1 已交付能力比較，以便只為真的新增價值設定里程碑。

- **驗證例：** 若立項，列出相對 v1 的增量、使用者證據、負責 WP 與驗收；基本人員或 Agent 編寫不再算 v2 新增。
- **邊界／待決：** v2 沒有已確認新增交付或驗收，先不排期。

### v2 候選 WP2｜進階品質證據（未承諾）

設計與驗收來源：[05.3 — Canonical 與 Wiki Quality Gate](../../05-knowledge-processing/pages/05.3-canonical-與-wiki-quality-gate.md)、[07.2 — Wiki Human Review 與發布決策](../../07-knowledge-evolution/pages/07.2-wiki-human-review-與發布決策.md)。

**Story 2-2-01** · QLT-02

身為知識品質評審者，我希望看到較複雜修訂與回復是否還有足夠的來源證據，以便把檢查結果交給治理流程而不自行作發布決策。

- **驗證例：** 若入版，驗證衝突合併及回復後的同版來源證據，明確區分通過、失敗和不可用；交 WP4 分流。
- **邊界／待決：** 具體品質能力須先和 v1 最低契約比較，不承諾自動放行。

### v2 候選 WP3｜進階 Wiki 維護（未承諾）

設計與驗收來源：[06.3 — Wiki 編修與人員／Agent 協作](../../06-knowledge-management/pages/06.3-wiki-編修與人員-agent-協作.md)、[06.2 — Wiki 候選、發布與回復](../../06-knowledge-management/pages/06.2-wiki-候選發布與回復.md)。

**Story 2-3-01** · ASSET-02／ASSET-01

身為頻繁維護 Wiki 的編輯者，我希望比較有衝突的改動、保留雙方差異並在必要時回復，以便降低複雜維護時誤覆寫的成本。

- **驗證例：** 若入版，以超出 v1 最低安全做法的情境驗證；回復仍服從現行 ACL 和治理。
- **邊界／待決：** 先定 v1 做法，再選哪些介面或協作能力算增量。

### v2 候選 WP4｜人審分流與回復治理（未承諾）

設計與驗收來源：[05.3 — Canonical 與 Wiki Quality Gate](../../05-knowledge-processing/pages/05.3-canonical-與-wiki-quality-gate.md)、[07.2 — Wiki Human Review 與發布決策](../../07-knowledge-evolution/pages/07.2-wiki-human-review-與發布決策.md)、[09.5 — 治理權限、稽核與保留](../../09-security-governance/pages/09.5-治理權限稽核與保留.md)。

**Story 2-4-01** · GOV-02

身為大量維護 Wiki 的 Reviewer，我希望依風險看到需要處理的變更及可追溯的核准與回復紀錄，以便減少不必要的打擾，又能追查重要修改。

- **驗證例：** 若入版，按 WP2 的品質結果和適用政策驗正確分流；審核與回復可追查，不能繞過硬性限制或來源授權。
- **邊界／待決：** 完整治理稽核（GOV-03）未排，不在此自動納入。

### v2 候選 WP6｜進階 Agent 協作與回饋（未承諾）

設計與驗收來源：[08.2 — 服務介面與呼叫者契約](../../08-agent-knowledge-services/pages/08.2-服務介面與呼叫者契約.md)、[v2｜Knowledge Feedback 與 WKID 小循環](../../02-product-definition/pages/v2-knowledge-feedback-與-wkid-小循環.md)。

**Story 2-6-01** · FB-01／ASSET-02／GOV-02

身為知識維護者，我希望把可定位至頁面、版本與證據的知識回饋交給有權 Agent 協作處理，以便讓已確認的內容問題能進編修流程。

- **驗證例：** 若入版，回饋可定位且能形成可評審變更；檢索或回答問題不自動改 Wiki，回饋不授予寫權或發布權。
- **邊界／待決：** 是否做統一入口、回饋觸發或更高自動化待決；不重複算 v1 的 Agent 編寫。

## 目標覆蓋與缺口

| Release 目標 | Story 對照 | 缺口／待決 |
| --- | --- | --- |
| 2-A 維護與發布深化（候選） | 2-0-01、2-2-01、2-3-01、2-4-01 | 差異、衝突、回復要說出相較 v1 的增量，未立項前無正式驗收。 |
| 2-B 進階 Agent 協作與回饋（候選） | 2-0-01、2-6-01 | 只有回饋驅動等進階模式；基礎 Agent 實際編寫不是 v2 增量。 |

## 交接順序（建議）

由 WP0 先確認相對 v1 的增量，再決定候選工作包。若立項，Quality（WP2）提供證據，Governance（WP4）作決策，資產（WP3）執行；進階 Agent／回饋（WP6）仍受原寫權與發布邊界。

