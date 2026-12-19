"""LaneSure read-only /ask application."""
import os, sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
env=Path(__file__).with_name(".env")
if env.exists():
    for line in env.read_text(encoding="utf-8-sig").splitlines():
        key,sep,val=line.strip().partition("=")
        if sep and not key.startswith("#"):os.environ.setdefault(key.strip(),val.strip())
from fastapi import FastAPI, Response, Header, HTTPException
from fastapi.responses import FileResponse, JSONResponse
from pydantic import BaseModel, Field
from typing import Literal
import hmac
from service import handle
from domain import DATA_DIR, Denied, identity
import feedback_memory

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
class UserFeedback(BaseModel):
    answer_id:str=Field(min_length=32,max_length=32,pattern=r"^[0-9a-f]{32}$")
    helpful:bool
    user:User
    comment:str|None=Field(default=None,max_length=500)
class HumanReview(BaseModel):
    decision:Literal["approve","reject"]
    reviewer_id:str=Field(min_length=1,max_length=80)
    note:str|None=Field(default=None,max_length=500)
app=FastAPI(title="LaneSure Claims Intelligence",version="0.1.0")
@app.get("/",include_in_schema=False)
def ui():return FileResponse(Path(__file__).with_name("static")/"index.html")
@app.get("/health")
def health():
    ready=(DATA_DIR/"database/lanesure_claims.db").is_file() and (DATA_DIR/"documents").is_dir()
    return JSONResponse({"status":"ok" if ready else "missing_private_input","mode":"read-only"},status_code=200 if ready else 503)
@app.post("/ask",response_model=Answer)
def ask(req:Ask,response:Response):return handle(req,response)

def require_reviewer(token:str|None):
    expected=os.environ.get("FEEDBACK_REVIEW_TOKEN","")
    if not expected:
        raise HTTPException(status_code=503,detail="Human review is not configured.")
    if not token or not hmac.compare_digest(token,expected):
        raise HTTPException(status_code=403,detail="Reviewer authorization required.")

@app.post("/feedback")
def submit_feedback(req:UserFeedback):
    if not feedback_memory.enabled():
        raise HTTPException(status_code=503,detail="Feedback memory is not enabled.")
    try:
        identity(req.user)
    except Denied:
        raise HTTPException(status_code=403,detail="User identity could not be verified.")
    if not feedback_memory.record_user_feedback(req.answer_id,req.user.id,req.helpful,req.comment):
        raise HTTPException(status_code=404,detail="Feedback item is unavailable.")
    return {"recorded":True}

@app.get("/review/pending")
def list_pending_feedback(limit:int=50,x_feedback_review_token:str|None=Header(default=None)):
    require_reviewer(x_feedback_review_token)
    if not feedback_memory.enabled():
        raise HTTPException(status_code=503,detail="Feedback memory is not enabled.")
    try:
        return {"items":feedback_memory.pending_items(limit)}
    except Exception:
        raise HTTPException(status_code=503,detail="Feedback store is unavailable.")

@app.post("/review/{answer_id}")
def review_feedback(answer_id:str,req:HumanReview,
                    x_feedback_review_token:str|None=Header(default=None)):
    require_reviewer(x_feedback_review_token)
    if not feedback_memory.enabled():
        raise HTTPException(status_code=503,detail="Feedback memory is not enabled.")
    if not feedback_memory.review_answer(answer_id,req.decision,req.reviewer_id,req.note):
        raise HTTPException(status_code=404,detail="Feedback item is unavailable.")
    return {"reviewed":True,"status":"approved" if req.decision=="approve" else "rejected"}
if __name__=="__main__":
    import uvicorn
    uvicorn.run(app,host="0.0.0.0",port=int(os.environ.get("PORT","8000")))
