"""Easy service onboarding: one JSON file, env-var credentials only."""
from __future__ import annotations
import json, os, re
from pathlib import Path
SERVICE_TYPES=("postgres","rds","rabbitmq","jenkins","aws-eks","mongodb")
_PATH=Path(os.getenv("DOCTOROPS_SERVICES_FILE","doctorops.services.json"))
_DEMO=[{"name":"Doctor Desk (demo)","type":"postgres","environment":"demo","host":"demo","read_only":True}]
def _load():
    try: return json.loads(_PATH.read_text()).get("services",[])
    except Exception: return []
def list_services(): return _load() or _DEMO
def attach_service(cfg:dict)->dict:
    name=str(cfg.get("name","")).strip(); typ=str(cfg.get("type","")).lower()
    if not name: raise ValueError("name required")
    if typ not in SERVICE_TYPES: raise ValueError(f"type must be one of {SERVICE_TYPES}")
    if any(k in cfg for k in ("password","secret","token","api_key")): raise ValueError("never pass raw secrets; use credential_env")
    svc={"name":name,"type":typ,"environment":cfg.get("environment","staging"),"read_only":True}
    for k in ("host","port","database","url","region","credential_env"):
        if cfg.get(k) is not None: svc[k]=cfg[k]
    if svc.get("credential_env") and not re.fullmatch(r"[A-Z_][A-Z0-9_]*",str(svc["credential_env"])): raise ValueError("credential_env must be an ENV_VAR name")
    services=[s for s in _load() if s.get("name")!=name]+[svc]
    _PATH.parent.mkdir(parents=True,exist_ok=True); _PATH.write_text(json.dumps({"services":services},indent=2))
    return {"attached":svc,"total":len(services),"next":"Ask your MCP client: use doctorops tools to diagnose "+name}
