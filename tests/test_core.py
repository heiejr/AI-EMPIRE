import pytest
from luqen.agents import AGENTS
from luqen.core import LuqenCore,opportunity_score
from luqen.db import Database
@pytest.fixture
def core(tmp_path): return LuqenCore(Database(tmp_path/"test.db"))
def test_registers_35_agents(core):
    assert len(core.workforce())==35 and len(AGENTS)==35
def test_task_lifecycle(core):
    task=core.create_task("Research R0 opportunities","opportunity_hunter")
    assert task["status"]=="queued"
    assert next(a for a in core.workforce() if a["id"]=="opportunity_hunter")["status"]=="queued"
    core.finish_task(task["id"],"Three ideas found")
    assert core.get_task(task["id"])["status"]=="completed"
    assert next(a for a in core.workforce() if a["id"]=="opportunity_hunter")["status"]=="idle"
def test_protected_action_requires_approval(core):
    aid=core.request_action("publish","Publish landing page",{"url":"https://example.com"})
    with core.db.connect() as c: row=c.execute("SELECT status FROM approvals WHERE id=?",(aid,)).fetchone()
    assert row["status"]=="pending"; core.decide_approval(aid,False)
def test_unprotected_action_rejected(core):
    with pytest.raises(ValueError): core.request_action("internal_research","Search notes")
def test_opportunity_score_bounded():
    score=opportunity_score({"demand":5,"customer_pain":5,"competition":1,"launch_speed":5,"margin":5,"scalability":5,"difficulty":1,"risk":1,"startup_cost_zar":0})
    assert 0<score<=100

def test_persistent_memory_and_projects(core):
    core.remember("ceo","Owner requires approval before publishing.")
    assert "Owner requires approval" in core.memories("ceo")[0]["content"]
    project=core.create_project("MVP","Build first release",0)
    task=core.create_task("Implement API","software_developer")
    core.attach_task(project,task["id"])
    assert core.project_tasks(project)[0]["id"]==task["id"]

def test_finance_is_not_fabricated(core):
    assert core.finance_summary()["received_revenue"]==0
    core.finance_entry("revenue","potential",500,"Forecast only")
    core.finance_entry("revenue","received",100,"Test payment")
    core.finance_entry("expense","paid",20,"Test expense")
    summary=core.finance_summary()
    assert summary["potential_revenue"]==500
    assert summary["cash_profit_received"]==80

def test_crm_and_content_records(core):
    core.add_contact("Example prospect",organization="Example Co")
    core.add_content_draft("Sample article","blog","Draft only")
    assert len(core.contacts())==1
    assert core.content_drafts()[0]["status"]=="draft"

def test_ceo_delegates_validated_project_plan(core):
    class Planner:
        def generate(self,prompt,system=None):
            return '[{"title":"Research demand","description":"Find evidence","assigned_agent":"market_research","priority":5},{"title":"Review risks","description":"Assess risks","assigned_agent":"business_validation","priority":4}]'
    project=core.create_project("Test venture","Validate a business")
    tasks=core.plan_project(project,"Validate a zero-budget business",Planner())
    assert len(tasks)==2
    assert len(core.project_tasks(project))==2
    assert len(core.memories("ceo"))==1

def test_phone_call_requires_explicit_approval(core):
    aid=core.request_action("phone_call","Call owner-approved contact",{"to":"+27123456789","message":"Test"})
    with core.db.connect() as c:
        assert c.execute("SELECT status FROM approvals WHERE id=?",(aid,)).fetchone()["status"]=="pending"

def test_agents_read_inbox_and_report_to_leadership(core):
    class Worker:
        def __init__(self): self.prompt=""
        def generate(self,prompt,system=None):
            self.prompt=prompt
            return "Research completed with two sourced findings."
    worker=Worker()
    task=core.create_task("Research a customer problem","market_research","Find public evidence")
    core.message("ceo","market_research","Prioritize evidence over assumptions.")
    result=core.run_task(task["id"],worker)
    assert result["status"]=="completed"
    assert "Prioritize evidence over assumptions." in worker.prompt
    with core.db.connect() as c:
        reports=[dict(m) for m in c.execute("SELECT * FROM messages WHERE sender='market_research' AND recipient='ceo' ORDER BY id DESC")]
    assert reports and "Research completed" in reports[0]["body"]

def test_task_claim_is_atomic(core):
    class Worker:
        def generate(self,prompt,system=None): return "done"
    task=core.create_task("Single execution","qa")
    core.run_task(task["id"],Worker())
    with pytest.raises(ValueError):
        core.run_task(task["id"],Worker())

def test_daily_report_uses_only_recorded_financials(core):
    core.create_task("Investigate demand","market_research")
    core.finance_entry("revenue","potential",900,"Unverified forecast")
    report=core.daily_report()
    assert report["tasks_by_status"]["queued"]==1
    assert report["finance"]["potential_revenue"]==900
    assert report["finance"]["received_revenue"]==0
    assert "not cash received" in report["disclaimer"]

def test_failed_task_requires_explicit_retry(core):
    task=core.create_task("Retryable task","qa")
    class Broken:
        def generate(self,prompt,system=None): raise RuntimeError("temporary model failure")
    with pytest.raises(RuntimeError):
        core.run_task(task["id"],Broken())
    assert core.get_task(task["id"])["status"]=="failed"
    requeued=core.retry_task(task["id"])
    assert requeued["status"]=="queued"
    with pytest.raises(ValueError):
        core.retry_task(task["id"])
