from pathlib import Path
from fpdf import FPDF

OUTPUT_DIR = Path("sample_docs")
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)


def create_pdf(filename: str, title: str, sections: list[tuple[str, str]]) -> None:
    pdf = FPDF()
    pdf.set_auto_page_break(auto=True, margin=15)
    pdf.add_page()

    pdf.set_font("Helvetica", "B", 16)
    pdf.cell(0, 10, title, new_x="LMARGIN", new_y="NEXT")
    pdf.ln(4)

    for heading, body in sections:
        pdf.set_font("Helvetica", "B", 12)
        pdf.cell(0, 8, heading, new_x="LMARGIN", new_y="NEXT")
        pdf.set_font("Helvetica", "", 11)
        pdf.multi_cell(0, 6, body)
        pdf.ln(4)

    pdf.output(str(OUTPUT_DIR / filename))


if __name__ == "__main__":
    create_pdf(
        "hr_leave_policy.pdf",
        "HR Leave & Remote Work Policy (2026)",
        [
            (
                "1. Annual & Sick Leave",
                "Full-time employees receive 20 days of paid annual leave and 10 days of paid sick leave per calendar year. Unused annual leave up to 5 days may carry over to the next year.",
            ),
            (
                "2. Remote Work Eligibility",
                "Employees who have completed their 90-day probation period may work remotely up to 2 days per week (Tuesday and Thursday) with prior manager approval.",
            ),
            (
                "3. Approval Process",
                "Leave requests exceeding 3 consecutive working days must be submitted in the HR portal at least 14 days in advance.",
            ),
        ],
    )

    create_pdf(
        "refund_sop.pdf",
        "Customer Refund & Cancellation SOP",
        [
            (
                "1. Standard Refund Window",
                "Customers may request a full refund within 14 calendar days of purchase if less than 20% of the service quota has been used.",
            ),
            (
                "2. Non-Refundable Items",
                "One-time onboarding fees, custom integration setups, and third-party API usage charges are strictly non-refundable once work has commenced.",
            ),
            (
                "3. Processing Timeline",
                "Approved refunds are issued back to the original payment method within 5 to 7 business days. Escalations over $500 require Finance Lead sign-off.",
            ),
        ],
    )

    create_pdf(
        "pricing_and_sla.pdf",
        "Service Pricing Tiers & SLA Guide",
        [
            (
                "1. Starter Plan ($299/month)",
                "Includes up to 5,000 automated workflow runs per month, email support with a 24-hour business response SLA, and monthly health checks.",
            ),
            (
                "2. Growth Plan ($799/month)",
                "Includes up to 25,000 runs per month, Slack/email support with a 4-hour business response SLA, and weekly accuracy audits.",
            ),
            (
                "3. Overage & API Billing",
                "Third-party LLM API costs and hosting fees are billed directly to the client account. Additional workflow runs are charged at $0.05 per 10 runs.",
            ),
        ],
    )

    print("Generated 3 sample PDFs inside sample_docs/")
    