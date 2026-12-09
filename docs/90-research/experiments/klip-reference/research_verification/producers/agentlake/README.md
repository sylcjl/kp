# Agent Lake producer 邊界核對

核對日期：2026-12-09。範圍只涵蓋 LangChain 官方 Agent Lake 身分、公開程式對應，以及 KnowledgePlatform 的 producer 接法。沒有重跑其他研究，沒有遠端帳戶操作或模型呼叫。

## 結論

**Agent Lake 是 trace/outcome 儲存與分析運算的平台架構，LangChain 以 LangSmith 實現；它不是一個固定的 lesson 抽取演算法，也不是自然就輸出標準 lessons 的 runtime。**

官方文章把 SmithDB、online evaluators、AI Search、Insights、Engine、SmithTune 放在同一平台架構中。對 KP 而言，Agent Lake 應首先標為 **evidence substrate / evidence provider**；其上運行的特定 trace miner、issue analyzer 或 extractor 才是可版本化的 **lesson producer**。這是本審查依官方架構做的角色判定。

[官方文章 The Agent Lake](https://www.langchain.com/blog/the-agent-lake)，頁面日期 2026-11-24，作者 Sam Crowder。原始文章的規模、性能、Engine自動修復數字是產品報告，本審查未驗證。

## 官方材料、公開程式與驗證程度

| 對象 | 官方／公開證據 | 本次可確認 | 不能據此宣稱 |
|---|---|---|---|
| Agent Lake | LangChain官方文章 | LangSmith的trace與outcome資料平台及分析運算架構 | 存在獨立通用lesson schema或已完成的KP adapter |
| LangSmith SDK | [官方repository](https://github.com/langchain-ai/langsmith-sdk) | Run、Feedback資料型別、查詢請求、project/trace來源欄位 | SmithDB儲存核心、Insights/Engine內部抽取推理或server性能已開源驗證 |
| SmithTune | [官方發布文](https://www.langchain.com/blog/langsmith-fine-tuning) 直接連到 [官方repository](https://github.com/langchain-ai/smithtune) | 訓練資料準備、來源保留、messages/tool contract處理、split與產物寫入 | 產物就是可供runtime檢索的lesson，或抽取品質已被本次重現 |
| Proposed LangSmith→KP bridge | 本文件設計 | 可用公開來源欄位定義映射與缺失欄位處置 | 已存在上游官方lesson producer或我們已完成真實帳號整合 |

本輪沒有找到官方命名為「Agent Lake」的獨立repository；可核對的對應是SDK與相關運算工具。這不等於宣稱整個平台所有元件的公開性都已被全面查證。

## 固定版本與真正的輸出

### LangSmith SDK

固定commit：`290f06a628dffb2ca690e389dc48b629f5623312`，commit日期2026-10-16。

| 檔案／行為 | 固定來源 | 具體欄位或介面 |
|---|---|---|
| RunBase | [schemas.py 313–373](https://github.com/langchain-ai/langsmith-sdk/blob/290f06a628dffb2ca690e389dc48b629f5623312/python/langsmith/schemas.py#L313-L373) | id、run_type、時間、inputs、outputs、error、events、parent_run_id、reference_example_id、tags、extra |
| Run | [schemas.py 400–456](https://github.com/langchain-ai/langsmith-sdk/blob/290f06a628dffb2ca690e389dc48b629f5623312/python/langsmith/schemas.py#L400-L456) | session_id、feedback_stats、status、token/cost欄位、trace_id、dotted_order |
| Feedback | [schemas.py 586–664](https://github.com/langchain-ai/langsmith-sdk/blob/290f06a628dffb2ca690e389dc48b629f5623312/python/langsmith/schemas.py#L586-L664) | feedback自身id、run_id/trace_id、key、score/value、comment、correction、feedback_source、created/modified時間 |
| Run query | [runs.py 126–165](https://github.com/langchain-ai/langsmith-sdk/blob/290f06a628dffb2ca690e389dc48b629f5623312/python/langsmith/_openapi_client/resources/runs/runs.py#L126-L165)、[220–259](https://github.com/langchain-ai/langsmith-sdk/blob/290f06a628dffb2ca690e389dc48b629f5623312/python/langsmith/_openapi_client/resources/runs/runs.py#L220-L259) | 低層query_v2送POST /api/v2/runs/query，帶project_ids、時間窗、cursor、filters、trace_id、selects；回傳分頁Run |
| 型別參考 | [官方schema reference](https://reference.langchain.com/python/langsmith/schemas) | 公開SDK資料模型文件；與已讀原碼互相核對 |

**關鍵命名陷阱：Run.session_id 與 Feedback.session_id 在此SDK代表 project ID，不是對話session。** KP adapter不可直接把它映射成task session/thread；thread/session要另從明確來源欄位或metadata/config解析，缺少就記unknown。

這些介面產出的是帶來源與outcome訊號的執行紀錄。Run.outputs是任意字典，不是標準lessons。Feedback source可能是API或model，不等同獨立人工確認，更不等同lesson因果效用。

### SmithTune

固定commit：`7c156d516c643f05e4b9e6c790f36d6ab30b1d15`，commit日期2026-12-08。

| 檔案／行為 | 固定來源 | 已讀到的實際產物／檢查 |
|---|---|---|
| Canonical training row | [dataset.py 690–746](https://github.com/langchain-ai/smithtune/blob/7c156d516c643f05e4b9e6c790f36d6ab30b1d15/src/smithtune/dataset.py#L690-L746) | messages、tool_policy、_source；保留example_id、來源identity、message_positions、target_message_indices、metadata；若指定contract則記tools與contract_sha256 |
| Prepared artifacts | [dataset.py 1211–1239](https://github.com/langchain-ai/smithtune/blob/7c156d516c643f05e4b9e6c790f36d6ab30b1d15/src/smithtune/dataset.py#L1211-L1239) | train.jsonl、validation.jsonl、test.jsonl、manifest.json、warnings.json、rejected.json、split_assignments.json；可另有inference_contract.json |
| Frozen evidence | [dataset_artifacts.py 16–32](https://github.com/langchain-ai/smithtune/blob/7c156d516c643f05e4b9e6c790f36d6ab30b1d15/src/smithtune/dataset_artifacts.py#L16-L32) | 用完整example內容hash命名conversation檔；讀回檢查內容與檔名hash一致，避免修改舊evidence |
| Triage output | [官方datasets文件](https://github.com/langchain-ai/smithtune/blob/7c156d516c643f05e4b9e6c790f36d6ab30b1d15/docs/datasets.md#L229-L240) | labels.jsonl的trajectory_id / keep / reason是訓練資料保留判斷，不是lesson正確性驗證 |

SmithTune可視為「從同一經驗來源產生另一種進化artifact」的例子：它服務weight training，不是自然語言lesson檢索。KP可以讓同一EvidenceBundle支援lesson producer、harness optimizer與training dataset producer，但三者產物與驗收必須分開。

## 建議的KP adapter：明確標記 Proposed

### 介面鏈

LangSmith trace / feedback / selected outcomes
→ versioned EvidenceBundle
→ 指定名稱與版本的 extractor/miner
→ ProposedLesson candidates
→ schema/scope/evidence validation
→ registry admission
→ consumer retrieval與usage feedback

Agent Lake本身不跳過extractor與admission直接進入active lesson庫。

### 欄位映射

| 上游資料 | KP角色 | 映射規則 |
|---|---|---|
| Workspace / project ID | namespace + provenance | 保留兩者，避免不同workspace重名project混合 |
| Run.id / trace_id / parent_run_id | evidence_ref + execution graph | root/child span只是同一次執行關係，不當作多次獨立成功 |
| Run.session_id | project_id | 不映射為conversation_id |
| 明確thread/session metadata | task/session context | 有值才映射；不能從project欄位猜測 |
| Inputs / outputs / events | extraction input | 保存原文artifact引用、hash、時間與存取範圍；不是直接當規則 |
| Feedback.id / modified_at / score / key | ObservationEvent | 保留原始metric名稱、方向、source與revision；代理分數不得升格為verified correctness |
| Outcome與多個trace的關聯 | many-to-many evidence relation | 不複製成多個獨立成功事件；PR merge等outcome不自動證明每條lesson有效 |
| SmithTune train rows / model manifest | evolution artifact ref | 關聯EvidenceBundle與evaluation，不偽裝成lesson正文 |

### Producer provenance 最少必填

- producer.identity：具體extractor/miner名稱，不能只有「Agent Lake」。
- producer.version：code commit與prompt/model/evaluator版本。
- producer.method：trace_mining / reflective_extraction / issue_analysis等明確方法。
- source.system：langsmith；另保留workspace/project和每個原始source ID。
- source.selection：資料窗、filter、query、cursor/checkpoint、extraction batch hash。
- evidence：每條candidate的支持、反例、未知與來源權限。
- extraction.status：proposed；若缺適用條件、可驗證建議或反例邊界，停留candidate/quarantine。
- idempotency：以穩定source bundle fingerprint + producer version + candidate identity去重；修訂不是新增獨立證據。
- evaluation：extractor confidence與獨立驗證結果分欄；不能把模型判分當硬性truth。

以上是KP的設計建議，並非宣稱LangSmith官方已支援這套標準。

## Snapshot與Feedback更新的精確語義

已核對固定commit的 [client.py 8620–8677](https://github.com/langchain-ai/langsmith-sdk/blob/290f06a628dffb2ca690e389dc48b629f5623312/python/langsmith/client.py#L8620-L8677)：`update_feedback`對同一feedback_id送PATCH `/feedback/{id}`，此版本只把非None的score/value/correction/comment放入body；`read_feedback`則GET同一ID的目前物件。因此同一feedback可以改變，不能把後續讀到的新分數當成另一個獨立投票。

KP的Proposed快照規則：EvidenceBundle應保存完整原始payload、內容hash、擷取observed_at、上游modified_at（有值時）、workspace/project以及feedback_id。相同ID且相同hash是重複；相同ID而內容改變是新evidence revision，須以supersedes/revises關係保留舊版。抽取作業永遠固定讀某個bundle revision，不能只留會變動的遠端URL。後來的修正觸發相依lesson revalidation，而非直接增加支持次數。

Run可以有多個child span；來源feedback也可能引用相同trace。採樣與去重至少保留trace/root/attempt關係，不能把同一次執行的span數當成獨立重複驗證。上游score與correction兩欄都保存；是否接受修正為驗證依據由可版本化policy決定。

注意：最新reference頁面對省略參數與None的敘述可能和此固定commit不同。本audit的實作判斷綁定commit；不將滾動文件中的新版語義套到舊程式。

## 尚未做的事

本次是固定版本原碼閱讀與官方材料核對。沒有連接用戶LangSmith、執行query、提取真實traces、呼叫模型、訓練或deploy；沒有運行這兩個repository的test suite，因此不增加前面已執行原碼檢查的數量。

接下來真正的adapter驗收應用人工標註的持出trace bundles，比較candidate的原子性、evidence可回查率、source去重、適用條件、錯誤歸因與負遷移；端到端任務增益是另一個測試層次。

## 原碼blob紀錄

- langsmith-sdk schemas.py：`60e766681494d641a4140033076651113527d781`
- langsmith-sdk generated runs.py：`ab41c0ec8cfe5be533d1aca1646d2db4ab6cc77c`
- langsmith-sdk client.py：`f468f637f8cad193dd70a2e7cf0382fd140cbe8e`
- smithtune dataset.py：`0dd72394133c8f085dfdbbe4e301c00c8c245260`
- smithtune dataset_artifacts.py：`ca3cdaf975ad58433a60590c2ee3734ef913b715`
- smithtune docs/datasets.md：`7ee91155bf56c7b5f919382854a923aef9472118`

## 可供主回答開啟引用的網頁

- 官方Agent Lake文章：https://www.langchain.com/blog/the-agent-lake — 本輪web ref `turn131828875view0`
- 官方SmithTune發布文：https://www.langchain.com/blog/langsmith-fine-tuning — 本輪web ref `turn138303687view0`
- 官方schema reference：https://reference.langchain.com/python/langsmith/schemas — 本輪web ref `turn131828875search0`
- 官方SDK repository：https://github.com/langchain-ai/langsmith-sdk
- 官方SmithTune repository：https://github.com/langchain-ai/smithtune

Root若使用GenUI citation，請先自行open對應來源；固定GitHub permalink也已列於上表。

