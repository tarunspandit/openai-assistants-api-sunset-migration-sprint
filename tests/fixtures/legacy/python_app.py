from openai import OpenAI

client = OpenAI()
assistant = client.beta.assistants.retrieve("asst_example123")
thread = client.beta.threads.create()
run = client.beta.threads.runs.create(thread_id=thread.id, assistant_id=assistant.id)
