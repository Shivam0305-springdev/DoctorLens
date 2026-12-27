"""DoctorOps MCP server: read-only metadata tools for any MCP client.

Transports: stdio (Claude Code/Desktop, VS Code Copilot) via
``python -m app.mcp_server`` and Streamable-HTTP-style JSON-RPC at
POST /mcp on the copilot FastAPI app. No LLM/API key needed here —
the client (Copilot/Claude) brings the model, DoctorOps brings tools.
"""
from __future__ import annotations
import json, sys
from typing import Any
from app import tools as _t
from app.services import list_services, attach_service, SERVICE_TYPES

def _schema(props): return {"type":"object","properties":props}
TOOLS=[
 {"name":"doctorops_list_services","description":"List attached services (metadata only, secrets masked)","inputSchema":_schema({})},
 {"name":"doctorops_attach_service","description":"Attach a service for diagnostics. Types: "+",".join(SERVICE_TYPES)+". Credentials via env var name only, never raw secrets.","inputSchema":_schema({"name":{"type":"string"},"type":{"type":"string"},"environment":{"type":"string","default":"staging"},"host":{"type":"string"},"port":{"type":"integer"},"database":{"type":"string"},"url":{"type":"string"},"region":{"type":"string"},"credential_env":{"type":"string"}})},
 {"name":"sql_explain","description":"Explain-plan metadata, never row data","inputSchema":_schema({"table":{"type":"string","default":"orders"},"connection_id":{"type":"string"}})},
 {"name":"queue_describe","description":"Queue depth/rates/consumers, never bodies","inputSchema":_schema({"queue_name":{"type":"string","default":"orders.retry"},"connection_id":{"type":"string"}})},
 {"name":"eks_pod_status","description":"EKS pod readiness/restarts/OOM","inputSchema":_schema({"namespace":{"type":"string","default":"prod"},"deployment":{"type":"string","default":"payments-api"},"connection_id":{"type":"string"}})},
 {"name":"rds_metrics","description":"RDS aggregate metrics","inputSchema":_schema({"instance_id":{"type":"string"},"connection_id":{"type":"string"}})},
 {"name":"jenkins_builds","description":"Recent Jenkins build metadata","inputSchema":_schema({"job_name":{"type":"string","default":"payments-api"},"connection_id":{"type":"string"}})},
]
_CALL={"sql_explain":_t.sql_explain,"queue_describe":_t.queue_describe,"eks_pod_status":_t.eks_pod_status,"rds_metrics":_t.rds_metrics,"jenkins_builds":_t.jenkins_builds}
def call_tool(name:str,args:dict[str,Any]|None=None)->dict:
    args={k:v for k,v in (args or {}).items() if v is not None}
    if name=="doctorops_list_services": return {"services":list_services()}
    if name=="doctorops_attach_service": return attach_service(args)
    if name not in _CALL: raise ValueError(f"unknown tool {name}")
    fn=_CALL[name]; return fn.invoke(args) if hasattr(fn,"invoke") else fn(**args)
def handle(req:dict)->dict|None:
    method,rid=req.get("method"),req.get("id")
    if method and method.startswith("notifications/"): return None
    try:
        if method=="initialize": result={"protocolVersion":req.get("params",{}).get("protocolVersion","2025-03-26"),"capabilities":{"tools":{}},"serverInfo":{"name":"doctorops","version":"0.2.0"}}
        elif method=="ping": result={}
        elif method=="tools/list": result={"tools":TOOLS}
        elif method=="tools/call":
            p=req.get("params",{}); out=call_tool(p.get("name",""),p.get("arguments"))
            result={"content":[{"type":"text","text":json.dumps(out,indent=2,default=str)}],"structuredContent":out,"isError":False}
        else: raise ValueError(f"method not found {method}")
        return {"jsonrpc":"2.0","id":rid,"result":result}
    except Exception as e:
        if method=="tools/call": return {"jsonrpc":"2.0","id":rid,"result":{"content":[{"type":"text","text":str(e)}],"isError":True}}
        return {"jsonrpc":"2.0","id":rid,"error":{"code":-32601,"message":str(e)}}
def main():
    for line in sys.stdin:
        if line.strip():
            r=handle(json.loads(line))
            if r: print(json.dumps(r),flush=True)
if __name__=="__main__": main()
