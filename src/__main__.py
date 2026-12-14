import argparse
from pathlib import Path
from typing import Any
from sys import stderr
from .errors import ParserError
from .loaders import load_functions, load_prompts
from .prompt import build_prompt


def parse_arguments() -> Any:
    """
    """
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--function_definition",
        default="data/input/functions_definition.json"
    )
    parser.add_argument(
        "--input",
        default="data/input/function_calling_tests.json"
    )
    parser.add_argument(
        "--output",
        default="data/output/function_calling_results.json"
    )
    return parser.parse_args()


def main() -> None:
    """
    """
    try:
        args = parse_arguments()
        functions = load_functions(args.function_definition)
        prompts = load_prompts(args.input)
        for case in prompts:
            model_prompt = build_prompt(case.prompt, functions)
            print(model_prompt)
        from llm_sdk import Small_LLM_Model
        model = Small_LLM_Model(model_name="Qwen/Qwen3-0.6B")
    except ParserError as error:
        print(error, file=stderr)
        exit(1)

if __name__ == "__main__":
    main()
