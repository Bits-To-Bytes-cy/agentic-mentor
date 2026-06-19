import os
import sys
import json
import google.generativeai as genai

# Define the dummy code representing a user's submitted project
DUMMY_CODE = """
import openai

def get_ai_response(prompt):
    # Basic API wrapper call without error handling, rate limiting, or guardrails
    response = openai.ChatCompletion.create(
        model="gpt-3.5-turbo",
        messages=[{"role": "user", "content": prompt}]
    )
    return response.choices[0].message.content

def test_ai_response():
    # Exact-match unit test that will fail due to LLM non-determinism
    prompt = "Say hello in French"
    result = get_ai_response(prompt)
    assert result == "Bonjour", "Expected exactly 'Bonjour' but got something else!"
"""

def evaluate_code(code_string: str) -> dict:
    """
    Evaluates the provided Python code using Gemini 1.5 Pro acting as an AI Architect.
    """
    # 1. Retrieve the API key from environment variables
    api_key = os.environ.get("GEMINI_API_KEY")
    if not api_key:
        print("[Error] GEMINI_API_KEY environment variable is not set.", file=sys.stderr)
        print("Please set it in your environment: $env:GEMINI_API_KEY='your_key' (PowerShell) or export GEMINI_API_KEY='your_key' (Bash)", file=sys.stderr)
        sys.exit(1)

    # 2. Configure the GenAI client
    genai.configure(api_key=api_key)

    # 3. Define the system instructions for the LLM
    system_instruction = (
        "You are an elite Senior AI Software Architect and Product Evaluator for 'Agentic Mentor'. "
        "Your task is to analyze user-submitted Python code and evaluate its readiness for transition into production-grade AI systems, "
        "focusing particularly on detecting 'Deterministic Bias' (relying on absolute expectations/assertions instead of probabilistic logic).\n\n"
        "Evaluate the code based on the following three criteria on a scale of 1 to 10:\n"
        "1. Traditional OOP/System Design: General code quality, separation of concerns, readability, structure, and basic design patterns.\n"
        "2. Probabilistic Bias: How well the code handles the non-deterministic nature of LLMs. (1/10 means extreme bias: exact-string matching assertions in tests, lack of semantic evaluation; 10/10 means advanced understanding: use of statistical evaluations, LLM-as-a-judge, semantic similarity, or fuzzy matching).\n"
        "3. LLMOps & Guardrails: Resilience mechanisms (retries, rate-limiting handlers), safety guardrails (input sanitization, output validation, PII masking), and production considerations (cost tracking, latency management).\n\n"
        "You must return the response in a strictly structured JSON object. The JSON object must match this schema:\n"
        "{\n"
        "  \"scores\": {\n"
        "    \"traditional_oop_design\": int,\n"
        "    \"probabilistic_bias\": int,\n"
        "    \"llmops_guardrails\": int\n"
        "  },\n"
        "  \"skill_gap_summary\": \"string (exactly 2 sentences summarizing the developer's core skill gaps and biases)\",\n"
        "  \"actionable_feedback\": [\n"
        "    \"string (concrete, actionable step 1)\",\n"
        "    \"string (concrete, actionable step 2)\",\n"
        "    ...\n"
        "  ]\n"
        "}"
    )

    # 4. Initialize the model configuration
    # We use response_mime_type="application/json" to guarantee a valid JSON response.
    config = {
        "temperature": 0.2,
        "response_mime_type": "application/json",
    }

    try:
        print("Initializing Gemini 1.5 Pro model...")
        model = genai.GenerativeModel(
            model_name="gemini-1.5-pro",
            generation_config=config,
            system_instruction=system_instruction
        )

        user_content = f"Evaluate the following Python codebase:\n\n```python\n{code_string}\n```"

        print("Sending code to Gemini 1.5 Pro for analysis...")
        response = model.generate_content(user_content)

        # Parse the JSON response
        result_json = json.loads(response.text)
        return result_json

    except json.JSONDecodeError as jde:
        print(f"[Error] Failed to parse JSON response from the LLM. Raw text was:\n{response.text}", file=sys.stderr)
        sys.exit(1)
    except Exception as e:
        print(f"[Error] Evaluation failed: {e}", file=sys.stderr)
        sys.exit(1)

if __name__ == "__main__":
    print("--- Starting Agentic Mentor Code Evaluator ---")
    
    # Run the evaluation on the dummy code
    evaluation_result = evaluate_code(DUMMY_CODE)
    
    # Print the formatted JSON result
    print("\n--- Evaluation Report (JSON) ---")
    print(json.dumps(evaluation_result, indent=2))
