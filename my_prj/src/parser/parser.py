import argparse
import sys

def parse_args():
    parser = argparse.ArgumentParser(
        description=""
    )
    parser.add_argument("--functions_definition", required=True , help= "3mol kaza kaza", type=str ,default="data/input/functions_definition.json")
    parser.add_argument("--input", type=str, default="data/input/function_calling_tests.json")
    parser.add_argument("--output", type=str, default= "data/output/function_calls.json")

    return parser.parse_args()