import argparse
import json
from pathlib import Path
from sys import stderr
from .generation import generate_response
from .loaders import load_functions, load_prompts


def parse_arguments() -> argparse.Namespace:
    """
    Parse file paths from the command line.

    Returns:
        A namespace containing the functions_definition, input, and output
        paths.

    Raises:
        SystemExit: If the user requests help or supplies invalid arguments.
    """
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--functions_definition",
        default="data/input/functions_definition.json"
    )
    parser.add_argument(
        "--input",
        default="data/input/function_calling_tests.json"
    )
    parser.add_argument(
        "--output",
        default="data/output/function_calls.json"
    )
    return parser.parse_args()


def main() -> None:
    """
    Generate one function call per prompt and write the calls as a JSON array.

    Raises:
        SystemExit: If argument parsing exits or the pipeline fails. Pipeline
            failures print an error to stderr and exit with status 1.
    """
    try:
        args = parse_arguments()
        functions = load_functions(args.functions_definition)
        prompts = load_prompts(args.input)
        from llm_sdk import Small_LLM_Model

        model = Small_LLM_Model(
            model_name="Qwen/Qwen3-0.6B"
        )
        results = []
        for case in prompts:
            response = generate_response(model, case.prompt, functions)
            results.append(response.model_dump())

        output = Path(args.output)
        output.parent.mkdir(parents=True, exist_ok=True)
        content = json.dumps(results, indent=2, allow_nan=False)
        output.write_text(content + "\n", encoding="utf-8")
        print(f"JSON output successfully written to {output}")
    except Exception as error:
        print(f"Error: {error}", file=stderr)
        raise SystemExit(1)


if __name__ == "__main__":
    main()
