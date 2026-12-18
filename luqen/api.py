"""Loopback-first local HTTP API."""
from fastapi import FastAPI,HTTPException
from pydantic import BaseModel,Field
from .core import LuqenCore
app=FastAPI(title="LUQÉN Core",version="0.1.0"); core=LuqenCore()
class TaskIn(BaseModel):
    title:str; assigned_agent:str; description:str=""; priority:int=Field(default=3,ge=1,le=5)
class ApprovalIn(BaseModel):
    action_type:str; description:str; payload:dict={}
class DecisionIn(BaseModel): approve:bool
class OpportunityIn(BaseModel):
    name:str; model:str; description:str=""; evidence:str=""
    startup_cost_zar:float=Field(default=0,ge=0)
    demand:int=Field(default=1,ge=1,le=5); customer_pain:int=Field(default=1,ge=1,le=5)
    competition:int=Field(default=1,ge=1,le=5); launch_speed:int=Field(default=1,ge=1,le=5)
    margin:int=Field(default=1,ge=1,le=5); scalability:int=Field(default=1,ge=1,le=5)
    difficulty:int=Field(default=1,ge=1,le=5); risk:int=Field(default=1,ge=1,le=5)
@app.get("/health")
def health(): return {"ok":True,"service":"luqen-core"}
@app.get("/overview")
def overview(): return core.overview()
@app.get("/agents")
def agents(): return core.workforce()
@app.get("/tasks")
def tasks(): return core.tasks()
@app.post("/tasks")
def create_task(body:TaskIn):
    try: return core.create_task(**body.model_dump())
    except KeyError as e: raise HTTPException(404,str(e))
@app.post("/tasks/{task_id}/complete")
def complete_task(task_id:int,result:str=""):
    try: core.finish_task(task_id,result); return {"ok":True}
    except KeyError as e: raise HTTPException(404,str(e))
@app.post("/tasks/{task_id}/run")
def run_task(task_id:int):
    try: return core.run_task(task_id)
    except KeyError as e: raise HTTPException(404,str(e))
    except ValueError as e: raise HTTPException(409,str(e))
    except RuntimeError as e: raise HTTPException(503,str(e))
    except Exception as e: raise HTTPException(502,str(e))
@app.post("/approvals")
def request_approval(body:ApprovalIn):
    try: return {"approval_id":core.request_action(**body.model_dump())}
    except ValueError as e: raise HTTPException(400,str(e))
@app.post("/approvals/{approval_id}/decision")
def decide(approval_id:int,body:DecisionIn):
    try: core.decide_approval(approval_id,body.approve); return {"ok":True}
    except ValueError as e: raise HTTPException(409,str(e))
@app.post("/opportunities")
def add_opportunity(body:OpportunityIn): return core.add_opportunity(body.model_dump())

from pathlib import Path
from fastapi.responses import FileResponse
from .runtime import AgentRuntime
from .business import portfolio, validate_launch
from . import research
runtime=AgentRuntime(core)
@app.get("/hq")
def headquarters():
    return FileResponse(Path(__file__).with_name("hq.html"))
@app.get("/runtime")
def runtime_status(): return runtime.status()
@app.post("/runtime/start")
def runtime_start(): return {"started":runtime.start(),"status":runtime.status()}
@app.post("/runtime/pause")
def runtime_pause(): runtime.pause(); return runtime.status()
@app.post("/runtime/resume")
def runtime_resume(): runtime.resume(); return runtime.status()
@app.post("/runtime/stop")
def runtime_stop(): runtime.stop(); return runtime.status()
@app.get("/approvals")
def approvals():
    with core.db.connect() as c:
        return [dict(r) for r in c.execute("SELECT * FROM approvals ORDER BY id DESC LIMIT 100")]
@app.get("/messages")
def messages():
    with core.db.connect() as c:
        return [dict(r) for r in c.execute("SELECT * FROM messages ORDER BY id DESC LIMIT 100")]
@app.get("/events")
def events():
    with core.db.connect() as c:
        return [dict(r) for r in c.execute("SELECT * FROM events ORDER BY id DESC LIMIT 100")]
@app.get("/business/portfolio")
def business_portfolio(): return portfolio()
@app.post("/business/validate")
def business_validate(body:dict): return validate_launch(body)
@app.get("/research/hackernews")
def research_hn(q:str,limit:int=10):
    try: return research.hackernews_search(q,limit)
    except Exception as e: raise HTTPException(502,str(e))
@app.get("/research/arxiv")
def research_papers(q:str,limit:int=10):
    try: return research.arxiv_search(q,limit)
    except Exception as e: raise HTTPException(502,str(e))
