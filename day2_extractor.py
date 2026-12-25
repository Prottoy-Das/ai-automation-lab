import os
from typing import Literal
from dotenv import load_dotenv
from google import genai
from google.genai import types
from pydantic import BaseModel, Field

load_dotenv()
client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))

# 1. Pydantic Blueprint (AI exact ei 6 ta field dibe)
class CustomerTicket(BaseModel):
    sender_name: str | None = Field(default=None, description="Customer name if mentioned, else null")
    category: Literal["SALES", "SUPPORT", "SPAM"]
    urgency: Literal["HIGH", "LOW"]
    estimated_budget: str | None = Field(default=None, description="Budget if mentioned, else null")
    summary: str = Field(description="1 short sentence summary of the message")
    suggested_reply: str = Field(description="Short polite reply, or NO_REPLY if SPAM")

# TODO 1: Ei 4 ta line muche tomar nijer 4 ta real English message lekho
messages = [
    "I am prottoy. My laptop budget almost $1000",
    "Can you show your laptop",
    "Your responce too bad",
    " any giveway offer?",
]

# 2. Loop: protita message Gemini te jabe ar strict JSON ashbe
for msg in messages:
    response = client.models.generate_content(
        model="gemini-3.5-flash-lite",
        contents=msg,
        config=types.GenerateContentConfig(
            system_instruction="Extract ticket details accurately. If category is SPAM, set suggested_reply to NO_REPLY.",
            temperature=0.0,
            response_mime_type="application/json",
            response_schema=CustomerTicket,
        ),
    )

    data = response.parsed
    print("Message:", msg)
    print("Name:", data.sender_name)
    print("Category:", data.category, "| Urgency:", data.urgency)
    print("Budget:", data.estimated_budget)
    print("Summary:", data.summary)
    print("Suggested Reply:", data.suggested_reply)
    print("-" * 40)