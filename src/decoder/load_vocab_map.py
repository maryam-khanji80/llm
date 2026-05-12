import json
from typing import Tuple


def load_vocab_map(path: str) -> Tuple[dict[str, int], list[str]]:

    with open(path, "r") as f:
        token_to_id = json.load(f)

    max_id = max(token_to_id.values())

    id_to_token = [""] * (max_id + 1)

    for token, idx in token_to_id.items():

        if 0 <= idx <= max_id:
            id_to_token[idx] = token

    return token_to_id, id_to_token
