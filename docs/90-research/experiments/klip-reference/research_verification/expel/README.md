# ExpeL：跨任務經驗、規則修訂與汰除的原始程式查核

## 固定來源與授權

- 論文：[ExpeL: LLM Agents Are Experiential Learners, v3](https://arxiv.org/html/2308.10144v3)，2024-12-20 版本；arXiv 摘要頁註記 AAAI-24。
- 官方 repo：[LeapLabTHU/ExpeL](https://github.com/LeapLabTHU/ExpeL)。論文直接連結此 repo。
- 固定 commit：`e41ec9a24823e7b560c561ab191441b56d9bcefc`，committer timestamp 2024-12-20。
- 4 個來源檔案、Git blob SHA、固定 URL：`sources.json`。`upstream/` 檔案均未改寫，與原始 blob SHA 相符。
- 原始 Apache-2.0 授權存於 `upstream/LICENSE`。

## 論文與程式如何對應

論文第 4.2 節從同一任務的成功／失敗配對，以及多個任務的成功經驗，抽出可跨任務使用的自然語言 insights。論文以 ADD、EDIT、UPVOTE、DOWNVOTE 描述操作：新 insight 的 importance count 為 2；UPVOTE 或 EDIT 加分、DOWNVOTE 扣分，降到零時移除。第 4.4 節跨領域轉移會再使用目標任務示例調整 insights。這支持「共享內容可遷移，當地適用性仍要驗證」的 KLIP 設計。

固定 commit 的 `agent/expel.py` 使用 ADD、EDIT、AGREE、REMOVE 名稱。原始 `update_rules` 的確落實 ADD=2、AGREE +1、EDIT +1、REMOVE −1，`list_full=True` 時 REMOVE −3；最後移除 count≤0 並依 count 排序。`create_rules` 以 `max_num_rules + 5 <= 目前數量` 設定 `list_full`。

這是抽取迴圈的 importance／支持度，不是每條 insight 在真實任務上的因果效益，也不是 ACL、保留政策或跨專案採用協議。論文的原始模型效益實驗未於本次重跑。

## 原始函式的實際驗證

以 AST 擷取原封不動的 `parse_rules`、`retrieve_rule_index`、`is_existing_rule`、`update_rules`，使用固定規則與操作輸入；9 案例各重複 5 次，共 45 次行為檢查結果一致。沒有呼叫模型、環境或網路。重複次數用於再現性檢查，不代表獨立效益試驗。

| 實測觀察 | 對 KLIP 的具體含意 |
|---|---|
| count 2 經普通 REMOVE 降至 1，再次 REMOVE 才移除；list_full 時一次即移除 | 將容量處理與證據退役分開；不要把省 token 的決策說成知識已被推翻 |
| 新文字包含舊規則時，ADD 被忽略，即使另加了條件 | 用 applicability / exception / evidence 的結構化比較，避免文字包含關係吃掉新條件 |
| 空規則集的一批相同 ADD 會留下兩條 | 同批與跨次提交都要檢查重複 identity / proposal |
| 同一 AGREE 重送兩次會計兩次 | 觀察事件必須去重，不能把重試當新證據 |
| EDIT 0 被當 Python index −1，修改最後一條 | 外部操作需要型別、範圍與精確 revision identity 驗證 |
| 長／短規則逐次 ADD 的順序不同，最後條數不同 | 匯入順序與 batching 是實驗條件，應記錄並測試敏感性 |
| 單行不完整句子不被解析；多行時，不完整 ADD 可吸收下一行 AGREE 標籤 | Consumer 不應直接執行自由文字 operation parser 的輸出；使用正式 schema 與 deterministic apply |

結果逐案存於 `results.json`；新寫的 harness 是 `verify_original_functions.py`。這些是特定 commit 的可重現行為，不推論所有 ExpeL 實作都相同。

## 對提案的採用範圍

採用成功／失敗對照、跨任務共通 insight 與可修訂支持度。importance count 可作候選整理的其中一個 signal；決定 production adoption 或 retirement 應依目標場景的 Assessment、當前依賴與明確政策。REMOVE proposal 應產生可稽核的退役候選，不直接物理刪除不可變內容與來源證據。

## 重跑

```bash
python klip_v0_1/research_verification/expel/verify_original_functions.py
```

只需要 Python 標準函式庫；本次環境為 Python 3.12.16。腳本先驗證 blob SHA，再執行案例並寫入 `results.json`。沒有重現完整 agent、模型或 benchmark 效果。
