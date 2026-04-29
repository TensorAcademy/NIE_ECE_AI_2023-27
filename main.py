from fastapi import FastAPI
from pydantic import BaseModel
import numpy as np
from helloworld import hello_world
app = FastAPI()

class Input(BaseModel):
    string: str
    
@app.get("/Hello")
def hello():
    return {"message": hello_world()}