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
@app.get("/report/daily")
def daily_report(): return core.daily_report()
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
@app.post("/tasks/{task_id}/retry")
def retry_task(task_id:int):
    try: return core.retry_task(task_id)
    except KeyError as e: raise HTTPException(404,str(e))
    except ValueError as e: raise HTTPException(409,str(e))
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
def runtime_start():
    try: return {"started":runtime.start(),"status":runtime.status()}
    except RuntimeError as e: raise HTTPException(503,str(e))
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

class ProjectIn(BaseModel):
    name:str
    objective:str=""
    budget_zar:float=Field(default=0,ge=0)
class MemoryIn(BaseModel):
    agent_id:str
    content:str
    memory_type:str="note"
    source:str="agent"
class FinanceIn(BaseModel):
    entry_type:str
    status:str
    amount_zar:float=Field(ge=0)
    description:str
    reference:str=""
class ContactIn(BaseModel):
    name:str
    organization:str=""
    email:str=""
    source:str="manual"
    notes:str=""
class DraftIn(BaseModel):
    title:str
    channel:str
    body:str
class MessageIn(BaseModel):
    sender:str
    recipient:str
    body:str
@app.get("/projects")
def projects(): return core.projects()
@app.post("/projects")
def create_project(body:ProjectIn): return {"project_id":core.create_project(**body.model_dump())}
@app.post("/projects/{project_id}/tasks/{task_id}")
def attach_project_task(project_id:int,task_id:int):
    try: core.attach_task(project_id,task_id); return {"ok":True}
    except Exception as e: raise HTTPException(404,str(e))
@app.get("/projects/{project_id}/tasks")
def project_tasks(project_id:int): return core.project_tasks(project_id)
@app.get("/memory")
def memories(agent_id:str|None=None,limit:int=100): return core.memories(agent_id,limit)
@app.post("/memory")
def remember(body:MemoryIn):
    try: return {"memory_id":core.remember(**body.model_dump())}
    except KeyError as e: raise HTTPException(404,str(e))
@app.get("/finance")
def finance(): return core.finance_summary()
@app.post("/finance")
def finance_entry(body:FinanceIn):
    try: return {"entry_id":core.finance_entry(**body.model_dump())}
    except ValueError as e: raise HTTPException(400,str(e))
@app.get("/crm/contacts")
def contacts(): return core.contacts()
@app.post("/crm/contacts")
def add_contact(body:ContactIn): return {"contact_id":core.add_contact(**body.model_dump())}
@app.get("/content/drafts")
def drafts(): return core.content_drafts()
@app.post("/content/drafts")
def add_draft(body:DraftIn): return {"draft_id":core.add_content_draft(**body.model_dump())}
@app.post("/messages")
def send_internal_message(body:MessageIn):
    try: return {"message_id":core.message(**body.model_dump())}
    except KeyError as e: raise HTTPException(404,str(e))

class PlanIn(BaseModel):
    objective:str
@app.get("/opportunities")
def opportunities():
    with core.db.connect() as c: return [dict(r) for r in c.execute("SELECT * FROM opportunities ORDER BY score DESC,id DESC")]
@app.post("/projects/{project_id}/plan")
def plan_project(project_id:int,body:PlanIn):
    try: return {"tasks":core.plan_project(project_id,body.objective)}
    except KeyError as e: raise HTTPException(404,str(e))
    except ValueError as e: raise HTTPException(422,str(e))
    except Exception as e: raise HTTPException(503,str(e))

class CallRequestIn(BaseModel):
    to:str
    message:str=Field(min_length=1,max_length=1000)
@app.post("/voice/calls/request")
def request_call(body:CallRequestIn):
    if not body.to.startswith("+"): raise HTTPException(422,"Use E.164 phone format.")
    try: return {"approval_id":core.request_action("phone_call","Request phone call to "+body.to,body.model_dump()),"status":"pending"}
    except ValueError as e: raise HTTPException(400,str(e))
@app.post("/voice/calls/{approval_id}/execute")
def execute_call(approval_id:int):
    try: return core.execute_approved_call(approval_id)
    except KeyError as e: raise HTTPException(404,str(e))
    except ValueError as e: raise HTTPException(409,str(e))
    except RuntimeError as e: raise HTTPException(503,str(e))
    except Exception as e: raise HTTPException(502,str(e))

class VoiceTextIn(BaseModel):
    text:str
class VoiceListenIn(BaseModel):
    seconds:int=Field(default=8,ge=1,le=30)
@app.post("/voice/speak")
def voice_speak(body:VoiceTextIn):
    try:
        from .voice import speak
        speak(body.text)
        return {"ok":True}
    except Exception as e: raise HTTPException(503,str(e))
@app.post("/voice/listen")
def voice_listen(body:VoiceListenIn):
    try:
        from .voice import listen
        return {"text":listen(body.seconds)}
    except Exception as e: raise HTTPException(503,str(e))
