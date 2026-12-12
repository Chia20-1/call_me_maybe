from typing import Any, Literal
from pydantic import BaseModel


ParameterType = Literal["number", "integer", "string", "boolean"]


class ParameterDefinition(BaseModel):
    """
    Describe the type of a function parameter or return value.

    Attributes:
        type: One of "number", "integer", "string", or "boolean".
    """
    type: ParameterType


class FunctionDefinition(BaseModel):
    """
    Describe a function's purpose, parameters, and return type.

    Attributes:
        name: Name of the function.
        description: Explanation of what the function does.
        parameters: Mapping from parameter names to their type definitions.
        returns: Type definition for the function's return value.
    """
    name: str
    description: str
    parameters: dict[str, ParameterDefinition]
    returns: ParameterDefinition

    @property
    def full_definition(self) -> str:
        """The complete function definition as a JSON string."""
        return self.model_dump_json()


class PromptInput(BaseModel):
    """
    Represent a single prompt test case.

    Attributes:
        prompt: Input text for the test case.
    """
    prompt: str


class FunctionCallOutput(BaseModel):
    """
    Represent the function call selected for a prompt.

    Attributes:
        prompt: Original input text.
        name: Name of the selected function.
        parameters: Mapping from parameter names to argument values.
    """
    prompt: str
    name: str
    parameters: dict[str, Any]
