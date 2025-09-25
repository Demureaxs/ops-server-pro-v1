import os
from fastapi import FastAPI


HERE = os.path.dirname(os.path.abspath(__file__))
PROJECT_ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))

app = FastAPI()


@app.get("/test")
def test():
    return {"Bellends always have the name kier"}
