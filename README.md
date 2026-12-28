# AI Customer Inbox Triage & Batch Extractor

An automated Python pipeline powered by the **Gemini API** and **Pydantic** that converts messy, unstructured customer messages into 100% strict JSON and exports an Excel-ready CSV report with auto-generated replies.

## Business Problem Solved
Small businesses waste hours manually reading mixed sales leads, angry support complaints, and spam messages. This tool processes batches automatically, flags high-urgency tickets, extracts names and budgets, and drafts professional replies.

## Key Features
- **Strict Structured Outputs:** Enforces schema validation using Pydantic (`BaseModel` + `Literal` types) so outputs never break downstream tools.
- **Production Error Handling:** Built-in auto-retry logic to handle temporary API spikes (`503 UNAVAILABLE`) and rate limits without crashing.
- **Excel-Ready Export:** Automatically exports structured results to `tickets_output.csv` with UTF-8 BOM encoding.

## Sample Messy Input vs. Clean Output

| Messy Customer Message | Name | Category | Urgency | Budget | Suggested Reply |
| :--- | :--- | :--- | :--- | :--- | :--- |
| Hi I'm Sarah from Dhaka. Need 15 Dell laptops for our office by Friday, budget around $9000. | Sarah | SALES | HIGH | $9000 | Hi Sarah, thank you for reaching out! We would be happy to assist with your order of 15 Dell laptops within your $9000 budget. Please share your preferred specifications so we can send a quote today. |
| My order #4582 arrived broken!! Nobody is picking up my call. I want a full refund TODAY! | None | SUPPORT | HIGH | None | We sincerely apologize for the damaged item in order #4582 and the trouble reaching us. We are prioritizing your case right now—please share a photo of the item so we can process your refund immediately. |
| CONGRATS!! You won $10,000 crypto bonus! Click here fast to claim now! | None | SPAM | LOW | None | NO_REPLY |

## Quick Setup & Run

1. Clone the repository and create a virtual environment:
   ```bash
   python -m venv venv
   .\venv\Scripts\Activate.ps1
   ```
2. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```
3. Copy `.env.example` to `.env` and add your Gemini API key:
   ```text
   GEMINI_API_KEY=your_actual_key_here
   ```
4. Run the batch processor:
   ```bash
   python day3_batch_processor.py
   ```
   # Applied AI & Business Workflow Automation Lab

Production-focused Python + LLM automation systems built to eliminate repetitive manual operations with strict schema validation, database integrity, error recovery, and live AI cost tracking.

## Projects Showcase

| # | Project | Business Problem Solved | Tech Stack | Folder |
| :--- | :--- | :--- | :--- | :--- |
| 1 | **AI Customer Inbox Triage** | Classifies messy customer messages, extracts budget/urgency & generates SQL analytics | Python, Gemini API, Pydantic, SQLite | [View Below](#) · [▶️ 60s Demo](https://youtu.be/akq0SyCyt0Y) |
| 2 | **Automated PDF Invoice Extractor** | Batch-extracts multi-currency PDFs to 3-sheet Excel with Python math verification, duplicate blocking & cost tracking (~$0.81 / 1k invoices) | Python, Gemini Multimodal API, Pydantic, SQLite, OpenPyXL | [View Project](./project2_invoice_extractor) |

---
