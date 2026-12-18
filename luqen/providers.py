"""Optional local Ollama adapter with simple .env loading."""
import os
from pathlib import Path
import requests
def load_env():
    path=Path(__file__).resolve().parent.parent/".env"
    if path.exists():
        for line in path.read_text(encoding="utf-8").splitlines():
            line=line.strip()
            if not line or line.startswith("#") or "=" not in line: continue
            key,value=line.split("=",1)
            os.environ.setdefault(key.strip(),value.strip().strip('"').strip("'"))
load_env()
class OllamaProvider:
    def __init__(self,base_url=None,model=None,timeout=180):
        self.base_url=(base_url or os.getenv("LUQEN_OLLAMA_URL","http://127.0.0.1:11434")).rstrip("/")
        self.model=model or os.getenv("LUQEN_OLLAMA_MODEL")
        self.timeout=timeout
    def available(self):
        try:
            r=requests.get(f"{self.base_url}/api/tags",timeout=3); r.raise_for_status()
            return {"available":True,"models":[m.get("name") for m in r.json().get("models",[])]}
        except requests.RequestException as exc:
            return {"available":False,"error":str(exc),"models":[]}
    def generate(self,prompt,system=None):
        if not self.model: raise RuntimeError("Set LUQEN_OLLAMA_MODEL in .env after installing and pulling a model.")
        payload={"model":self.model,"prompt":prompt,"stream":False}
        if system: payload["system"]=system
        r=requests.post(f"{self.base_url}/api/generate",json=payload,timeout=self.timeout); r.raise_for_status()
        return r.json().get("response","")
