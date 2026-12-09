# WikiSkill producer audit：來源、原始碼與 KnowledgePlatform 介面

查核日：2026-12-09。本文把「論文所定義的方法」、「實際讀過且固定版本的程式」與「建議新增的 KP adapter」分開。沒有修改 Notion、實際 skill 或 production service。

## 結論

WikiSkill 是值得明確列入的 **skill evolution producer 場景**。它不只產生一份新 skill，還產生 pattern、提案、驗證結果和被拒絕的介入經驗。現有 LessonRevision / Assessment / AdoptionBinding / UsageEvent 可以承接其產物；要稱為「已涵蓋可落地的 producer」，仍須補上可靠的來源事件擷取、artifact 版本與評估對象的對應，以及來源 gate 與 KP 採用決策之間的界線。

最關鍵的不變量是：**拒絕某個 skill 修改時，保留診斷知識與驗證結果；來源系統接受某個修改時，KP 仍獨立決定是否採用。**

## 1. 研究與專案身分

| 對象 | 已核實的來源 | 這次可做的聲明 |
|---|---|---|
| WikiSkill 論文 | [arXiv:2608.27454v1](https://arxiv.org/html/2608.27454v1)，2026-08-27；作者 Liyan Tang 等，Google Research / Virginia Tech | 已讀方法、算法、artifact 描述與附錄介面；它目前是 preprint，沒有在本次查核中確認作者實驗程式的官方公開 repo |
| GoogleCloudPlatform/knowledge-compiler 的 WikiSkill | [固定 commit](https://github.com/GoogleCloudPlatform/knowledge-compiler/tree/ed9b6f137893aa6dbca294ed374799a4289f5bca)，2026-12-09 | 已檢查 Google org 下的實際實作並測試原始 deterministic helpers；這不等同論文作者的實驗程式 |
| 第三方同名 repos | kenhuangus/wikiskill、IvanLukianenko/WikiSkill 等 | 可作工程參考；不能因為名稱相同就標為原論文官方 code |
| WikiTrace | [論文](https://arxiv.org/abs/2611.14320)及作者連結的 [yukyeongleee/wikitrace](https://github.com/yukyeongleee/wikitrace)，head 已核為 `dc06570f2fc69e20d36fede62128a806e35edfcd` | 另一個 evidence-linked memory 方法；不要與 WikiSkill 混稱。本次僅作身分／來源連結對照，不作完整方法重現 |
| WikiSim | 精確名稱搜尋未確認與本題相符的近期 agent lesson 方法 | 保留為待確認名稱，不補造論文或 repo，也不把它當 WikiSkill 別名 |
| SkillOps | [arXiv:2605.13716v2](https://arxiv.org/html/2605.13716v2)直接連結 [Hik289/SkillOps](https://github.com/Hik289/SkillOps) | 屬 skill library maintenance 的不同 producer；本次確認身分，沒有把其 maintenance actions 誤算成 WikiSkill 的實測能力 |

作者個人頁的 WikiSkill 引用文字有另一個 arXiv 編號，但 PDF 連向 2608.27454，因此本文以 arXiv 論文本身的標題、作者與版本為準。

## 2. 論文可直接支持的 producer 邊界

WikiSkill 將 immutable raw trajectories、持續更新的 wiki、可執行 skills 分層。Wiki 的 pattern pages 描述失敗或成功策略，並保留演化歷史；skill 的 PURPOSE.md 連回促成修改的 patterns。每輪 proposer 只提出一個 skill 的新增或 patch。驗證評估候選 skill set；分數嚴格高於最佳值才保留，否則 skill 回退，wiki 不回退。outer harness 將提案、diff、分數及接受結果追加到 skill-impact.md。這些是 [論文 §3、Appendix A/E](https://arxiv.org/html/2608.27454v1) 的方法與介面描述。

對 KP 的含意是：同一輪應分別擷取 **pattern、skill intervention、evaluation**，不能只監看最後的 SKILL.md。Pattern 存續、來源 skill gate 結果、KP binding 是否啟用是不同狀態。

## 3. 已固定版本的程式實際做什麼

Repository：`GoogleCloudPlatform/knowledge-compiler`。

Commit：`ed9b6f137893aa6dbca294ed374799a4289f5bca`。

| 來源檔案 | 實際行為 | 對 producer adapter 的限制 |
|---|---|---|
| [skills/wikiskill/scripts/analyze_trace.py](https://github.com/GoogleCloudPlatform/knowledge-compiler/blob/ed9b6f137893aa6dbca294ed374799a4289f5bca/skills/wikiskill/scripts/analyze_trace.py) | 解析 transcript / error telemetry，從錯誤與明示 user correction 建立 diff-only proposals；輸出 proposal ID、類別、trigger count、sample evidence、guardrail 與 diff preview | 它是提案 helper。sample 字串不能取代完整 episode reference；`prop-001-*` 不能獨立作全域 identity |
| [scripts/wikiskill_eval.py](https://github.com/GoogleCloudPlatform/knowledge-compiler/blob/ed9b6f137893aa6dbca294ed374799a4289f5bca/scripts/wikiskill_eval.py) | 檢查候選 frontmatter、byte ceiling、wiki reference isolation，以及 required / forbidden text patterns；產生 report、decision 和 diff summary | 這是 deterministic document checks，不是任務 rollout 或真實成功率實驗。Assessment 必須標明 evaluator kind |
| 同一 evaluator 的 acceptance predicate | 不允許舊 pass case regression；候選改善可接受；候選與 baseline 都全過時，同分也可接受 | 與論文嚴格改善 gate 不完全相同，必須記錄 gate policy identity/version，不能只記 Accepted |
| 同一 evaluator 的 `apply_impact` 路徑 | 可選擇追加 impact ledger；未負責把候選 SKILL.md 部署到 active target | evaluation_completed、ledger_recorded 與 deployment_completed 必須分開 |
| [skills/wikiskill/SKILL.md](https://github.com/GoogleCloudPlatform/knowledge-compiler/blob/ed9b6f137893aa6dbca294ed374799a4289f5bca/skills/wikiskill/SKILL.md) | 將驗證通過的 diff 交予後續批准再套用；拒絕保留 baseline，保留 wiki 知識 | 來源 workflow 的批准／套用要求應由 adapter 讀取結果，不由 KP 匯入動作冒充完成 |

`latest_proposals.json` / `.md` 會被下次輸出取代。因此若 KP 要保存 producer 歷史，應在取得穩定來源 snapshot 後給予每次 run / iteration / artifact 獨立 identity，不可持續引用 mutable `latest` 路徑。

## 4. 原始函式離線檢查

保存路徑：`klip_v0_1/research_verification/producers/wikiskill/`。

已保存來源 manifest、原始檔案、Apache-2.0 LICENSE、測試腳本與結果。4 個 upstream blobs 的 Git SHA 全部相符。執行 evaluator 時使用原始 OKF parser 與原始函式，輸入為臨時 synthetic skill files；`apply_impact=False`，未執行安裝流程、模型或真實 vault 變更。

| 案例 | 觀察 |
|---|---|
| Baseline 與候選同分且全部 checks 通過 | ACCEPTED |
| 候選新增通過項，沒有 regression | ACCEPTED |
| 同分但仍有未通過項 | REJECTED |
| 2/4 → 3/4，但失去一個原本通過項 | REJECTED |
| Patterns 通過但候選含 wiki reference | REJECTED |
| 空 evaluation suite | REJECTED |
| 同工具的數字化錯誤訊息被正規化成同組 | 形成一個 proposal，保留 sample 文字；不保證它們是相同根因 |
| 9 次相同 user correction | `trigger_count` 回報 5，因保存 sample 上限為 5 |

8 個案例各重複 3 次，24 次一致重現。所有 evaluator 案例的 baseline、candidate、suite bytes 前後相同，也沒有新增 ledger；**這直接驗證 acceptance report 不等於實際套用**。

這些不是 24 個獨立 agent 效益試驗，也未測試 ledger 在並行 writer 下的原子性。原始 helper 的 `trigger_count` 不能當精確 exposure denominator 或 lesson 因果效果。

## 5. 建議的 KP producer adapter：擷取時點與輸出

下表是 **KP 新設計**；事件名是語意建議，並非聲稱 upstream 已存在同名 API。

| 擷取時點 | Adapter 讀取 | KP 應產生的內容 | 不應做的推論 |
|---|---|---|---|
| `episode.finalized` | Task / run identity、來源 actor/model、active skill-set digest、可觀察 action/output、task outcome | Evidence manifest／外部 trace references；可排入抽取佇列 | 單次錯誤即成為已證實 lesson |
| `wiki.pattern_snapshot_committed` | Pattern before/after snapshot、patch、相關 episodes、wiki compiler version | 新 LessonRevision candidate 或既有 lesson 的新 revision；整合粒度為一個條件化命題 | Markdown 檔名就是全域 lesson ID；source stable 就代表可跨 project 啟用 |
| `skill.proposal_finalized` | Proposal ID、目標 skill、parent artifact digest、完整 candidate artifact digest、diff、PURPOSE／pattern refs | Intervention artifact reference；必要時抽出一條帶條件的設計 lesson | 整份 SKILL.md 都是一條 lesson；沒有變更的 no_action 也新增 lesson |
| `evaluation.completed` | Baseline/candidate skill-set digests、suite/split、evaluator code/model/config、case results、budget、來源 gate policy | Assessment 或 validation report，明確連到受評 artifact 與候選 lesson | Pattern text check 就是真實 task success；分數可以分配到每個被引用 pattern |
| `source.gate_decided` | Accepted / Rejected 及完整理由、是否產生 rollback、impact record | 追加來源決策事實與 evidence；無論接受／拒絕均保留 | 來源 Accepted 自動讓 KP AdoptionBinding approved / active |
| `source.skill_deployed` | 實際 target artifact digest、部署 actor/time、批准／套用紀錄 | 真正套用事件與精確 artifact reference；必要時進入 KPI 觀察 | evaluator exit code 0 或 ledger 出現 Accepted 就等於部署完成 |

Producer submission 可以一次攜帶多個 atomic outputs，但每個 output 都必須有自己的 identity、完整來源聯集與粒度。Raw trace、整份 wiki、skill package 仍作 EvidenceRef／ArtifactRef，不直接塞成單一 lesson。

## 6. 最小來源契約

以下欄位應由既有 ProducerSubmission schema 或其 method extension 對應；名稱以最終 schema 為準。

1. **來源執行身分**：producer ID/type、adapter version、producer code revision、source run ID、source iteration ID、source event ID、workspace/project/app、source event time、ingested time。
2. **冪等性**：key 以 producer namespace + source event ID 建立；附 payload digest。相同 key、相同 body 是重送；相同 key、不同 body 是 conflict。不能拿提案排序編號充當全域鍵。
3. **Artifact 身分**：artifact kind、source URI、exact content digest、parent digest、snapshot／commit ID；patch 應同時連到 parent 與 materialized result。Missing parent 或 digest 不符時拒收或隔離，不能猜套用。
4. **抽取資訊**：source span／pattern key、extractor identity/version、candidate statement、recommendation、applicability、exceptions、limitations、motivating patterns。跨語言或重寫需建立新的 derived record，不遺失來源。
5. **評估資訊**：evaluation ID、baseline/candidate set digests、suite hash、split、evaluator identity/version、metric definition、case IDs、denominator、per-case outcomes、execution budget、wiki visibility/isolation configuration、gate policy identity/version、source gate decision/reasons。
6. **授權資訊**：source policy references、來源存取／分享邊界、衍生內容政策、需要重新授權的 dependencies。Producer 自報來源允許分享不會自動擴權。
7. **內容與變更結果分離**：candidate contents、assessment、source gate fact、deployment fact 各自可追溯；不得用單一 `status=accepted` 同時代表四者。

## 7. 版本與證據判斷

**LessonRevision 版本單位**是一個可檢驗、帶適用條件的命題；**skill artifact 版本單位**是具 digest 的 skill package；**evaluation unit** 是完整 baseline/candidate skill-set snapshot。三者可互相引用，但不能互換。

一個 single-skill atomic proposal 仍可能引用多個 wiki patterns。驗證改善支持該修改在記錄條件下的效果，不能直接證明每個 motivating pattern 都正確或具有獨立因果貢獻。

拒絕結果應依理由處理：

| 來源 gate 理由 | 建議 KP 表達 |
|---|---|
| JSON/frontmatter/digest/byte/isolation 不合法 | Validation failure；候選不進入自動供應 |
| 同分、未改善、資料不足 | 通常是 scoped inconclusive；不證明 lesson 永遠錯誤 |
| 相同環境與 protocol 下有明確 regression | 對該 intervention / target / revision 的反證；保留 uncertainty、sample size 與比較資料 |
| 來源接受候選 | 支持性證據或來源 gate fact；仍等待 KP 的當地採用政策 |
| 來源 rollback | Artifact 回退事件；保留拒絕經驗，且不物理刪除既有 evidence |

新的模型、harness、工具、dataset split 或 skill dependency 版本，均可能改變適用範圍。不能因來源 wiki 永久保存某次 rejection，就禁止所有未來情境再試；重試必須引用舊 evidence 並說明條件改變。

## 8. 最小驗收場景

WikiSkill adapter 至少應驗證以下情境，才能宣稱 producer 已接上：

- 一次失敗 episode → 一個 pattern candidate → 一個 skill proposal → 評估拒絕 → skills 保留 baseline，pattern 與 rejection evidence 仍在。
- 另一 proposal 通過來源 gate → KP 仍為 candidate / inactive；本地 policy actor 才能改 AdoptionBinding。
- 同一 source event 重送不產生第二份 revision／assessment；相同 event ID 換 body 產生 conflict。
- `latest_proposals.json` 被覆寫時，先前已匯入 snapshot 與 evidence refs 不變。
- Patch parent digest 過時時拒收；更新 producer 先 materialize 正確新 revision。
- 來源 only text-pattern evaluator 的結果不可被標為 task rollout success 或 controlled causal effect。
- Rejected/no-improvement 與 invalid-input 有不同 reason；不一律將 lesson 標為 false。
- source policy 撤銷後，原先匯入但仍含受限資訊的衍生 lesson 不能繼續被供應。

本次交付提供了方法對應、固定版本程式查核與 helper 反例；沒有宣稱上述 KP adapter 已對真實 WikiSkill workspace 部署。下一步可用 synthetic producer fixtures 驗收同一 ProducerSubmission ingress，再針對實際來源 harness 加入事件擷取。

## 9. 查核檔案與重跑

- `klip_v0_1/research_verification/producers/wikiskill/sources.json`
- `klip_v0_1/research_verification/producers/wikiskill/results.json`
- `klip_v0_1/research_verification/producers/wikiskill/verify_original_functions.py`
- `klip_v0_1/research_verification/producers/wikiskill/upstream/LICENSE`

```bash
python klip_v0_1/research_verification/producers/wikiskill/verify_original_functions.py
```

測試需要 Python；實際使用 Python 3.12.16。腳本先驗證 upstream Git blob hashes，再執行原始函式的 synthetic cases。`upstream/` 僅保存上述測試所需的固定來源，並保留原始版權與授權。
