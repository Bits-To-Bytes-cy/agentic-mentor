# Agentic Mentor — AI Transition & Readiness Engine

A personalized AI recommendation engine that evaluates developer codebases for **AI Readiness** and **Deterministic Bias**, helping traditional software engineers transition into production-grade AI Engineering roles.

## Features

- **LLM-as-a-Judge Evaluator** — Submits Python code to Google Gemini 1.5 Pro, which grades it across three dimensions:
  - Traditional OOP / System Design
  - Probabilistic Bias (handling non-deterministic outputs)
  - LLMOps & Guardrails (retries, rate-limiting, input sanitization)
- **Evaluation History** — All evaluations are persisted to a local `database.json` and displayed in a sidebar log.
- **Premium Dark-Themed Dashboard** — Glassmorphism UI built with Tailwind CSS, animated score bars, and keyword highlighting.

## Tech Stack

| Layer      | Technology                          |
|------------|-------------------------------------|
| Backend    | Python, FastAPI, Uvicorn            |
| AI/LLM     | Google Gemini 1.5 Pro (`google-generativeai`) |
| Frontend   | HTML, Tailwind CSS (CDN), Vanilla JS |
| Database   | Local JSON file (`database.json`)   |

## Quick Start

### 1. Install Dependencies

```bash
pip install -r requirements.txt
```

### 2. Set Your Gemini API Key

```powershell
# PowerShell
$env:GEMINI_API_KEY="your-api-key-here"
```

```bash
# Bash / macOS / Linux
export GEMINI_API_KEY="your-api-key-here"
```

### 3. Run the Backend

```bash
python app.py
```

The server starts at `http://127.0.0.1:8000`.

### 4. Open the Frontend

Open `index.html` in your browser, or navigate to `http://127.0.0.1:8000/docs` for the interactive Swagger API.

## Project Structure

```
├── app.py              # FastAPI backend (Gemini integration, /evaluate-code, /history)
├── evaluator.py        # Standalone CLI evaluator script
├── main.py             # Async mock evaluator server (development/testing)
├── test_client.py      # HTTP test client for endpoint verification
├── index.html          # Frontend dashboard (Tailwind CSS)
├── requirements.txt    # Python dependencies
├── .gitignore          # Git exclusions
└── database.json       # Auto-generated evaluation history (git-ignored)
```

## License

MIT
