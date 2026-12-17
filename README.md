# Knowledge Platform — Notion Mirror

> **Canonical source / 唯一正式來源：** [Knowledge Platform on Notion](https://app.notion.com/p/4252cf37e09d8157a41ecf215e60da38).  
> **GitHub role:** read-only Markdown mirror for version control, offline review, coding assistants and code review. Do not edit this copy as a source of product decisions.

## 開始閱讀

- [完整 KP 文件索引](docs/00-kp-index.md)
- [產品與版本規劃](docs/02-product-definition/README.md)
- [L1–L5 Capability Architecture｜主管報告主視覺](docs/02-product-definition/pages/02.1.a-l1-l5-functional-capability-stack-business-view.md#0-executive-capability-architecture主管報告主視覺2026-12-02)
- [研究論文庫](docs/90-research/papers/README.md)
- [業界與工程研究](docs/90-research/industry/README.md)
- [Knowledge Factory 研究](docs/90-research/pages/knowledge-factory-kp-企業知識生產-curator-與演進閉環.md)
- [架構決策紀錄（ADR）](docs/91-architecture-decisions/README.md)

## RAG 選型研究（Proposed）

- [Executive Summary](docs/90-research/pages/rag-storage-retrieval-candidates.md#executive-summary)
- [完整候選報告與 Mermaid 圖](docs/90-research/pages/rag-storage-retrieval-candidates.md)
- [12 種候選架構圖集](docs/90-research/assets/rag-architecture-atlas.svg)
- [Proposed ADR](docs/91-architecture-decisions/pages/adr-rag-source-aware-partitioning.md)

> 本次公開 repo 同步由維護者明確授權；不修改下方一般同步政策。

## 成熟平台架構哲學研究（Proposed）

- [Executive Summary](docs/90-research/pages/platform-design-philosophies-splunk-palantir.md#executive-summary)
- [Splunk、Palantir Foundry 與其他系統完整報告](docs/90-research/pages/platform-design-philosophies-splunk-palantir.md)

## Lessons 經驗管理與精簡驗證（Proposed）

- [主管版：價值、試點範圍與決策依據](docs/90-research/pages/lessons-executive-brief.md)
- [Lessons 協議與 Context Composer 完整提案](docs/90-research/pages/lessons-protocol-context-composer.md)
- [可重跑的精簡驗證套件](docs/90-research/experiments/klip-minimal/README.md)
- [完整 reference 與官方研究原碼核對](docs/90-research/experiments/klip-reference/README.md)
- [Proposed ADR](docs/91-architecture-decisions/pages/adr-lessons-context-consumption.md)

本次包含實際文件、程式、結果與歷史反例；原生來源接入、模型效益及多程序 runtime 協調仍未驗證。

- [Harness² 原生 Lessons：實跑轉換與可重跑證據](docs/90-research/experiments/harness2-conversion/README.md)

## Agent Evolution 主管簡報（Proposed）

- [三個核心、Human Gating 與 Benchmark Datasets 的完整說明](docs/90-research/pages/agent-evolution-governed-stages.md)
- [三頁可編輯 PPTX](docs/90-research/artifacts/Agent_Evolution_Governed_Stages.pptx)
- [Day 0–2 主圖](docs/90-research/assets/knowledge-evolution/Agent_Evolution_Governed_Stages.png)

本視圖來自 Agent Self-Evolution × Harness² 的指定 Notion 章節，保留 Proposed / Experimental 狀態。

## Documentation

| Volume | Topic |
| --- | --- |
| [01](docs/01-platform-strategy/README.md) | Platform Strategy & Foundation |
| [02](docs/02-product-definition/README.md) | Product Definition & Capability Architecture |
| [03](docs/03-knowledge-architecture/README.md) | Knowledge Architecture |
| [04](docs/04-platform-technical-architecture/README.md) | Platform Technical Architecture |
| [05](docs/05-knowledge-processing/README.md) | Knowledge Processing & Transformation |
| [06](docs/06-knowledge-management/README.md) | Knowledge Management |
| [07](docs/07-knowledge-evolution/README.md) | Knowledge Evolution |
| [08](docs/08-agent-knowledge-services/README.md) | Agent & Knowledge Services |
| [09](docs/09-security-governance/README.md) | Security & Governance |
| [10](docs/10-operations/README.md) | Operations & Administration |
| [11](docs/11-ui-ux-applications/README.md) | UI/UX & Applications |
| [12](docs/12-engineering-implementation/README.md) | Engineering & Implementation |
| [90](docs/90-research/README.md) | Research & Reference |
| [91](docs/91-architecture-decisions/README.md) | Architecture Decisions (ADR) |
| [92](docs/92-working-notes/README.md) | Working Notes & Open Questions |
| [93](docs/93-writing-guidelines/README.md) | KP Agent 書寫規範（中文版） |

## Sync policy

- **One-way:** Notion → GitHub. Revisions and decision authority remain in Notion.
- **Scope:** the KP root, 01–12, 90–93, child pages, release work packages, research database items, and available textual content.
- **Status matters:** *Confirmed*, *Proposed*, *Open*, *Assumption*, *Experimental*, and *Deprecated* remain distinct. Mirroring a page never approves its recommendations.
- **Traceability:** each mirrored file contains its original Notion page URL and ID; supporting references retain links.
- **Privacy:** this repository must remain **Private**; re-check visibility before every bulk sync.
- **Re-sync:** update pages by their source Notion page ID. Preserve files not explicitly managed by the mirror; never force-push.

This directory is a documentation mirror, not the runnable platform implementation.

