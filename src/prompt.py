from .models import FunctionDefinition


def _build_function_catalog(
    functions: list[FunctionDefinition]
) -> str:
    definitions: list[str] = []

    for function in functions:
        definitions.append(function.full_definition)

    joined = ",\n".join(definitions)
    catalog = "[\n" + joined + "\n]"
    return catalog


def build_prompt(
    request: str,
    functions: list[FunctionDefinition]
) -> str:
    catalog = _build_function_catalog(functions)
    instruction = (
        "Select one function from the list below. "
        "Get the argument values from the user request. "
        "Use the parameter names and types in the function definition. "
        "Return only a JSON object with the keys 'name' and 'parameters'. "
        "Do not run the function or answer the request directly."
    )
    return (
        f"{instruction}\n\n"
        f"Available functions:\n{catalog}\n\n"
        f"User request:\n{request}"
    )
