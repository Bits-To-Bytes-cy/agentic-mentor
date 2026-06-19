import os
import json
from datetime import datetime
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field
from typing import List
import google.generativeai as genai
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Configure Gemini API
GENAI_API_KEY = os.getenv("GEMINI_API_KEY")
if not GENAI_API_KEY:
    # Fallback to check if it's set in the environment directly without dotenv
    GENAI_API_KEY = os.environ.get("GEMINI_API_KEY")
    if not GENAI_API_KEY:
        print("WARNING: GEMINI_API_KEY is not set. The evaluation endpoint will fail.")

if GENAI_API_KEY:
    genai.configure(api_key=GENAI_API_KEY)

app = FastAPI(title="Agentic Mentor - AI Transition Engine")

# Fully enable CORS for frontend fetch requests
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

DATABASE_FILE = "database.json"

# --- Pydantic Models ---
class EvaluationRequest(BaseModel):
    user_id: str = Field(..., description="Unique identifier for the user submitting the code.")
    code: str = Field(..., description="The block of Python code to be evaluated.")

class ScoreBreakdown(BaseModel):
    traditional_oop_design: int = Field(..., ge=1, le=10)
    probabilistic_bias: int = Field(..., ge=1, le=10)
    llmops_guardrails: int = Field(..., ge=1, le=10)

class EvaluationResponse(BaseModel):
    user_id: str
    scores: ScoreBreakdown
    skill_gap_summary: str
    actionable_feedback: List[str]
    timestamp: str = ""

# --- Database Setup ---
def init_db():
    if not os.path.exists(DATABASE_FILE):
        with open(DATABASE_FILE, "w") as f:
            json.dump([], f)

init_db()

def save_to_db(record: dict):
    try:
        with open(DATABASE_FILE, "r") as f:
            data = json.load(f)
    except (FileNotFoundError, json.JSONDecodeError):
        data = []
        
    data.insert(0, record)  # Append to the top of the history list
    
    with open(DATABASE_FILE, "w") as f:
        json.dump(data, f, indent=4)

# --- Endpoints ---

@app.get("/history")
def get_history():
    """Reads database.json and returns past scans."""
    try:
        if os.path.exists(DATABASE_FILE):
            with open(DATABASE_FILE, "r") as f:
                data = json.load(f)
            return {"history": data}
        return {"history": []}
    except Exception as e:
        return {"history": []}

@app.post("/evaluate-code", response_model=EvaluationResponse)
async def evaluate_code(request: EvaluationRequest):
    """Evaluates the code using Gemini 1.5 Pro and enforces strict JSON output."""
    if not request.code.strip():
        raise HTTPException(status_code=400, detail="Code cannot be empty.")
        
    if not GENAI_API_KEY:
        raise HTTPException(status_code=500, detail="GEMINI_API_KEY is not configured on the server.")

    # Objective system instructions to avoid anchoring bias and reward clean production-ready code.
    system_instruction = """
    You are an objective, unbiased, and highly skilled AI Engineering code evaluator. 
    Your task is to review the provided Python code and assess the developer's readiness for building production-grade AI systems. 

    You must act as a strict but completely fair and objective judge:
    - Avoid anchoring bias: Do not assume the developer always has a poor skill set or deterministic bias. Carefully inspect the actual code they submit and grade them objectively.
    - Heavily penalize (score 1-4) rigid, deterministic testing methods applied to non-deterministic AI outputs (e.g., exact string matching `assert result == "hello"`).
    - Highly reward (score 8-10) production-ready AI patterns, such as semantic validation (e.g., cosine similarity, LLM-as-a-judge, probabilistic threshold checks), exponential backoffs / retry structures for API calls, cost/latency tracking, and proper exception handling for rate limits or token limits.
    
    You must return a valid JSON object matching this schema EXACTLY. Do not include markdown formatting or backticks around the JSON.
    {
      "scores": {
        "traditional_oop_design": <int 1-10>,
        "probabilistic_bias": <int 1-10>,
        "llmops_guardrails": <int 1-10>
      },
      "skill_gap_summary": "<exactly 2 sentence summary of core skill gaps and strengths>",
      "actionable_feedback": ["<feedback item 1>", "<feedback item 2>", "<feedback item 3>"]
    }
    """

    model = genai.GenerativeModel(
        model_name="gemini-1.5-pro",
        system_instruction=system_instruction,
        generation_config={
            "response_mime_type": "application/json",
            "temperature": 0.2, # Keep output relatively deterministic
        }
    )

    try:
        response = model.generate_content(request.code)
        result_text = response.text
        
        # Parse the JSON response
        result_json = json.loads(result_text)
        
        # Build the final database record
        record = {
            "user_id": request.user_id,
            "timestamp": datetime.utcnow().isoformat() + "Z",
            "code_snippet": request.code,
            "evaluation": result_json
        }
        
        # Save to database.json
        save_to_db(record)
        
        # Return structured response
        return EvaluationResponse(
            user_id=request.user_id,
            scores=ScoreBreakdown(**result_json["scores"]),
            skill_gap_summary=result_json["skill_gap_summary"],
            actionable_feedback=result_json["actionable_feedback"],
            timestamp=record["timestamp"]
        )

    except json.JSONDecodeError as e:
        raise HTTPException(status_code=500, detail=f"Failed to parse LLM response as JSON: {str(e)}")
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Evaluation failed: {str(e)}")

if __name__ == "__main__":
    import uvicorn
    uvicorn.run("app:app", host="127.0.0.1", port=8000, reload=True)
