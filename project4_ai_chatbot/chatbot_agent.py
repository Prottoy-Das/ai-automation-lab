import json
import os
import sqlite3
import urllib.parse
import urllib.request
from pathlib import Path

from dotenv import load_dotenv
from google import genai
from google.genai import types

load_dotenv(Path(__file__).resolve().parent.parent / ".env")

DB_PATH = Path("chat_memory.db")
MODEL = "gemini-3.5-flash-lite"

client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))


def init_db() -> None:
    conn = sqlite3.connect(DB_PATH)
    conn.execute(
        """
        CREATE TABLE IF NOT EXISTS messages (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            session_id TEXT NOT NULL,
            role TEXT NOT NULL,
            content TEXT NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
        """
    )
    conn.commit()
    conn.close()


def save_message(session_id: str, role: str, content: str) -> None:
    conn = sqlite3.connect(DB_PATH)
    conn.execute(
        "INSERT INTO messages (session_id, role, content) VALUES (?, ?, ?)",
        (session_id, role, content),
    )
    conn.commit()
    conn.close()


def load_history(session_id: str, limit: int = 10) -> list[types.Content]:
    conn = sqlite3.connect(DB_PATH)
    rows = conn.execute(
        """
        SELECT role, content FROM (
            SELECT id, role, content FROM messages
            WHERE session_id = ?
            ORDER BY id DESC LIMIT ?
        ) ORDER BY id ASC
        """,
        (session_id, limit),
    ).fetchall()
    conn.close()

    return [
        types.Content(role=role, parts=[types.Part.from_text(text=content)])
        for role, content in rows
    ]


def _http_get_json(url: str) -> dict:
    req = urllib.request.Request(url, headers={"User-Agent": "ai-automation-lab/1.0"})
    with urllib.request.urlopen(req, timeout=10) as resp:
        return json.loads(resp.read().decode("utf-8"))


# Tool 1: Internal Order Status (Mock DB)
def check_order_status(order_id: str) -> dict:
    """Checks the current shipping status of a customer order by order ID."""
    mock_orders = {
        "ORD-101": {"status": "Shipped", "eta": "2027-01-02", "carrier": "Steadfast"},
        "ORD-102": {"status": "Processing", "eta": "2027-01-04", "carrier": "Pathao"},
    }
    return mock_orders.get(order_id.upper(), {"status": "Not Found", "eta": "N/A"})


# Tool 2: Live HTTP API — Currency Exchange Rate (no API key needed)
def get_exchange_rate(base_currency: str, target_currency: str) -> dict:
    """Fetches the latest live currency exchange rate (e.g., USD to BDT or EUR to USD)."""
    base = base_currency.upper().strip()
    target = target_currency.upper().strip()
    url = f"https://api.frankfurter.app/latest?from={base}&to={target}"
    try:
        data = _http_get_json(url)
        rate = data.get("rates", {}).get(target)
        return {"base": base, "target": target, "rate": rate, "date": data.get("date")}
    except Exception as e:
        return {"error": str(e)}


# Tool 3: Live HTTP API — Current Weather by City (no API key needed)
def get_live_weather(city: str) -> dict:
    """Fetches the current temperature and wind speed for any city using Open-Meteo."""
    try:
        encoded = urllib.parse.quote(city.strip())
        geo_url = f"https://geocoding-api.open-meteo.com/v1/search?name={encoded}&count=1"
        geo = _http_get_json(geo_url)
        if not geo.get("results"):
            return {"error": f"City '{city}' not found"}
        loc = geo["results"][0]
        lat, lon = loc["latitude"], loc["longitude"]
        w_url = (
            f"https://api.open-meteo.com/v1/forecast"
            f"?latitude={lat}&longitude={lon}&current=temperature_2m,wind_speed_10m"
        )
        w = _http_get_json(w_url)
        curr = w.get("current", {})
        return {
            "city": loc.get("name"),
            "country": loc.get("country"),
            "temperature_c": curr.get("temperature_2m"),
            "wind_speed_kmh": curr.get("wind_speed_10m"),
        }
    except Exception as e:
        return {"error": str(e)}


def chat_turn(session_id: str, user_message: str) -> str:
    history = load_history(session_id)
    history.append(
        types.Content(role="user", parts=[types.Part.from_text(text=user_message)])
    )

    config = types.GenerateContentConfig(
        system_instruction=(
            "You are a helpful business support & operations AI agent. "
            "Use the available tools whenever asked about order status, "
            "live currency exchange rates, or current city weather."
        ),
        tools=[check_order_status, get_exchange_rate, get_live_weather],
    )

    resp = client.models.generate_content(
        model=MODEL,
        contents=history,
        config=config,
    )

    reply = resp.text.strip()
    save_message(session_id, "user", user_message)
    save_message(session_id, "model", reply)
    return reply


if __name__ == "__main__":
    init_db()
    session_id = "demo_user_1"
    print("=== Project #4: AI Chatbot Agent with Live APIs (type 'exit' to quit) ===")
    while True:
        msg = input("\nYou: ").strip()
        if not msg or msg.lower() in {"exit", "quit"}:
            break
        print("Bot:", chat_turn(session_id, msg))