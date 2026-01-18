from langextract import extract
from langextract.data import ExampleData, Extraction, Document
from typing import Dict, List


# --------------------------------------------------
# 1. Convert JSON Schema → langextract schema
# --------------------------------------------------

def json_schema_to_langextract_schema(json_schema: dict) -> dict:
    """
    Converts JSON Schema to langextract instruction schema
    """
    properties = json_schema.get("properties", {})
    lang_schema = {}

    for field in properties:
        readable = field.replace("_", " ")
        lang_schema[field] = f"Extract {readable} from the document"

    return lang_schema


# --------------------------------------------------
# 2. Build STRONG dynamic examples from schema
# --------------------------------------------------

def build_examples_for_schema(schema: dict) -> List[ExampleData]:
    """
    Dynamically builds schema-aligned examples.
    ALWAYS returns at least one valid ExampleData.
    """

    properties = schema.get("properties", {})

    # Generic but information-rich example text
    example_text = (
        "Lakmé Peach Milk Crème provides intense hydration, improves skin texture, "
        "strengthens the skin barrier, and leaves skin soft and nourished. "
        "Price is 299. Manufactured in 2024."
    )

    extractions = []

    for field, field_def in properties.items():
        field_type = field_def.get("type", "string")

        if field_type == "array":
            extractions.append(
                Extraction(
                    field,
                    "example item one, example item two"
                )
            )

        elif field_type == "number":
            extractions.append(
                Extraction(
                    field,
                    "123"
                )
            )

        elif field_type == "boolean":
            extractions.append(
                Extraction(
                    field,
                    "true"
                )
            )

        else:  # string or unknown
            extractions.append(
                Extraction(
                    field,
                    "example text"
                )
            )

    # ✅ Guaranteed valid example
    return [
        ExampleData(
            text=example_text,
            extractions=extractions
        )
    ]


# --------------------------------------------------
# 3. Post-process extracted output (CRITICAL)
# --------------------------------------------------

def normalize_output(raw_output: Dict, schema: dict) -> Dict:
    """
    Normalizes output to strictly follow schema
    """
    normalized = {}
    properties = schema.get("properties", {})

    for field, field_def in properties.items():
        field_type = field_def.get("type", "string")
        value = raw_output.get(field)

        if value is None:
            # graceful fallback
            normalized[field] = [] if field_type == "array" else None
            continue

        if field_type == "array":
            if isinstance(value, list):
                normalized[field] = value
            else:
                # split comma-separated text
                normalized[field] = [
                    v.strip()
                    for v in str(value).split(",")
                    if v.strip()
                ]

        elif field_type == "number":
            try:
                normalized[field] = float(value)
            except Exception:
                normalized[field] = None

        elif field_type == "boolean":
            normalized[field] = str(value).lower() in ["true", "yes", "1"]

        else:
            normalized[field] = str(value)

    return normalized


# --------------------------------------------------
# 4. MAIN EXTRACTION FUNCTION (ROBUST)
# --------------------------------------------------

def extract_insights(text: str, schema: dict) -> dict:
    documents = [
        Document(
            document_id="doc1",
            text=text
        )
    ]

    langextract_schema = json_schema_to_langextract_schema(schema)
    examples = build_examples_for_schema(schema)

    result = extract(
        documents,
        langextract_schema,
        examples
    )

    raw_output = {}
    for doc in result:
        for ext in doc.extractions:
            raw_output[ext.extraction_class] = ext.extraction_text

    return normalize_output(raw_output, schema)

