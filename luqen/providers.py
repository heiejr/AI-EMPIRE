"""Optional local Ollama adapter."""
import requests
class OllamaProvider:
    def __init__(self,base_url="http://127.0.0.1:11434",model=None,timeout=120):
        self.base_url=base_url.rstrip("/"); self.model=model; self.timeout=timeout
    def available(self):
        try:
            r=requests.get(f"{self.base_url}/api/tags",timeout=3); r.raise_for_status()
            return {"available":True,"models":[m.get("name") for m in r.json().get("models",[])]}
        except requests.RequestException as exc:
            return {"available":False,"error":str(exc),"models":[]}
    def generate(self,prompt,system=None):
        if not self.model: raise RuntimeError("No Ollama model selected. Install Ollama and pull a model first.")
        payload={"model":self.model,"prompt":prompt,"stream":False}
        if system: payload["system"]=system
        r=requests.post(f"{self.base_url}/api/generate",json=payload,timeout=self.timeout); r.raise_for_status()
        return r.json().get("response","")
