# v1 團隊說明｜工作包、User Stories 與目標覆蓋

> Source: https://app.notion.com/p/4252cf37e09d81558071fc80224960d1  
> Notion ID: `4252cf37e09d81558071fc80224960d1` — Notion is authoritative.


**歷史彙整稿。** 每個工作包已拆成 Release 的直屬子頁；閱讀與維護請進 [v1｜文字＋向量 Hybrid RAG 與可編修 LLM Wiki](../../02-product-definition/pages/v1-文字向量-hybrid-rag-與可編修-llm-wiki.md) 的「工作包一覽」。下文只供追溯。

## 目的與維護邊界

**工作包／Stories 草案。** 七組是建議分工，不是團隊指派。v1 有權人員和明確授權的 Agent 都需能寫入實際 KP Wiki 變更；Agent 讀取、編寫與發布分權。

能力定義：[02.1 — Overall Feature Map｜產品能力地圖](../../02-product-definition/pages/02.1-overall-feature-map-產品能力地圖.md)；跨版對照：[02.2 — Release Roadmap｜版本與交付範圍](../../02-product-definition/pages/02.2-release-roadmap-版本與交付範圍.md)；正式版本範圍與驗收只看 [v1｜文字＋向量 Hybrid RAG 與可編修 LLM Wiki](../../02-product-definition/pages/v1-文字向量-hybrid-rag-與可編修-llm-wiki.md)。本頁維護工作包與驗證例，不另立版本承諾。

## 各工作包的 User Stories

### v1 WP0｜整合驗收（建議）

設計與驗收來源：[12.2 — 契約測試、整合驗證與證據](../../12-engineering-implementation/pages/12.2-契約測試整合驗證與證據.md)、[v1｜文字＋向量 Hybrid RAG 與可編修 LLM Wiki](../../02-product-definition/pages/v1-文字向量-hybrid-rag-與可編修-llm-wiki.md)。

**Story 1-0-01** · RAG-01／HYB-01／WIKI-01／ASSET-02／REF-01／SEC-01

身為產品驗收人，我希望分別驗 Hybrid RAG、Wiki 閱讀，以及人員與 Agent 的編寫鏈路，以便證明同版交付三項結果而不混同驗收。

- **驗證例：** 同一真實 KM 設代表性查詢、Wiki 與編寫任務；Agent 必須在 KP 寫入變更，不能只回傳文字。驗無權寫入與未審不能供應；不要求跨 RAG／Wiki 聯合查詢。
- **邊界／待決：** 真實資料、門檻、介面與驗收人仍待定。

### v1 WP1｜文件索引與來源處理（建議）

設計與驗收來源：[05.2 — Data Pipeline、Projection 與重跑](../../05-knowledge-processing/pages/05.2-data-pipeline-projection-與重跑.md)、[03.3 — 來源 Lineage、版本與 Reference](../../03-knowledge-architecture/pages/03.3-來源-lineage-版本與-reference.md)、[08.1 — Knowledge Serving、Retrieval 與 Reference](../../08-agent-knowledge-services/pages/08.1-knowledge-serving-retrieval-與-reference.md)。

**Story 1-1-01** · PIPE-02／RAG-01／REF-01

身為檢索服務維護者，我希望從合格 Canonical 產出同一文件來源的文字與向量檢索表示，以便讓兩路結果可合併、可追蹤、可驗權。

- **驗證例：** 兩路結果可對到來源版本與授權參照；來源更新前後能辨識索引版本，不把舊索引當現行授權依據。
- **邊界／待決：** 搜尋引擎、Embedding、更新與回復策略未定。

### v1 WP2｜Wiki 編寫品質與檢索取證（建議）

設計與驗收來源：[05.3 — Canonical 與 Wiki Quality Gate](../../05-knowledge-processing/pages/05.3-canonical-與-wiki-quality-gate.md)、[08.1 — Knowledge Serving、Retrieval 與 Reference](../../08-agent-knowledge-services/pages/08.1-knowledge-serving-retrieval-與-reference.md)、[12.2 — 契約測試、整合驗證與證據](../../12-engineering-implementation/pages/12.2-契約測試整合驗證與證據.md)。

**Story 1-2-01** · QLT-02／ASSET-02／REF-01

身為Wiki 品質維護者，我希望取得人員或 Agent 寫入變更的品質與來源證據，以便避免修改後的內容失去可驗證性。

- **驗證例：** 品質結果可對應同一修改版本；證據不能確認時不得冒充通過；具體機制待定。
- **邊界／待決：** 不承諾某套評估引擎、全自動放行或數值門檻。

**Story 1-2-02** · HYB-01／REF-01

身為檢索品質評審者，我希望用代表性問題看到文字與向量訊號均參與同一查詢，以便能驗收混合能力，不只看到兩個獨立搜尋框。

- **驗證例：** 保留可核對的來源與兩路參與證據；可用固定語料分別對比兩路與混合結果。
- **邊界／待決：** 融合、權重、fallback 及品質／延遲門檻待定；此列不是新增 RAG Gate。

### v1 WP3｜Wiki 編寫與資產版本（建議）

設計與驗收來源：[06.3 — Wiki 編修與人員／Agent 協作](../../06-knowledge-management/pages/06.3-wiki-編修與人員-agent-協作.md)、[06.2 — Wiki 候選、發布與回復](../../06-knowledge-management/pages/06.2-wiki-候選發布與回復.md)、[11.3 — Wiki 設定、編修與審核介面](../../11-ui-ux-applications/pages/11.3-wiki-設定編修與審核介面.md)。

**Story 1-3-01** · ASSET-02／REF-01

身為有權 Wiki 編輯者，我希望在 KP 修改 Wiki 並保留來源與變更歷程，以便能修正內容而不影響原 KM 或直接覆蓋未核准的正式版。

- **驗證例：** 有權者能寫入內容變更，唯讀者不能寫；寫入可回查原頁、變更、來源與執行者，不回寫 KM。
- **邊界／待決：** 草稿介面與合併方式未定。

**Story 1-3-02** · ASSET-02／SEC-01／REF-01

身為獲委派的 Wiki Agent 使用者，我希望讓 Agent 把編寫結果真正寫入獲授權的 Wiki，以便不用手動把助手建議貼回頁面，又能保留治理。

- **驗證例：** Agent 呼叫後 KP 有可檢視的實際內容變更及發起人／執行身分；只回建議不通過。未獲目標 Wiki 寫權不能變更。
- **邊界／待決：** 建議先寫候選；觸發方式、是否可新增頁、寫入形態與獨立發布能力未定。

**Story 1-3-03** · ASSET-01／ASSET-02／GOV-02

身為Wiki 維護者，我希望在編寫碰到重新生成或基準版本改變時辨識衝突，以便不讓兩條流程靜默覆蓋彼此。

- **驗證例：** 用同頁人員／Agent 修改與重跑驗證不無聲覆寫；未核准的修訂不能變成正式版。
- **邊界／待決：** 建議的安全證據；衝突算法、UI 與回復能力待拍板。

### v1 WP4｜編寫後的審核與發布（建議）

設計與驗收來源：[07.2 — Wiki Human Review 與發布決策](../../07-knowledge-evolution/pages/07.2-wiki-human-review-與發布決策.md)、[09.5 — 治理權限、稽核與保留](../../09-security-governance/pages/09.5-治理權限稽核與保留.md)、[ADR（草案）｜依風險分流的知識發布 Gating Policy](../../91-architecture-decisions/pages/adr-依風險分流的知識發布-gating-policy.md)。

**Story 1-4-01** · GOV-02／QLT-02／ASSET-02

身為Wiki 審核者，我希望對人員與 Agent 產出的同一版本看到證據並作決策，以便確保編寫權不會繞過發布治理。

- **驗證例：** 需要人審卻未核准者不供應；核准只適用對應變更，修改後不得偷沿用舊核准；不預設 Agent 有發布權。
- **邊界／待決：** 最低審核方式、必審分類／例外與人員角色待定；完整後台非承諾。

### v1 WP5｜RAG ACL 與人員／Agent 編寫授權（建議）

設計與驗收來源：[09.1 — 身分驗證與授權執行](../../09-security-governance/pages/09.1-身分驗證與授權執行.md)、[09.4 — Agent 執行身分與撤權](../../09-security-governance/pages/09.4-agent-執行身分與撤權.md)、[09.5 — 治理權限、稽核與保留](../../09-security-governance/pages/09.5-治理權限稽核與保留.md)。

**Story 1-5-01** · SEC-01／HYB-01

身為來源安全負責人，我希望讓文字檢索、向量檢索及融合結果遵守來源權限，以便避免任一路在返回證據或組裝 Agent 上下文時擴權。

- **驗證例：** 權限不同的帳號與撤權用例涵蓋兩路及結果；不因結果融合、快取或切換入口放寬來源 ACL。
- **邊界／待決：** 有效 ACL 與授權時效沿用 v0.5 契約或驗證變更。

**Story 1-5-02** · SEC-01／ASSET-02／GOV-02

身為App 管理者，我希望對人員和 Agent 區分讀、編寫與發布的授權，以便只把必要權限委派到指定 Wiki。

- **驗證例：** 讀者、無委派 Agent、跨 Wiki Agent 無法寫；有寫權但未授予發布權不能發布。檢查發起人、執行身分與目標範圍。
- **邊界／待決：** 使用者代行／背景身分、可寫動作、委派及撤銷與公司 PDP 的細節未定。

### v1 WP6｜檢索、Wiki 取用與 Agent 編寫入口（建議）

設計與驗收來源：[08.1 — Knowledge Serving、Retrieval 與 Reference](../../08-agent-knowledge-services/pages/08.1-knowledge-serving-retrieval-與-reference.md)、[08.2 — 服務介面與呼叫者契約](../../08-agent-knowledge-services/pages/08.2-服務介面與呼叫者契約.md)、[11.2 — Wiki Reader、搜尋、Reference 與 Chat](../../11-ui-ux-applications/pages/11.2-wiki-reader-搜尋-reference-與-chat.md)、[11.3 — Wiki 設定、編修與審核介面](../../11-ui-ux-applications/pages/11.3-wiki-設定編修與審核介面.md)。

**Story 1-6-01** · HYB-01／RAG-01／REF-01

身為需要找企業文件的使用者，我希望用同一查詢取得結合文字與向量訊號的文件結果及來源，以便能同時找精確字詞和語意相近的內容。

- **驗證例：** 可單獨驗文件模式與兩種信號，不要求與 Wiki 聯合；來源可核對且結果受有效授權。
- **邊界／待決：** 最小 Chat／API 介面、排序與 fallback 待定。

**Story 1-6-02** · WIKI-01／READ-01／REF-01

身為Wiki 讀者，我希望沿索引和頁間連結讀已發布 Wiki，並核對來源，以便不用進文件檢索也能使用整理好的知識。

- **驗證例：** 讀、遍歷、引用可獨立驗證；無權目標不透過連結顯示受保護內容。
- **邊界／待決：** Wiki 不等同獨立 KG。

**Story 1-6-03** · ASSET-02／SEC-01

身為App 整合開發者，我希望讓獲授權 Agent 呼叫受控編寫入口並取得變更識別，以便能串接實際改動又不把一般讀取工具升級成寫入。

- **驗證例：** 編寫請求交 WP3，成功可定位實際變更；失敗不誤報成功；無發布權者不會因此切換正式版。
- **邊界／待決：** 工具、觸發、憑證及介面待定；不等同公開通用寫入 API。

## 目標覆蓋與缺口

| Release 目標 | Story 對照 | 缺口／待決 |
| --- | --- | --- |
| 1-A 文字＋向量參與同一文件查詢，結果可核對 | 1-0-01、1-1-01、1-2-02、1-5-01、1-6-01 | 尚無融合、品質、延遲門檻與實際入口定案。 |
| 1-B Wiki 可讀、連結可遍歷且引用可核對 | 1-0-01、1-6-02 | 承接同版、引用與 ACL，驗收與 Hybrid RAG 分開。 |
| 1-C 有權的人能編修、唯讀人員不能寫 | 1-3-01、1-4-01、1-5-02 | 最低作業與受治理提交狀態未定。 |
| 1-D 有權 Agent 能在 KP 實際寫入，未授權不可寫 | 1-0-01、1-3-02、1-5-02、1-6-03 | 待定新增頁或僅修改、觸發／代行模式、委派、工具及最小變更回應。 |
| 1-E 人員與 Agent 的變更不繞過品質／適用人審 | 1-2-01、1-3-03、1-4-01、1-5-02 | 缺最低衝突、核准、發布契約；建議加失去寫權／內容變更後重驗的負向案例。 |
| 1-F 實際入口與撤權不得擴張可見性；不回寫 KM | 1-0-01、1-3-01、1-5-01/02、1-6-01/03 | Agent 寫入只作用於 KP；檢查跨 Wiki 及未授予發布權的情況。 |

## 交接順序（建議）

檢索：WP1 產索引 → WP6 供 Hybrid → WP2／WP0 取證。編寫：人員或 WP6 Agent → WP3 寫入 → WP2／WP4 驗證與決策 → WP3 切版。WP5 橫跨兩條工作線。

