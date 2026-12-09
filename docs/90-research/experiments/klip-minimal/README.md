# KLIP 精簡實作驗證

日期：2026-12-09（Asia/Taipei）。狀態：研究／可行性驗證，既有 KLIP 0.1 提案仍為 Proposed。

這份交付保存舊 reference、獨立實作的 SQLite 最小模組、相同情境的對照測試、持久性與故障驗證，以及實際加入第二種 source/runtime mapping 的差異。它不包含模型效益、企業 PDP、原生 Agent SDK 或原生 producer connector 的驗證。

## 從哪裡開始

- `KP_Lessons_Minimal_Validation_Report.md`：結論、已修正問題、未通過／未實作範圍與提案修訂。
- `gate_status.json`：16 個預先宣告 gate 的分項狀態；未支援不能當成成功。
- `VALIDATION_SPEC.md`：在讀取新實作前固定的驗收規格及修訂 hash。
- `minimal/service.py`：獨立中央服務；只重用既有 JSON Schema。
- `minimal/CHANGELOG.md`：實作修正與歷史 hash，包括評估、權限、lineage、供應限制與並行邊界。
- `shared_final_results.json`：19 個相同 service 情境在 A/B 兩版各執行一次。
- `results/audit_results.json`：新 Python process、SQLite 交易、兩連線 CAS 與獨立反例驗證。
- `change_exercise/RESULTS.md` 與 `added_adapters.patch`：真正新增 adapter 的變更證據與 G16 缺口。
- `structure_metrics.json`：程式歸屬、schema 重用、全新程序 import 檢查與環境版本。

## 重跑

測試環境為 Python 3.12。新環境需先安裝列出的依賴；本次沒有在執行時連接外部服務。

```bash
python -m pip install -r requirements-validation.txt
python run_validation.py
```

Runner 在臨時副本執行四組測試，避免覆寫已保存的實驗歷史或 baseline。新結果寫入 `reruns/<UTC timestamp>/`。測試命令全部成功，仍不代表 `gate_status.json` 中未支援的能力已實作。

只使用精簡服務時需要 `requirements-minimal.txt`；FastAPI/Starlette/httpx 是對照舊版 ASGI 測試所需，精簡服務本身沒有 HTTP transport。

## 最小呼叫範例

```python
import json
from minimal.service import LessonsService

service = LessonsService("lessons.sqlite3")
produced = service.produce("producer")
admitted = service.ingest("producer", json.dumps(produced["submission"]).encode())
revision_id = admitted["outputs"][0]["revision_id"]

# Candidate 尚未取得該 target 的獨立採用，不會注入。
assert service.refresh("runtime", produced["run_id"])["status"] == "empty"
service.adopt("reviewer", revision_id, 0, operation_id="demo-adoption-1")
context = service.refresh("runtime", produced["run_id"])
assert context["status"] == "injected"

# 這個欄位是測試程式指定，不是模型讀取 lesson 後推理得出。
observation = service.tool_action("runtime", produced["run_id"], "query", "net_total")
assert observation["result"]["status"] == "success"
service.close()
```

`producer`、`reviewer`、`runtime` 等字串由本地 fixture 控制，不是身分驗證機制。API 是可信 host 的 Python API。不能把外部使用者的自報身分直接傳入並當作企業授權。

## 範圍

支援一個 structured-query profile、一個 deterministic trace template、同 profile 多個 lesson lineage、同 Workspace 的兩個 target fixture，以及 executor guidance。資料保存在四張 SQLite 表：records、runs、adoptions、receipts；不是一個整體 JSON state blob。

每次最多供應四條完整 lesson 與 8,192 UTF-8 bytes，依 lesson ID 排序。這不是語意排序或模型 token budget；資料庫歷史紀錄沒有 retention/compaction。本地 runtime slot 是實際寫入的 SQLite 欄位，沒有把內容送給 LLM。一次共享 runtime 必須由單一 active service instance/process 擁有；不同程序或多個實例對同一 run 並行仍不支援。

第二種 source shape 只驗證 normalized trace mapping，尚未保存每次原生輸入的 raw snapshot 與獨立 native source identity。因此不能將它稱為 Agent Lake、Harness² 或 WikiSkill connector。Required artifacts、未知 extension、optimizer mode 等會明確拒絕，不會降成純文字接受。

## 歷史保留

`baseline_manifest.json` 固定原始 reference 的 37 個檔案；原始專案 `klip_v0_1` 保持不變。第一輪 shared runner 的介面假設錯誤、adapter runner 的回傳格式錯誤，以及實作／並行問題的反例都有獨立保留。不同版本的測試報告各自記錄實際使用的 source hash；不能把早期的通過結果套用到未測版本。

既有完整方案及論文／GitHub 核對仍由 Notion 研究頁維護：
https://app.notion.com/p/4312cf37e09d81af91c1da3663ac955a
