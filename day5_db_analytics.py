import sqlite3
import csv   # <--- 1. ei line-ta upore add koro

conn = sqlite3.connect("tickets.db")
cursor = conn.cursor()

# Tomar ager CREATE TABLE block-ta ekhane jemon ache temon-i thakbe
cursor.execute("""
CREATE TABLE IF NOT EXISTS tickets (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    original_message TEXT UNIQUE,
    sender_name TEXT,
    category TEXT,
    urgency TEXT,
    estimated_budget TEXT,
    summary TEXT,
    suggested_reply TEXT
)
""")

# <--- 2. Ekhane notun CSV insert code-ta boshao:
with open("tickets_output.csv", "r", encoding="utf-8-sig") as file:
    reader = csv.DictReader(file)
    for row in reader:
        cursor.execute("""
        INSERT OR IGNORE INTO tickets (
            original_message, sender_name, category, urgency,
            estimated_budget, summary, suggested_reply
        ) VALUES (?, ?, ?, ?, ?, ?, ?)
        """, (
            row["original_message"],
            row["sender_name"],
            row["category"],
            row["urgency"],
            row["estimated_budget"],
            row["summary"],
            row["suggested_reply"],
            # ekhane baki 5 ta row["..."] nije boshao
        ))

conn.commit()

# <--- 3. Row count check korar ei 3 ta line conn.close()-er age add koro:
cursor.execute("SELECT COUNT(*) FROM tickets")
total = cursor.fetchone()[0]
print("Total tickets in DB:", total)

# --- NOTUN CODE EKHAN THEKE ---
print("\n--- INBOX ANALYTICS REPORT ---")

cursor.execute("SELECT category, COUNT(*) FROM tickets GROUP BY category")
print("\nCategory Breakdown:")
for category, count in cursor.fetchall():
    print(f"  - {category}: {count}")

cursor.execute("SELECT COUNT(*) FROM tickets WHERE urgency = 'HIGH'")
high_urgency = cursor.fetchone()[0]   
print("\nHigh Urgency Tickets:", high_urgency)
# --- NOTUN CODE EKHANE SHESH ---
cursor.execute("SELECT sender_name, estimated_budget FROM tickets WHERE category = 'SALES' AND urgency = 'HIGH'")
print("\nHot Sales Leads:")
for name, budget in cursor.fetchall():
 print(f"  - {name or 'Unknown'} | Budget: {budget or 'Not Specified'}")

conn.close()
