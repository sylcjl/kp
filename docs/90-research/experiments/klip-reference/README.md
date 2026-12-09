# KLIP 0.1 — Lessons 與 Context Composer 合約參考套件

這個套件把 KnowledgePlatform lessons 提案收斂為可討論、可實作、可重跑的協議草案。**狀態：Proposed；reference kit，不是 production service。**

## 先讀

1. [完整提案](KP_Lessons_Protocol_Proposal.md)：研究整合、四種record、跨Agent/Project/task/進化方式、Context Composer與KP邊界。
2. [實驗計畫](EXPERIMENT_PROTOCOL.md)：等預算、保留集、負遷移、policy drift與持續驗證。
3. [Producer Contract](PRODUCER_CONTRACT.md)：Agent Lake、Harness²、WikiSkill 的角色、三種 profile、共同 ingress 與組合方式。
4. [本次驗證報告](VALIDATION_REPORT.md)：真實執行結果、發現後修正的問題、未驗證範圍。
5. [全流程實作審查](IMPLEMENTATION_REVIEW.md)：從來源 capture 到 Agent consume、目前權威、失敗恢復、實作缺口及分階段估算。

## 規格與實作

- schema/klip.schema.json：LessonRevision、Assessment、AdoptionBinding、UsageEvent。
- schema/context-packet.schema.json：暫態LessonContextPacket。
- schema/producer-submission.schema.json：ProducerSubmission envelope，透過本地 schema registry 引用核心 LessonRevision。
- schema/producer-provenance.schema.json：必要的 artifact/report provenance payload，保留歷史固定版本與 report subjects。
- examples/：20份合成JSON，含A/B獨立bindings、兩種adapter state、executor/optimizer packet與exposed/applied事件；另含三個 producer profile 及 standalone provenance payload。
- reference/klip.py：嚴格validation、三值適用、可信revision/binding/assessment介面、CAS與event去重。
- reference/composer.py：原子渲染、mode/trigger、conflict/budget、發行快照與consume重驗。
- reference/producer.py：server manifest、完整候選、artifact/report subject、來源閉包、重送、批次與 attempt fencing；不建立 binding 或正式 assessment。
- reference/vertical_slice.py：真實 FastAPI ASGI handling 的單行程 demo；來源 run 與消費 run 分開，同一 admitted revision 經 canonical registry、review/slot、Composer、context slot、usage/revoke。沒有模型／真實框架呼叫。
- tests/：95項測試（35 core＋21 packet＋29 producer＋10 integrated ASGI）。
- conformance_results.json／test_run.log：本輪全套真實執行結果、版本與 source hashes。
- walkthrough_results.json：完整本地資料鏈及限制；demo principals、memory stores、固定時間與 mock tokenizer 不能當作 production 實作。
- walkthrough_trace.json：另外實際執行的11個連續HTTP階段、固定revision、packet與runtime receipt；由run_walkthrough.py重建。
- producer_test_results.json：新 producer 入口的已執行結果；三種 profile 是合成案例，不是真實平台 connectors。
- diagrams/：Presentation SVG/PNG與Mermaid原稿。
- research_verification/：固定官方source manifests、原始函式驗證、反例及結果；各研究保留獨立README。

## 執行

Python 3.12測試環境；core依賴jsonschema，整合示範另依賴固定版 FastAPI／Starlette／httpx。原始研究機制測試另需要NumPy。

    python -m pip install -r requirements-integration.txt
    python run_validation.py
    python run_walkthrough.py

`python -m unittest discover -s tests -v` 可直接重跑95項；`run_validation.py` 另輸出schema／examples與source hash報告。實測固定依賴組會顯示Starlette的httpx deprecation warning，測試仍通過；正式整合需另選定支援的dependency組合，不由此聲稱長期相容。

上游原始函式重跑命令見VALIDATION_REPORT。不要將fixture的mock tokenizer當作模型tokenizer；不要用client自報身分、active、assessment或packet取代trusted callbacks。

## 重要語義

- 同一revision可以在Project A active，在B candidate。
- Project是業務分組；Workspace/App及既有Serving Binding才是KP權威資源邊界。
- Evidence、confidence、state、授權分開。Candidate永不自行核准。
- Unknown applicability不自動注入；空packet是合法結果。
- LessonContextPacket是Context Pack中的lessons slice，不授予action權限。
- token不足省略整條lesson，保留條件與限制；不得只留標題。
- 消費前同時檢查可信發行快照與當前授權。TTL內也可能撤權。
- evidence_refs 是不可變快照URI；同URI不改綁不同版本。必要的artifact/report來源要穿過核心到consumer。
- Binding active仍需目前ServingSlot選中、Assessment有效與當前權限。核心callbacks需要真實authority實作。
- Runtime先清舊lessons slot再重驗與提交；只有實際input提交才記exposed，零lesson結果另存TaskOutcome。
- Exposed不等於applied；applied不等於因果貢獻。
- 論文policy參數留在可替換policy，不能硬編碼為全域協議。

## 範例與版本

protocol_version精確為0.1。這是我們提出的交換協議，不是現有產業標準，且與KP release v1/v2無關。所有examples採urn:example識別碼與synthetic證據。

本套件的hash例子驗證exact UTF-8 bytes，不是JSON canonicalization或簽章；BCP47、URI及RFC3339採有記錄的受限profile。跨語言正式實作需要用相同conformance cases驗證。

正式設計採納仍走KP的Proposed ADR、Feature與Release流程。Notion研究頁是後續維護位置；本包是2026-12-09可重跑快照。

