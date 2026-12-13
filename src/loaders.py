import json
from pydantic import TypeAdapter, ValidationError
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
        raise ParserError(f"Expected a JSON array in {path}")
    if not raw:
        raise ParserError(f"Expected a non-empty JSON array in {path}")
    
    try:
        return adapter.validate_python(raw)
    except ValidationError as exc:
        raise ParserError(f"Invalid data in {path}: {exc}") from exc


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
        raise ParserError(f"Expected a JSON array in {path}")
    if not raw:
        raise ParserError(f"Expected a non-empty JSON array in {path}")
    
    try:
        return adapter.validate_python(raw)
    except ValidationError as exc:
        raise ParserError(f"Invalid data in {path}: {exc}") from exc
