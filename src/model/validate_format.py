# ABOUTME: Pydantic models for validating function definitions and calling results.
# ABOUTME: Used for input parsing and output serialization.

from typing import Any
from pydantic import BaseModel


class Parameters(BaseModel):
    """A single parameter definition with its type."""

    type: str


class Func_Definition(BaseModel):
    """A complete function definition including name, description, and parameters."""

    name: str
    description: str
    parameters: dict[str, Parameters]
    returns: dict[str, Any]


class Func_calling(BaseModel):
    """A single prompt to be processed."""

    prompt: str


class FuncCallingResult(BaseModel):
    """The output for one processed prompt."""

    prompt: str
    name: str
    parameters: dict[str, Any]