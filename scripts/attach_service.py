#!/usr/bin/env python3
"""Attach a service in 30s: python scripts/attach_service.py --name X --type postgres --host H --credential-env MY_PW"""
import argparse,json,sys; sys.path.insert(0,"copilot")
from app.services import attach_service
p=argparse.ArgumentParser(); [p.add_argument(f"--{a}") for a in ("name","type","environment","host","database","url","region","credential-env")]
p.add_argument("--port",type=int); a=vars(p.parse_args()); a["credential_env"]=a.pop("credential_env")
print(json.dumps(attach_service({k:v for k,v in a.items() if v}),indent=2))
