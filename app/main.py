from fastapi import FastAPI, Request
from fastapi.responses import HTMLResponse
from fastapi.templating import Jinja2Templates
from pydantic import BaseModel

from app.ai_schema.generator import generate_schema
from app.ai_schema.validator import validate_schema
from app.extractor import extract_insights
from app.database import save_to_db

# -------------------------
# App initialization
# -------------------------
app = FastAPI()
templates = Jinja2Templates(directory="app/templates")

# -------------------------
# Request Models
# -------------------------
class IntentRequest(BaseModel):
    intent: str


class ExtractRequest(BaseModel):
    text: str
    schema: dict


# -------------------------
# UI Route
# -------------------------
@app.get("/", response_class=HTMLResponse)
def home(request: Request):
    return templates.TemplateResponse(
        "index.html",
        {"request": request}
    )

# -------------------------
# Schema Generation API
# -------------------------
@app.post("/schema-from-intent")
def schema_from_intent(request: IntentRequest):
    intent = request.intent

    schema = generate_schema(intent)

    if "error" in schema:
        return {"status": "error", "schema": schema}

    if not validate_schema(schema):
        return {"status": "error", "message": "Invalid schema generated"}

    return {"status": "success", "schema": schema}

# -------------------------
# Extraction API
# -------------------------
@app.post("/extract")
def extract_text(data: ExtractRequest):
    """
    Extract structured data from text using the provided schema
    """
    extracted_data = extract_insights(
        text=data.text,
        schema=data.schema
    )

    record_id = save_to_db(extracted_data)

    return {
        "id": record_id,
        "extracted_data": extracted_data
    }
