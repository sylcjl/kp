# 應用場景原始記錄｜Agent 維護、LLM Wiki 客製與 Gating Policy

> Source: https://app.notion.com/p/4252cf37e09d81a19168dfea357d0382  
> Notion ID: `4252cf37e09d81a19168dfea357d0382` — Notion is authoritative.


## 記錄範圍

下文保留討論當時的原話，包含早期的 tenant、KB 與版本用語。現行模型已確認 Workspace 為租戶邊界。Resource Binding 將來源納入 Workspace 的 KB，App 可從中選用來源。資源模型見 [03.2 — Workspace 與知識資源綁定](../../03-knowledge-architecture/pages/03.2-workspace-與知識資源綁定.md)，交付分期見 [02.2 — Release Roadmap｜版本與交付範圍](../../02-product-definition/pages/02.2-release-roadmap-版本與交付範圍.md)。原始記錄的第 4 點為空白。

## 原始場景

> 1 知識管理除了人可以編輯之外，也可透過對應的 agent 協助，像是 weknora, nashsu的設定，但是誰可以編輯，誰只能讀取，可依據 tenant owner 設定。

> 2 llm wiki 可依據不同的需求進行客製化，例如如果application developer 覺得系統 default 提供的 llm wiki 不好用，可以提供多種建立方式，也有提供自行客製化的選項（應該是在wiki create／modify) 時可調整的。這件事情可行是因為有 tenant（workspace） 切分, 所以這件事情可以做到。只是還需要定義整個系統資料的架構，像是 tenant 可有自己的 kb (knowledge base), agents, owners, 但是我還沒想清楚他們的 application 以及 api 要怎麼管權線。之前有討論三層權限架構： tenant, resource owner, resource scope 需要調整嗎？

> 3 需要定義 knowledge 需要人review 的關鍵節點，要讓知識沉澱被管控，但不能很煩人，需要一定程度自動化，真的有需要時才讓人決定，Gating policy.

> 4

## 補充原始場景：從 KM 生成與使用 LLM Wiki

> 先定義目前的使用場景，使用者會從原本的KM系統上的資料轉換成 llm wiki, 透過 agent 進行查詢以及修改。此外，人會需要看到產生的 wiki，並且能搜索並修改。權限需求則有兩種，1. agent 能看到 application 下有設定的所有資料（might be multi spaces from source KM)；2. 呈1的場景，使用者只能看到他自己有權限的 KM space.

## 補充原始定義：七步工作流程與系統介面

<quote>



1. data source 是從 KM 串接，而且可能會擴增其他系統的資料
2. data pipeline
3. canonical data model
4. projection from canonical to knowledge type
5. knowledge type (RAG, llm wiki, KG)
6. knowledge serving (agent)
7. UI chat
</quote>

> 系統interface: GUI chat, Agent, knowledge API (5,6,7)

正式流程維護於 [04 — Platform Technical Architecture](../../04-platform-technical-architecture/README.md)；對外介面由 [08 — Agent & Knowledge Services](../../08-agent-knowledge-services/README.md)、[11 — UI/UX & Applications](../../11-ui-ux-applications/README.md) 維護。

## 補充原始定義：Quality Gating 與 Human Review

<quote>
啊，還有 quality Gating 環節跟 human review 也要加入

quality 在 canonical 環節需要，但目前還沒定義誰有權限處理。

而llm wiki 則是兩個都需要
</quote>

對應 [ADR｜KM 至知識服務的七步邏輯流程與介面邊界](../../91-architecture-decisions/pages/adr-km-至知識服務的七步邏輯流程與介面邊界.md)、[ADR（草案）｜依風險分流的知識發布 Gating Policy](../../91-architecture-decisions/pages/adr-依風險分流的知識發布-gating-policy.md)。

## 版本與資源關係補充（需求紀錄）

**歷史版本註記。** 下段保留早期規劃；「V2 提供編輯」已由 [ADR｜KM 至知識服務的七步邏輯流程與介面邊界](../../91-architecture-decisions/pages/adr-km-至知識服務的七步邏輯流程與介面邊界.md) 的版本調整取代。人員與獲授權 Agent 的基礎編寫已排入 [v1｜文字＋向量 Hybrid RAG 與可編修 LLM Wiki](../../02-product-definition/pages/v1-文字向量-hybrid-rag-與可編修-llm-wiki.md)。

決定：V1 不回寫 KM，但後續會有回寫；V1 交付可讀的 RAG、LLM Wiki 與 Hybrid，Wiki index traversal 可能是目前口語所稱 Light KG，實體／關係 KG 不納入。V2 提供編輯，候選修改機制可評估，參考其他系統。

產品想像：同一 Workspace（暫以有限的 Tenant 資料範圍理解）有多個 Application，每個 App 選擇範圍內需要的資料，一個 App 有多個 Wiki。每個 Wiki 是否預設啟用 Agent、Serving API 與 Chat、怎麼正式回饋，以及各系統與權限邊界仍需評審。見 [02 — Product Definition & Capability Architecture](../../02-product-definition/README.md)、[ADR（草案）｜Workspace／Application／Wiki 的服務綁定與統一回饋](../../91-architecture-decisions/pages/adr-workspace-application-wiki-的服務綁定與統一回饋.md)。

## 拆解後的文件入口

- [02 — Product Definition & Capability Architecture](../../02-product-definition/README.md)：跨版本使用情境（KP-UC-01 至 KP-UC-03）。
- [03 — Knowledge Architecture](../../03-knowledge-architecture/README.md)、[05 — Knowledge Processing & Transformation](../../05-knowledge-processing/README.md)、[06 — Knowledge Management](../../06-knowledge-management/README.md)、[11 — UI/UX & Applications](../../11-ui-ux-applications/README.md)：資源關係、Wiki 生成、協作編修及建立／修改操作。
- [07 — Knowledge Evolution](../../07-knowledge-evolution/README.md)、[08 — Agent & Knowledge Services](../../08-agent-knowledge-services/README.md)、[09 — Security & Governance](../../09-security-governance/README.md)：發布流程、服務介面與權限政策。

架構提案均待評審：[ADR（草案）｜Workspace 資源授權與 Application／Agent 身分](../../91-architecture-decisions/pages/adr-workspace-資源授權與-application-agent-身分.md)、[ADR（草案）｜LLM Wiki 生成設定的作用範圍與版本](../../91-architecture-decisions/pages/adr-llm-wiki-生成設定的作用範圍與版本.md)、[ADR（草案）｜依風險分流的知識發布 Gating Policy](../../91-architecture-decisions/pages/adr-依風險分流的知識發布-gating-policy.md)。

## 已取代的授權模型圖與部門映射

下列圖表保存 09.2 的早期設計，用來追溯為何改採單一 Workspace 邊界與 Resource Binding。現行角色與操作矩陣見 [09.2 — Workspace 隔離、資源角色與委派](../../09-security-governance/pages/09.2-workspace-隔離資源角色與委派.md)。

<toggle>
歷史模型（已取代）｜早期資產邊界與選用 Workspace 的圖表

下表與圖保留早期獨立 KB、Tenant 下另設 Workspace 的提案，供比較跨租戶處理重用的原始設計。現行設計依頁首的 Workspace KB 歸屬與 App 使用範圍說明。

| 維度 | 責任 | 不代表 |
| --- | --- | --- |
| Organization／Reuse Domain | 政策相容的處理重用範圍 | Tenant 互通或必須有組織管理 UI |
| Tenant | 資產、管理及授權隔離 | 物理資料庫或重複處理 |
| Workspace | Tenant 內候選管理分組 | 外部 KM Space |
| KB | 知識集合及資源授權目標 | 全部來源自動可讀 |
| Application／Serving Binding | 限縮來源與服務使用範圍 | 來源 ACL 或資產所有權 |
| Resource Owner | 主體對資源的管理關係 | 自動讀取、審核或發布 |
| Processing Artifact | 內部不可變處理結果 | 可直接授權或公開查詢的資產 |

```mermaid
flowchart TD
  O[Organization / Reuse Domain] -. policy .-> T1[Tenant A]
  O -. policy .-> T2[Tenant B]
  T1 --> K1[KB / Tenant Asset A]
  T2 --> K2[KB / Tenant Asset B]
  K1 --> R[Shared Processing Artifact]
  K2 --> R
  T1 --> W[Workspace optional]
  W --> A[Application]
  A --> S[Wiki / Serving Binding]
  A -. scoped reference .-> K1
```

圖中實線表示管理或資產參照，不表示授權繼承；虛線表示政策或範圍約束。共用 Artifact 不提供對外讀取入口。KB 已有集合語意，暫不另建 Collection；明確跨 Tenant 分享仍須另行核准接收方的資產參照與來源政策，不等同內容指紋相同。依 [ADR（草案）｜跨 Workspace 處理結果重用與獨立授權](../../91-architecture-decisions/pages/adr-跨-workspace-處理結果重用與獨立授權.md)。
</toggle>

<toggle>
歷史場景（已取代）｜早期部門映射假設

下段保留當時假設；部門映射依下一節的場景修正，Workspace 的現行定義見頁首。

依 [ADR（草案）｜Workspace 資源授權與 Application／Agent 身分](../../91-architecture-decisions/pages/adr-workspace-資源授權與-application-agent-身分.md) 已確認的場景前提，優先以部門管理的知識資產、企業群組與服務委派建模。建議 Tenant 作為部門級隔離的候選映射，Workspace 如有需要才作部門內專案或業務分組；Owner 為部門指定責任人或群組，而非私人資產所有權。個人身分仍用於操作授權及稽核，逐人來源 ACL 不因部門級場景而取消。個人 Workspace、私人 KB、個人自助分享不在現階段設計範圍。上述實體映射仍待評審。
</toggle>

