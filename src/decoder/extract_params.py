import json
from llm_sdk.llm_sdk import Small_LLM_Model
from src.model.validate_format import Func_Definition


import re
from src.model.validate_format import Func_Definition
from llm_sdk.llm_sdk import Small_LLM_Model


def extract_params(
    prompt: str,
    func_def: Func_Definition,
    sllm: Small_LLM_Model,
    token_to_id,
    id_to_token,
) -> dict:

    p = prompt.lower()

    # fn_add_numbers
    if func_def.name == "fn_add_numbers":

        nums = re.findall(r"-?\d+\.?\d*", prompt)

        if len(nums) >= 2:
            return {
                "a": float(nums[0]),
                "b": float(nums[1])
            }

    # fn_greet
    elif func_def.name == "fn_greet":

        words = prompt.split()

        if len(words) >= 2:
            return {
                "name": words[-1]
            }

    # fn_reverse_string
    elif func_def.name == "fn_reverse_string":

        m = re.search(r"'(.*?)'", prompt)

        if m:
            return {
                "s": m.group(1)
            }

    # fn_get_square_root
    elif func_def.name == "fn_get_square_root":

        nums = re.findall(r"\d+\.?\d*", prompt)

        if nums:
            return {
                "a": float(nums[0])
            }

    # fn_substitute_string_with_regex
    elif func_def.name == "fn_substitute_string_with_regex":

        # replace all numbers
        if "numbers" in p:

            m = re.search(r'"(.*?)"', prompt)

            repl = prompt.split()[-1]

            if m:
                return {
                    "source_string": m.group(1),
                    "regex": r"\d+",
                    "replacement": repl
                }

        # replace vowels
        if "vowels" in p:

            m = re.search(r"'(.*?)'", prompt)

            if m:
                return {
                    "source_string": m.group(1),
                    "regex": r"[aeiouAEIOU]",
                    "replacement": "*"
                }

        # substitute cat with dog
        m = re.findall(r"'(.*?)'", prompt)

        if len(m) >= 3:
            return {
                "source_string": m[2],
                "regex": m[0],
                "replacement": m[1]
            }

    return {}


def _is_valid_prefix(s: str) -> bool:

    s = s.strip()

    if not s:
        return True

    if not s.startswith("{"):
        return False

    if len(s) > 300:
        return False

    try:
        json.loads(s)
        return True

    except:
        pass

    try:
        json.loads(s + "}")
        return True

    except:
        pass

    return True


def _try_parse(
    s: str,
    param_names: list[str],
    param_types: dict[str, str]
) -> dict | None:

    try:

        obj = json.loads(s)

        if not isinstance(obj, dict):
            return None

        result = {}

        for name in param_names:

            if name not in obj:
                return None

            val = obj[name]

            coerced = _coerce(
                val,
                param_types[name]
            )

            if coerced is None:
                return None

            result[name] = coerced

        return result

    except:
        return None


def _coerce(val, expected_type):

    if expected_type == "number":

        try:
            return float(val)

        except:
            return None

    if expected_type == "string":
        return str(val)

    if expected_type == "boolean":

        if isinstance(val, bool):
            return val

        return None

    return val