"""Build Qwen chat prompts for function calls."""

from .models import FunctionDefinition


def build_prompt(
    request: str,
    functions: list[FunctionDefinition]
) -> str:
    """
    Build a prompt for Qwen to select one function and copy its arguments.

    The marker `<|im_start|>` starts a message. The role name follows it.
    The `user` message contains the instructions, function list, and request.
    The marker `<|im_end|>` ends this message.

    The `assistant` message starts with an empty `<think>` block. The goal is
    to encourage the model to proceed directly to the answer without generating
    a thinking section.

    The text `{"name": "` follows this block. Qwen can then supply the
    function name and complete the JSON object.

    Args:
        request: The user's request in its original form.
        functions: The function definitions available to Qwen.

    Returns:
        A string with the complete user message and the start of the
        assistant message.
    """
    catalog = []
    for function in functions:
        arguments = ", ".join(
            f"{name}: {parameter.type}"
            for name, parameter in function.parameters.items()
        )
        catalog.append(f"{function.name}({arguments}): {function.description}")

    return (
        "<|im_start|>user\n"
        "Choose one function and extract its arguments from the request. "
        "Copy the original values exactly. Do not compute the result. "
        'Return only JSON with keys "name" and "parameters".\n\n'
        "Functions:\n" + "\n".join(catalog) +
        f"\n\nRequest: {request}<|im_end|>\n"
        "<|im_start|>assistant\n<think>\n\n</think>\n\n"
        '{"name": "'
    )
