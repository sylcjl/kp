# ADR｜Python 後端、FastAPI 與 Deep Agents

> Source: https://app.notion.com/p/4262cf37e09d818d8fd7f0d8b59d5c1f  
> Notion ID: `4262cf37e09d818d8fd7f0d8b59d5c1f` — Notion is authoritative.


**Accepted｜2026-11-28**　適用於 Knowledge Platform。工程負責人待指派。

## 技術決策

- **後端語言採 Python，平台 HTTP API 使用 FastAPI。** 五人團隊熟悉 Python，可用同一套型別、測試工具和維運經驗交付上傳、作業查詢及知識讀取。
- **KP 自行開發的 Agent 使用 Python 的 Deep Agents（****<code>deepagents</code>****）。** v0.5 的既有 Agent 依現行授權查頁、讀頁與解析引用。外部呼叫者可依服務契約使用自己的框架。[08.2 — 服務介面與呼叫者契約](../../08-agent-knowledge-services/pages/08.2-服務介面與呼叫者契約.md)
- **長時間業務流程沿用 Temporal。** 匯入、Canonical 品質檢查、Wiki 生成、適用審核與發布由既有固定流程協調。Wiki 生成器依既有輸入輸出契約接入。採用 Deep Agents 的實際功能依各版交付範圍。[05.4 — LLM Wiki Generate Profile 與重建](../../05-knowledge-processing/pages/05.4-llm-wiki-generate-profile-與重建.md)

## 取捨與容量驗證

原設計已選 Temporal，後端語言、Web 框架與 KP 自建 Agent 框架於本次定案。Go、Rust 曾列入候選。採 Python 能沿用團隊經驗，但尖峰容量仍需用實際資料驗證。建議將線上 API 與背景 Worker 分開配置資源，以批次上傳、解析與生成同時發生時的授權查頁延遲、吞吐及排隊時間驗證。若量測指向個別元件的 CPU 或傳輸成本，再針對該元件比較方案。[04.3 — 部署、儲存與可靠性](../../04-platform-technical-architecture/pages/04.3-部署儲存與可靠性.md)

## v0.5 通訊建議（Proposed）

平台自有業務介面建議沿用 HTTP 與 OpenAPI 3.1，檔案以二進位傳送，結構化欄位依 API 契約驗證。Temporal Client 和 Worker 透過官方 SDK 使用 Temporal 自帶的 gRPC API，Worker 從 Task Queue 取得工作。建議先沿用 SDK 可交換的資料型別，並保持欄位相容。公司授權服務若提供 gRPC，介接時沿用服務方的契約。自訂 <code>.proto</code> 可等到有具體的獨立服務、消費端需求或經量測的傳輸瓶頸時再評估。此段為介面建議，尚待確認。[05.1 — 來源 Connector、匯入與同步](../../05-knowledge-processing/pages/05.1-來源-connector-匯入與同步.md) · [Temporal 通訊協定](https://docs.temporal.io/self-hosted-guide/server-frontend-api-reference) · [Deep Agents Python SDK](https://docs.langchain.com/oss/python/deepagents/overview)

