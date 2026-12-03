# ADR（草案）｜雙授權模式、Serving Grant 與 Owner 治理視圖

> Source: https://app.notion.com/p/42b2cf37e09d813da591e4e41825fb05
> Notion is authoritative. Synced: 2026-12-03.

**狀態：Proposed｜2026-12-03。** 使用者要求記錄雙授權模式與 Owner 治理視圖需求；是否允許向無原始 KM Read Permission 的受眾供應知識，仍須公司與來源授權權責方正式確認。未取代既有 Confirmed ADR，未新增交付版本。

## Executive Summary

在 Serving-first 模型下，保留 User-level（依終端使用者的現行來源 ACL），新增候選 Application-authorized（依來源權責方獨立核准的知識供應權及指定受眾）。既有 Application-level 共同讀權在語意上仍屬來源 ACL 模式，可候選改稱 Common Audience Optimization；不是新模式。授權策略在 Create Serving Binding 時選擇，Activate 時驗證及核准，Runtime 僅執行有效 revision，不允許 User 或 Agent 依拒絕結果切換至較寬鬆的模式。

同時需要可追溯、可回收的 Owner 視圖：Source Space Owner 從來源往下游查 Workspace、KB、Wiki、App、Serving Binding、受眾、公開／限制狀態及撤銷影響；Workspace Owner 從自身隔離區往下管理來源、資產及 App 服務。兩者共用完整 Lineage、有效 Binding、Grant、policy revision 與授權稽核，不另建 ACL 權威。詳細治理規格與卡片式圖見 [09.5 — 治理權限、稽核與保留](https://app.notion.com/p/4252cf37e09d8116b2e6e69a72c102b4)。

## Context / Alternatives

現行 [ADR｜Wiki 資產解耦與 Source ACL Serving Strategy](https://app.notion.com/p/4282cf37e09d81c9a1f5cb72fba7c451) 已確認原生 KM ACL、User-level 預設、Application-level 共同讀權、不另設 Publication Grant。[ADR｜Serving-first 資源綁定與 Derived App Knowledge Scope](https://app.notion.com/p/42a2cf37e09d81fea4dee25f7bdb225c) 已確認 Serving Binding 分型、Derived App Scope 不擴權。新的業務需求是使用者可由受控 App 取得核准知識，即使無原 KM Space 直接 Read。這不是共同讀權最佳化，須另獲授權供應依據。若公司不允許轉授或資料衍生供應，本案不成立，原模型不變。

比較：A 全平台僅 User ACL（保守且易驗證，但不能滿足上述新需求）；B 整個 App 使用服務帳號直接讀／轉發（缺少受眾及輸出政策，不採）；C 按 Serving Binding 分型且有獨立有效 Serving Grant（建議），可讓同一 App 的不同服務採不同策略；初期 UI 可限制一 App 一種模式，資料契約預留 Binding-level，但混合模式交付待排。

## Proposed decision / contracts

| 層級 | 責任與限制 |
| --- | --- |
| KM Space / Source authority | 原始 ACL、來源政策及合法處理／供應權威。Source owner 不一定有轉授權限；指定角色由公司確認。 |
| Workspace Resource Binding | Workspace 獲准使用來源的上限；不授予個人 ACL，也不隱含對無來源讀權者的供應權。 |
| Application | 使用入口、受眾及可選預設策略；公司 PDP 決定操作／使用權，不等於內容讀權。 |
| Serving Binding | 明確 target、version/profile、ceiling、audience、authorization mode、policy revision；配置、啟用、切換各自驗權。 |
| Knowledge Serving Grant（候選） | 可信核准允許特定 App／Binding 對指定受眾供應特定來源／資產版本及輸出；可由公司 PDP／來源核准系統保存或驗證，不預設 KP 建第二套 ACL。 |
| KP PEP | 每次選定 Binding 獨立執行現行授權；未知、失效、超出用途或輸出政策即拒絕。Derived App Scope 只是盤點聯集。 |

```mermaid
flowchart TD
 A["Create Serving Binding: target / ceiling / audience / mode"] --> M{"Authorization mode"}
 M -->|"User-level (default)"| U["Validate config and current source ACL contract"]
 M -->|"Application-authorized (proposed)"| G["Source authority / corporate policy: independent Serving Grant"]
 U --> V["Activate validated Binding revision"]
 G --> V
 V --> P["Runtime PEP: selected binding only"]
 P --> W["Wiki release / actual lineage"]
 P --> R["RAG KB / explicit selection / placement"]
 P --> D["Deny: no fallback or runtime privilege escalation"]
```

User-level：入口及 App 使用權、有效 Workspace Binding、所選 Serving Binding ceiling、合法 target 範圍、subject current ACL、適用委派及政策交集；Wiki 逐頁完整依賴，RAG 逐候選。Common Audience Optimization 仍須證明全部受眾對全部實際來源有共同現行讀權；證明失效先限制供應。

Application-authorized：入口及 App 使用權、受眾資格、有效 Workspace Binding、該 Binding ceiling、獨立有效 Serving Grant、當前 app/service 執行授權、完整實際依賴、用途及 output policy 全部成立；不再強制 subject 持 KM Read，僅對合法供應目標生效，不授予直接 KM、Canonical、附件或原文讀權。多來源 Wiki 或答案的每個必要依賴都須被有效供應依據覆蓋；不可用 Prompt 當安全邊界。可允許的來源範圍／資產、精確 release 或受控版本策略、受眾、read/query/reference/export、用途、允許輸出類型、政策、核准證據、期限及撤銷 revision 為候選 Grant 契約。服務帳號讀權本身不代表有權轉授；公司政策或來源禁止供應時一律拒絕。原文／附件／跨渠道引用另驗獨立授權；外部匿名公開另需公司明確允許與指定核准，不能將全公司可讀等同公眾可讀。

## Owner governance requirements

Source owner view：My Source Assets / Used by Workspaces / Downstream Knowledge Assets / Applications & Serving / Audience & Exposure / Approval & Revocation / Audit。能查到誰申請、來源哪些資料被實際依賴、誰可供應、有效及失效狀態、受影響版本與服務；區分 configured / active / actually used（實際用量需可信 telemetry）、來源 ACL 與下游供應受眾、公開與限制。跨區 metadata discovery 只提供有權治理本 Space 的必要摘要，不授予其他 Workspace 的私有內容或全量關係資料。

Workspace owner view：My Applications / Source Spaces & approvals / KBs / Wiki versions / Serving Binding policies / Audience & Exposure / Review & Revocation / Audit。只能管理自身 Workspace、申請新增來源、限制用途、配置及撤回自身服務／Binding；不能修改 KM ACL、替來源核准 Grant 或影響他區。App Owner 可管理獲委派 App，但不能自行批准擴權。

撤銷要分清 KM 個人／群組 ACL、Workspace Source Binding、Application 使用權、Serving Grant、Serving Binding／版本與全域來源政策／刪除。先執行拒絕屏障、失效決策／快取及對應入口，後追蹤影響、必要時重建、退役及清理，不能等待索引重建。撤回已輸出的資料無法保證；稽核與通知不能取代存取阻斷。對 Mode B，個人失去 KM Read 不必然停止核准供應，但若來源政策、受眾資格、service identity 或 Grant 失效則停止。來源權威的事件傳播、一致性期限與緊急停供契約待定。

## Reference design（前次研究記錄）

- [Microsoft Graph Permissions Overview](https://learn.microsoft.com/en-us/graph/permissions-overview)：Delegated / application permissions 是執行身分參考，不是任意資料轉發許可。
- [Copilot Studio authentication governance](https://learn.microsoft.com/en-us/microsoft-copilot-studio/configure-no-maker-authentication)：End-user / maker-provided credentials 的管理控制；KP 不建議長期使用個人 maker 憑證。
- [BigQuery Authorized Views](https://cloud.google.com/bigquery/docs/authorized-views)：可授權 View 而不授底層 Dataset 直接存取；Wiki 是生成資產，仍需內容與完整依賴驗證。
- [Power BI Embedded for customers](https://learn.microsoft.com/en-us/power-bi/guidance/powerbi-implementation-planning-usage-scenario-embed-for-your-customers)：App owns data 的服務身分與受眾／資料限制參考。

## Landing / Acceptance / Open

建議先以版本化 Wiki 做 POC；Application-authorized RAG（文件片段／原文風險）另做受控資料集合與輸出政策驗證。兩種模式可共用資料表示，但每個 Binding 的候選及快取、授權 context 與回答必須隔離。不得因 User-level 被拒就自動以 App 模式重試；策略變更建立候選 revision，重新核准後才 activate，失效前不能自動擴權。初期不強制獨立微服務。

驗收方向：相同 App 受眾與同一來源，User-level 依不同個人 ACL 產生不同結果；有合法 Grant 的 Mode B 才可供無直接 KM Read 的合格受眾；無 Grant、未知 Lineage、跨區、過期、失效、超出輸出政策、latest 新增來源、模式旁路均拒絕；來源 owner／workspace owner 視圖反映實際依賴及授權現況，撤銷後命中 Reader／Agent／API／Reference／快取與長任務不得繼續供應失效資料，其他合法服務不受影響。

待確認：公司是否允許轉授、誰有供應核准權、source policy 與 Grant 權威、專用服務身分、ACL 同步／事件／一致性、Wiki 與 RAG 安全資料粒度、受眾與輸出限制、Owner 跨 Workspace metadata 可見性及 KM 原生 UI 整合。Owner Dashboard、Grant lifecycle、mixed mode 等列 [02.2 — Release Roadmap｜版本與交付範圍](https://app.notion.com/p/4252cf37e09d81138f80df295808b3bc) 未定版 Backlog；畫面入口見 [11.5 — Information Architecture 與 Screen Inventory｜GUI 全平台畫面清單](https://app.notion.com/p/4282cf37e09d819693b7d4ac24162f94)。不改現行 v0.5／v1／v2 承諾；在正式採用前維持既有不新增 Publication Grant 的 Confirmed 規則。