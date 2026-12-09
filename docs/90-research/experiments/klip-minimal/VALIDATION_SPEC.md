# Lessons 最小實作：預先宣告的驗證規格

日期：2026-12-09（Asia/Taipei）  
作者角色：獨立驗收／反例審查。  
狀態：本規格在閱讀新的最小實作前固定；它不是新的通用協議，也不更改既有 KLIP 0.1 的 Proposed 狀態。

## 1. 驗證問題與比較範圍

要回答的是：在明確收斂的支援範圍內，能否減少需要維護的實作與整合責任，同時維持必要的不變式？

比較對象：

- A：既有完整 reference，以原始測試及固定程式快照作保留基線，不覆寫。
- B：新的單一中央 Lessons 模組，使用實際本地 SQLite，提供一個 producer、一個 task profile、一個消費模式及一個 runtime 的完整路徑。

兩者共同使用相同的來源觀察、目標、條件、撤回與回報情境。比較的是外部可觀測行為，不能只把同一判斷函式複製到 assertion 裡。

新實作可重用既有驗證或確定性 policy helpers，但必須揭露重用範圍。只在原有 ProducerInbox／Composer／BindingStore 外加一層 façade，僅能證明呼叫介面較簡單，不能宣稱核心維護責任已減少。

公平基線：既有 `DemoService` 已經集中 trusted callbacks，並提供高階 HTTP／service 介面。比較 caller 負擔時，應以它的高階介面對比新模組，不能用舊低階 `compose`／`consume` 的長參數列對比新 façade，以製造不存在的改善。新 SQLite 持久性是新增能力，單看程式行數或本地 timing 不能作同功能維護成本比較。

每個 gate 必須報告執行層：原 core conformance、整合 service、或 SQLite。既有 DemoService 固定單一 TARGET；若 A 的雙 target 能力僅在 core／bindings fixtures 驗證，必須明標，不能聲稱已在 HTTP 層驗證，也不能修改舊 engine 或 monkeypatch 全域 TARGET 來掩蓋差異。若 B 亦只有單 target，外 target 被拒只支持隔離，不能算完整獨立採用功能通過。

## 2. 最小支援範圍

支援：同一 Workspace、兩個可獨立採用的 App／Project targets；一種 structured-query applicability profile；trace reflection；executor guidance；有權 reviewer 的受控採用；目前採用版本；固定 evidence snapshots；來源／評估撤回；runtime input receipt；工具授權；零 lesson outcome。

兩個 targets 是隔離及不自動採用的驗收情境，不代表本輪要建立第二套真實企業整合。

明確不支援：Harness²／WikiSkill 原生 connectors、artifact 安裝或部署、required artifact-provenance extension、多種 optimizer modes、任意 context profile、跨 Workspace 交換、semantic merge、learned ranking、因果 reward、自動汰除最適化。

不支援的輸入必須明確拒收或拒供應；不得 silently drop required extension、轉譯成無條件文字，或暗中走完整引擎以聲稱最小模組原生支援。

## 3. 建議測試 driver 介面

這是讓同一組情境操作 A／B 的測試轉接層，不要求產品 API 具備相同名稱或路由數量：

- `capture(native_source, trusted_source_context)` → immutable snapshot reference。
- `submit(candidate, producer_principal, idempotency_key)` → stable candidate receipt。
- `adopt(target, revision, reviewer_principal, expected_generation)` → current adoption identity。
- `invalidate_assessment`／`revoke_source`／`change_grant` → trusted authority mutation。
- `before_model(runtime_state, principal)` → actual local context commit／receipt，或明確 empty／denied。
- `advance_step`、`tool_action` → observable runtime boundary。
- `record_outcome(receipt, observation_reference, principal, idempotency_key)` → append-only observation receipt。

身份、授權、評估與來源權威由 fixture 的可信端建立，不讓 candidate request 自報批准狀態。測試可以使用標示為 fake 的 principal/PDP，但不能把此結果宣稱成企業身份整合。

若 B 不提供 client 可攜 packet，測試不能要求它支援同一 wire format；應檢查等價的不變式：client 不能置換待注入的可信文字、越過當前 eligibility，或重用先前 step 的授權決定。移除 packet 功能列為範圍減少，不算 packet 功能的 PASS。

## 4. 預先宣告的 16 個 gates

| Gate | 情境與必須觀察到的結果 | 比較方式 |
| --- | --- | --- |
| G01 Immutable revision | 相同 revision ID／相同內容可辨識重送；修改 recommendation、條件或來源後仍用原 ID 必須衝突。`true` 與 `1` 的替換也不能通過。失敗後舊內容保持不變。 | A／B 共享 |
| G02 Immutable evidence | 同 snapshot URI 不能重新指向另一版本或內容；來源更新需要新 snapshot。舊 revision 的 evidence 解讀保持固定。 | A／B 共享；如 A 只驗 version pin，內容真實性標明未涵蓋 |
| G03 Candidate 與 target 隔離 | Candidate 未採用不供應；A 採用不使 B 自動採用。B 合法空結果不能影響 A。 | A／B 共享 |
| G04 決策權限 | Producer、一般 runtime principal、僅有來源讀權者不得批准／停用他人的 adoption；target B reviewer 不可改 A。 | A／B 共享 |
| G05 目前評估有效性 | supporting assessment 被可信 authority 撤回後，下一次供應不得沿用；另一 target 的無關反證不應任意全球撤回。 | A／B 共享；局部 scope 明確 |
| G06 目前採用與 CAS | 同 lineage 的 revision 2 取得合法支持後以 generation 切換；舊決定不能供應 revision 1。過期 CAS 不新增半套 assessment/adoption 或推進 generation。不同 lessons 可以並存。 | A／B 共享；B 另實作 SQLite 競爭檢查 |
| G07 來源及使用權撤回 | Source／evidence 的派生使用權撤回後，即使有舊候選或舊 prepared context，下一個消費邊界應阻擋。沒有原文讀權不自動代表沒有派生使用權，兩者由固定 policy fixture 明確決定。 | A／B 共享 |
| G08 固定 applicability | Dynamic＋stale 符合；pinned 排除；required attribute/capability 缺失為 unknown，不能自動注入。Unsupported profile 不猜測映射。 | A／B 共享 |
| G09 不支援能力 fail fast | B 對 H²／WikiSkill required artifact-provenance、optimizer mode、未知 required extension 明確拒收／拒供應；不得丟棄 provenance 後接受。A 原有 extension 功能的通過另保留，不能算 B 等價支援。 | 預期結果不同，明確報為 UNSUPPORTED／SUPPORTED |
| G10 實際輸入與清除 | 只有 exact bytes 真正提交到本地 runtime slot 後才有 exposed receipt。空結果、權威錯誤及 consume 失敗會清除先前 slot；不得 rollback 回舊文字。 | A／B 共享；no model call |
| G11 Run／step 與內容綁定 | Source run 與 consumer run 不同；新 step 不能沿用舊 step 的準備結果。Client 改動輸入文字、target、revision 或偽造另一 runtime 的 receipt 不得注入／歸屬。 | A／B 共享；可攜 packet 只測 A 有該功能的附加情境 |
| G12 Outcome 關聯及真實觀察 | Failure 不能由 client 改報 success；baseline、較早 injection、別的 run／step 的觀察不能掛到目前 lesson receipt。結果以服務端保存的觀察核對。 | A／B 共享 |
| G13 重送與歷史觀察 | 相同 submission／observation key、相同內容回原結果且不重複計數；同 key 不同內容衝突。來源撤回後合法歷史 observation 可保存，但不能重新啟用 lesson。 | A／B 共享；權限仍依 operation 語義檢查 |
| G14 工具權與 baseline | 取得 lesson 不增加工具執行權；撤回工具 grant 後即使 guidance 可讀也不能執行。零 lesson／空結果的合法工具觀察與 outcome 可保存，無虛構 UsageEvent。 | A／B 共享 |
| G15 SQLite 持久與交易 | B 的 revision、evidence pins、目前 adoption、評估有效性、idempotency receipt 及必要 observations 於新 Python process 可讀。下述 F1/F2/F3 故障不產生部分提交／重複；兩個 connection 的同 generation 更新只有一個成功。 | B 的額外 gate；A memory reference 明標未支援持久性 |
| G16 真正的維護演練 | 先固定 B baseline，再實際加入第二 runtime state mapping 及第二 source payload mapping，跑相同核心語義情境，保存前後 file diff、改動分類及耗時觀測。不能只新增 fixtures 或文件。 | B 實測；不外推長期維護成本 |

G01–G14 是情境 gate，不要求固定剛好 14 個 test functions。每個 gate 可含數個反例。各結果用 PASS／FAIL／UNSUPPORTED／NOT EXECUTED 表示，不能把 unsupported 或未執行計入成功率。

## 5. 少量但必要的故障注入

| 編號 | 注入位置 | 必須檢查 |
| --- | --- | --- |
| F1 | 同一 mutation 已寫入其中一筆資料、commit 前發生例外 | 該 mutation 的 revision／receipt／pointer 等寫入全部 rollback；更早獨立 commit 的來源快照可保留；同 key retry 可正常完成。 |
| F2 | DB commit 已成功、API 回覆前發生例外 | 新 process／新 connection 以相同 operation key 重送，取得同一結果；無重複候選、adoption、支持計數或工具副作用。 |
| F3 | Runtime 已清除舊 slot、authority lookup／準備新 context 時失敗 | 舊 slot 仍為空；不能把整個步驟 rollback 回先前已失效內容。這是 runtime boundary 驗證，不宣稱與遠端模型 atomic。 |

CAS 至少用兩個 SQLite connections 對同一 expected generation 進行有控制的交錯操作。若只是同 connection 連續呼叫，需標明尚未涵蓋連線競爭。

「Restart」需由新的 Python process 開啟既有 DB 並核對資料；若僅 close/reopen connection，報告只能稱 reopen。SQLite local transaction 通過不能推論 PG／Mongo、網路分割、多 region、distributed exactly-once 或 production SLO。

## 6. 維護演練的實際變更

先保存最小模組 baseline 的檔案 SHA-256、runtime/source mapping、公開介面與依賴。再加入下列映射，保持同一 task profile、same evidence semantics 與中央 policy：

### 第二 runtime

輸入形狀與第一個 runtime 不同，例如原本扁平欄位改成 `execution.scope`、`execution.step`、`environment.contract`、`capabilities`。Adapter 真正把此 state 帶入相同 before-model 路徑，保存獨立 runtime identity，實際驗證 step 改變、unknown、撤回與 slot 清除。

新增映射不應另寫 approval、source ACL、assessment validity、revision selection 或 outcome truth 判斷。如果確實需要核心改動，保存 diff 並解釋原因；不為了通過「零核心改動」而用硬編碼繞過契約。

### 第二 source

輸入形狀不同，例如事件清單改成 `execution.entries`，以另一組欄位名稱表示操作、輸入與結果。Adapter 真正產生獨立原始快照、source identity 與 normalized observations，再走同一 candidate 產生／admission 路徑。相同事件的來源修訂不得被重算為獨立支持。

這是本地 synthetic source adapter exercise；不能稱作已完成 LangSmith／Agent Lake／Harness²／WikiSkill connector。

### 必須報告的維護資料

- 新增與修改檔案數，分 implementation、adapter wiring、tests、docs。
- 新增／刪除行數與實際 diff；保留 baseline 與修改後 hashes。
- 公開 API／schema／中央 policy 是否改動；若改動，列出原因。
- 新增直接 dependency、deployment unit、data store、policy 分支數。
- 實際測試與耗時；不要把等待工具／研究時間包裝成工程團隊估算。
- 新程式自己擁有的 source 與重用舊 reference 的 source 分開列；不得省略 transitively imported 原有引擎。

若只是 SDK façade 包住完整引擎，結論應寫「整合介面收斂」，不寫「平台核心維護成本已下降」。若確實移除未支援功能的執行路徑，仍只能推論這個受限範圍的變更面較小；一個本地演練無法估算每月維運工時。

## 7. 交付報告的最小結構

1. 固定範圍、明確未支援項目及來源／程式 versions。
2. 每一 gate 的 A/B 結果、實際 command、必要 observation references。
3. 所有失敗、修正與重新執行，不能只留最後一次成功。
4. SQLite restart／故障／CAS 的實際範圍。
5. 第二 runtime/source 的真正 diff 與核心變動。
6. 簡化是 façade、scope reduction、共用 helper，或混合；逐項說明。
7. 未驗證的模型效益、真實框架／企業 PDP、原生來源 connector、部署故障與長期維護成本。

通過這份規格，才支持「可以用受限實作承接第一個 pilot」；不自動支持完整平台功能等價、任意跨域泛化或 production ready。

## 8. 預宣告修訂紀錄

- 初始16 gates規格於讀取最小實作前固定；SHA-256：`a5980567c541cc636c5b0d104caf5704e14c786990db30ccc5977c575adeb30d`。
- 同樣在讀取最小實作前，新增公平基線及測試層澄清：原DemoService已提供中央高階介面；雙target的core測試不得冒稱HTTP整合。修訂版SHA-256：`702a93d18dd102b57f64ea0be7c7e1b76f605670c767d6c55c8c74f01e6e3d1b`。
- 此交付副本採第二版全文，另附本修訂紀錄；因此副本檔案本身的hash與上述凍結原稿不同。任何後續因實作揭露而變更的gate，應另列理由與時間，不覆寫此預宣告規格。
