# KP Lessons 精簡方案：實作與維護可行性驗證

日期：2026-12-09（Asia/Taipei）  
提案狀態：Proposed；本次未改動 KP release scope 或正式技術選型。

## 1. 判定

**精簡方向有可執行證據：一個中央 Lessons 模組可以保留必要的生命週期與消費邊界，不需要把每個邏輯責任部署成獨立服務。** 本次完成獨立 SQLite 實作、相同情境對照、故障／程序重啟檢查，以及新增 adapter 的實際變更演練。

但是，**尚不能判定完整企業方案或長期維護成本已驗證通過**。原生 producer 的 raw snapshot／source identity 尚未綁定，沒有執行真實 Agent SDK 或 LLM，也沒有測量團隊的維運工時。預先宣告的 G16 只完成 mapping 擴充部分，不能把它整項記成 PASS。

這次簡化主要來自三個具體決定：固定一種 task profile 與消費模式；把評估、採用、有效性與交付狀態收在同一模組與資料庫，採用相關寫入放在同一交易、runtime 清除另行 commit；暫不實作 portable packet、通用 artifact profile、optimizer、語意合併及自動汰除策略。舊版原本就有集中式 `DemoService`，所以本報告不把新增 façade 或少幾個 caller 參數當作改善證據。

### 可以採納的提案修訂

1. 先以同一個 KP backend 中的 Lessons 模組承接一個受控 integration spike；不用先拆 Registry、Composer、Validity、ServingSlot 等微服務。
2. 保留共同資料契約及其語義：LessonRevision、Assessment、AdoptionBinding、UsageEvent。實體表格可以合併，批准、來源、版本及觀測責任仍須分清楚。
3. Context Composer 第一版只做目前可用性檢查、固定 profile、整條 lesson 選擇、有限容量和實際輸入 receipt。完整 context platform 與一般化 optimizer 等待真實使用情境證明需求。
4. 真正接入企業任務前，必須完成一個原生 producer 的來源證據保存與一個真實 runtime hook。這些是目前缺口，不另列為已完成的 adapter。

## 2. 比較範圍與公平性

| 項目 | A：既有完整 reference | B：本次受限實作 |
| --- | --- | --- |
| 執行方式 | Python core、Composer、ProducerInbox、集中式 DemoService／ASGI | 單一 Python LessonsService，實際 SQLite |
| 生命週期存放 | 記憶體狀態及受控交易示範 | 四張表：records、runs、adoptions、receipts |
| 交換資料契約 | 四類核心 record，加 packet／producer／provenance schema | 重用核心與 submission 兩份 schema，只實作其明確子集 |
| Context profile | 可解釋的 predicate／required extension 機制 | 固定 structured-query profile |
| Producer | 三種 synthetic producer profile 的完整契約測試 | 一種 deterministic trace template；兩種 synthetic 輸入 shape |
| 消費 | executor guidance／optimizer evidence、portable packet | executor guidance、內部 durable delivery receipt |
| Target | 跨 target 在 core fixture；DemoService 固定單一 target | 同 Workspace 的兩個 target fixture、獨立採用及 reviewer scope |
| 持久性 | 未提供 | 實測 local SQLite，並非 PG／Mongo／分散式證明 |
| Runtime | 本地 RuntimeProbe／腳本工具 | 實際 SQLite context slot／腳本工具；單一 active service instance |

B 沒有 import 舊 `klip.py`、`composer.py`、`producer.py` 或 `vertical_slice.py`，全新 Python 程序的 import 檢查亦確認四者都未載入。因此它不是在完整引擎外再包一層。但兩份 schema 共 30,274 bytes 仍被重用，不能把契約維護成本算成零。[程式歸屬與 import 證據](structure_metrics.json)

A 的四個執行模組共有 1,340 行；B 的 service 為 618 行，另有 5 行 package export。這些是包含註解與空白的實際快照行數。A 包含 HTTP transport、B 新增 SQLite 並移除一些功能，兩者並非同功能比較，所以不能推論「維護成本下降某個百分比」。Adapter、測試與共用 schema 亦另行列出，沒有藏進行數比較。[詳細維護演練](change_exercise/RESULTS.md)

## 3. 實際執行結果

| 驗證 | 實際執行 | 結果與意義 |
| --- | --- | --- |
| 舊版回歸 | 95 項既有測試、4 份 schema、20 份 JSON examples | 95/95；保留原 baseline，沒有為了對照改寫舊引擎 |
| A/B 共同情境 | 19 個 service 情境，各在 A、B 執行一次 | 38/38；證明受測行為相容，不是 38 個獨立 agent 任務 |
| SQLite／獨立反例 | 19 個測試方法 | 19/19；包括程序重啟、交易、CAS、授權、容量與修正後的並行邊界 |
| Adapter 擴充 | 6 個測試方法；4 組正向 source × runtime，2 組 missing-observation 管線 | 6/6；不同 shape 可以進入同一固定語義管線，G16 的 native provenance 部分仍未完成 |
| 同實例並行反例 | 保存修正前 600 行原檔，執行受控 interleaving；再跑修正版 | 修正前重現空隙；修正後同實例的第二個 runtime call 不能插入 clear→work 之間 |
| 真實模型與 native framework | 0 次模型呼叫、0 次原生 Agent SDK 執行 | NOT EXECUTED；沒有成功率、token 成本或因果效益結論 |

原始輸出：[共同情境](shared_final_results.json)、[獨立 audit](results/audit_results.json)、[adapter 最新結果](change_exercise/expanded_results.json)、[修正前並行反例](minimal/runtime_concurrency_before.json)、[修正後並行結果](minimal/runtime_concurrency_after.json)。完整一鍵重跑結果另見 `final_run_summary.json` 及其相對目錄。

### 3.1 從 produce 到 consume，這次真正走過什麼

本地 dictionary tool 使用不存在的欄位而失敗，inspect 找到目前欄位，再查詢成功。固定 template 由這份觀察產生 candidate；其 source run 與後續 consumer run 不同。Ingress 驗 schema、registered capture、immutable identity 與 replay receipt，保存 candidate；未被該 target 採用前，runtime 只能得到空 context。

獨立 reviewer 採用時，服務執行三個固定 profile 案例：stale＋dynamic 符合、current 排除、pinned 排除。真實執行的輸入、預期、結果保存在 immutable assessment evidence；它是 contract check，不是 lesson 的任務效果評估。Assessment、binding 及 current adoption pointer 在同一 SQLite transaction 提交。

Runtime boundary 先獨立 commit 清空舊 slot，再檢查目前來源／證據／評估有效性、派生使用權、dependency、target、run、step 與 context。選中的完整 lesson 寫入本地 slot 後，才保存 exposure receipt。工具執行另外檢查 tool grant；outcome 依服務端實際觀察，綁定精確 injection／delivery／run／step。沒有 lesson 時仍保存 baseline observation，但不產生虛構的 UsageEvent。

測試中的成功查詢欄位由腳本指定，並非模型讀懂 lesson 後自行採取行動。因此整段走通的證據支持資料流與邊界正確性，不能當作 agent 已學會或任務成功率已提升。

### 3.2 失效與失敗的實際觀察

- Source、evidence 或 supporting assessment 撤回後，舊 delivery 也不能繼續注入；不等待索引或 cache 更新。
- 同 lineage 新版本經 generation 切換後，舊 delivery 失效；過期 CAS 沒有留下半套 assessment。不同 lineage 可同時存在，更新其中一條不會覆蓋另一條。
- 空結果、retrieval 例外、injection receipt 的 DB 寫入失敗，都不會把已清除的舊 slot 復原。
- Client 不能把 failure 改成 success，不能把 baseline／前一個 injection／其他 run 的 observation 掛到當前 lesson receipt。
- 同 submission／outcome identity 重送不重複計數；更改同 identity 的內容會衝突。合法歷史 outcome 可以在來源撤回後保存，但不重新啟用 lesson。
- 來源／評估等資料在新的 Python process 可讀；commit 前故障 rollback；commit 後回覆遺失由新程序重送取得已提交結果。
- 兩條真正獨立 SQLite connections 以 barrier 同時嘗試相同 adoption generation，只有一方成功。這是 adoption CAS，不等於所有 runtime 工作都具有分散式 single-flight。

## 4. 驗證過程發現、修正及保留的問題

| 發現 | 實際處理 | 保留的限制 |
| --- | --- | --- |
| 初版 Assessment 寫了「3 checks」卻沒執行 | 改為真的執行三個正反案例，保存可引用的評估證據；失敗不採用 | 仍只是固定 template 的 contract test |
| Reviewer 權限只有全域角色 | 加入 reviewer_a／reviewer_b，跨 target 採用／撤回拒絕；全域來源撤回另受限制 | 身分與 PDP 是本地 fixture |
| 原本硬編碼一條 lesson lineage | 支援同 profile 多 lineage；head 精確綁 target＋lesson | 沒有新增任意 task profile 或通用抽取演算法 |
| 多 lesson 後沒有供應上限 | 最多四條完整 lesson、8,192 UTF-8 bytes；cached delivery 也重查 | 字節上限不是模型 token 預算；ID 排序不是 relevance ranking |
| 同實例並行可穿過 clear→work 空隙 | 用既有 RLock 包住完整 runtime call，涵蓋 refresh／consume／tool／advance／set_context | 每個 DB 僅一個 active runtime-owning service instance/process；整個 instance 的 runtime calls 會串行，未量測吞吐量 |
| 第一輪 shared runner 假設兩版回傳格式完全相同 | 區分 replay annotation、nested tool result、generation 欄位及 empty／exception；比較外部行為與實際 slot | 初始失敗完整保存，未改掉 assertion 的安全目標 |
| 第二 source mapping 沒有原生來源證明 | 如實列為未實作；不把 fixture 名稱或報告標籤當作來源綁定 | G16 不能整項判定通過 |

共同情境第一輪有 9 個 failure 與 2 個 error，均為上述 runner 的介面假設；調整觀測轉接後 38/38 通過。實作中的評估、scope、lineage、budget 及並行問題由程式／反例審查另外找出，兩者沒有混淆成同一種失敗。[初始 shared 結果](shared_initial_results.json)、[正規化後結果](shared_normalized_results.json)、[完整實作修正紀錄](minimal/CHANGELOG.md)

並行修復有完整的修正前 source 與實際 diff：[並行問題紀錄](minimal/RUNTIME_CONCURRENCY_FINDING.md)、[18 行修正差異](minimal/runtime_serialization_fix.diff)。更早的初版只保存 hash 與執行輸出，沒有完整 source snapshot，故沒有事後偽造可重跑的歷史版本。

## 5. 維護演練的結論

在第一次接受的核心快照 `8ddad1e…` 上，先執行 source A／runtime A，再真正新增 source B／runtime B。

| 真正新增的程式 | 改動 | 作用 |
| --- | --- | --- |
| source_b.py | 38 行 | diagnostic bundle shape → 相同 canonical trace |
| runtime_b.py | 30 行 | nested host observations → 相同固定 context profile |
| 原有 adapter／共用 reader／核心 | 此次 mapping 擴充沒有修改 | 採用、來源使用權、評估有效性、版本與 outcome 核對留在中央服務 |

這 68 行包含 fixture、註解與空白。沒有新增 dependency、部署單位、資料庫或中央 policy 分支，也沒有測量實際工程工時。對應完整 diff 在 [added_adapters.patch](change_exercise/added_adapters.patch)。

之後的 audit 確實修改了核心，包括最後的並行修復；最終 hash 已經不同。因此「零核心改動」只描述原始兩個 mapping 的變更，不能說整次驗證核心完全沒改。最終版本另外重跑擴充測試，確認它仍可通過。

這項演練支持一個有限判斷：**相同語義 profile 下，新的資料形狀可以維持在薄 adapter 中，不必重寫中央 policy。** 它不證明跨演算法 producer 可無成本互通，也不證明未來 SDK 升級、資料遷移、on-call 或 schema 演進會花多少時間。

### G16 沒有完成的部分

兩個 source 都以 `produce(trace=normalized_trace)` 進入服務。服務保存 canonical trace 與 `capture=host_fixture`，並共用一個 demo source ID。沒有獨立持久化每個原生來源的 identity、raw payload snapshot、原始版本與其到 canonical input 的綁定。

因此 Agent Lake／Harness²／WikiSkill 仍應保留各自 producer adapter／profile 的責任。共同入口能重用候選、證據、採用與觀測契約；artifact 語義不能靠去掉 metadata 合併成一種純文字 producer。本次未知 required extension／artifact／optimizer input 會拒收，此行為通過測試，功能本身仍是 UNSUPPORTED。

## 6. 對原提案的實作收斂

| 原本的邏輯責任 | 精簡版實體安排 | 不能刪掉的語義 |
| --- | --- | --- |
| Revision Registry、Evidence Catalog、Assessment、Usage | 同一 records 表；immutable body 與目前有效性分開 | 原始 identity 不變，來源／評估失效立即影響新消費 |
| ServingSlot／目前採用 | adoptions 表 | 每 target＋lesson lineage 的 pointer、generation／CAS |
| Runtime context | runs 表 | owner、run、step 與已清除／已寫入的 slot |
| Submission／adoption replay、delivery／injection | receipts 表 | 重送穩定、實際寫入與 outcome 關聯 |
| Eligibility＋Composer＋Consume gate | 同一 service 內的方法 | 先清 slot、查現在權威、整條供應、另查工具權 |
| Producer-specific extraction | 固定 trace template；未來各自接 adapter | 來源快照與 provenance 不能由生成文字取代 |

SQLite 是為這個本地可行性實驗選用的持久層，不是更改 KP 已有 PG／Mongo 的產品方向。正式實作可維持既有 backend 與資料服務，但須重新驗證該資料庫的交易及 invalidation 行為。Temporal、outbox、事件總線與 retention 不會因這份本地報告自動成為已驗證能力。

Context Composer 可從中央函式開始：授權與有效性過濾 → 固定 profile → 有界的完整 lesson 集合 → host 的輸入 slot／receipt。暫時不需要發明一個普遍的跨模型 context 封包服務。當第二個真實 runtime 確實需要可攜 packet 或獨立部署，再擴這個邊界。

## 7. 進入真實 pilot 前的三個驗收點

1. **一個真實 producer。** 保存原生 source identity、raw snapshot／版本／digest、抽取方法版本及 canonical evidence 的對應；做同一原始事件重送及來源撤回案例。優先接實際能取得的 trace producer；artifact producer 的必要 profile 另接。
2. **一個真實 runtime。** 在實際 model/tool dispatch 前寫入並清除 context，使用真實 tokenizer／budget，驗證 checkpoint resume、取消及來源撤回。明確由單一 owner 序列化同 run；若要多 worker，就另外驗證 run ownership／lease。
3. **獨立任務成效。** 使用保留測試集、相同模型與預算，比較無 lessons 與精簡 lessons；保存零 lesson 的失敗、成本及 verifier。先定義最低改善及可接受退化門檻，再決定是否加入自動 consolidation／淘汰；本次沒有足以設定收益數字的實驗資料。

資料庫歷史保留、版本遷移、備份恢復、throughput 與長期維護工時仍未測量。這些應在第一個真實使用情境中量測，不能用這次快速本地測試的 elapsed time 代替估算。

## 8. 重跑、版本及權威文件

```bash
python -m pip install -r requirements-validation.txt
python run_validation.py
```

Runner 會在臨時副本執行四組測試，新輸出放到 `reruns/`；原始 baseline 與實驗歷史不被覆寫。所有已執行方法通過，並不會把未支援能力從 gate matrix 中消除。

- 最終核心 SHA-256：`17d92f828c75972d47f5604e92ea52097af068845d3bcb697e6a595e9b0dab66`。
- 新實作直接依賴：stdlib sqlite3、jsonschema 4.26.0、referencing 0.37.0。
- 本次環境：Python 3.12.16、SQLite 3.53.1。
- 既有完整 baseline：37 個檔案由 baseline_manifest.json 固定；原始 klip_v0_1 未修改。
- 16 個 gates 分項：[gate_status.json](gate_status.json)。其中原生 producer provenance、portable packets、分散式 runtime、真實模型效益等沒有被計入成功。
- Notion SSOT：[KLIP 0.1 提案與本次驗證](https://app.notion.com/p/4312cf37e09d81af91c1da3663ac955a)。本報告接續先前論文及官方 GitHub 程式核對；這一輪沒有重新執行論文原始模型 benchmark。
