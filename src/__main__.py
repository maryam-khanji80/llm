import json
import os
import sys

from llm_sdk.llm_sdk import Small_LLM_Model

from src.parser.validate import (
    call_funcjson,
    load_funcjson
)

from src.parser.parser import parse_args

from src.decoder.choose_func import choose_func
from src.decoder.extract_params import extract_params
from src.decoder.load_vocab_map import load_vocab_map

from src.model.validate_format import FuncCallingResult


def main():

    args = parse_args()

    func_defs = load_funcjson(
        args.functions_definition
    )

    prompts = call_funcjson(
        args.input
    )

    print("Loading model...")

    sllm = Small_LLM_Model()

    fn_by_name = {
        f.name: f
        for f in func_defs
    }

    name_to_ids = {}

    for f in func_defs:

        ids = sllm.encode(
            f.name
        ).tolist()[0]

        name_to_ids[f.name] = ids

    vocab_path = sllm.get_path_to_vocab_file()

    token_to_id, id_to_token = load_vocab_map(
        vocab_path
    )

    results = []

    for item in prompts:

        print(f"Processing: {item.prompt}")

        try:

            func_name = choose_func(
                name_to_ids,
                item.prompt,
                sllm,
                func_defs
            )

            func_def = fn_by_name[func_name]

            params = extract_params(
                item.prompt,
                func_def,
                sllm,
                token_to_id,
                id_to_token
            )
            
            print(f"DEBUG params type: {type(params)}, value: {params}")

            result = FuncCallingResult(
                prompt=item.prompt,
                name=func_name,
                parameters=params
            )

            results.append(
                result.model_dump()
            )

            print(f"{result.model_dump()}\n")

        except Exception as e:
            import traceback
            traceback.print_exc()
            print("ERROR:", e)

            results.append({
                "prompt": item.prompt,
                "name": "error",
                "parameters": {}
            })

    os.makedirs(
        os.path.dirname(args.output),
        exist_ok=True
    )

    with open(args.output, "w") as f:
        json.dump(results, f, indent=2)

    print(f"Saved to {args.output}")


if __name__ == "__main__":

    try:
        main()
    except KeyboardInterrupt as e:
        print(e)
