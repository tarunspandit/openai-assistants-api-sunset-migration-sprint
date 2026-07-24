# Assistants API sunset inventory

- Files discovered: **6**
- Files scanned: **6**
- Files skipped: **0**
- Scan status: **complete**
- Findings: **32**
- Source fingerprint: `69d4a72ed502c9e0daee0c67b1be4763abb92f01a0c278b7527102df49bba84b`

## Migration workstreams

| Workstream | Findings | Highest severity | Rules |
|---|---:|---|---|
| legacy_transport | 5 | critical | `assistants-beta-header`, `http-assistants-endpoint`, `http-threads-endpoint` |
| assistant_definition | 5 | critical | `assistant-id-field`, `python-beta-assistants` |
| conversation_state | 15 | critical | `assistant-object-id`, `python-beta-threads`, `run-polling-helper`, `thread-run-id-field` |
| tooling | 1 | medium | `code-interpreter-tool` |
| files | 5 | high | `assistants-file-purpose`, `file-search-tool`, `vector-store-dependency` |
| streaming | 1 | medium | `run-streaming-event` |

## Findings

| Severity | Workstream | Rule | Location | Recommended replacement |
|---|---|---|---|---|
| critical | legacy_transport | `http-assistants-endpoint` Assistants REST endpoint | `legacy/direct_http.js:1:28` | Use the supported /v1/responses endpoint and current tools APIs. |
| low | conversation_state | `assistant-object-id` Stored Assistants object identifier | `legacy/direct_http.js:1:43` | Do not expose production IDs; migrate only the state required by the target design. |
| critical | legacy_transport | `http-threads-endpoint` Threads, Messages, or Runs REST endpoint | `legacy/direct_http.js:2:25` | Use Responses plus an explicit state strategy; use Conversations only after data-retention review. |
| low | conversation_state | `assistant-object-id` Stored Assistants object identifier | `legacy/direct_http.js:2:37` | Do not expose production IDs; migrate only the state required by the target design. |
| high | legacy_transport | `assistants-beta-header` Assistants v2 beta header | `legacy/direct_http.js:3:19` | Responses requests do not use the Assistants beta header. |
| high | legacy_transport | `assistants-beta-header` Assistants v2 beta header | `legacy/node_app.ts:1:19` | Responses requests do not use the Assistants beta header. |
| critical | legacy_transport | `http-threads-endpoint` Threads, Messages, or Runs REST endpoint | `legacy/node_app.ts:2:19` | Use Responses plus an explicit state strategy; use Conversations only after data-retention review. |
| low | conversation_state | `assistant-object-id` Stored Assistants object identifier | `legacy/node_app.ts:2:31` | Do not expose production IDs; migrate only the state required by the target design. |
| critical | assistant_definition | `python-beta-assistants` Assistants SDK client | `legacy/python_app.py:4:13` | Move reusable configuration to versioned prompts or application configuration and call Responses. |
| low | conversation_state | `assistant-object-id` Stored Assistants object identifier | `legacy/python_app.py:4:46` | Do not expose production IDs; migrate only the state required by the target design. |
| critical | conversation_state | `python-beta-threads` Threads SDK client | `legacy/python_app.py:5:10` | Use Responses with explicit input history, previous_response_id, or Conversations after a retention review. |
| critical | conversation_state | `python-beta-threads` Threads SDK client | `legacy/python_app.py:6:7` | Use Responses with explicit input history, previous_response_id, or Conversations after a retention review. |
| medium | conversation_state | `thread-run-id-field` Thread or run identifier dependency | `legacy/python_app.py:6:39` | Define the target response/conversation identifiers and application-side idempotency contract. |
| medium | assistant_definition | `assistant-id-field` Assistant identifier dependency | `legacy/python_app.py:6:60` | Replace assistant-ID lookup with versioned prompt/configuration identifiers owned by the application. |
| high | files | `assistants-file-purpose` File uploaded for Assistants | `legacy/tools_and_streaming.py:4:49` | Revalidate the supported file purpose and lifecycle for the target Responses/tools workflow. |
| critical | assistant_definition | `python-beta-assistants` Assistants SDK client | `legacy/tools_and_streaming.py:5:13` | Move reusable configuration to versioned prompts or application configuration and call Responses. |
| low | conversation_state | `assistant-object-id` Stored Assistants object identifier | `legacy/tools_and_streaming.py:6:6` | Do not expose production IDs; migrate only the state required by the target design. |
| medium | tooling | `code-interpreter-tool` Code Interpreter tool configuration | `legacy/tools_and_streaming.py:7:22` | Recreate and test the Code Interpreter tool contract in Responses; verify data-control compatibility. |
| medium | files | `file-search-tool` File Search tool configuration | `legacy/tools_and_streaming.py:7:52` | Configure File Search for Responses and regression-test retrieval quality and citations. |
| medium | files | `file-search-tool` File Search tool configuration | `legacy/tools_and_streaming.py:8:22` | Configure File Search for Responses and regression-test retrieval quality and citations. |
| medium | files | `vector-store-dependency` Vector store dependency | `legacy/tools_and_streaming.py:8:38` | Map existing stores to current File Search configuration and verify data-control requirements. |
| medium | files | `vector-store-dependency` Vector store dependency | `legacy/tools_and_streaming.py:8:59` | Map existing stores to current File Search configuration and verify data-control requirements. |
| critical | conversation_state | `python-beta-threads` Threads SDK client | `legacy/tools_and_streaming.py:10:7` | Use Responses with explicit input history, previous_response_id, or Conversations after a retention review. |
| medium | conversation_state | `run-polling-helper` Run polling helper | `legacy/tools_and_streaming.py:10:29` | Replace run polling with the target Responses request/background/streaming control flow. |
| medium | conversation_state | `thread-run-id-field` Thread or run identifier dependency | `legacy/tools_and_streaming.py:11:5` | Define the target response/conversation identifiers and application-side idempotency contract. |
| low | conversation_state | `assistant-object-id` Stored Assistants object identifier | `legacy/tools_and_streaming.py:11:16` | Do not expose production IDs; migrate only the state required by the target design. |
| medium | assistant_definition | `assistant-id-field` Assistant identifier dependency | `legacy/tools_and_streaming.py:12:5` | Replace assistant-ID lookup with versioned prompt/configuration identifiers owned by the application. |
| critical | conversation_state | `python-beta-threads` Threads SDK client | `legacy/tools_and_streaming.py:14:6` | Use Responses with explicit input history, previous_response_id, or Conversations after a retention review. |
| medium | streaming | `run-streaming-event` Assistants run streaming lifecycle | `legacy/tools_and_streaming.py:14:23` | Map handlers to current Responses streaming events and add deterministic event-sequence tests. |
| medium | conversation_state | `thread-run-id-field` Thread or run identifier dependency | `legacy/tools_and_streaming.py:14:35` | Define the target response/conversation identifiers and application-side idempotency contract. |
| low | conversation_state | `assistant-object-id` Stored Assistants object identifier | `legacy/tools_and_streaming.py:14:46` | Do not expose production IDs; migrate only the state required by the target design. |
| medium | assistant_definition | `assistant-id-field` Assistant identifier dependency | `legacy/tools_and_streaming.py:14:64` | Replace assistant-ID lookup with versioned prompt/configuration identifiers owned by the application. |
