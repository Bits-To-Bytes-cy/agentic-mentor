<div align="center">

# 🚀 Agentic Mentor

### AI Engineer Transition & Readiness Engine

An intelligent code evaluation platform powered by **Google Gemini 1.5 Pro** that analyzes Python codebases for **AI Readiness**, detects **Deterministic Bias**, and generates actionable feedback to help traditional software engineers transition into production-grade AI Engineering roles.

[![Python](https://img.shields.io/badge/Python-3.11+-3776AB?style=for-the-badge&logo=python&logoColor=white)](https://python.org)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.137-009688?style=for-the-badge&logo=fastapi&logoColor=white)](https://fastapi.tiangolo.com)
[![Gemini](https://img.shields.io/badge/Gemini_1.5_Pro-4285F4?style=for-the-badge&logo=google&logoColor=white)](https://ai.google.dev)
[![Tailwind CSS](https://img.shields.io/badge/Tailwind_CSS-06B6D4?style=for-the-badge&logo=tailwindcss&logoColor=white)](https://tailwindcss.com)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg?style=for-the-badge)](https://opensource.org/licenses/MIT)

</div>

---

## 🎯 The Problem

Traditional software developers write excellent **deterministic code** — where inputs always produce predictable outputs. But AI Engineering requires a fundamentally different mindset:

- LLM outputs are **non-deterministic** — the same prompt can produce different responses.
- Testing with `assert result == "expected_string"` **fails** in AI systems.
- Production AI needs **exponential backoffs**, **guardrails**, **semantic validation**, and **cost tracking**.

**Agentic Mentor** bridges this gap by acting as an automated AI Architect that reviews your code and tells you exactly where your thinking is still "deterministic."

---

## ✨ Features

### 🤖 LLM-as-a-Judge Evaluator
Submits Python code to **Gemini 1.5 Pro**, which acts as a Senior AI Architect and grades submissions across three dimensions on a 1–10 scale:

| Dimension | What It Measures |
|-----------|-----------------|
| **Traditional OOP** | Code structure, separation of concerns, design patterns |
| **Probabilistic Bias** | Handling of non-deterministic outputs vs. rigid exact-match assertions |
| **LLMOps & Guardrails** | Retry logic, rate-limiting, input sanitization, cost tracking |

### 📊 Evaluation History Dashboard
- Every evaluation is persisted to a local JSON database.
- The sidebar displays all past scans with average scores.
- Click any past scan to reload its results instantly.

### 🎨 Premium Dark-Themed UI
- Glassmorphism panels with backdrop blur effects.
- Animated gradient header and ambient background lighting.
- Smooth progress bar animations on score updates.
- Keyword highlighting in feedback summaries (`deterministic`, `semantic`, `probabilistic`).

---

## 🏗️ Architecture

```
┌─────────────────────────────────────────────────────┐
│                  Frontend (index.html)              │
│         Tailwind CSS · Vanilla JavaScript           │
│    ┌──────────────┐    ┌─────────────────────┐      │
│    │ History Log   │    │ Code Editor + Scores│      │
│    │ (Sidebar)     │    │ (Main Dashboard)    │      │
│    └──────┬───────┘    └──────────┬──────────┘      │
└───────────┼───────────────────────┼─────────────────┘
            │ GET /history          │ POST /evaluate-code
            ▼                       ▼
┌─────────────────────────────────────────────────────┐
│               Backend (app.py · FastAPI)             │
│                                                      │
│   ┌────────────┐  ┌──────────────┐  ┌────────────┐  │
│   │ CORS       │  │ Pydantic     │  │ JSON File  │  │
│   │ Middleware  │  │ Validation   │  │ Database   │  │
│   └────────────┘  └──────────────┘  └────────────┘  │
│                          │                           │
│                          ▼                           │
│              ┌───────────────────────┐               │
│              │  Google Gemini 1.5 Pro │               │
│              │  (LLM-as-a-Judge)     │               │
│              │  response_mime: JSON   │               │
│              └───────────────────────┘               │
└─────────────────────────────────────────────────────┘
```

---

## 🛠️ Tech Stack

| Layer | Technology | Purpose |
|-------|-----------|---------|
| **Backend** | Python 3.11+, FastAPI, Uvicorn | Async API server |
| **AI/LLM** | Google Gemini 1.5 Pro | Code evaluation via `google-generativeai` SDK |
| **Frontend** | HTML5, Tailwind CSS (CDN), Vanilla JS | Responsive dashboard UI |
| **Database** | Local JSON file | Lightweight evaluation persistence |
| **Validation** | Pydantic v2 | Request/response schema enforcement |

---

## 🚀 Quick Start

### Prerequisites

- Python 3.11 or higher
- A [Google AI Studio](https://aistudio.google.com/apikey) API key for Gemini

### 1. Clone the Repository

```bash
git clone https://github.com/<your-username>/agentic-mentor.git
cd agentic-mentor
```

### 2. Install Dependencies

```bash
pip install -r requirements.txt
```

### 3. Set Your Gemini API Key

```powershell
# PowerShell (Windows)
$env:GEMINI_API_KEY="your-api-key-here"
```

```bash
# Bash / macOS / Linux
export GEMINI_API_KEY="your-api-key-here"
```

Or create a `.env` file in the project root:

```env
GEMINI_API_KEY=your-api-key-here
```

### 4. Start the Server

```bash
python app.py
```

The API server starts at **http://127.0.0.1:8000**.

### 5. Open the Dashboard

Open `index.html` directly in your browser. The frontend connects to `http://127.0.0.1:8000` by default.

> **Tip:** Visit `http://127.0.0.1:8000/docs` for the interactive Swagger API documentation.

---

## 📡 API Reference

### `POST /evaluate-code`

Submits a block of Python code for AI readiness evaluation.

**Request Body:**
```json
{
  "user_id": "usr_abc123",
  "code": "def test():\n    assert get_response('hi') == 'hello'"
}
```

**Response:**
```json
{
  "user_id": "usr_abc123",
  "scores": {
    "traditional_oop_design": 6,
    "probabilistic_bias": 2,
    "llmops_guardrails": 1
  },
  "skill_gap_summary": "The developer demonstrates clean structure but exhibits strong deterministic bias. Exact-match assertions on LLM outputs will fail in production due to non-deterministic responses.",
  "actionable_feedback": [
    "Replace exact-match assertions with semantic similarity thresholds using sentence-transformers.",
    "Add exponential backoff retry logic using the tenacity library for API resilience.",
    "Implement input sanitization and output guardrails to prevent prompt injection."
  ],
  "timestamp": "2026-06-19T18:15:00.000Z"
}
```

### `GET /history`

Returns all past evaluation records.

**Response:**
```json
{
  "history": [
    {
      "user_id": "usr_abc123",
      "timestamp": "2026-06-19T18:15:00.000Z",
      "code_snippet": "def test(): ...",
      "evaluation": { "scores": { ... }, "skill_gap_summary": "...", "actionable_feedback": [...] }
    }
  ]
}
```

---

## 📁 Project Structure

```
agentic-mentor/
├── app.py               # FastAPI backend — Gemini integration, evaluation & history endpoints
├── evaluator.py          # Standalone CLI evaluator script (run independently)
├── main.py               # Async mock evaluator server (for development/testing without API key)
├── test_client.py        # HTTP test client for endpoint verification
├── index.html            # Frontend dashboard — Tailwind CSS, glassmorphism UI
├── requirements.txt      # Pinned Python dependencies
├── .gitignore            # Excludes .env, database.json, __pycache__
├── README.md             # This file
└── database.json         # Auto-generated at runtime (git-ignored)
```

---

## 🧪 Testing

### Run the Mock Server (No API Key Required)

```bash
python main.py
```

This starts a server with **mock evaluation logic** that uses heuristic pattern-matching instead of calling Gemini. Useful for UI development and testing.

### Run the HTTP Test Client

With either server running:

```bash
python test_client.py
```

---

## 🗺️ Roadmap

- [ ] GitHub OAuth integration for automated repository scanning
- [ ] MongoDB backend for persistent user profiles and skill vectors
- [ ] 5-dimensional skill radar chart visualization
- [ ] Dynamic learning path DAG generator with LangGraph
- [ ] Project submission and automated code review pipeline

---

## 📄 License

This project is licensed under the [MIT License](https://opensource.org/licenses/MIT).

---

<div align="center">
  <sub>Built with ❤️ as part of the <b>Agentic Mentor</b> platform — helping developers transition from deterministic to probabilistic thinking.</sub>
</div>
