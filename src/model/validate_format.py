from typing import Any

from pydantic import BaseModel


class Parameters(BaseModel):
    """Single parameter definition."""

    type: str


class Func_Definition(BaseModel):
    """Function definition."""

    name: str
    description: str
    parameters: dict[str, Parameters]
    returns: dict[str, Any]


class Func_calling(BaseModel):
    """Single input prompt."""

    prompt: str


class FuncCallingResult(BaseModel):
    """Processed function call result."""

    prompt: str
    name: str
    parameters: dict[str, Any]
