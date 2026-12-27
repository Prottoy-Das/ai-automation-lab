import os
import sqlite3
import time
from pathlib import Path
from typing import Optional
from dotenv import load_dotenv
from google import genai
from google.genai import types
from pydantic import BaseModel, Field
import openpyxl
from openpyxl.styles import Font

# 1. Setup Gemini client
load_dotenv()
client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))
MODEL_NAME = "gemini-3.5-flash-lite"

# 2. Setup SQLite Database (Normalized Duplicate Blocker)
base_dir = Path(__file__).parent
db_path = base_dir / "invoices.db"
conn = sqlite3.connect(db_path)
cursor = conn.cursor()

cursor.execute("""
CREATE TABLE IF NOT EXISTS processed_invoices (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    file_name TEXT,
    vendor_name TEXT,
    invoice_number TEXT,
    invoice_date TEXT,
    currency TEXT,
    grand_total REAL,
    UNIQUE(vendor_name, invoice_number, invoice_date, grand_total)
)
""")
conn.commit()

# 3. Strict Pydantic Schemas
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

# 4. Auto-Retry Helper for 503 / Temporary API Spikes
def extract_invoice_with_retry(pdf_bytes: bytes, max_retries: int = 3):
    for attempt in range(1, max_retries + 1):
        try:
            return client.models.generate_content(
                model=MODEL_NAME,
                contents=[
                    types.Part.from_bytes(data=pdf_bytes, mime_type="application/pdf"),
                    "Extract all invoice details accurately. Convert dates to YYYY-MM-DD. If invoice number is missing, return null."
                ],
                config=types.GenerateContentConfig(
                    response_mime_type="application/json",
                    response_schema=InvoiceData,
                    temperature=0
                )
            )
        except Exception as e:
            if attempt == max_retries:
                raise
            wait_sec = attempt * 4
            print(f"    -> Server busy (attempt {attempt}/{max_retries}). Retrying in {wait_sec}s...")
            time.sleep(wait_sec)

# 5. Prepare Excel Workbook with 3 Sheets
wb = openpyxl.Workbook()

summary_ws = wb.active
summary_ws.title = "Invoices_Summary"
summary_ws.append([
    "File Name", "Vendor", "Invoice No", "Date", "Currency",
    "Subtotal", "Tax", "Grand Total", "Math Check", "Status", "AI Cost (USD)"
])

items_ws = wb.create_sheet(title="Line_Items")
items_ws.append([
    "File Name", "Vendor", "Invoice No", "Description",
    "Quantity", "Unit Price", "Line Total"
])

cost_ws = wb.create_sheet(title="AI_Cost_Report")
cost_ws.append(["Metric", "Value"])

for sheet in [summary_ws, items_ws, cost_ws]:
    for cell in sheet[1]:
        cell.font = Font(bold=True)

# 6. Find all PDFs
invoice_dir = base_dir / "sample_invoices"
pdf_files = sorted(invoice_dir.glob("*.pdf"))

total_in_tokens = 0
total_out_tokens = 0
total_cost_usd = 0.0
new_count = 0
duplicate_count = 0

print(f"Found {len(pdf_files)} PDF invoices. Starting extraction...\n")

# 7. Process each PDF safely
for idx, pdf_path in enumerate(pdf_files, start=1):
    try:
        pdf_bytes = pdf_path.read_bytes()
        response = extract_invoice_with_retry(pdf_bytes)
        invoice = InvoiceData.model_validate_json(response.text)

        # Accounting sanity check
        expected_total = round(invoice.subtotal + invoice.tax_amount, 2)
        math_status = "PASS" if expected_total == round(invoice.grand_total, 2) else "MISMATCH"

        # Cost tracking
        usage = response.usage_metadata
        in_tok = usage.prompt_token_count or 0
        out_tok = usage.candidates_token_count or 0
        cost = (in_tok / 1_000_000) * 0.30 + (out_tok / 1_000_000) * 2.50

        total_in_tokens += in_tok
        total_out_tokens += out_tok
        total_cost_usd += cost

        # Normalize key fields so casing/extra spaces never bypass duplicate checks
        vendor_clean = " ".join(invoice.vendor_name.strip().upper().split())
        inv_no_clean = " ".join((invoice.invoice_number or "MISSING").strip().upper().split())
        date_clean = invoice.invoice_date.strip()
        currency_clean = invoice.currency.strip().upper()
        total_clean = round(invoice.grand_total, 2)

        cursor.execute("""
            INSERT OR IGNORE INTO processed_invoices
            (file_name, vendor_name, invoice_number, invoice_date, currency, grand_total)
            VALUES (?, ?, ?, ?, ?, ?)
        """, (pdf_path.name, vendor_clean, inv_no_clean, date_clean, currency_clean, total_clean))
        conn.commit()

        if cursor.rowcount == 0:
            status = "DUPLICATE_BLOCKED"
            duplicate_count += 1
        else:
            status = "OK (NEW)"
            new_count += 1
            for item in invoice.items:
                items_ws.append([
                    pdf_path.name, invoice.vendor_name, inv_no_clean,
                    item.description, item.quantity, item.unit_price, item.line_total
                ])

        summary_ws.append([
            pdf_path.name, invoice.vendor_name, inv_no_clean, date_clean,
            currency_clean, invoice.subtotal, invoice.tax_amount,
            total_clean, math_status, status, round(cost, 6)
        ])

        print(f"[{idx}/{len(pdf_files)}] {pdf_path.name} -> {status} | {total_clean} {currency_clean} | Math: {math_status}")

    except Exception as e:
        summary_ws.append([pdf_path.name, "", "", "", "", "", "", "", "N/A", f"ERROR: {e}", 0])
        print(f"[{idx}/{len(pdf_files)}] {pdf_path.name} -> FAILED: {e}")

    time.sleep(2)

conn.close()

# 8. Write overall AI Cost Report
processed_total = new_count + duplicate_count
avg_cost = (total_cost_usd / processed_total) if processed_total > 0 else 0
cost_ws.append(["Total PDFs Found", len(pdf_files)])
cost_ws.append(["New Invoices Saved", new_count])
cost_ws.append(["Duplicates Blocked", duplicate_count])
cost_ws.append(["Total Input Tokens", total_in_tokens])
cost_ws.append(["Total Output Tokens", total_out_tokens])
cost_ws.append(["Total Batch Cost (USD)", round(total_cost_usd, 6)])
cost_ws.append(["Estimated Cost per 1,000 Invoices (USD)", round(avg_cost * 1000, 2)])

# 9. Auto-Fit Excel Column Widths
for sheet in [summary_ws, items_ws, cost_ws]:
    for col in sheet.columns:
        col_letter = col[0].column_letter
        max_len = max(len(str(cell.value)) if cell.value is not None else 0 for cell in col)
        sheet.column_dimensions[col_letter].width = max_len + 4

# 10. Save Excel file
output_excel = base_dir / "invoices_report.xlsx"
wb.save(output_excel)

print(f"\nDONE! Saved to: {output_excel}")
print(f"New: {new_count} | Duplicates Blocked: {duplicate_count} | Est. per 1,000: ${avg_cost * 1000:.2f}")