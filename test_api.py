from openai import OpenAI
from dotenv import load_dotenv

load_dotenv()

client = OpenAI()

response = client.responses.create(
    model="gpt-4.1-nano",
    input="Di 'Hola, la conexión funciona correctamente'"
)

print(response.output_text)
