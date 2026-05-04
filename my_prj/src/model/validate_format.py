from pydantic import BaseModel # pyright: ignore[reportMissingImports]
from typing import Any

class Parameters(BaseModel):
  type : str

class Func_Definition(BaseModel):
  name : str
  description : str
  parameters : dict[str, Parameters]
  returns : dict[str, Any]

class Func_calling(BaseModel):
  prompts : str