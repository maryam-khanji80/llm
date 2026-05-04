import json
from typing import TypeAdapter
from my_prj.src.model.validate_format import Func_Definition, Func_calling

def load_funcjson(data):
  try:
    with open(data, 'r') as d:
      js = json.load(d)
  except json.JSONDecodeError :
    raise SystemExit("Error json")
  except FileNotFoundError:
    raise SystemExit("error not found")
  
  if not isinstance(js , list):
    raise SystemExit("error not list")

  try:
    return TypeAdapter(list[Func_Definition]).validate_python(js)
  except ValidationError:
    raise SystemExit()
  
def call_funcjson(data):
  try:
    with open(data, 'r') as d:
      js = json.load(d)
  except json.JSONDecodeError :
    raise SystemExit("Error json")
  except FileNotFoundError:
    raise SystemExit("error not found")
  
  if not isinstance(js , list):
    raise SystemExit("error not list")

  try:
    return TypeAdapter(list[Func_calling]).validate_python(js)
  except ValidationError:
    raise SystemExit()
  
  
  

  