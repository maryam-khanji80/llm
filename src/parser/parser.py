import argparse
import os


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Function calling tool using constrained decoding"
    )

    parser.add_argument(
        "--functions_definition",
        type=str,
        default="data/input/functions_definition.json"
    )

    parser.add_argument(
        "--input",
        type=str,
        default="data/input/function_calling_tests.json"
    )

    parser.add_argument(
        "--output",
        type=str,
        default="data/output/function_calling_results.json"
    )

    parser.add_argument(
        "--model-name",
        type=str,
        default=os.getenv("HF_MODEL", "Qwen/Qwen3-0.6B"),
        help="Hugging Face model id to load (env HF_MODEL overrides)"
    )

    return parser.parse_args()
