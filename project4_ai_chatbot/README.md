# Project 4: Business AI Chatbot Agent (Memory + Live HTTP APIs)

A multi-turn AI support and operations agent that remembers conversations across turns using SQLite and dynamically calls live external HTTP APIs (plus internal order tools) via Gemini function calling.

## Key Features
- **Persistent Conversation Memory:** Stores multi-turn chat history by `session_id` in a local SQLite database (`chat_memory.db`).
- **Tool Calling / AI Agent Routing:** Uses Gemini (`gemini-3.5-flash-lite`) function calling to decide when to answer directly vs. invoke a tool.
- **Live HTTP API Integrations (No Extra Keys Needed):**
  - `get_live_weather(city)` via Open-Meteo geocoding & forecast APIs.
  - `get_exchange_rate(base, target)` via Frankfurter live FX API.
  - `check_order_status(order_id)` mock internal order lookup tool.

## Tech Stack
- Python, Google GenAI SDK (`gemini-3.5-flash-lite`)
- `sqlite3`, `urllib` (HTTP/JSON), `python-dotenv`

## Quick Start
```powershell
python chatbot_agent.py