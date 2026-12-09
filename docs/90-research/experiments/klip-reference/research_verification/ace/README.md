# ACE：論文、程式與本地驗證對照

本目錄是原始程式行為查核，不是 ACE benchmark 重現，也不是對所有 ACE 衍生實作的判定。

## 固定來源與授權

- 論文：[Agentic Context Engineering, v3](https://arxiv.org/html/2510.04618v3)，2026-03-29 版本；arXiv 摘要頁註記 ICLR 2026。
- 官方 repo：[ace-agent/ace](https://github.com/ace-agent/ace)。論文頁直接連結此 repo。
- 固定 commit：`82709de050e1db6e6ef2f07bcb0393560b94992a`。
- 來源檔案、Git blob SHA、固定 URL：`sources.json`。
- 保留原始 `upstream/LICENSE.txt`，Apache-2.0。`upstream/` 內 8 個檔案都與 Git blob SHA 相符，沒有改寫。
- 本地新寫的測試不會執行 upstream 的安裝、初始化、網路或 API 流程；以 AST 選取原始定義，保留函式內容。

## 三種不同層級的證據

**論文主張。** 第 3 節以 Generator、Reflector、Curator 分工，採 itemized bullets 與 incremental delta 更新，避免每輪重寫整份 context；第 3.2 節將語意相似度用於去除冗餘。這支持採用小單位、版本化、有來源的 lesson。論文第 A.6 節另有 context 長度觸發 pruning 的結果；這些是作者報告，我們沒有重跑。

**固定 commit 的程式事實。** `playbook_utils.apply_curator_operations` 真正落地的操作是 ADD；UPDATE、MERGE、DELETE、CREATE_META 明列為 TODO。`Curator._extract_and_validate_operations` 允許多種 operation type，但僅對 ADD 檢查必要欄位是否存在，沒有完整欄位型別驗證。`BulletpointAnalyzer` 是另外一條相似度去重／LLM merge 路徑。它不能與前述 ADD 套用函式混稱為完整 CRUD 或權限生命週期。

**本地實測。** `verify_original_functions.py` 執行 10 個行為案例，固定輸入重複 5 次；共 50 次檢查結果一致，詳見 `results.json`。這些重複是可再現性檢查，並非 50 個獨立模型效益樣本。

## 主要可重現結果

| 行為 | 原始函式的觀察 | KLIP 應採取的要求 |
|---|---|---|
| DELETE delta | 原條目保留，操作沒有作用 | Adapter 必須宣告實際支援的操作；不可把接受 JSON 等同套用成功 |
| 重送 ADD / helpful tag | 分別新增另一 ID / 再次加分 | 以 producer event identity 與 body digest 去重；識別碼由 registry 管理 |
| Merge 回應格式錯誤或 client 丟例外 | 保留第一條，卻仍刪除組內其餘條目 | Merge 失敗 MUST 保留所有來源，不得標記 superseded |
| Merge 格式合法但 ID/count 錯誤 | 原函式接受 fixture 的新 ID 與 999 helpful | LLM 只能產生候選內容，不能改寫 authoritative identity 或 counters |
| Simple dedup | 不看效益 counters，保留第一條；排列改變結果 | 相似度僅產生 merge proposal；需比較適用條件、例外、來源與證據 |
| 相似群重疊 | 固定向量產生 `[0,2]`、`[1,2]`；忠實加總的 mock merge 使總 helpful 3→4 | Evidence 必須依唯一來源聯集計算，不能將重疊群的計數相加 |
| 缺少 dedup dependencies | 完整保留原 playbook | 對未執行的維護顯示狀態，不宣稱已去重 |
| ADD 型別檢查 | list section 與 object content 可通過 `_extract_and_validate_operations` | Registry 以正式 schema 與 semantic validators 驗證 |

分析器測試用固定的單位向量替代 embeddings，並以明示的 mock client 測試成功、格式錯誤及例外回應。它們證明控制流程的行為；沒有測量真實模型的錯誤率或自然語言相似度準確率。

## 對提案的採用範圍

採用 ACE 的增量、小單位、反思與整理分工。KnowledgePlatform 的權限、跨專案採用、相容性、撤銷、不可變版本及 retirement 是另外設計的 registry protocol，並非 ACE 已經實作的能力。合併產物應建立新 revision，保留來源聯集；只有當候選通過驗證並由本地 binding 採用後，才能替換供應內容。

## 重跑

```bash
python klip_v0_1/research_verification/ace/verify_original_functions.py
```

需要 Python 與 NumPy；本次環境為 Python 3.12.16、NumPy 2.3.5。腳本先驗證上游 blob SHA，再執行行為案例，輸出 `results.json` 與 `run.log`。沒有模型權重、付費 API 或實際 agent runtime 整合。
