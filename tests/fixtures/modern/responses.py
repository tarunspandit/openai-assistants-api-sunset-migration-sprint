from openai import OpenAI

client = OpenAI()
response = client.responses.create(model="gpt-5", input="hello", store=False)
print(response.output_text)
