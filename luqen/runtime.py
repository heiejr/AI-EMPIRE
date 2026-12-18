"""Background queue runner. Actual model execution only occurs when Ollama is configured."""
import threading,time
from .core import LuqenCore
from .providers import OllamaProvider
class AgentRuntime:
    def __init__(self,core=None,poll_seconds=3):
        self.core=core or LuqenCore(); self.poll_seconds=poll_seconds
        self._stop=threading.Event(); self._pause=threading.Event(); self._thread=None
        self.last_error=None; self.completed=0
    def start(self):
        provider=OllamaProvider(); state=provider.available()
        if not state["available"]: raise RuntimeError("Ollama is not running. Start Ollama before starting agents.")
        if not provider.model: raise RuntimeError("Set LUQEN_OLLAMA_MODEL to a model installed in Ollama before starting agents.")
        if provider.model not in state["models"]: raise RuntimeError(f"Configured model {provider.model} is not installed in Ollama.")
        if self._thread and self._thread.is_alive(): return False
        self._stop.clear()
        self._thread=threading.Thread(target=self._loop,name="luqen-agent-runtime",daemon=True)
        self._thread.start(); return True
    def pause(self): self._pause.set()
    def resume(self): self._pause.clear()
    def stop(self):
        self._stop.set()
        if self._thread and self._thread.is_alive(): self._thread.join(timeout=5)
    def status(self):
        return {"running":bool(self._thread and self._thread.is_alive()),"paused":self._pause.is_set(),"completed_tasks":self.completed,"last_error":self.last_error}
    def _loop(self):
        provider=OllamaProvider()
        while not self._stop.is_set():
            if self._pause.is_set(): self._stop.wait(self.poll_seconds); continue
            try:
                with self.core.db.connect() as c:
                    row=c.execute("SELECT id FROM tasks WHERE status='queued' ORDER BY priority DESC,id LIMIT 1").fetchone()
                if row:
                    self.core.run_task(row["id"],provider); self.completed+=1; self.last_error=None
                else: self._stop.wait(self.poll_seconds)
            except Exception as exc:
                self.last_error=str(exc); self._stop.wait(self.poll_seconds)
