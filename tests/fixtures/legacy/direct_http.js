const assistantEndpoint = "/v1/assistants/asst_http123";
const threadEndpoint = "/v1/threads/thread_http123/runs";
const headers = { "OpenAI-Beta": "assistants=v2" };
console.log(assistantEndpoint, threadEndpoint, headers);
