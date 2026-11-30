# ADR｜Workspace Knowledge Base 歸屬、來源綁定與 App 使用範圍

> Source: https://app.notion.com/p/4262cf37e09d81569409f4168eefb8ea  
> Notion ID: `4262cf37e09d81569409f4168eefb8ea` — Notion is authoritative.

**部分取代（2026-11-30）：** 本頁 Workspace 擁有多個 KB、同區 App 多 KB 選用與查詢能力仍有效。Resource Binding 直接指向 KB 的定義已被 [ADR｜平台共用 Canonical 與 Workspace Source Scope 授權](adr-platform-canonical-workspace-source-scope.md) 取代：Workspace 先申請來源範圍，核准後 Binding；KB 僅選用有效 Workspace Source Scope。以下原始段落保留決策歷史，衝突處以新 ADR 為準。



## 決策與理由

**Confirmed · 2026-11-28**　每個 Workspace 可擁有多個 Knowledge Base（KB），每個 KB 歸屬於一個 Workspace。Resource Binding 是把選定來源納入指定 KB 的配置動作。同一 Workspace 的 Application 可選用一個或多個 KB，並於一次查詢中檢索其選用的 KB。跨各 KB 選用的來源範圍合稱 App Knowledge Scope。

本決策取代先前將 KB 定義為 App Knowledge Scope 的段落。原決策關於 Workspace 隔離、App 服務綁定與 Wiki 發布的各項狀態仍依原頁維護。[ADR（草案）｜Workspace／Application／Wiki 的服務綁定與統一回饋](adr-workspace-application-wiki-的服務綁定與統一回饋.md)。

## 從來源到應用

| 概念 | 語意 |
| --- | --- |
| Workspace Knowledge Base | Workspace 所擁有的知識來源集合。同一 Workspace 可分別管理多個 KB，各自記錄所收錄來源及其版本沿革。 |
| Resource Binding | 有權者將特定來源納入指定 KB 的配置動作。設定結果可回答「哪一個 Workspace 的哪一個 KB 收錄了這個來源」。 |
| App Knowledge Scope | App 在所屬 Workspace 選用的 KB，以及在各 KB 選用的來源範圍。一次查詢可涵蓋多個已選 KB。從 App 移除一個 KB 或來源，只改變該 App 的選用設定。 |
| Wiki／RAG | 依所選範圍和實際授權生成 Wiki 或建立檢索表示。是否已匯入、已建索引或已發布，各依作業與資產版本判定。 |

## 同一 Workspace 內的跨 KB 查詢

例如，「設備維護」Workspace 有「設備規範 KB」與「維修案例 KB」。維護者將核准手冊納入前者、將維修紀錄納入後者；「點檢助手」App 選用這兩個 KB。使用者只需問一次「B 型泵浦振動超標時，手冊要求先做什麼？過去的案例如何處理？」。

| 查詢者與範圍 | 預期可觀察的行為 |
| --- | --- |
| App 已選兩個 KB，查詢者有權讀取兩份相關文件 | 同一次查詢可取回手冊程序與過往案例，各筆證據能查回實際來源版本及位置。 |
| 同一 App、同一問題，查詢者只可讀規範 | 可用有權的規範回答程序。受限案例的標題、摘要、內容及引用均不能進入回答。混合內容只有在可安全分離時才可部分供應。 |
| App 取消選用「維修案例 KB」 | 後續透過該 App 查詢時選用範圍只含「設備規範 KB」。「維修案例 KB」及其來源仍由原 Workspace 管理。其他 Workspace 的 KB 均在這次查詢範圍之外。 |

這些案例描述能力與驗證方式；納入哪一版正式驗收仍待版本規劃。

## 分期、授權與待決項目

v0.5 在既有 Workspace 下以預配置的 KB 來源和固定 App 範圍驗證 Wiki 試點。v1 的 App 設定頁允許維護者在 Workspace KB 可用的同一 KM 來源內增刪 Space，儲存並核對 App 生效範圍。App 調整來源的權限與 Workspace 納管來源的權限可分別判斷。既有來源 ACL、背景委派與撤權規則仍適用。同一 KM 的多個 Space 是外部來源配置。單次查詢多個 KB 是已確認的 App 能力，對應交付版本與正式驗收時點待排。Workspace KB 自助管理頁也另行排期。

先前列為待決的 Workspace／KB 數量關係已確認為一對多。Workspace 繼續作為管理與隔離邊界，系統須能區分查詢涉及的 Workspace、KB 與 App 選用範圍。KB 成員關係及 App 選用關係均不授予文件讀權。

**Proposed**　03.2 的 DP-02 已提出四張候選表與實體 ER 圖。每筆 App 的來源選用同時參照「此 App 已選該 KB」及「此 KB 已收錄該來源」，兩組外鍵皆包含 Workspace。KB 的對外識別格式、實體表與鍵值定案、正式 migration 及目標資料庫驗證仍待工程評審。

**Open**　查詢與管理 API、管理介面、跨 KB 檢索的實作及交付版本待決。

[03.2 — Workspace 與知識資源綁定](../../03-knowledge-architecture/pages/03.2-workspace-與知識資源綁定.md)　[02.2 — Release Roadmap｜版本與交付範圍](../../02-product-definition/pages/02.2-release-roadmap-版本與交付範圍.md)　[09.2 — Workspace 隔離、資源角色與委派](../../09-security-governance/pages/09.2-workspace-隔離資源角色與委派.md)

