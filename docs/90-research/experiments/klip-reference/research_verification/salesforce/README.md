# Salesforce Agent Context SDK：消費端契約核對

核對日期：2026-12-09。限定範圍：官方SDK的請求、回應與framework adapter；沒有研究或重現Salesforce私有server。

## 官方對應與版本

Salesforce的 [Agent Memory in Data 360官方開發文件](https://developer.salesforce.com/docs/data/agentic-memory-context/guide/agentic-memory-context-home.html) 直接把「GitHub: Agent Context SDK」連到 [salesforce-misc/agent-context-sdk](https://github.com/salesforce-misc/agent-context-sdk)。

固定HEAD：`63973edc49f9f5374ba6976decd0e00fe789e4be`，commit時間 `2026-12-09T05:35:06Z`。官方文件目前使用 Agent Memory，註明原名Agent Context Engine。

這個repository可公開閱讀，但 [LICENSE.txt](https://github.com/salesforce-misc/agent-context-sdk/blob/63973edc49f9f5374ba6976decd0e00fe789e4be/LICENSE.txt) 是Salesforce Public Code License／專有條款，不是MIT或Apache；此審查不將它分類為OSI開源。這份交付只有來源manifest與分析，不複製上游程式碼。

## 已核對的實際SDK契約

| 機制 | 固定程式來源 | 已讀到的實作 |
|---|---|---|
| Default GetContext | [retrieval.py](https://github.com/salesforce-misc/agent-context-sdk/blob/63973edc49f9f5374ba6976decd0e00fe789e4be/src/agentic_context/retrieval.py#L396-L419)、[共用body](https://github.com/salesforce-misc/agent-context-sdk/blob/63973edc49f9f5374ba6976decd0e00fe789e4be/src/agentic_context/retrieval.py#L1427-L1445) | POST `/api/v1/agentic/context`；body只有conversation_id、owner_id、agent_id、owner_type。dataspace另走`ctx-dataspace-ds_name` header。同步／非同步client共用body建構。 |
| LangGraph request binding | [retrieval_node.py](https://github.com/salesforce-misc/agent-context-sdk/blob/63973edc49f9f5374ba6976decd0e00fe789e4be/adapters/langgraph/src/agentic_context_langgraph/retrieval_node.py#L221-L259) | 從state/config取owner與session，缺任一就不發retrieval；回應再轉graph state delta。Exception記錄後回空delta，避免中斷agent turn。 |
| LangGraph response normalization | [retrieval_normalize.py](https://github.com/salesforce-misc/agent-context-sdk/blob/63973edc49f9f5374ba6976decd0e00fe789e4be/adapters/langgraph/src/agentic_context_langgraph/retrieval_normalize.py#L139-L243) | 依序呈現summary、conversation_summary、userContext facts。fact type與numeric confidence是annotation。可選text/type去重與urgent排序，預設保持server順序。 |
| 不重複累積context | [context_to_system_message](https://github.com/salesforce-misc/agent-context-sdk/blob/63973edc49f9f5374ba6976decd0e00fe789e4be/adapters/langgraph/src/agentic_context_langgraph/retrieval_normalize.py#L210-L243) | 預設SystemMessage使用穩定ID `agentic-memory-context`，由LangGraph add_messages替換舊版本。空payload沒有message。 |
| OpenAI框架instruction assembly | [adapter.py instructions_provider](https://github.com/salesforce-misc/agent-context-sdk/blob/63973edc49f9f5374ba6976decd0e00fe789e4be/adapters/openai/src/agentic_context_openai/adapter.py#L883-L944) | 依序組合base instructions、server instruction、context-pack catalog。session開啟時取catalog；catalog失敗走pinned fallback且該次session不持續重試catalog。released auth回base。 |
| OpenAI mid-turn recall | [recall tool](https://github.com/salesforce-misc/agent-context-sdk/blob/63973edc49f9f5374ba6976decd0e00fe789e4be/adapters/openai/src/agentic_context_openai/adapter.py#L950-L974)、[response](https://github.com/salesforce-misc/agent-context-sdk/blob/63973edc49f9f5374ba6976decd0e00fe789e4be/adapters/openai/src/agentic_context_openai/adapter.py#L1020-L1051) | owner/session在adapter綁定，model不傳customer id。topic只供audit log，不轉成server query。首個recall可消費auto-seed cache，後續live read；回傳JSON，尚無session時回not_ready。 |
| Best-effort first-turn seed | [adapter.py](https://github.com/salesforce-misc/agent-context-sdk/blob/63973edc49f9f5374ba6976decd0e00fe789e4be/adapters/openai/src/agentic_context_openai/adapter.py#L1522-L1553) | seed cache鍵為session+connection；讀取錯誤不終止turn，留下後續重試機會。與catalog一次性fetch是不同生命週期。 |
| Context packs | [retrieval.py contract notes](https://github.com/salesforce-misc/agent-context-sdk/blob/63973edc49f9f5374ba6976decd0e00fe789e4be/src/agentic_context/retrieval.py#L35-L50) | named pack另有context_pack/params形狀及server catalog。標示preview，某些環境可能404/405。不能把它與default四identifier read混為已普遍部署的generic query+token budget API。 |

## 上游測試證據：已閱讀，未在本次執行

[LangGraph request/error tests](https://github.com/salesforce-misc/agent-context-sdk/blob/63973edc49f9f5374ba6976decd0e00fe789e4be/adapters/langgraph/tests/test_retrieval_node.py#L74-L134) 用respx/httpx mock核對四個body欄位、auth/dataspace headers、空payload、缺owner/thread以及500時空delta。

[LangGraph normalization tests](https://github.com/salesforce-misc/agent-context-sdk/blob/63973edc49f9f5374ba6976decd0e00fe789e4be/adapters/langgraph/tests/test_retrieval_normalize.py#L115-L154) 核對空payload、SystemMessage內容與穩定ID。

[OpenAI instructions-provider tests](https://github.com/salesforce-misc/agent-context-sdk/blob/63973edc49f9f5374ba6976decd0e00fe789e4be/adapters/openai/tests/test_instructions_provider.py#L274-L309) 使用AsyncMock核對base→server instruction→catalog的順序、每session只取一次，以及避免重複instruction。

**這些測試是上游提供的mock contract tests；本次只閱讀，沒有將它們計入先前53項已執行檢查。** 沒有credentials、server/model呼叫，也沒有Salesforce performance重現。

## 對KnowledgePlatform標準協議的可採用部分

1. Request必須綁定tenant/data space、subject/owner、agent、session/task；授權與owner解析在trusted host完成，不任由模型修改。
2. Response與consumer binding是獨立契約。協議物件要能轉成framework message、tool result或state delta，並提供穩定context slot ID，避免每回合重複堆疊。
3. Context assembly應記錄傳給模型的完整版本、來源與選取原因。Salesforce已讀SDK顯示注入路徑；不能據此聲稱私有server的治理、排序、權限實作已由我們驗證。
4. 將empty、not_ready、unauthorized、transient_error等狀態分開；adapter可依policy降級，但監控不可把錯誤當成真正沒有lesson。
5. Cache要綁定tenant/owner/connection與context版本，並有失效條件。首輪seed與catalog不是同一cache。
6. 我們若增加task query、capability constraints、token budget、lesson revision IDs與usage receipt，應標為KP提案設計，不說這些就是Salesforce default GetContext wire contract。

## 哪些仍只是產品文件主張

官方文件描述的server端記憶抽取、組合、資料治理與object/field/record權限，需要Salesforce服務或server實作才能驗證。公開SDK只可核對用戶端如何帶識別、取得payload與注入framework；它不是整個context assembly engine。此audit不以產品說明當成實測結果，也不推估延遲、正確率或跨agent成功率。

機器可讀的固定版本與各檔Git blob SHA列於 `source_manifest.json`。

