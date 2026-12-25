import os
from dotenv import load_dotenv
from google import genai
from google.genai import types

load_dotenv()
client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))

# 1. SYSTEM_PROMPT oboshshoi loop er UPORE thakbe
SYSTEM_PROMPT = """
You are an automated customer message classifier. Do NOT reply to the customer.

### Categories:
- SALES: Customer wants to buy, asks for price, or shows buying interest.
- SUPPORT: Complaints, bugs, refund issues, or doubts/feedback about our offers.
- SPAM: Unwanted ads, scams, fake giveaways, or random promotions.

### Urgency:
- HIGH: Angry customer, urgent deadline, or ready-to-buy lead.
- LOW: General question, casual feedback, or spam.

### Examples:
Message: "Congrats! Claim your $5000 free crypto bonus now!"
Output: Category: SPAM | Urgency: LOW

Message: "I think this offer is spam."
Output: Category: SUPPORT | Urgency: LOW

Message: "EKHANE TOMAR 1 TA URGENT KENAR MESSAGE LIKHO"
Output: Category: SALES | Urgency: HIGH

### Strict Output Rule:
Reply ONLY in this exact 1-line format:
Category: <CATEGORY> | Urgency: <URGENCY>
"""

# 2. Tomar ager 3 ta messages list
messages = [
    "I want buy macbook air-2",
    "Your support very poor...try improve",
    "I think this offer is spam.",
]

# 3. Tarpor loop (ekhane SYSTEM_PROMPT use hobe)
for msg in messages:
    response = client.models.generate_content(
        model="gemini-3.5-flash-lite",
        contents=msg,
        config=types.GenerateContentConfig(
            system_instruction=SYSTEM_PROMPT,
            temperature=0.0,
        ),
    )

    print("Message:", msg)
    print("Result:", response.text)
    print("Tokens:", response.usage_metadata.total_token_count)
    print("-" * 40)