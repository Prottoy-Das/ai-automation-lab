import os
from fpdf import FPDF

output_dir = os.path.join(os.path.dirname(__file__), "sample_invoices")
os.makedirs(output_dir, exist_ok=True)

invoices = {
    "invoice_01_technova.pdf": """
TECHNOVA HARDWARE LLC
450 Market Street, San Francisco, CA
====================================================
INVOICE
Invoice No: INV-2026-1042
Date: 2026-12-10
Bill To: Apex Logistics Ltd.
----------------------------------------------------
Items:
1. Dell Latitude 5440 Laptop       Qty: 2  Unit: $950.00   Total: $1,900.00
2. Logitech MX Master 3S Mouse     Qty: 5  Unit: $95.00    Total: $475.00
3. USB-C Docking Station           Qty: 2  Unit: $120.00   Total: $240.00
----------------------------------------------------
Subtotal: $2,615.00
Tax (8%): $209.20
GRAND TOTAL: $2,824.20 USD

Payment Terms: Net 15 Days. Thank you for your business!
""",
    "invoice_02_pixelcraft.pdf": """
PixelCraft Digital Agency (Berlin, Germany)
----------------------------------------------------
BILLING STATEMENT
Bill Ref: PC-8891
Issued On: 18 Dec 2026
Client: BrightPath E-Commerce
----------------------------------------------------
Services Rendered:
- Landing Page UI/UX Redesign (Qty: 1) .......... EUR 1,200.00
- Monthly SEO Audit & Report (Qty: 1) ........... EUR 450.00
----------------------------------------------------
Subtotal: EUR 1,650.00
VAT (0% - Export Service): EUR 0.00
Total Payable: EUR 1,650.00

Note: Please include Bill Ref PC-8891 in wire transfer notes.
""",
    "invoice_03_officemart.pdf": """
Chattogram Office Mart
Agrabad Commercial Area, Chattogram
*** CASH MEMO / RECEIPT ***
Date: 22/12/2026
Customer: Starline Trading
----------------------------------------------------
10 x A4 Paper Ream (80gsm) @ BDT 550  = BDT 5,500
4  x Ergonomic Office Chair @ BDT 8,500 = BDT 34,000
1  x Delivery Charge = BDT 1,200
----------------------------------------------------
Subtotal: BDT 40,700
VAT (5%): BDT 2,035
Net Payable: BDT 42,735

Goods once sold cannot be returned. Urgent delivery completed.
"""
}

for filename, content in invoices.items():
    pdf = FPDF()
    pdf.add_page()
    pdf.set_font("Helvetica", size=11)
    pdf.multi_cell(0, 7, content.strip())
    file_path = os.path.join(output_dir, filename)
    pdf.output(file_path)
    print(f"Created: {file_path}")