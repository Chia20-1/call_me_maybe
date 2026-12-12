import json
from pydantic import TypeAdapter
from .models import FunctionDefinition, PromptInput
from .errors import ParserError


def load_functions(path: str) -> list[FunctionDefinition]:
    """
    Load and validate function definitions from a JSON file.

    Args:
        path: Path to the UTF-8 JSON file.

    Returns:
        A list of validated function definitions in file order.

    Raises:
        ParserError: If the file does not exist, contains invalid JSON,
            or does not contain a non-empty JSON array.
        ValidationError: If an array item does not match the
            FunctionDefinition model.
    """
    adapter = TypeAdapter(list[FunctionDefinition])

    try:
        with open(path, encoding="utf-8") as file:
            raw = json.load(file)
    except FileNotFoundError:
        raise ParserError(f"Functions definition file not found: {path}")
    except json.JSONDecodeError as exc:
        raise ParserError(f"Invalid JSON in {path}: {exc}") from exc

    if not isinstance(raw, list):
        raise ParserError(
            "Functions definition file must contain a JSON array"
        )
    if not raw:
        raise ParserError(
            "Functions definition file is empty"
        )
    return adapter.validate_python(raw)


def load_prompts(path: str) -> list[PromptInput]:
    """
    Load and validate prompt test cases from a JSON file.

    Args:
        path: Path to the UTF-8 JSON file.

    Returns:
        A list of validated PromptInput objects in file order.

    Raises:
        ParserError: If the file does not exist, contains invalid JSON,
            or does not contain a non-empty JSON array.
        ValidationError: If an array item does not match the PromptInput model.
    """
    adapter = TypeAdapter(list[PromptInput])

    try:
        with open(path, encoding="utf-8") as file:
            raw = json.load(file)
    except FileNotFoundError:
        raise ParserError(f"Function calling test file not found: {path}")
    except json.JSONDecodeError as exc:
        raise ParserError(f"Invalid JSON in {path}: {exc}") from exc
    
    if not isinstance(raw, list):
        raise ParserError(
            "Function calling tests file must contain a JSON array"
        )
    if not raw:
        raise ParserError(
            "Function calling tests file is empty"
        )
    return adapter.validate_python(raw)
