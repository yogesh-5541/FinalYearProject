from jsonschema import Draft7Validator

def validate_schema(schema: dict) -> bool:
    try:
        Draft7Validator.check_schema(schema)
        return True
    except Exception:
        return False
