"""SQLite persistence layer."""
import os, sqlite3
from pathlib import Path
from contextlib import contextmanager
DEFAULT_DB = Path(os.getenv("LUQEN_DATA_DIR") or (Path.home() / ".luqen")) / "luqen.db"
SCHEMA = """
PRAGMA foreign_keys=ON;
CREATE TABLE IF NOT EXISTS agents (id TEXT PRIMARY KEY,name TEXT NOT NULL,department TEXT NOT NULL,mission TEXT NOT NULL,status TEXT NOT NULL DEFAULT 'idle',current_task_id INTEGER,created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP);
CREATE TABLE IF NOT EXISTS tasks (id INTEGER PRIMARY KEY AUTOINCREMENT,title TEXT NOT NULL,description TEXT NOT NULL DEFAULT '',assigned_agent TEXT NOT NULL REFERENCES agents(id),status TEXT NOT NULL DEFAULT 'queued',priority INTEGER NOT NULL DEFAULT 3,result TEXT,created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,updated_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP);
CREATE TABLE IF NOT EXISTS messages (id INTEGER PRIMARY KEY AUTOINCREMENT,sender TEXT NOT NULL,recipient TEXT NOT NULL,body TEXT NOT NULL,created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP);
CREATE TABLE IF NOT EXISTS approvals (id INTEGER PRIMARY KEY AUTOINCREMENT,action_type TEXT NOT NULL,description TEXT NOT NULL,payload TEXT NOT NULL DEFAULT '{}',status TEXT NOT NULL DEFAULT 'pending',created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,decided_at TEXT);
CREATE TABLE IF NOT EXISTS opportunities (id INTEGER PRIMARY KEY AUTOINCREMENT,name TEXT NOT NULL,model TEXT NOT NULL,description TEXT NOT NULL DEFAULT '',evidence TEXT NOT NULL DEFAULT '',startup_cost_zar REAL NOT NULL DEFAULT 0,demand INTEGER NOT NULL DEFAULT 1,customer_pain INTEGER NOT NULL DEFAULT 1,competition INTEGER NOT NULL DEFAULT 1,launch_speed INTEGER NOT NULL DEFAULT 1,margin INTEGER NOT NULL DEFAULT 1,scalability INTEGER NOT NULL DEFAULT 1,difficulty INTEGER NOT NULL DEFAULT 1,risk INTEGER NOT NULL DEFAULT 1,score REAL NOT NULL DEFAULT 0,status TEXT NOT NULL DEFAULT 'research',created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP);
CREATE TABLE IF NOT EXISTS events (id INTEGER PRIMARY KEY AUTOINCREMENT,kind TEXT NOT NULL,detail TEXT NOT NULL,data TEXT NOT NULL DEFAULT '{}',created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP);
CREATE TABLE IF NOT EXISTS agent_memory (id INTEGER PRIMARY KEY AUTOINCREMENT,agent_id TEXT NOT NULL REFERENCES agents(id),memory_type TEXT NOT NULL DEFAULT 'note',content TEXT NOT NULL,source TEXT NOT NULL DEFAULT 'agent',created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP);
CREATE TABLE IF NOT EXISTS projects (id INTEGER PRIMARY KEY AUTOINCREMENT,name TEXT NOT NULL,objective TEXT NOT NULL DEFAULT '',status TEXT NOT NULL DEFAULT 'planning',budget_zar REAL NOT NULL DEFAULT 0,created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,updated_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP);
CREATE TABLE IF NOT EXISTS project_tasks (project_id INTEGER NOT NULL REFERENCES projects(id) ON DELETE CASCADE,task_id INTEGER NOT NULL REFERENCES tasks(id) ON DELETE CASCADE,PRIMARY KEY(project_id,task_id));
CREATE TABLE IF NOT EXISTS finance_entries (id INTEGER PRIMARY KEY AUTOINCREMENT,entry_type TEXT NOT NULL,status TEXT NOT NULL,amount_zar REAL NOT NULL CHECK(amount_zar>=0),description TEXT NOT NULL,reference TEXT NOT NULL DEFAULT '',created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP);
CREATE TABLE IF NOT EXISTS crm_contacts (id INTEGER PRIMARY KEY AUTOINCREMENT,name TEXT NOT NULL,organization TEXT NOT NULL DEFAULT '',email TEXT NOT NULL DEFAULT '',source TEXT NOT NULL DEFAULT 'manual',status TEXT NOT NULL DEFAULT 'prospect',notes TEXT NOT NULL DEFAULT '',created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP);
CREATE TABLE IF NOT EXISTS content_drafts (id INTEGER PRIMARY KEY AUTOINCREMENT,title TEXT NOT NULL,channel TEXT NOT NULL,body TEXT NOT NULL,status TEXT NOT NULL DEFAULT 'draft',created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP);
"""
class Database:
    def __init__(self,path=DEFAULT_DB):
        self.path=Path(path); self.path.parent.mkdir(parents=True,exist_ok=True); self.initialize()
    @contextmanager
    def connect(self):
        conn=sqlite3.connect(self.path,timeout=20); conn.row_factory=sqlite3.Row; conn.execute("PRAGMA foreign_keys=ON")
        try: yield conn; conn.commit()
        except Exception: conn.rollback(); raise
        finally: conn.close()
    def initialize(self):
        with self.connect() as conn: conn.executescript(SCHEMA)
    def event(self,kind,detail,data=None):
        import json
        with self.connect() as conn: conn.execute("INSERT INTO events(kind,detail,data) VALUES(?,?,?)",(kind,detail,json.dumps(data or {})))
    def backup(self,destination):
        dest=sqlite3.connect(str(destination))
        try:
            with self.connect() as source: source.backup(dest)
        finally: dest.close()
