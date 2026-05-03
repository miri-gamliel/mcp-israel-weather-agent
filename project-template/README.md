# Israel Weather MCP Agent 🌤️🤖

An intelligent Weather Agent built using the **Model Context Protocol (MCP)** and **Playwright**. This project enables an LLM to interact directly with a web browser to fetch real-time weather forecasts for cities in Israel, bypassing traditional APIs for a more dynamic "human-like" interaction.

---

## 🎯 Project Overview

This project demonstrates how to extend an LLM's capabilities using the MCP SDK. Unlike standard weather agents that rely on structured API data, this agent uses Playwright to:

1. Navigate to a specific weather website.
2. Interact with search fields and dynamic autocomplete components.
3. Extract relevant forecast data directly from the page content (RAG approach).

---

## 🛠️ Tech Stack

| Technology | Description |
|---|---|
| [MCP SDK](https://modelcontextprotocol.io/) | The official protocol by Anthropic for connecting tools to LLMs |
| [Playwright](https://playwright.dev/) | A powerful browser automation library used to control Chromium |
| Python | The core programming language |
| FastMCP | A high-level framework for building MCP servers quickly |

---

## 🚀 Getting Started

### Prerequisites

Make sure you have `uv` installed (the modern Python package manager).

### Installation

1. **Sync Dependencies:**

```bash
uv sync
```

2. **Install Playwright Browsers:**

```bash
uv run playwright install chromium
```

---

## ▶️ Running the Project

To start the chat terminal (the Host) which connects to both the USA Weather API and the Israel Weather Playwright server:

```bash
uv run host.py
```

---

## 🧩 Tools Provided

The `weather-Israel` server exposes the following tools:

| Tool | Description |
|---|---|
| `open_weather_forecast_israel` | Launches the browser and navigates to the weather portal |
| `enter_weather_forecast_city_israel` | Enters the requested city name into the search bar |
| `select_weather_forecast_city_israel` | Confirms the selection from the dropdown list and waits for the page to load |
| `get_weather_data_israel` | Scrapes and cleans the text from the loaded page to provide the forecast to the LLM |

---

## ❓ Example Queries

Once the host is running, you can ask questions like:

- "What is the weather in Bnei Brak today?"
- "Show me the forecast for Jerusalem."
- "Is it going to rain in Haifa this afternoon?"
- "Give me the temperature in Tel Aviv."

---

## 📁 Project Structure

```
project/
├── weather_Israel.py   # The Playwright-based MCP Server (Main Logic)
├── weather_USA.py      # Example API-based MCP Server
├── host.py             # The terminal interface connecting the LLM to servers
├── client.py           # Generic MCP Client logic
└── pyproject.toml      # Project dependencies and configuration
```