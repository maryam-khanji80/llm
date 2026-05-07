from llm_sdk.llm_sdk import Small_LLM_Model
from src.model.validate_format import Func_Definition


def choose_func(
    name_to_ids: dict[str, list[int]],
    prompt: str,
    sllm: Small_LLM_Model,
    funcs: list[Func_Definition]
) -> str:

    descriptions = []

    for f in funcs:

        params = ", ".join(
            f"{k}: {v.type}"
            for k, v in f.parameters.items()
        )

        descriptions.append(
            f"{f.name}({params}) -> {f.description}"
        )

    context = "\n".join(descriptions)

    chat = (
        f"Available functions:\n"
        f"{context}\n\n"
        f"User request: {prompt}\n"
        f"Answer ONLY with the exact function name:"
    )

    enc = sllm.encode(chat).tolist()[0]

    candidates = dict(name_to_ids)

    position = 0

    while True:

        allowed = set()

        # allowed next tokens
        for ids in candidates.values():

            if position < len(ids):
                allowed.add(ids[position])

        if not allowed:
            break

        logits = sllm.get_logits_from_input_ids(enc)

        # keep only valid token ids
        valid_allowed = [
            tid for tid in allowed
            if 0 <= tid < len(logits)
        ]

        if not valid_allowed:
            break

        # choose highest scoring token
        next_id = max(
            valid_allowed,
            key=lambda tid: logits[tid]
        )

        enc.append(next_id)

        # keep matching candidates
        new_candidates = {}

        for name, ids in candidates.items():

            if (
                position < len(ids)
                and ids[position] == next_id
            ):
                new_candidates[name] = ids

        candidates = new_candidates

        position += 1

        # exact match found
        if len(candidates) == 1:

            name, ids = next(iter(candidates.items()))

            if position >= len(ids):
                return name

        if not candidates:
            break

    # fallback
    return funcs[0].name