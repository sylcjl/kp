# 最小 Lessons 實作：獨立驗收紀錄

日期：2026-12-09（Asia/Taipei）。角色：獨立規格、反例及持久性驗收；本作者沒有修改 `minimal/service.py` 或原 reference engine。

## 結論與適用範圍

這次驗收支持的結論是：**在固定 structured-query profile、固定 trace template、單一 active runtime service instance/process 的本地範圍內，新的 SQLite 模組可以保留採用、撤回、消費及觀察關聯所需的主要不變式。** 最終獨立測試 19 個方法通過；它們包含參數化子情境，不能當成 19 個完整平台功能或 16 個 gates 全數通過。

這不是原 proposal 的全部功能等價實作。H²／WikiSkill artifact 流程、可攜 context packet、任意 profile、原生來源快照、企業身份／PDP、模型呼叫及多個 active runtime instances 均未完成。G16 原生來源身分與 raw snapshot 部分仍未通過；不能用合成 adapter 的成功替代它。原 reference 已有中央 `DemoService`，因此高階介面比較也不能拿舊底層 callback 參數數量來製造簡化成果。

本輪沒有測量模型效益、長期維護工時、維運人力或 production SLO。19 個測試通過不是這些成本或效益的證據。

## 固定規格與實際版本

| 項目 | SHA-256／說明 |
| --- | --- |
| 最初預宣告規格 | `a5980567c541cc636c5b0d104caf5704e14c786990db30ccc5977c575adeb30d` |
| 閱讀最小實作前加入公平基線說明的規格 | `702a93d18dd102b57f64ea0be7c7e1b76f605670c767d6c55c8c74f01e6e3d1b` |
| `VALIDATION_SPEC.md` 交付副本，含修訂紀錄 | `c3ab1d4c0b438977ba1fde19010025360d5100d3a1979ceb50716ad27e1e881f` |
| 最終 `minimal/service.py`，618 行 | `17d92f828c75972d47f5604e92ea52097af068845d3bcb697e6a595e9b0dab66` |
| 最終 `validation/audit_tests.py` | `e4c4c817cb51abcf1b9c56f7025d8204a193b9911627697fd2546f69c53551b4` |

最終執行前後三個交付檔案的 hash 相同。重現命令是在 kit 根目錄執行：

```bash
python validation/audit_tests.py
```

完整逐項輸出在 `results/audit_results.json`；所有獨立稽核執行保留於 `results/audit_history.jsonl`。最終本地測試耗時約 0.77 秒，僅是這次自動測試的 wall time，沒有推算成工程工時或服務效能。

## Gate coverage：明示測試層與缺口

下表是本獨立稽核的 coverage ledger，不取代根任務的 A/B 共享情境結果。`PASS（子情境）` 表示所列反例通過，並不宣稱整個 gate 已由本檔案單獨涵蓋；`NOT EXECUTED` 表示本獨立 suite 未重複執行，需看共享 suite。

| Gate | 獨立稽核結果與實際層 | 可支持的結論／保留缺口 |
| --- | --- | --- |
| G01 immutable revision | PASS（子情境）；private immutable-store boundary | 相同 ID 的 `true`／`1` 內容不同，不能混為重送。這是底層型別及內容身份檢查，不把任意 bool 物件當成已通過 lesson template；公開 ingress 內容變更由共享 suite 驗證。 |
| G02 immutable evidence | PASS（子情境）；private `_put` 與 SQLite trigger | 原 evidence ID 換版本／內容被拒；直接 SQL 修改 immutable body 被拒。沒有驗證外部 blob 的真實性，也沒有原生 raw snapshot capture。 |
| G03 candidate／target 隔離 | PASS；service | A 採用後，B 在自行採用前仍為空；B 可獨立採用同 revision；B 的局部撤回不影響 A。這是兩個 demo target，未連企業專案系統。 |
| G04 決策權限 | PASS（子情境）；service＋local principal fixtures | reviewer B 不能撤回 A 的 assessment 或全域 source；非 owner runtime 不能清除另一 run 的 slot。producer activation 等完整權限矩陣由共享 suite 補足。 |
| G05 目前 assessment | PASS；service＋evaluator fault fixture | 評估真的執行正／反例；把 applicability 判斷故意改成全部符合時，採用失敗；原判斷恢復後保存 3 個實際結果；撤回 assessment evidence 後不再供應。不是 agent 成效評估。 |
| G06 adoption／CAS／並存 | PASS；service＋兩個 SQLite connections | 不同 lesson lineages 在同一固定 profile 下並存，修訂其中之一不改另一個；兩個 connection 對同 generation 競爭只有一個成功，失敗方沒有孤立 assessment／evidence／receipt。 |
| G07 來源／使用權 | PASS（子情境）；service＋fresh process | source 撤回持久化，新 process 的下一次 refresh 為空。derived-use policy 仍是 fixture；沒有 raw-read endpoint，也沒有證明原文讀權與派生使用權兩套真實 ACL 整合。 |
| G08 applicability | PASS；service | pinned、required attribute 缺失、capability 缺失、unsupported profile 均不注入且清掉舊 slot；缺失為 unknown。仍只有固定 profile。 |
| G09 unsupported features | 拒絕行為 PASS；功能 UNSUPPORTED；service | 既有 H²／WikiSkill 合成 profile submissions、required artifact extension、未知 required extension、optimizer mode 明確拒絕且不部分寫入。這不代表支援那些 producer 或 artifact 安裝。 |
| G10 input／清除 | PASS（子情境）；service＋SQLite fault injection | lookup 失敗仍保留已提交的空 slot；injection receipt 寫入被 trigger 中止後，沒有新 exposure，也不還原舊文字。slot 是本地持久狀態，沒有遠端 model request。 |
| G11 run／step／ownership | PASS（子情境）；service | 非 owner 無法清除另一 run 的 slot；fresh process 讀回原 injection/run association。完整 source/consumer、step、tampering 情境由共享 suite 補足；新模組沒有 portable packet。 |
| G12 outcome 關聯 | PASS（同一 instance 競態回歸）；service＋controlled threads | 工具紀錄實際提交時的 slot／injection association 不再被同一 instance 的 concurrent refresh 穿插。failure 改報 success、其他 run／receipt 偽掛等內容核對由共享 suite 驗證。 |
| G13 idempotency／歷史 | PASS（子情境）；service＋fresh process | ingress、adopt 已 commit 卻遺失回覆後，另 process 以同 key 得同一 receipt／decision，沒有重複記錄。outcome 去重與合法歷史 observation 另由共享 suite 驗證。 |
| G14 tool permission／baseline | NOT EXECUTED as an independent gate | 本 suite 使用本地工具觀察執行其他反例，沒有因此宣稱完整工具授權 gate；以共享 suite 的獨立 grant／zero-lesson cases 為準。 |
| G15 SQLite／fault／restart | PASS（限定本地）；service＋SQLite＋subprocess | 5 次真正的新 Python process 驗證持久狀態；F1、F2、F3、兩 connection CAS、receipt DB failure 通過。沒有 OS kill/power-loss、PG／Mongo、多 region 或 distributed exactly-once 證據。 |
| G16 維護演練 | PARTIAL；另有實際 adapter exercise | 真正加入 source B、runtime B mapping，保留新增 diff 並跑 4 組配對。兩者仍只提交 canonical trace 到 common SOURCE，缺獨立原生 source identity／raw snapshot binding；不能算全 gate PASS。 |

## 故障與重啟實驗做了什麼

F1 在 ingress／adopt 寫入後、commit 前注入例外，確認整個 command 的寫入回滾；adopt 包括 assessment evidence、current pointer、replay receipt。先前獨立提交的 capture 可以保留，沒有錯把它算成部分失敗。

F2 在 commit 後、回覆前注入例外，再用真正的另一個 Python process 重送相同 ingress／adopt operation key。新 process 取得已保存的 receipt／decision，記錄數不增加。這是受控 reply-loss，不是殺死 OS process。

F3 先確實提交空 slot，再令後續 retrieval 失敗；新 process 看到的 slot 仍為空。另一個 SQLite trigger case 在 injection receipt 寫入時中止交易，確認沒有未附 receipt 的新 exposure，也沒有回復舊 slot。

CAS 使用兩個不同 service objects、兩個不同 SQLite connections、兩個 thread 與同一 barrier。只一方取得 generation 1，另一方得到 `adoption_cas_conflict`；沒有把同 connection 的連續呼叫包裝成並行實驗。

這些是本地持久性與交易檢查。principals、PDP、tool 均為明示的 demo fixtures；private methods、SQL triggers 和 fault hooks 僅用於驗收，並非建議的產品 API。

## 發現過的失敗不能被最後一次成功抹掉

根任務先前的 review 發現三項實作問題：未實際執行卻宣稱 3 個評估 checks、缺 target-scoped reviewer 約束、missing capability 被分類錯誤。實作者修正後才進入本獨立 executable audit。這份報告不冒稱曾獨立重現那三個修正前版本。

本獨立 audit 的保存歷史：

| 實際 core snapshot | 當時 suite | 結果與解讀 |
| --- | --- | --- |
| `2afb4c4c83857a576371fb04c09e131a881b241ecea67fe480d20cef1e3f1834`，588 行 | 13 tests | PASS；尚無後來的 budget 與 runtime race case。 |
| `32a1025ede1eed241ad1e077cfda9e5dd3bb8935e4473b9e90a1cc7c519475cc`，600 行 | 18 tests | PASS；仍未涵蓋後來發現的 concurrent runtime boundary。 |
| 同一 600 行 snapshot | 獨立 controlled interleaving 反例 | **FAIL／reproduced=true**：tool 清空 slot 後暫停，refresh 可在 tool 完成前注入；工具 observation 保留 null injection，而實際 boundary 已被新 context 穿插。 |
| `17d92f828c75972d47f5604e92ea52097af068845d3bcb697e6a595e9b0dab66`，618 行 | 19 tests | PASS；包含不同於實作者腳本的同一 instance 雙 thread regression。 |

獨立修正前反例存於 `results/independent_runtime_race_before_fix.json`，原 600 行 source 保存於 `minimal/history/service_600_lines.py`。實作者另保存 `minimal/runtime_serialization_fix.diff` 和自己的 before／after reproduction。

修正以既有 RLock 覆蓋完整 `refresh`、`consume_cached`、`tool_action`、`advance`、`set_context`。最終獨立測試在工具完成前的控制點檢查 refresh 不能完成，並在 tool_outcome 真正寫入時讀取 slot；工具完成之後 refresh 合法注入不算錯誤。此為單次受控交錯、含短觀察窗口，沒有宣稱壓力測試或形式化並行證明。

**仍須一個 DB 只有一個 active runtime-owning service instance/process。** 同一 instance 的 lock 也會序列化不同 runs，是此小型實作的吞吐量取捨。兩個 connections 的 adoption CAS 與跨 instance runtime ownership 是不同問題；前者通過不能支持後者。

## 維護結論與必要負責範圍

新的實作沒有 import 舊 Python engine，僅重用兩個 bundled JSON schemas，使用 `jsonschema`／`referencing` 驗證；不是把完整 engine 藏在薄 façade 後面。但它同時刪減功能範圍並新增 SQLite 持久性，不能單用 618 行對比 reference 行數估算維護優勢。

實際 adapter exercise 的第一個擴充加入 2 個 Python 檔案、共 68 行（含 fixtures、註解與空白），當時核心未變；後續 audit 的核心修正必須另外計入。`change_exercise/RESULTS.md` 與 `added_adapters.patch` 已清楚保留這個區別。沒有測量工程人時，因此也沒有「每個 connector 只需多少小時」的結論。

若用兩位工程師承接受限 pilot，可把責任集中為兩部分：一位擁有來源／runtime mapping 與固定 profile 的資料品質，另一位擁有中央採用、當前有效性、持久性、回報關聯；兩人互相 review 權限及撤回改動。這是建議的分工，不是本輪已驗證的 staffing estimate。

可以維持單一模組與一個 metadata store，但不能省略 immutable identity、獨立 target adoption、目前 eligibility、fail-clearing slot、receipt-bound observation 與工具權限邊界。正式 pilot 還需要明確決定 native source capture、真實 runtime hook／身份整合、備份與 retention 的 owner；目前 records 無 retention／compaction 實作，歷史資料會持續增加。這些未完成項目不能由本地測試通過自動補齊，也不應為了展示維護簡單而隱去。

驗收至此停止；沒有為了提高數字而追加與已知風險無關的測試。
