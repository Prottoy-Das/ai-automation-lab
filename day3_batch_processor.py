import csv
import json
import os
import time
from typing import Literal
from dotenv import load_dotenv
from google import genai
from google.genai import types
from pydantic import BaseModel, Field

load_dotenv()
client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))


# 1. Pydantic Blueprint
class CustomerTicket(BaseModel):
    sender_name: str | None = Field(default=None, description="Customer name if mentioned, else null")
    category: Literal["SALES", "SUPPORT", "SPAM"]
    urgency: Literal["HIGH", "LOW"]
    estimated_budget: str | None = Field(default=None, description="Budget if mentioned, else null")
    summary: str = Field(description="1 short sentence summary of the message")
    suggested_reply: str = Field(description="Short polite reply, or NO_REPLY if SPAM")


# 2. API Call Function with Auto-Retry (503 / Rate Limit Protection)
def process_message(msg: str, max_retries: int = 3) -> CustomerTicket | None:
    for attempt in range(1, max_retries + 1):
        try:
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
            return response.parsed
        except Exception as e:
            print(f"  [Warning] Attempt {attempt} failed: {e}")
            if attempt < max_retries:
                print("  Waiting 5 seconds before retry...")
                time.sleep(5)
    return None


# 3. External messages.json theke data load kora
with open("messages.json", "r", encoding="utf-8") as f:
    messages = json.load(f)

print(f"Loaded {len(messages)} messages. Starting batch processing...\n")

results = []

# 4. Protita message process kora
for i, msg in enumerate(messages, start=1):
    print(f"[{i}/{len(messages)}] Processing: {msg[:50]}...")
    ticket = process_message(msg)

    if ticket is not None:
        row = {
            "original_message": msg,
            "sender_name": ticket.sender_name,
            "category": ticket.category,
            "urgency": ticket.urgency,
            "estimated_budget": ticket.estimated_budget,
            "summary": ticket.summary,
            "suggested_reply": ticket.suggested_reply,
        }
        results.append(row)
        print(f"  -> Done: {ticket.category} | {ticket.urgency}")
    else:
        print("  -> FAILED after 3 attempts. Skipping.")

    time.sleep(2)

# 5. Sob clean data CSV (Excel) file e save kora
fieldnames = [
    "original_message",
    "sender_name",
    "category",
    "urgency",
    "estimated_budget",
    "summary",
    "suggested_reply",
]

with open("tickets_output.csv", "w", newline="", encoding="utf-8-sig") as f:
    writer = csv.DictWriter(f, fieldnames=fieldnames)
    writer.writeheader()
    writer.writerows(results)

print(f"\nAll done! {len(results)}/{len(messages)} tickets saved to tickets_output.csv")