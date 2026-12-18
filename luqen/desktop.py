"""PySide6 desktop control room for LUQÉN."""
import sys
from PySide6.QtCore import Qt, QTimer
from PySide6.QtWidgets import (QApplication,QMainWindow,QWidget,QVBoxLayout,QHBoxLayout,
    QLabel,QPushButton,QTabWidget,QTableWidget,QTableWidgetItem,QHeaderView,QMessageBox)
from .core import LuqenCore
from .providers import OllamaProvider

class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.core=LuqenCore()
        self.setWindowTitle("LUQÉN | Business Operating System")
        self.resize(1180,760)
        self.setStyleSheet("""
        QMainWindow,QWidget { background:#0a0d16; color:#e7ecff; font-family:Segoe UI; }
        QLabel#hero { font-size:25px; font-weight:700; color:#b7c9ff; padding:10px; }
        QLabel#metric { background:#131a2b; border:1px solid #263657; border-radius:10px; padding:16px; font-size:16px; }
        QPushButton { background:#263b65; border:0; border-radius:7px; padding:9px 15px; color:white; }
        QPushButton:hover { background:#36558b; }
        QTabWidget::pane { border:1px solid #263657; }
        QTabBar::tab { background:#121a2b; padding:12px 18px; }
        QTabBar::tab:selected { background:#263b65; }
        QTableWidget { background:#0e1422; gridline-color:#26334d; border:0; }
        QHeaderView::section { background:#17233a; color:#dce6ff; padding:8px; border:0; }
        """)
        root=QWidget(); layout=QVBoxLayout(root)
        hero=QLabel("LUQÉN  /  AUTONOMOUS BUSINESS SYSTEM"); hero.setObjectName("hero")
        layout.addWidget(hero)
        self.metrics=QHBoxLayout(); layout.addLayout(self.metrics)
        self.metric_labels=[]
        for _ in range(4):
            label=QLabel("Loading…"); label.setObjectName("metric"); self.metrics.addWidget(label); self.metric_labels.append(label)
        self.tabs=QTabWidget(); layout.addWidget(self.tabs)
        self.agent_table=self.table(["Agent","Department","Status","Current task"])
        self.task_table=self.table(["ID","Task","Assigned agent","Status","Priority"])
        self.tabs.addTab(self.agent_table,"Workforce")
        self.tabs.addTab(self.task_table,"Tasks")
        self.activity=QLabel("System ready. No model activity is simulated.")
        self.activity.setWordWrap(True); layout.addWidget(self.activity)
        controls=QHBoxLayout()
        refresh=QPushButton("Refresh"); refresh.clicked.connect(self.refresh)
        ollama=QPushButton("Check local AI"); ollama.clicked.connect(self.check_ollama)
        controls.addWidget(refresh); controls.addWidget(ollama); controls.addStretch()
        layout.addLayout(controls)
        self.setCentralWidget(root)
        self.timer=QTimer(self); self.timer.timeout.connect(self.refresh); self.timer.start(5000)
        self.refresh()
    def table(self,headers):
        t=QTableWidget(0,len(headers)); t.setHorizontalHeaderLabels(headers)
        t.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        t.setEditTriggers(QTableWidget.NoEditTriggers); t.setSelectionBehavior(QTableWidget.SelectRows)
        return t
    def refresh(self):
        overview=self.core.overview()
        vals=[f"AGENTS  {overview['agents_registered']}",f"TASKS  {sum(overview['tasks_by_status'].values()) if overview['tasks_by_status'] else 0}",f"PENDING APPROVALS  {overview['pending_approvals']}",f"OPPORTUNITIES  {overview['opportunities']}"]
        for label,value in zip(self.metric_labels,vals): label.setText(value)
        agents=self.core.workforce(); self.agent_table.setRowCount(len(agents))
        for i,a in enumerate(agents):
            vals=[a["name"],a["department"],a["status"],str(a["current_task_id"] or "—")]
            for j,v in enumerate(vals): self.agent_table.setItem(i,j,QTableWidgetItem(str(v)))
        tasks=self.core.tasks(); self.task_table.setRowCount(len(tasks))
        for i,t in enumerate(tasks):
            vals=[t["id"],t["title"],t["assigned_agent"],t["status"],t["priority"]]
            for j,v in enumerate(vals): self.task_table.setItem(i,j,QTableWidgetItem(str(v)))
        self.activity.setText("Persistent local state loaded. Registered roles are idle until real tasks and an AI provider are configured.")
    def check_ollama(self):
        state=OllamaProvider().available()
        msg=("Ollama is available. Models: "+", ".join(state["models"])) if state["available"] else ("Ollama not available: "+state.get("error","unknown error"))
        QMessageBox.information(self,"Local AI status",msg)

def main():
    app=QApplication(sys.argv); window=MainWindow(); window.show(); sys.exit(app.exec())
if __name__=="__main__": main()
