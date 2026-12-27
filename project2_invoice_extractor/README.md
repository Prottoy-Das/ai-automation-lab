# Automated PDF Invoice Extractor (AI + Python + Excel)

An automated accounting pipeline that extracts structured invoice data from messy multi-format PDFs (different layouts, date formats, currencies, and missing fields), validates the math in Python, blocks duplicate bills via SQLite, and exports a clean, auto-formatted 3-sheet Excel report with live AI cost tracking.

## Business Problem Solved
Finance teams, agencies, and e-commerce businesses spend hours manually typing vendor invoices into spreadsheets—leading to typos, inconsistent dates, and accidental double payments. This pipeline automates batch extraction at roughly **$0.81 per 1,000 invoices**.

## Key Engineering Features
* **Direct Multimodal PDF Parsing:** Reads PDFs directly via the Gemini API (`gemini-3.5-flash-lite`) without brittle regex or separate OCR tools.
* **Nested Schema Validation (Pydantic):** Enforces strict JSON output for both invoice headers (`InvoiceData`) and multi-row line items (`list[LineItem]`), standardizing dates to `YYYY-MM-DD`.
* **Python Accounting Sanity Check:** Independently verifies `round(subtotal + tax_amount, 2) == round(grand_total, 2)` in Python instead of trusting LLM arithmetic.
* **Normalized Duplicate Invoice Blocker (SQLite):** Normalizes vendor names and invoice numbers (`UPPER` + trimmed whitespace) and uses `UNIQUE` + `INSERT OR IGNORE` to block duplicate bills (`DUPLICATE_BLOCKED`).
* **Auto-Retry for API Spikes:** Handles temporary `503 UNAVAILABLE` server spikes automatically with retry backoff so batch runs complete reliably.
* **Client-Ready 3-Sheet Excel Export (`openpyxl`):** Generates `Invoices_Summary`, `Line_Items`, and `AI_Cost_Report` with bold headers and auto-fit column widths.

## Sample Extraction Results

| File Name | Vendor | Invoice No | Date | Currency | Grand Total | Math Check | Status |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| `invoice_01_technova.pdf` | TECHNOVA HARDWARE LLC | INV-2026-1042 | 2026-12-10 | USD | 2,824.20 | PASS | OK (NEW) |
| `invoice_02_pixelcraft.pdf` | PixelCraft Digital Agency | PC-8891 | 2026-12-18 | EUR | 1,650.00 | PASS | OK (NEW) |
| `invoice_03_officemart.pdf` | Chattogram Office Mart | MISSING | 2026-12-22 | BDT | 42,735.00 | PASS | OK (NEW) |

> **Estimated AI API Cost:** ~$0.81 USD per 1,000 invoices (tracked dynamically per run in the `AI_Cost_Report` tab).

## Project Structure
* `generate_samples.py` — Generates 3 multi-currency test PDF invoices (USD, EUR, BDT).
* `extract_single.py` — Minimal single-PDF extraction script with token/cost reporting.
* `batch_extract_to_excel.py` — Production batch pipeline with retry logic, SQLite duplicate blocking, and multi-sheet Excel export.
* `sample_invoices/` — Sample PDF invoices for testing.
* `invoices_report.xlsx` — Sample generated 3-sheet Excel report.

## How to Run
```bash
# 1. Install dependencies
pip install google-genai pydantic python-dotenv fpdf2 openpyxl

# 2. Add GEMINI_API_KEY to a .env file in the repository root
# 3. Generate sample PDFs (optional)
python project2_invoice_extractor/generate_samples.py

# 4. Run batch extraction to Excel
python project2_invoice_extractor/batch_extract_to_excel.py
```