# WikiSkill producer verification

完整分析見 [AUDIT.md](AUDIT.md)。

本目錄固定查核 GoogleCloudPlatform/knowledge-compiler 的 WikiSkill helpers：

- Commit：`ed9b6f137893aa6dbca294ed374799a4289f5bca`。
- 論文：[WikiSkill v1](https://arxiv.org/html/2608.27454v1)。此 repo 是 Google org 下的實作，尚未建立其與論文作者實驗程式相同的證據。
- `sources.json`：固定來源 URL、blob SHA、來源身分與授權。
- `verify_original_functions.py`：原始 evaluator 與 proposal helper 的 offline synthetic checks。
- `results.json`：8 個案例，各重複 3 次；結果一致。
- `upstream/`：原始碼與 Apache-2.0 LICENSE；檔案 byte-identical，沒有修改。

驗證範圍包含同分全過的 acceptance、改善／regression gate、wiki isolation、空 suite、evaluation 不套用 skill，以及 proposal sample-count 語意。不是 task rollout、LLM benchmark、production部署或 ledger concurrency 的驗證。

```bash
python research_verification/producers/wikiskill/verify_original_functions.py
```
