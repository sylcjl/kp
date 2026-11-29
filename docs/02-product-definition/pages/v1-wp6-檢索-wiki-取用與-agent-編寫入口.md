# WP6｜檢索、Wiki 取用與 Agent 編寫入口

> Source: https://app.notion.com/p/4252cf37e09d818eac0ef28ecdafc9ee  
> Notion ID: `4252cf37e09d818eac0ef28ecdafc9ee` — Notion is authoritative.


**建議分工，User Stories 為草案。** 版本範圍與驗收見 [v1｜文字＋向量 Hybrid RAG 與可編修 LLM Wiki](v1-文字向量-hybrid-rag-與可編修-llm-wiki.md)。對照編號：1-A、1-B、1-D、1-F、1-H、1-I、1-L、1-M。

## User Stories 與工作交付

設計與驗收來源：[08.1 — Knowledge Serving、Retrieval 與 Reference](../../08-agent-knowledge-services/pages/08.1-knowledge-serving-retrieval-與-reference.md)、[08.2 — 服務介面與呼叫者契約](../../08-agent-knowledge-services/pages/08.2-服務介面與呼叫者契約.md)、[11.2 — Wiki Reader、搜尋、Reference 與 Chat](../../11-ui-ux-applications/pages/11.2-wiki-reader-搜尋-reference-與-chat.md)、[11.3 — Wiki 設定、編修與審核介面](../../11-ui-ux-applications/pages/11.3-wiki-設定編修與審核介面.md)。

**Story 1-6-01** · HYB-01／RAG-01／REF-01

身為需要找企業文件的使用者，我希望用同一查詢取得結合文字與向量訊號的文件結果及來源，以便能同時找精確字詞和語意相近的內容。

- **驗證例：** 以實際選用的文件入口對照 WP1 命中、來源版本與段落；來源換版或定位失效時，保留可解釋的結果，不能改指到無關的新段落。正常融合及 fallback 的實際行為分別交 WP2／WP0；Chat 與 Knowledge API 的查詢與引用驗收見 1-L。
- **邊界／待決：** Chat 畫面細節、Knowledge API 欄位、排序與 fallback 待定。

**Story 1-6-02** · WIKI-01／READ-01／REF-01／SRV-01／SEC-01

身為Wiki 讀者，我希望使用承接自 v0.5 的 Wiki 基本搜尋，並沿索引和頁間連結讀已發布 Wiki，並核對來源，以便不用進文件檢索也能使用整理好的知識。

- **驗證例：** 以同一發布版核對 Reader 與代查 Agent 的可見內容，將使用者、完整來源依賴與文件的原 KM 讀權對上。按 1-H／1-I 取證到每個已開放入口，含 Reference、深層連結、實際使用的搜尋／快取、舊版及 Agent 同會話續問。撤權後重測受影響者以及仍有權的對照者，證據交 WP0。
- **邊界／待決：** Wiki 不等同獨立 KG。

**Story 1-6-03** · ASSET-02／SEC-01

身為App 整合開發者，我希望讓獲授權 Agent 呼叫受控編寫入口並取得變更識別，以便能串接實際改動又不把一般讀取工具升級成寫入。

- **驗證例：** 編寫請求交 WP3；成功時回傳可讀回實際修訂的識別，失敗回傳明確結果。由有權檢視者對照執行身分、正文及狀態，再由一般 Reader／Agent 驗對應發布版。向無權呼叫者回應時避免顯露受限的正文、差異與審核狀態。
- **邊界／待決：** 工具、觸發、憑證及介面待定；不等同公開通用寫入 API。

**Story 1-6-04** · SRV-02／REF-01／SEC-01／OPS-02

身為知識使用者，我能從 Chat 輸入問題並核對回答引用。身為應用開發者，我也能直接呼叫 Knowledge API，取得同一查詢服務在當前身分與 App Scope 下可提供的結果及來源。

- **1-L 驗證例。** 同一代表性問題分別經 Chat 與 API 各執行一次，以同一有效授權核對答覆或結果、引用及實際來源版本。撤去來源讀權後重試兩個入口，確認受限的內容、摘錄與引用均不可取得。
- **交接。** 交 WP0 一筆可重查的 Chat 操作及一組 API 請求／回應，連同 WP5 的授權與撤權對照。這項交付以單次問答及可程式化查詢為範圍。

## 交接

取 WP1 索引、WP5 授權及 WP3 正式版本；Agent 寫入交 WP3，取證回 WP0。依 1-M 提供查詢服務健康、請求量、錯誤與延遲，以及能定位到該次請求的 Trace 或關聯識別，供 WP0 核對上線觀測與告警。

