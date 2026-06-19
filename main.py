import asyncio
from fastapi import FastAPI, HTTPException, status
from fastapi.responses import FileResponse
from pydantic import BaseModel, Field
from typing import List

app = FastAPI(
    title="Agentic Mentor - Async Evaluator Service",
    description="Asynchronous FastAPI service wrapper for the LLM-as-a-Judge code evaluator.",
    version="1.0.0"
)

# ----------------------------------------------------
# Pydantic Schemas (Request/Response Validation)
# ----------------------------------------------------

class EvaluationRequest(BaseModel):
    user_id: str = Field(
        ..., 
        json_schema_extra={"example": "usr_9f82d381a"}, 
        description="The unique identifier of the developer submitting the code."
    )
    code: str = Field(
        ..., 
        json_schema_extra={"example": "def test_ai():\n    assert get_response('hi') == 'hello'"}, 
        description="The Python code block representing the user's project or tests."
    )

class ScoreBreakdown(BaseModel):
    traditional_oop_design: int = Field(
        ..., ge=1, le=10, 
        description="Score for OOP design and structural code quality."
    )
    probabilistic_bias: int = Field(
        ..., ge=1, le=10, 
        description="Score representing how well the user handles stochastic/non-deterministic outputs."
    )
    llmops_guardrails: int = Field(
        ..., ge=1, le=10, 
        description="Score representing transient safety, retry mechanisms, and runtime safety implementations."
    )

class EvaluationResponse(BaseModel):
    user_id: str = Field(..., description="The unique identifier of the user.")
    scores: ScoreBreakdown = Field(..., description="Detailed score breakdown out of 10.")
    skill_gap_summary: str = Field(..., description="2-sentence summary outlining the developer's core skill gaps.")
    actionable_feedback: List[str] = Field(..., description="List of concrete steps the developer can take to improve.")

# ----------------------------------------------------
# Mock Asynchronous LLM Evaluation Function
# ----------------------------------------------------

async def mock_async_evaluate_code(code_string: str) -> dict:
    """
    Simulates an asynchronous call to an external LLM (e.g. Gemini 1.5 Pro).
    Yields execution context to mock remote API network latency.
    """
    # Simulate API network delay (e.g. 1.5 seconds)
    await asyncio.sleep(1.5)
    
    # Simple semantic heuristics to mock evaluation results
    has_assert = "assert" in code_string
    has_exact_match = "==" in code_string
    
    # If the user is writing exact string matching unit tests for LLM responses, flag it.
    if has_assert and has_exact_match:
        return {
            "scores": {
                "traditional_oop_design": 7,
                "probabilistic_bias": 2,
                "llmops_guardrails": 1
            },
            "skill_gap_summary": "The submission displays competent code structure but reveals a distinct deterministic bias in its testing suite. It incorrectly asserts a static expected value on non-deterministic LLM function outputs.",
            "actionable_feedback": [
                "Refactor rigid assert assertions to use semantic distance or cosine similarity thresholds of embeddings.",
                "Integrate transient fault-tolerance such as exponential backoff retries using the tenacity library.",
                "Implement an LLM-as-a-judge review pattern for evaluating unstructured output relevance."
            ]
        }
    else:
        return {
            "scores": {
                "traditional_oop_design": 8,
                "probabilistic_bias": 8,
                "llmops_guardrails": 7
            },
            "skill_gap_summary": "The developer shows good awareness of non-deterministic systems by avoiding exact-match string checks. Safety logic is present, though further runtime cost tracking could be added.",
            "actionable_feedback": [
                "Integrate real-time prompt tokens tracking to monitor runtime usage costs.",
                "Add circuit breakers to handle API rate limiting during high-concurrency loops."
            ]
        }

# ----------------------------------------------------
# FastAPI Endpoint Routes
# ----------------------------------------------------

@app.get("/", tags=["UI"])
def root():
    return FileResponse("index.html")

@app.post(
    "/evaluate-code", 
    response_model=EvaluationResponse, 
    status_code=status.HTTP_200_OK, 
    tags=["Evaluation"]
)
async def evaluate_code_endpoint(payload: EvaluationRequest):
    """
    Accepts user ID and code, runs an asynchronous code evaluation, 
    and returns a structured skill assessment score report.
    """
    if not payload.code.strip():
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST, 
            detail="Submitted code block cannot be empty."
        )
    
    try:
        # Asynchronously call the evaluation task
        evaluation = await mock_async_evaluate_code(payload.code)
        
        # Format and return the validated response
        return EvaluationResponse(
            user_id=payload.user_id,
            scores=ScoreBreakdown(**evaluation["scores"]),
            skill_gap_summary=evaluation["skill_gap_summary"],
            actionable_feedback=evaluation["actionable_feedback"]
        )
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Asynchronous evaluation failed: {str(e)}"
        )

if __name__ == "__main__":
    import uvicorn
    # Start the server locally on port 8000
    uvicorn.run("main:app", host="127.0.0.1", port=8000, reload=True)
