import os
from dotenv import load_dotenv
from google import genai
from google.genai import types

load_dotenv()
client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))

response = client.models.generate_content(
    model="gemini-3.5-flash-lite",
    contents="Give me 1 short reason why businesses pay for AI automation.",
    config=types.GenerateContentConfig(
        system_instruction="Answer in 1 very simple sentence.",
        temperature=0.0,
    ),
)

print("AI Reply:", response.text)