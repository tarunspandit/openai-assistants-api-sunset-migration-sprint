from openai import OpenAI

sdk = OpenAI()
legacy_file = sdk.files.create(file=b"example", purpose="assistants")
assistant = sdk.beta.assistants.update(
    "asst_tools123",
    tools=[{"type": "code_interpreter"}, {"type": "file_search"}],
    tool_resources={"file_search": {"vector_store_ids": ["vs_example123"]}},
)
run = sdk.beta.threads.runs.create_and_poll(
    thread_id="thread_tools123",
    assistant_id=assistant.id,
)
with sdk.beta.threads.runs.stream(thread_id="thread_tools123", assistant_id=assistant.id):
    pass
