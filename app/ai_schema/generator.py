import json
import os
import google.generativeai as genai

# ---------------- Gemini Setup ----------------
genai.configure(api_key=os.getenv("GOOGLE_API_KEY"))
MODEL_NAME = "gemini-2.5-flash"


def generate_schema_with_gemini(user_intent: str) -> dict:
    prompt = f"""
You are a system that generates STRICT JSON Schema.

Rules:
- Output ONLY valid JSON
- No explanations
- No markdown
- Use snake_case
- Infer correct data types
- Use arrays when appropriate

User intent:
{user_intent}

Return JSON Schema only.
"""

    model = genai.GenerativeModel(MODEL_NAME)
    response = model.generate_content(prompt)

    raw_text = response.text.strip()

    # Remove ```json fences if Gemini adds them
    if raw_text.startswith("```"):
        raw_text = raw_text.split("```")[1].strip()

    return json.loads(raw_text)


def fallback_schema(user_intent: str) -> dict:
    intent = user_intent.lower()

    if "resume" in intent:
        return {
            "type": "object",
            "properties": {
                "name": {"type": "string"},
                "email": {"type": "string"},
                "phone_number": {"type": "string"},
                "skills": {
                    "type": "array",
                    "items": {"type": "string"}
                }
            }
        }

    if "invoice" in intent:
        return {
            "type": "object",
            "properties": {
                "invoice_number": {"type": "string"},
                "total_amount": {"type": "number"},
                "tax": {"type": "number"}
            }
        }

    return {
        "type": "object",
        "properties": {
            "text": {"type": "string"}
        }
    }


def generate_schema(user_intent: str) -> dict:
    """
    Primary: Gemini
    Fallback: Rule-based
    """
    try:
        return generate_schema_with_gemini(user_intent)
    except Exception as e:
        print(f"[Schema Fallback] {e}")
        return fallback_schema(user_intent)
