# WeKnora、Nashsu、OpenWiki 與 GitBook 對照｜Wiki 維護、檢索與編修

> Source: https://app.notion.com/p/4252cf37e09d8140bccdf24a5fd623c6  
> Notion ID: `4252cf37e09d8140bccdf24a5fd623c6` — Notion is authoritative.


## 目的與範圍

對照 WeKnora 的 KB／Agent／Channel/API，以及可編輯 Wiki 的版本與審核模式。查閱官方文件及公開程式碼，未部署驗證；未找到的機制不等於不存在。

## WeKnora 如何組合知識與介面

- **知識與執行分開。** 在 WeKnora 的模型中，Workspace 即 Tenant。其 KB 持有 Wiki 設定及索引能力。操作者在 Agent 設定選取知識庫範圍，儲存後可用一次提問核對來源。KP 借用「先設定範圍、再從取用結果查證」的操作順序，KP 的 App 從 Workspace KB 選用已納管的來源。WeKnora 的 Hybrid RAG/Wiki 預設同時提供 Wiki 搜尋／讀頁及文件搜尋／回讀工具。來源：[空間與權限](https://github.com/Tencent/WeKnora/blob/main/website-docs/03-features/01-tenant-auth.md)、[Agent 設計](https://github.com/Tencent/WeKnora/blob/main/website-docs/03-features/07-agent.md)。
- **對話與 API 是不同入口。** Embed Channel 綁定 Agent，官方實作可為同一 Agent 建立多個 Channel；直接搜尋 API 的 KB 範圍與會話式 API 的 Agent 呼叫區分，受限憑證按操作與 KB 範圍授權。這不是 Wiki : Agent : API : Chat 的 1:1:1:1 綁定。來源：[Embed Channel](https://github.com/Tencent/WeKnora/blob/main/website-docs/03-features/13-embed-channel.md)、[API 總覽](https://github.com/Tencent/WeKnora/blob/main/website-docs/04-api/01-api-overview.md)、[官方 API 客戶端整合](https://github.com/Tencent/WeKnora/blob/main/packages/dsh-weknora/README.md)。
- **回饋與觀測不要混用。** 渠道可發出會話事件、Wiki Agent 可標記過時或矛盾等頁面問題；在本次所查的文件與 API 中，未驗證有跨入口、完整串接「回答回饋 → 知識候選 → 核准發布」的流程。會話事件也不等於使用者回饋。來源：[Embed 事件](https://github.com/Tencent/WeKnora/blob/main/website-docs/03-features/13-embed-channel.md)、[Wiki 問題與修正](https://github.com/Tencent/WeKnora/blob/main/website-docs/03-features/14-wiki.md)。
- **兩種 Hybrid。** WeKnora 的 RAG 檢索可混合關鍵字與向量；Hybrid RAG/Wiki 則在 Agent 層搭配文件檢索和 Wiki 讀頁。Wiki links 的遍歷和具備獨立實體／關係模型的 KG 不同；樹狀目錄、索引和頁間連結即可支援一部分所謂 Light KG 的體驗。來源：[Agent 工具與模式](https://github.com/Tencent/WeKnora/blob/main/website-docs/03-features/07-agent.md)、[Wiki 圖譜](https://github.com/Tencent/WeKnora/blob/main/website-docs/03-features/14-wiki.md)。

## 可編輯流程的參考

| 系統 | 已查機制 | 對 KP 的建議 |
| --- | --- | --- |
| WeKnora | 人員與 Agent 維護、版本差異、回復、問題清單 | 借編修體驗與版本沿革；不預設直接覆寫正式版。 |
| GitBook | Change Request 與正式內容分開，有 diff、預覽、審核、合併及衝突處理 | 用於候選與正式發布的交界；是否需審可依規則。 |
| Nashsu LLM Wiki | 異步人工佇列，模型標記問題供有界處置，不堵塞全部匯入 | 借非同步處理；尚待審核的特定候選不能進入 Serving。 |

來源：[WeKnora Wiki](https://github.com/Tencent/WeKnora/blob/main/website-docs/03-features/14-wiki.md) · [GitBook Change Request](https://gitbook.com/docs/guides/editing-and-publishing-documentation/how-to-collaborate-on-change-requests) · [GitBook 合併規則](https://gitbook.com/docs/collaboration/merge-rules) · [Nashsu Review](https://github.com/nashsu/llm_wiki#12-review-system-async-human-in-the-loop)。

## KP 的設計含意（Proposed）

保留 Workspace → Application → Wiki 的產品想像；Wiki 可提供預設 Agent、API 與 Chat，但把三個入口映射到同一個可服務的發布版，不讓每個入口擁有不同的內容副本或回饋管線。一筆回饋記錄來源介面、App、回覆或查詢識別及已知的知識版本；混合檢索可對多個證據標註而不硬指定單一 Wiki。回饋先分類為內容／檢索／回答問題；只有可定位的內容問題才建立 Wiki 變更候選。回饋本身不是可發布知識，也不是授權證明。

關聯：[WeKnora 設計對照｜租戶權限、Wiki 版本與知識發布](weknora-設計對照-租戶權限-wiki-版本與知識發布.md)、[02 — Product Definition & Capability Architecture](../../02-product-definition/README.md)、[08 — Agent & Knowledge Services](../../08-agent-knowledge-services/README.md)、[ADR（草案）｜依風險分流的知識發布 Gating Policy](../../91-architecture-decisions/pages/adr-依風險分流的知識發布-gating-policy.md)。

## Wiki 維護與使用情境的三方對照

WeKnora 是 KP 的產品與介面主參照。另以 nashsu/llm\_wiki 對照文件型 Wiki 的持續維護，以 langchain-ai/openwiki 對照程式庫 Wiki 的證據追蹤與增量評估。研究依據為官方文件、程式碼與發行紀錄；以下產品能力各自有對應的使用情境。

| 使用場景 | WeKnora | nashsu/llm\_wiki | langchain-ai/openwiki |
| --- | --- | --- | --- |
| 將來源變更反映到頁面 | 文件可非同步生成 Wiki；自動生成與人工／Agent 維護可分開。 | 原始文件、Wiki、規則分開。攝入會建立或更新摘要、概念頁和索引；未變更來源可略過。 | 程式庫 Wiki 可依程式變更及過期證據選擇需更新頁，逐頁提交並完成檢查。 |
| 從回答或頁面查證 | Wiki 或回答可連回來源分塊；能否在原文高亮依解析定位而定。 | 回答可展開使用的 Wiki 頁，頁面另記形成內容的來源檔清單。 | Repository wiki 把可核對的主張連到特定檔案、位置及其證據版本。這套證據語意有其程式庫範圍。 |
| 人員與 Agent 的介面 | 知識庫 Wiki Reader、編寫與歷程；授權 Agent 可實際寫入及局部替換。 | 桌面介面提供 Sources、Activity、Wiki 預覽和非同步 Review。需人判斷的項目可稍後處理；攝入可繼續。 | Agent 可唯讀搜尋、讀取章節，生成走頁面工作流程；本機瀏覽器提供連結圖與並排 Markdown 閱讀器，亦可靜態匯出。 |
| 何時成為可供信任的正式內容 | 已查的 KB 寫入、回復及工具操作仍須與 KP 的權威來源讀權及內容發布流程分別評估。 | 人工待辦適合處理模糊、衝突或缺頁；這個待辦不能充當候選版的正式發布核准。 | LEDGER 是跨來源版本的離線評測，可檢查舊說法是否過期及新說法是否有依據；評測結果本身不授予企業發布權。 |

**WeKnora。** [Wiki、介面與 Agent 工具](https://github.com/Tencent/WeKnora/blob/main/website-docs/03-features/14-wiki.md) · [區分來源與衍生 Wiki 的程式變更](https://github.com/Tencent/WeKnora/commit/20597163de353de530601fd553b0840d29e13fb9)。

**Nashsu。** [桌面產品、攝入與 Review 操作](https://github.com/nashsu/llm_wiki) · [攝入程式](https://github.com/nashsu/llm_wiki/blob/main/src/lib/ingest.ts) · [v0.6.13 發行變更](https://github.com/nashsu/llm_wiki/commit/e08cfce65aad8b76b13546a081c1a8d4422b70c3)。

**OpenWiki。** [官方 CLI、MCP 與瀏覽器閱讀介面](https://github.com/langchain-ai/openwiki/blob/main/README.md) · [Repository Claims 與適用範圍](https://github.com/langchain-ai/openwiki/blob/main/openwiki/concepts/grounded-claims.md) · [離線評估元件](https://github.com/langchain-ai/openwiki/blob/main/openwiki/architecture/source-map.md) · [v0.9.0 發行變更](https://github.com/langchain-ai/openwiki/commit/b7027e3299c666e426cf218b3412a05767f702b6)。

**KP 的取捨。** 唯讀 MVP 先讓人及既有 Agent 對同一個已發布 Wiki 查到可核對的證據；以一次手動更新檢查頁面與引用是否跟著正確版本。逐主張 Ledger、圖譜畫面、多編輯模式、自動同步均不構成 MVP 交付條件。可編寫 Wiki 的階段則觀察一次由人或 Agent 送出的實際修訂、來源沿革、與重建相遇時的處置，以及治理後的讀回。資料層、品質、資產與畫面分別見 [03.3 — 來源 Lineage、版本與 Reference](../../03-knowledge-architecture/pages/03.3-來源-lineage-版本與-reference.md)、[05.3 — Canonical 與 Wiki Quality Gate](../../05-knowledge-processing/pages/05.3-canonical-與-wiki-quality-gate.md)、[06.3 — Wiki 編修與人員／Agent 協作](../../06-knowledge-management/pages/06.3-wiki-編修與人員-agent-協作.md)、[11.2 — Wiki Reader、搜尋、Reference 與 Chat](../../11-ui-ux-applications/pages/11.2-wiki-reader-搜尋-reference-與-chat.md)、[11.3 — Wiki 設定、編修與審核介面](../../11-ui-ux-applications/pages/11.3-wiki-設定編修與審核介面.md)。

