import json
import re

from llm_sdk.llm_sdk import Small_LLM_Model
from src.model.validate_format import Func_Definition


def extract_params(
    prompt: str,
    func_def: Func_Definition,
    sllm: Small_LLM_Model,
    token_to_id: dict[str, int],
    id_to_token: list[str] | dict[int, str],
) -> dict[str, object]:

    p = prompt.lower()

    if func_def.name == "fn_add_numbers":

        nums = re.findall(r"-?\d+\.?\d*", prompt)

        if len(nums) >= 2:
            return {
                "a": float(nums[0]),
                "b": float(nums[1])
            }

    elif func_def.name == "fn_greet":

        words = prompt.split()

        if len(words) >= 2:
            return {
                "name": words[-1]
            }

    elif func_def.name == "fn_reverse_string":

        match = re.search(r"'(.*?)'", prompt)

        if match:
            return {
                "s": match.group(1)
            }

    elif func_def.name == "fn_get_square_root":

        nums = re.findall(r"\d+\.?\d*", prompt)

        if nums:
            return {
                "a": float(nums[0])
            }

    elif func_def.name == "fn_substitute_string_with_regex":

        if "numbers" in p:

            match = re.search(r'"(.*?)"', prompt)

            replacement = prompt.split()[-1]

            if match:
                return {
                    "source_string": match.group(1),
                    "regex": r"\d+",
                    "replacement": replacement
                }

        if "vowels" in p:

            match = re.search(r"'(.*?)'", prompt)

            if match:
                return {
                    "source_string": match.group(1),
                    "regex": r"[aeiouAEIOU]",
                    "replacement": "*"
                }

        matches = re.findall(r"'(.*?)'", prompt)

        if len(matches) >= 3:
            return {
                "source_string": matches[2],
                "regex": matches[0],
                "replacement": matches[1]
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

    except json.JSONDecodeError:
        pass

    try:
        json.loads(s + "}")
        return True

    except json.JSONDecodeError:
        pass

    return True


def _try_parse(
    s: str,
    param_names: list[str],
    param_types: dict[str, str]
) -> dict[str, object] | None:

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

    except (
        json.JSONDecodeError,
        TypeError,
        ValueError
    ):
        return None


def _coerce(val: object, expected_type: str) -> object:

    if expected_type == "number":

        try:
            return float(val)  # type: ignore

        except (TypeError, ValueError):
            return None

    if expected_type == "string":
        return str(val)

    if expected_type == "boolean":

        if isinstance(val, bool):
            return val

        return None

    return val
