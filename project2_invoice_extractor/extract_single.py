import os
from pathlib import Path
from typing import Optional
from dotenv import load_dotenv
from google import genai
from google.genai import types
from pydantic import BaseModel, Field

# 1. Load API key from root .env file
load_dotenv()
client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))

# 2. Nested Pydantic Schema (Line items inside an Invoice)
class LineItem(BaseModel):
    description: str
    quantity: float
    unit_price: float
    line_total: float

class InvoiceData(BaseModel):
    vendor_name: str
    invoice_number: Optional[str] = Field(None, description="Null if missing")
    invoice_date: str = Field(description="Standardized YYYY-MM-DD format")
    currency: str = Field(description="3-letter code like USD, EUR, BDT")
    subtotal: float
    tax_amount: float
    grand_total: float
    items: list[LineItem]

# 3. Read the first sample PDF as raw bytes
pdf_path = Path(__file__).parent / "sample_invoices" / "invoice_01_technova.pdf"
pdf_bytes = pdf_path.read_bytes()

# 4. Send PDF directly to Gemini with strict JSON schema
response = client.models.generate_content(
    model="gemini-3.5-flash-lite",
    contents=[
        types.Part.from_bytes(data=pdf_bytes, mime_type="application/pdf"),
        "Extract all invoice details accurately. Convert dates to YYYY-MM-DD."
    ],
    config=types.GenerateContentConfig(
        response_mime_type="application/json",
        response_schema=InvoiceData,
        temperature=0
    )
)

# 5. Parse structured output
invoice = InvoiceData.model_validate_json(response.text)

# 6. Accounting sanity check (Python verification!)
expected_total = round(invoice.subtotal + invoice.tax_amount, 2)
math_ok = expected_total == round(invoice.grand_total, 2)

# 7. Token & API Cost Tracker (Standard Flash rates per 1M tokens)
usage = response.usage_metadata
in_tokens = usage.prompt_token_count or 0
out_tokens = usage.candidates_token_count or 0
cost_usd = (in_tokens / 1_000_000) * 0.30 + (out_tokens / 1_000_000) * 2.50

# 8. Print clean summary
print("=== EXTRACTED INVOICE ===")
print(f"Vendor:      {invoice.vendor_name}")
print(f"Invoice No:  {invoice.invoice_number or 'MISSING'}")
print(f"Date:        {invoice.invoice_date}")
print(f"Total:       {invoice.grand_total} {invoice.currency}")
print(f"Math Check:  {'PASS' if math_ok else 'MISMATCH!'}")
print(f"Line Items:  {len(invoice.items)} found")
for item in invoice.items:
    print(f"  - {item.description} (x{item.quantity}) = {item.line_total}")

print("\n=== AI COST REPORT ===")
print(f"Tokens: {in_tokens} in / {out_tokens} out")
print(f"Est. Cost: ${cost_usd:.6f} USD (1,000 invoices ~ ${cost_usd * 1000:.2f})")