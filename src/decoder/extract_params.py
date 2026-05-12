import json
import re
from src.model.validate_format import Func_Definition


def generate(prompt: str, sllm, token_to_id: dict, id_to_token: dict, max_new_tokens: int = 200) -> str:

    input_ids = sllm.encode(prompt).tolist()[0]
    generated = []

    for _ in range(max_new_tokens):

        logits = sllm.get_logits_from_input_ids(input_ids + generated)

        next_id = int(max(range(len(logits)), key=lambda i: logits[i]))

        generated.append(next_id)

        token = id_to_token.get(next_id, "")

        # stop at eos or closing brace of json
        if next_id == token_to_id.get("</s>") or next_id == token_to_id.get("<|endoftext|>"):
            break

        # stop once we have a complete json object
        so_far = sllm.decode(generated)
        if so_far.strip().startswith("{") and so_far.strip().endswith("}"):
            break

    return sllm.decode(generated)


def extract_params(
    prompt: str,
    func_def: Func_Definition,
    sllm,
    token_to_id: dict,
    id_to_token: dict,
) -> dict:

    param_schema = json.dumps(
        {k: v.model_dump() for k, v in func_def.parameters.items()},
        indent=2
    )

    extraction_prompt = f"""Extract parameters from the user prompt for the function "{func_def.name}".

Function parameters schema:
{param_schema}

User prompt: "{prompt}"

Respond with ONLY a valid JSON object containing the extracted parameter values. No explanation.
Example for a function with parameters a and b: {{"a": 2.0, "b": 3.0}}

JSON:"""

    raw = generate(extraction_prompt, sllm, token_to_id, id_to_token)

    param_names = list(func_def.parameters.keys())
    param_types = {k: v.type for k, v in func_def.parameters.items()}

    # try to extract json even if there's noise around it
    match = re.search(r"\{.*?\}", raw, re.DOTALL)
    if match:
        return _try_parse(match.group(0), param_names, param_types) or {}

    return {}


def _try_parse(s: str, param_names: list, param_types: dict) -> dict | None:

    try:
        obj = json.loads(s)

        if not isinstance(obj, dict):
            return None

        result = {}

        for name in param_names:
            if name not in obj:
                return None
            coerced = _coerce(obj[name], param_types[name])
            if coerced is None:
                return None
            result[name] = coerced

        return result

    except (json.JSONDecodeError, TypeError, ValueError):
        return None


def _coerce(val, expected_type: str):

    if expected_type == "number":
        try:
            return float(val)
        except (TypeError, ValueError):
            return None

    if expected_type == "string":
        return str(val)

    if expected_type == "boolean":
        if isinstance(val, bool):
            return val
        return None

    return val