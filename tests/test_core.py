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
    core.finish_task(task["id"],"Three ideas found")
    assert core.get_task(task["id"])["status"]=="completed"
def test_protected_action_requires_approval(core):
    aid=core.request_action("publish","Publish landing page",{"url":"https://example.com"})
    with core.db.connect() as c: row=c.execute("SELECT status FROM approvals WHERE id=?",(aid,)).fetchone()
    assert row["status"]=="pending"; core.decide_approval(aid,False)
def test_unprotected_action_rejected(core):
    with pytest.raises(ValueError): core.request_action("internal_research","Search notes")
def test_opportunity_score_bounded():
    score=opportunity_score({"demand":5,"customer_pain":5,"competition":1,"launch_speed":5,"margin":5,"scalability":5,"difficulty":1,"risk":1,"startup_cost_zar":0})
    assert 0<score<=100
