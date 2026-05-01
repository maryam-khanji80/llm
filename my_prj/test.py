import numpy as np
from pydantic import BaseModel

class User(BaseModel):
	name:str
	age:int

print(np.array([1,2,3]))
print(User(name="Ali", age= 23))