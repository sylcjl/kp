# ADR（草案）｜跨 Workspace 處理結果重用與獨立授權

> Source: https://app.notion.com/p/4252cf37e09d815aba3fd0d64a2dc63f  
> Notion ID: `4252cf37e09d815aba3fd0d64a2dc63f` — Notion is authoritative.

**部分取代（2026-11-30）：** [ADR｜平台共用 Canonical 與 Workspace Source Scope 授權](adr-platform-canonical-workspace-source-scope.md) 確認 Canonical 為平台共用資產，不再以各 Workspace 獨立持有 Canonical 或跨區 Canonical 共用僅是遠期提案為前提。Workspace 各自申請核准 Source Scope、獨立授權與撤權；本頁其餘處理 Artifact 的共享政策、政策相容性與回收條件仍是待評審提案。Source Version / Raw Storage 實體模型另議。原 v0.5 不跨區重用處理結果是版本歷史，不否定目標 Canonical 共用模型；具體共用驗收版本待排。



## 名詞與分期修正

**Confirmed。** Workspace 是隔離單位。每個 Workspace 各自登錄來源、版本、資產參照與授權。v0.5 不跨 Workspace 去重或共用處理結果。**Proposed。** 以下集中記錄日後受政策約束的重用條件，v2 或更後續才評審，尚無交付承諾。原題「跨 Tenant 處理結果重用與獨立授權」沿用 tenant 的架構語意。早期的 MVP 跨區試行時程已被取代（Superseded）。

**狀態：Proposed（待架構評審，未定案）**  
**ADR 編號／Decision Owner：待指派**

## 背景與範圍

KP 希望同一份資料不必為每個 Workspace 重複解析、切塊或產生 Embedding。難點是來源、保留政策及可見範圍可能不同：即使兩份內容完全相同，Workspace A 的授權也不能讓 Workspace B 取得內容或得知 A 的資料存在。本 ADR 只定義處理結果的重用條件、讀取邊界與撤權語意，不決定資料庫、索引產品或跨 Organization 共享政策。

## 建議決策

採用 **「受管控範圍內共用 Artifact，Workspace 各自持有資產與授權」**。後續試行限政策明確允許且條件相容的同一 Organization。Organization 是候選重用邊界，不代表其下 Workspace 自動互通。來源條款、資料分類、駐留、加密或刪除義務不相容，或無法確認時，回退到各 Workspace 獨立處理。

- **Workspace 資產參照／Source Version：** 每個 Workspace 保留獨立資產、來源、版本、適用政策與來源沿革。Workspace 只能看見自己的參照與來源。
- **Processing Artifact：** 平台內部保存不可變的處理結果。只有在重用範圍、內容指紋、處理階段及版本、設定與所有影響輸出的輸入均相容時，才重用同一 Artifact。指紋與 Artifact ID 不作為 Workspace 對外的查詢鍵，也不代表權限。
- **Asset → Artifact 參照：** 各 Workspace 資產版本獨立關聯 Artifact。平台透過冪等的處理鍵與原子提交避免併發上傳產生多份有效結果；暫時性失敗仍可重試。含 Workspace 私有標註、提示詞、受限來源或不同處理設定的產物，不進入共用範圍。

## 授權與撤權

- **只透過 Workspace 資產參照提供讀取。** 由平台 PEP 依公司 PDP 的結果檢查主體、Workspace、資產與操作；若來源仍有約束，必須一併滿足。Artifact 不提供可繞開授權的直接讀取路徑。搜尋與檢索應在各 Workspace 的授權範圍內選取候選，且在輸出內容前檢查資產授權；摘要、引用、結果數及 Agent 回傳都不應揭露未授權資產。
- **先阻斷讀取，再非同步清理。** A 被撤權時，先建立可觀測的授權新狀態；只有在撤權已生效、各讀取路徑不再採用舊允許決策後才回報完成。完成後的新請求、分頁、重試與後續串流輸出不得沿用舊權限。查不到足夠新的授權狀態時拒絕讀取。索引、快取及可撤銷下載連結的清理不得成為阻斷存取的前提；後續試行只發放可在撤權後阻擋新讀取的連結。已送達外部的資料無法回收，本 ADR 不承諾回溯撤回。
- **撤權與刪除分開。** A 撤權不影響 B 的有效資產與參照，也不必刪除 Artifact。A 的資產刪除則移除 A 的參照及其專屬投影。共享 Artifact 只在沒有有效參照，且保留、刪除政策允許時回收。若某來源要求刪除所有衍生物，事前應判定為不可重用，不能事後僅靠引用計數處理。

## 選項與取捨

| 選項 | 優點 | 取捨 |
| --- | --- | --- |
| 各 Workspace 獨立處理 | 撤權、刪除及稽核較單純 | 重複算力與儲存；保留為回退方案 |
| 受管控範圍重用 Artifact，授權各自獨立（建議） | 節省重複處理，保留各自的來源與權限 | 增加參照一致性、撤權可見性、索引與回收管理成本 |
| 全域按內容指紋共用 | 重用範圍最大 | 跨組織政策與內容存在性風險難以控制；不列入後續試行提案 |

## 後續提案的驗證情境｜A、B 共用結果後撤銷 A

1. **重用成立：** A、B 上傳內容相同且政策相容的來源，用同一版本及設定併發處理。平台只提交一份有效 Artifact，建立兩個獨立的 Workspace 資產參照。兩方各自只能看見自己的來源、資產與版本。
2. **先暖快取再撤權：** 先讓 A、B 走過搜尋、詳情、下載、API／Agent Retrieval。撤銷 A 測試主體的存取且確認無其他有效授權，記錄撤權完成時間。完成後 A 必須無法取得內容、摘要、引用或暴露命中的資訊；舊分頁、已暖快取及撤權前啟動但尚未輸出的結果也要驗。B 的有效讀取及引用不受影響。
3. **落後或不可用不放行：** 模擬索引仍有 A 的舊投影，或 PDP／權限狀態無法確認新鮮度。相關讀取不得以舊的允許結果放行。稽核要能判斷撤權及拒絕原因，不記錄未授權內容。
4. **隔離與回收：** 政策不相容時，即使位元或指紋相同也不重用。另在移除 A 的資產參照後確認 B 仍可讀取；最後一個有效參照移除後，再依保留條件驗證回收。

## 待評審

- **Open：** 首批允許重用的資料分類、來源類型及 Organization 邊界；具特殊刪除義務的來源如何識別。
- **Open：** 公司 PDP 可提供的撤權一致性合約；撤權完成的判定與延遲上限、授權不可用時的行為，以及索引過濾與結果快取的實作方式。
- **Open：** 首批納入的處理階段與重用收益。PoC 記錄處理次數、重用率、撤權完成延遲，以及各讀取路徑的測試結果。

## 相關章節

[03 — Knowledge Architecture](../../03-knowledge-architecture/README.md) 定義身分、來源沿革與參照；[09 — Security & Governance](../../09-security-governance/README.md) 定義授權、新鮮度與保留政策。[05 — Knowledge Processing & Transformation](../../05-knowledge-processing/README.md) 落實重用鍵與冪等；[06 — Knowledge Management](../../06-knowledge-management/README.md) 落實參照生命週期；[08 — Agent & Knowledge Services](../../08-agent-knowledge-services/README.md) 落實讀取及引用邊界。

來源：[KP Blueprint — Volume Boundary Audit v0.1](../../92-working-notes/pages/kp-blueprint-volume-boundary-audit-v0.1.md)、[Knowledge Platform — Architecture & Capability Consolidation v0.1](../../92-working-notes/pages/knowledge-platform-architecture-capability-consolidation-v0.1.md)。

