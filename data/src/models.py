from typing import Any, Literal
from pydantic import BaseModel


ParameterType = Literal["number", "integer", "string", "boolean"]


class ParameterDefinition(BaseModel):
    """
    """
    type: ParameterType


class FunctionDefinition(BaseModel):
    """
    """
    name: str
    description: str
    parameters: dict[str, ParameterDefinition]
    returns: ParameterDefinition

    @property
    def full_definition(self) -> str:
        """
        """
        return self.model_dump_json()


class PromptCase(BaseModel):
    """
    """
    prompt: str


class FunctionCallOutput(BaseModel):
    """
    """
    prompt: str
    name: str
    parameters: dict[str, Any]
