"""Command line entry point."""
import argparse,json,uvicorn
from .core import LuqenCore
from .providers import OllamaProvider
def main():
    p=argparse.ArgumentParser(prog="luqen"); s=p.add_subparsers(dest="command",required=True)
    s.add_parser("init"); s.add_parser("status"); s.add_parser("ollama"); s.add_parser("desktop")
    api=s.add_parser("api"); api.add_argument("--host",default="127.0.0.1"); api.add_argument("--port",type=int,default=8765)
    a=p.parse_args(); core=LuqenCore()
    if a.command=="init": print(f"LUQÉN initialized. Registered {len(core.workforce())} agents.")
    elif a.command=="status": print(json.dumps(core.overview(),indent=2))
    elif a.command=="ollama": print(json.dumps(OllamaProvider().available(),indent=2))
    elif a.command=="api": uvicorn.run("luqen.api:app",host=a.host,port=a.port,reload=False)
    elif a.command=="desktop":
        from .desktop import main as desktop_main
        desktop_main()
if __name__=="__main__": main()
