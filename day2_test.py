import os
from typing import Literal
from dotenv import load_dotenv
from google import genai
from google.genai import types
from pydantic import BaseModel, Field

load_dotenv()
client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))

# 1. Pydantic Blueprint (AI exact ei 3 ta field dibe)
class SimpleResult(BaseModel):
    category: Literal["SALES", "SUPPORT", "SPAM"]
    urgency: Literal["HIGH", "LOW"]
    summary: str = Field(description="1 short sentence summarizing the message")

# 2. Gemini API call with strict JSON schema
response = client.models.generate_content(
    model="gemini-3.5-flash-lite",
    contents="Hi I am Rahim, need 5 laptops urgently, budget $4000.",
    config=types.GenerateContentConfig(
        system_instruction="Analyze the customer message accurately.",
        temperature=0.0,
        response_mime_type="application/json",
        response_schema=SimpleResult,
    ),
)

# 3. Direct Python object hishebe access kora
data = response.parsed
print("Raw JSON:", response.text)
print("-" * 40)
print("Category:", data.category)
print("Urgency:", data.urgency)
print("Summary:", data.summary)