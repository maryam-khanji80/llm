import json
from pydantic import TypeAdapter
from pydantic import ValidationError
from src.model.validate_format import Func_Definition, Func_calling


def load_funcjson(path: str) -> list[Func_Definition]:
    try:
        with open(path, 'r') as f:
            js = json.load(f)
    except json.JSONDecodeError:
        raise SystemExit("Error: invalid JSON in functions definition file")
    except FileNotFoundError:
        raise SystemExit(f"Error: file not found: {path}")

    if not isinstance(js, list):
        raise SystemExit("Error: functions definition must be a JSON array")

    try:
        return TypeAdapter(list[Func_Definition]).validate_python(js)
    except ValidationError as e:
        raise SystemExit(f"Error: invalid function definition format: {e}")


def call_funcjson(path: str) -> list[Func_calling]:
    try:
        with open(path, 'r') as f:
            js = json.load(f)
    except json.JSONDecodeError:
        raise SystemExit("Error: invalid JSON in input file")
    except FileNotFoundError:
        raise SystemExit(f"Error: file not found: {path}")

    if not isinstance(js, list):
        raise SystemExit("Error: input file must be a JSON array")

    try:
        return TypeAdapter(list[Func_calling]).validate_python(js)
    except ValidationError as e:
        raise SystemExit(f"Error: invalid input format: {e}")
