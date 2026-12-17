import json
import re
from typing import TYPE_CHECKING
import numpy as np
from .models import FunctionCallOutput, FunctionDefinition, ParameterType
from .prompt import build_prompt


if TYPE_CHECKING:
    from llm_sdk import Small_LLM_Model


def choose(model: "Small_LLM_Model", prompt: str, options: list[str]) -> str:
    """
    Select an option using constrained decoding.

    Restrict each token selection to tokens that match the remaining
    options. Continue until only one option remains.

    Args:
        model: Language model used to encode text and predict tokens.
        prompt: Input text provided to the model.
        options: List of permitted output strings.

    Returns:
        The selected option.

    Raises:
        ValueError: If the list of options is empty.
    """
    if not options:
        raise ValueError("Expected at least one option")
    input_ids = model.encode(prompt).flatten().tolist()
    candidates = {
        option: model.encode(option).flatten().tolist() for option in options
    }
    position = 0
    while len(candidates) > 1:
        allowed = {token_ids[position] for token_ids in candidates.values()}
        if len(allowed) == 1:
            token_id = next(iter(allowed))
        else:
            logits = model.get_logits_from_input_ids(input_ids)
            # Taking the maximum over allowed IDs masks every other token.
            token_id = max(allowed, key=logits.__getitem__)

        input_ids.append(token_id)
        filtered = {}

        for option, ids in candidates.items():
            if ids[position] == token_id:
                filtered[option] = ids

        candidates = filtered
        position += 1

    return next(iter(candidates))


def read_number(
    model: "Small_LLM_Model", prompt: str, kind: ParameterType
) -> int | float:
    """Generate a valid JSON number one character at a time.

    Args:
        model: Language model used to predict tokens.
        prompt: Input text provided to the model.
        kind: Expected numeric type, either "integer" or "number".

    Returns:
        An integer or floating-point value.

    Raises:
        ValueError: If generation exceeds the limit.
    """
    # Qwen encodes the space and minus sign together in a negative number.
    text = choose(model, prompt, [" ", " -"]).strip()
    prompt += " "
    for _ in range(64):
        allowed = list("0123456789")
        if text in ("0", "-0"):
            allowed = []  # JSON forbids a leading zero before another digit.
        if text and text[-1].isdigit():
            allowed.extend([",", "}"])
            if kind == "number" and "." not in text:
                allowed.append(".")

        char = choose(model, prompt + text, allowed)
        if char in (",", "}"):
            return int(text) if kind == "integer" else float(text)
        text += char

    raise ValueError("Number exceeded the generation limit")


# A JSON string can contain ordinary characters and escaped characters.
# A token may end partway through an escape, e.g. just after a backslash.
CONTENT = r' ?"(?:[^"\\\x00-\x1f]|\\["\\/bfnrt]|\\u[0-9a-fA-F]{4})*'
STRING_PREFIX = re.compile(CONTENT + r'(?:\\|\\u[0-9a-fA-F]{0,3})?')
STRING_END = re.compile('(' + CONTENT + r'")(?:,|}}?)?\s*')


def read_string(
    model: "Small_LLM_Model", prompt: str, max_tokens: int = 128
) -> str:
    """
    Generate a valid JSON string using constrained decoding.

    Args:
        model: Language model used to predict and decode tokens.
        prompt: Input text provided to the model.
        max_tokens: Maximum number of tokens to generate.

    Returns:
        The decoded string without the surrounding JSON quotes.

    Raises:
        ValueError: If no valid token is available or generation
            exceeds the token limit.
    """
    input_ids = model.encode(prompt).flatten().tolist()
    generated: list[int] = []

    for _ in range(max_tokens):
        logits = model.get_logits_from_input_ids(input_ids)
        # Check tokens in score order until we find the best legal one.
        for index in np.argsort(logits)[::-1]:
            token_id = int(index)
            if not model.decode([token_id]):
                continue
            # Decode together because a Unicode character may span tokens.
            text = model.decode(generated + [token_id])
            # A token can include the closing quote and a comma or braces.
            match = STRING_END.fullmatch(text)
            if match:
                value: str = json.loads(match.group(1))
                return value
            if STRING_PREFIX.fullmatch(text):
                input_ids.append(token_id)
                generated.append(token_id)
                break
        else:
            raise ValueError("No valid string token available")

    raise ValueError("String exceeded the generation limit")


def generate_response(
    model: "Small_LLM_Model",
    request: str,
    functions: list[FunctionDefinition],
) -> FunctionCallOutput:
    """
    Select a function and generate its arguments.

    Generate argument values in the order specified by the function
    definition. Restrict each value to its declared parameter type.

    Args:
        model: Language model used for constrained decoding.
        request: Original user request.
        functions: List of available function definitions.

    Returns:
        A function call containing the original request, selected
        function name, and generated arguments.

    Raises:
        ValueError: If the function list is empty, function names
            are duplicated, or argument generation fails.
    """
    prompt = build_prompt(request, functions)
    # Include the closing quote to distinguish names like "add" and "add_all".
    options = {
        json.dumps(f.name, ensure_ascii=False)[1:]: f for f in functions
    }
    if len(options) != len(functions):
        raise ValueError("Function names must be unique")
    name = choose(model, prompt, list(options))
    function = options[name]
    prompt += name + ', "parameters": {'

    arguments: dict[str, str | int | float | bool] = {}
    for key, parameter in function.parameters.items():
        if arguments:
            prompt += ", "
        prompt += json.dumps(key, ensure_ascii=False) + ":"
        if parameter.type == "string":
            arguments[key] = read_string(model, prompt)
        elif parameter.type == "boolean":
            choice = choose(model, prompt, [" true", " false"])
            arguments[key] = choice == " true"
        else:
            arguments[key] = read_number(model, prompt, parameter.type)
        prompt += " " + json.dumps(arguments[key], ensure_ascii=False)

    return FunctionCallOutput(
        prompt=request, name=function.name, parameters=arguments
    )
