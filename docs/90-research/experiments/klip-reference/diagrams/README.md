# KLIP 0.1 diagrams

## Shared content, independent adoption

`klip_architecture.svg` / `klip_architecture.png`

經驗生產者輸出同一交換協議的候選。LessonRevision 內容不可變，Assessment 另存。Project A 與 B 各自透過 AdoptionBinding 決定是否採用、固定哪個版本，以及是否啟用。圖中 A 已批准並啟用，B 仍是 candidate / inactive，因此 B 當下不能取得該 lesson。之後只有在完成本地批准與啟用後，才能沿同一 Resolve 路徑取得內容。生產者沒有因提交候選而取得自行啟用的權限。

Resolve + Context Composer 根據 consumer 的觸發點、使用模式和 token 預算，組成短期 LessonContextPacket。封包完整保留條件與建議，攜帶精確版本及來源，不授予額外存取權。Adapter 在真正消費前重新驗證期限、版本、當前權限、依賴及適用性。

UsageEvent 是觀察紀錄，成功執行不自動構成單條 lesson 的因果貢獻；它會成為後續 Assessment 的輸入。

## Approval, serving state and effective access

`klip_lifecycle.svg` / `klip_lifecycle.png`

批准決策、供應狀態、每次實際存取的政策判斷是三件不同的事。approved 不會自動變成 active；active 也不是永久授權。ACL 撤銷由當前 Resolve Gate 優先阻擋，不等待非同步狀態或索引更新。

這是主要轉移示意，並非完整狀態轉移規格。retired 表示退役，不代表物理刪除。內容保留、衍生索引清除及依法或依政策刪除屬另外的 retention / purge 契約。

## Sources and rendering

- `.mmd`：可維護 Mermaid 語意原稿。
- `.dot`：Graphviz 排版原稿。
- `render_diagrams.py`：以 Graphviz `dot` 產生 SVG / PNG。
- 字型：Noto Sans CJK TC。PNG 已嵌入中文字形；SVG 若在缺少此字型的環境中開啟，會由閱讀器進行字型替代。
- 圖表均為本次 KLIP 提案設計，並非外部論文原圖、Salesforce 實作圖或實測結果。

## Producer roles and shared ingress

`klip_producers.svg` / `klip_producers.png` / `klip_producers.html`：Agent Lake 與 runtime traces 為經驗來源，trace reflector、Harness²、WikiSkill 保留各自演化流程，透過共同入口分流 lesson、artifact 與評估證據。虛線表示經評估／授權後的依據或回饋，不是自動批准或上游已完成 connector。
