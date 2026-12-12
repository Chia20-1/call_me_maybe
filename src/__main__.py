import argparse
from pathlib import Path
from typing import Any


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
    parser = parse_arguments()


if __name__ == "__main__":
    main()
