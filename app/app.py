"""LaneSure read-only /ask application."""
import os, sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
env=Path(__file__).with_name(".env")
if env.exists():
    for line in env.read_text(encoding="utf-8-sig").splitlines():
        key,sep,val=line.strip().partition("=")
        if sep and not key.startswith("#"):os.environ.setdefault(key.strip(),val.strip())
from fastapi import FastAPI
from fastapi.responses import FileResponse
from pydantic import BaseModel, Field
from service import handle

class User(BaseModel):
    id:str=Field(min_length=1,max_length=80)
    role:str=Field(min_length=1,max_length=40)
class Ask(BaseModel):
    question:str=Field(min_length=1,max_length=3000)
    user:User
    conversation_id:str|None=Field(default=None,max_length=150)
class Answer(BaseModel):
    answer:str
    value:int|float|str|None
    sources:list[str]
    refused:bool
app=FastAPI(title="LaneSure Claims Intelligence",version="0.1.0")
@app.get("/",include_in_schema=False)
def ui():return FileResponse(Path(__file__).with_name("static")/"index.html")
@app.get("/health")
def health():return {"status":"ok","mode":"read-only"}
@app.post("/ask",response_model=Answer)
def ask(req:Ask):return handle(req)
if __name__=="__main__":
    import uvicorn
    uvicorn.run(app,host="0.0.0.0",port=int(os.environ.get("PORT","8000")))
