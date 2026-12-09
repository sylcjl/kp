# KLIP 本地驗證報告

日期：2026-12-09。狀態：本地 reference／原始函式機制驗證完成；真實 Agent benchmark 與企業環境效益尚待執行。

## 1. 本次真的執行了什麼

| 驗證組 | 實際執行 | 結果 | 能支持的結論 |
| --- | --- | --- | --- |
| KLIP core | 35 項 unittest | 全通過 | 加含 typed JSON identity、evidence 使用權及狀態管理權；不代表真實 PDP |
| LessonContextPacket | 21 項 unittest | 全通過 | 組裝／消費時的完整性、budget、role/trigger、過期、撤權與衝突處理 |
| ProducerSubmission | 29 項 unittest；三種合成 profile | 全通過 | 加含 evidence URI/version 固定，以及 artifact/report provenance 的 ingress→core→optimizer 交接 |
| 完整本地資料鏈 | 10 項 FastAPI ASGI integration tests | 全通過 | 同一 admitted revision 到 runtime slot、當前評估／slot、回報與撤回；no model call |
| JSON Schema | 四份 Draft 2020-12 metaschema；20份JSON examples的對應檢查 | 全通過 | 型別化records/packets/submissions/provenance採對應schema；adapter state/envelope語義由conformance驗證；不證明真實知識 |
| TokenEconomizer／Sico／EvoLib／Harness² | 53 項原碼機制與來源檢查；含6項未改寫Sico上游測試及30seed replay | 53項觀察均符合預期 | 原始程式的確認、need、prune、merge帳務與shape gate行為 |
| ACE | 10個原碼案例，各跑5次 | 50次一致重現 | 包含重送、optional merge mode失敗與相似群重疊的行為 |
| ExpeL | 9個原碼案例，各跑5次 | 45次一致重現 | count/remove、文字包含去重、順序與解析邊界 |
| NoteTaker／ReasoningBank | 10項原函式檢查；三項性質各用100個seed | 全通過 | 延遲reward與grouping；選取函式在固定screening下的行為 |
| WikiSkill 下游 helpers | GoogleCloudPlatform 固定原碼 8 個案例，各跑 3 次 | 24 次一致重現 | offline pattern gate、regression／isolation、evaluation 不部署、sample count 語義；非作者 benchmark 重現 |
| Agent Lake／LangSmith／SmithTune | 官方架構與固定 SDK／資料產物原碼閱讀 | 核對完成，未執行服務 | trace／feedback 型別、快照修訂、來源欄位；不含私有 server 抽取邏輯 |
| Salesforce Agent Context SDK | 固定commit、client／adapter／上游測試閱讀 | 程式核對完成，未執行 | request binding、回應正規化、穩定context slot；不含server組裝或產品效能 |

以上數字屬於不同檢查單位，**不相加成一個「總體成功率」**。重放合成 bullets不是企業任務；mock LLM不測語義品質；重複確定性函式不等於獨立學習效益樣本。

所有原碼檢查固定 GitHub commit；下載／保存的 source 先比對 Git blob SHA，主要 source manifest亦保存SHA-256。相關授權檔隨可散布的原始程式保存。NoteTaker的固定tree未找到LICENSE/COPYING，交付包只附來源識別及我們的測試程式，重跑時下載原碼。

本輪重新執行的reference測試合計 **95／95 PASS**（35＋21＋29＋10），完整名單、環境版本及source hashes見 `conformance_results.json`，原始runner輸出見 `test_run.log`。以下原始研究機制結果沿用先前固定快照，沒有冒稱本輪重跑了所有研究benchmark。

## 2. 多輪 review 確實改了 reference code

### 同一 revision ID 置換本文

初版 resolver 核對 trusted binding，卻仍接受 client 提供的 lesson 本文。獨立 review保留已批准revision_id、只改 recommendation，就能使替換文字通過。

修正：resolve必須取得可信 Registry 的 exact LessonRevision，完整比對；新增 recommendation substitution及source_refs removal反例。Activation同時改為從trusted_assessment callback查權威評估，不接受client自帶評估物件。

### 延長已發行 Context Packet 的 TTL

初版packet在consume時會重查ACL／依賴，但client更改expires_at仍可延長過期時間。此問題沒有繞過當前ACL，卻破壞了發行者設定的TTL。

修正：consume必須查短期trusted issuance store的原始packet快照，完整比對，再重查當前授權／依賴／binding／context。修改TTL、created_at或packet_id均被拒絕。這是ephemeral發行快照，不新增第五種持久lesson record。

先前 consumer 修訂的獨立review重跑全部50項測試，另以原先TTL反例復驗，結果為拒絕。這表明具體反例已處理，並不表示沒有其他未發現問題。

### Producer 補充的交叉檢查

前一輪新增23項producer conformance測試，當時與31項core及19項packet合計73項通過。此為歷史結果；本輪新增聚焦修正及完整串接後，最新為第1節的95項。

獨立review實際重現並修正兩個問題：

- **間接證據漏查。** Artifact引用額外evidence時，初版只強制source closure，未把間接evidence納入lesson及授權檢查。修正為保留完整evidence聯集、精確版本並逐一授權；刪除或撤權任一必要證據即拒收。
- **重送scope漂移。** 重送原submission時，初版用新manifest的target／policy授權舊receipt。修正為查保存的原target／policy／resources；原scope不因新manifest改變。can_submit由可信server明確提供，撤銷後連receipt重送也拒絕。

Reference ingress只是單執行緒記憶體示範；實際來源解析、身分委派、權限PDP、durable inbox與跨store transaction均未整合。三種profile的共同語義通過，不等於三套上游服務已可上線。

### 全流程 review 的新增修正

- **Evidence identity**：同一immutable URI在後續run改綁version會拒收；catalog pin與候選一起提交。
- **消費授權**：resolve也核對evidence_refs的派生使用及metadata權限；原文讀權另定。
- **嚴格identity**：`true` 與 `1` 不再被語言預設equality誤當同一內容；非有限數值拒絕。
- **狀態管理權**：非批准／管理者不得藉binding update改變採用狀態；由server提供can_manage_state。
- **Provenance交接**：H²／WikiSkill wrapper的artifact/report及subject以required extension保留；unknown handler或metadata撤權不供應；歷史artifact不強迫等於目前安裝版本。
- **目前有效採用**：整合示範的AssessmentValidity及ServingSlot接入trusted callbacks；評估撤回／slot換版後舊packet不得供應。
- **實際context與回報**：先清除舊slot，input提交後才記local exposure；source run與consumer run獨立；工具權限另外檢查。

獨立review在新增串接中重現兩類問題後修正：較早／baseline outcome可被掛到新packet、失敗可被宣告成功；以及跳過refresh直接走tool path可能殘留舊lesson。現在TaskOutcome固定injection／packet／step，outcome結果核對server觀察，tool boundary先clear再重驗。正確歷史觀測在來源撤回後仍可去重保存，但不重新啟用lesson。

### 10項整合測試的實際範圍

1. 來源查詢失敗→inspect→成功，candidate未採用不供應，同一canonical revision到runtime slot。
2. Canonical寫入衝突時，Inbox候選、receipt與evidence pins整批回復。
3. ServingSlot CAS／版本切換，舊packet拒用；CAS錯誤不留下新assessment／binding。
4. Evidence失效阻擋cached packet，即使原binding仍active。
5. Assessment撤回後，cached packet及tool boundary都移除舊guidance。
6. Step變更使舊context fingerprint失效，須重新compose。
7. 檢索失敗／空packet／來源撤回不恢復舊slot。
8. Usage核對實際injection／target／revision／結果，拒絕baseline重標及新ID重複計數。
9. 零lesson TaskOutcome保留；已取得lesson仍不能繞過工具權限。
10. 另一runtime principal不能使用或回報他人的packet。

這些request由真實FastAPI路由及ASGI TestClient處理；沒有開網路listener。Producer為固定template，runtime是本地slot probe／dictionary tool，身分是明示demo header，state為記憶體copy-and-commit。測試不證明LLM採用、PDP、durable transaction、併行服務或業務成功率。

## 3. 上游實驗讓提案做出的修正

| 觀察到的具體行為 | 對KLIP的修正 |
| --- | --- |
| TokenEconomizer連續1,000個未exercise任務後仍可ACTIVE／injectable | 需要程度、stale revalidation與反證退休分開；不把衰減當成自動遺忘 |
| Sico capacity以下的harmful項目不由prune處理；helpful保護未在所有mutation路徑強制 | 真實性失效應有即時gate；不能依賴容量清理或prompt保護 |
| Sico／ACE／ExpeL的部分函式重送會再計數 | Registry以source/event_id與body digest去重，merge保留distinct evidence lineage |
| ACE特定optional analyzer的merge失敗回退會丟掉其他來源 | KP merge失敗保留全部原來源；僅新增候選revision |
| ExpeL文字包含去重可能忽略新增條件 | 相似／包含只能生成候選；條件與例外需逐項保留 |
| EvoLib帳務不是durable跨專案provenance graph | lineage是本提案增加的契約，不宣稱上游已完成 |
| Harness²shape gate只要求非空字串 | Schema合格、evidence可信、本地批准三道分開 |
| NoteTaker回饋在後續任務才發生 | Assessment保留延遲觀察，不把下一題當唯一效益 |
| ReasoningBank select_memory本身未排除同task_id | 評估adapter明確做來源排除與holdout污染防護 |

所有結論限於固定commit、指定函式及測試條件；不推論整個上游產品的所有部署都有相同風險。

## 4. 可重跑入口

### 全套reference與逐站walkthrough

    python -m pip install -r requirements-integration.txt
    python run_validation.py
    python run_walkthrough.py

第一個runner已實際完成95項測試、4份schema及20份JSON examples的對應檢查；第二個runner已完成11個連續HTTP階段，保存同一revision從來源run到獨立consumer run的packet／receipt與撤回結果。11階段不是11個獨立任務或效益樣本。

先依requirements.txt安裝jsonschema；原始機制重現另需要NumPy，當次環境版本為2.3.5。以下從交付包根目錄執行。

### 我們的協議與Composer

    python -m unittest discover -s tests -v

### 四個上游研究

    python research_verification/run_original_code_checks.py

### ACE與ExpeL

    python research_verification/ace/verify_original_functions.py
    python research_verification/expel/verify_original_functions.py

### WikiSkill 下游原始 helpers

    python research_verification/producers/wikiskill/verify_original_functions.py

### NoteTaker與ReasoningBank

    python research_verification/root/fetch_sources.py --source-dir /tmp/klip-upstream-sources
    python research_verification/root/verify_original_functions.py --source-dir /tmp/klip-upstream-sources

Root組別下載函式固定repo／commit／path並驗證blob，未下載或完整性不符就停止；無credentials、模型服務或GPU需求。其他組別使用包內保留授權的byte-exact原碼。所有AST擷取只是隔離SDK初始化，並非安全sandbox宣稱。

## 5. 還沒有證明什麼

- 尚未重跑各論文原模型、資料與預算的完整benchmark。
- 尚未串接真正LangGraph／ADK／企業PDP／持久DB。
- 尚未測量企業task success、P95、總成本或production負遷移。
- Kit中的evidence、assessment、adoption、runtime adapters與tokenizer是合成示範，不能拿來當實際產品成果。
- JSON Schema與exact hash不能驗證真實性或科學有效性。
- Current callback interfaces必須由可信服務端實作；記憶體store不是分散式原子交易。
- 批准門檻、evaluator independence、證據樣本量仍須由目標task policy定義；supports不是因果證明。

接下來實驗依EXPERIMENT_PROTOCOL.md進行：固定baseline與budget、隔離候選生成集和acceptance集、先驗收互通，再驗收真實效果；結果未成立時保留負結果及縮小適用scope。

