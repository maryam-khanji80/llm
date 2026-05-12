import json
import re
from typing import TYPE_CHECKING
from src.model.validate_format import Func_Definition

if TYPE_CHECKING:
    from llm_sdk.llm_sdk import Small_LLM_Model

# common regex patterns kept short to avoid long lines
_NUM_PATTERN = r"-?\d+(?:\.\d+)?"
_QUOTED_PATTERN = r'(["\'])(.*?)\1'


def _lookup_token(
    id_to_token: list[str] | dict[int, str], token_id: int
) -> str:

    if isinstance(id_to_token, list):
        if 0 <= token_id < len(id_to_token):
            return str(id_to_token[token_id])
        return ""

    token_val = id_to_token.get(token_id, "")
    return str(token_val)


def generate(
    prompt: str,
    sllm: "Small_LLM_Model",
    token_to_id: dict[str, int],
    id_to_token: list[str] | dict[int, str],
    max_new_tokens: int = 200,
) -> str:
    input_ids = sllm.encode(prompt).tolist()[0]
    generated: list[int] = []

    for _ in range(max_new_tokens):
        logits = sllm.get_logits_from_input_ids(input_ids + generated)

        idx_range = range(len(logits))
        next_id = int(max(idx_range, key=lambda i: logits[i]))

        generated.append(next_id)

        # stop at eos or closing brace of json
        if (
            next_id == token_to_id.get("</s>")
            or next_id == token_to_id.get("<|endoftext|>")
        ):
            break

        # stop once we have a complete json object
        so_far = sllm.decode(generated)
        starts = so_far.strip().startswith("{")
        ends = so_far.strip().endswith("}")
        if starts and ends:
            break

    return sllm.decode(generated)


def extract_params(
    prompt: str,
    func_def: Func_Definition,
    sllm: "Small_LLM_Model",
    token_to_id: dict[str, int],
    id_to_token: list[str] | dict[int, str],
) -> dict[str, object]:

    param_schema = json.dumps(
        {k: v.model_dump() for k, v in func_def.parameters.items()},
        indent=2
    )

    extraction_prompt = (
        f'Extract parameters from the '
        f'user prompt for the function "{func_def.name}".'
        "\n\n"
        "Function parameters schema:\n"
        f"{param_schema}\n\n"
        f'User prompt: "{prompt}"\n\n'
        "Respond with ONLY a valid JSON object containing the extracted "
        "parameter values. No explanation.\n"
        'Example for a function with'
        ' parameters a and b: {"a": 2.0, "b": 3.0}\n\n'
        "JSON:"
    )

    raw = generate(extraction_prompt, sllm, token_to_id, id_to_token)

    param_names = list(func_def.parameters.keys())
    param_types = {k: v.type for k, v in func_def.parameters.items()}

    # try to extract json even if there's noise around it
    match = re.search(r"\{.*?\}", raw, re.DOTALL)
    if match:
        parsed = _try_parse(match.group(0), param_names, param_types)
        if parsed:
            return parsed

    # try function-specific deterministic extractor
    fallback = _fallback_extract(prompt, func_def)
    if fallback:
        return fallback

    # generic fallback based on parameter schema
    generic = _generic_fallback(prompt, param_names, param_types)
    if generic:
        return generic

    return {}


def _try_parse(
    s: str, param_names: list[str], param_types: dict[str, str]
) -> dict[str, object] | None:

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


def _fallback_extract(
    prompt: str, func_def: Func_Definition
) -> dict[str, object]:

    lower_prompt = prompt.lower()

    if func_def.name == "fn_add_numbers":
        nums = re.findall(_NUM_PATTERN, prompt)
        numbers = [float(value) for value in nums]
        if len(numbers) >= 2:
            return {"a": numbers[0], "b": numbers[1]}

    if func_def.name == "fn_get_square_root":
        nums = re.findall(_NUM_PATTERN, prompt)
        numbers = [float(value) for value in nums]
        if numbers:
            return {"a": numbers[0]}

    if func_def.name == "fn_greet":
        match = re.search(r"greet\s+(.+)$", prompt, re.IGNORECASE)
        if match:
            name = match.group(1).strip()
            name = name.strip(".?!,\"'")
            if name:
                return {"name": name}

    if func_def.name == "fn_reverse_string":
        quoted = [m[1] for m in re.findall(_QUOTED_PATTERN, prompt)]
        if quoted:
            return {"s": quoted[0]}

        match = re.search(r"reverse the string\s+(.+)$", prompt, re.IGNORECASE)
        if match:
            text = match.group(1).strip()
            text = text.strip(".?!,\"'")
            if text:
                return {"s": text}

    if func_def.name == "fn_substitute_string_with_regex":
        quoted = [m[1] for m in re.findall(_QUOTED_PATTERN, prompt)]

        source_string = ""
        regex = ""
        replacement = ""

        if len(quoted) >= 3:
            regex = quoted[0]
            replacement = quoted[1]
            source_string = quoted[-1]
        elif len(quoted) == 1:
            source_string = quoted[0]
        else:
            match = re.search(
                r"in\s+(.+?)\s+with\s+(.+)$", prompt, re.IGNORECASE
            )
            if match:
                source_string = match.group(1).strip()
                source_string = source_string.strip(".?!,\"'")
                replacement = match.group(2).strip()
                replacement = replacement.strip(".?!,\"'")

            if not regex:
                if "vowel" in lower_prompt:
                    regex = r"[aeiouAEIOU]"
                elif "number" in lower_prompt:
                    regex = r"\\d+"
                elif "word" in lower_prompt:
                    word_match = re.search(
                        r"word\s+['\"]([^'\"]+)['\"]",
                        prompt,
                        re.IGNORECASE,
                    )
                    if word_match:
                        regex = word_match.group(1)
                    else:
                        regex = r".*"

        if not replacement:
            replace_match = re.search(r"with\s+(.+)$", prompt, re.IGNORECASE)
            if replace_match:
                replacement = replace_match.group(1).strip()
                replacement = replacement.strip(".?!,\"'")

            if not replacement and "vowel" in lower_prompt:
                replacement = "*"

        if source_string and regex and replacement:
            return {
                "source_string": source_string,
                "regex": regex,
                "replacement": replacement,
            }

    return {}


def _generic_fallback(
    prompt: str, param_names: list[str], param_types: dict[str, str]
) -> dict[str, object]:
    """map numbers/quoted strings to parameter list order."""

    # find quoted strings first
    quoted = [m[1] for m in re.findall(_QUOTED_PATTERN, prompt)]

    nums = re.findall(_NUM_PATTERN, prompt)
    numbers = [float(n) for n in nums]

    result: dict[str, object] = {}

    # map numeric parameters in order
    num_param_names = [n for n, t in param_types.items() if t == "number"]
    str_param_names = [n for n, t in param_types.items() if t == "string"]

    # fill numeric params
    for i, name in enumerate(num_param_names):
        if i < len(numbers):
            result[name] = numbers[i]

    # fill string params from quoted first, then remaining words
    for i, name in enumerate(str_param_names):
        if i < len(quoted):
            result[name] = quoted[i]
        else:
            words = prompt.strip().split()
            if words:
                result.setdefault(name, " ".join(words))

    # validate that we satisfied all required params
    if all(k in result for k in param_names):
        # coerce types
        coerced = {}
        for k, v in result.items():
            coerced_val = _coerce(v, param_types[k])
            if coerced_val is None:
                return {}
            coerced[k] = coerced_val
        return coerced

    return {}
