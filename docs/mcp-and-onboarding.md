# DoctorOps MCP + easy onboarding
Model is yours (Copilot/Claude), tools are DoctorOps — no API key needed.
## 1. Attach services (pick one)
- UI: **+ Add Connection** wizard (type → host → Test → save), or **MCP** button for client config.
- CLI: `python scripts/attach_service.py --name "Doctor Desk Prod" --type postgres --host db... --database doctordesk --credential-env DOCTORDESK_DB_PASSWORD`
- File: copy `doctorops.services.example.json` → `doctorops.services.json`. Secrets only via env-var names, never in file.
- MCP: ask client to call `doctorops_attach_service`.
Types: postgres, rds, rabbitmq, jenkins, aws-eks, mongodb. All read-only, metadata-only.
## 2. Connect MCP client
VS Code/Copilot: copy `examples/vscode-mcp.json` to `.vscode/mcp.json`, start server, use Agent mode.
Claude Code: `claude mcp add doctorops -- python -m app.mcp_server` (run in `copilot/`), or merge `examples/claude-mcp.json`.
Claude Desktop: merge `examples/claude-mcp.json` into `claude_desktop_config.json`, restart.
HTTP (Docker stack): `POST http://localhost:8000/mcp` JSON-RPC (`initialize`, `tools/list`, `tools/call`).
Stdio via Docker image: `docker compose run --rm -T copilot python -m app.mcp_server` (config: `examples/docker-mcp.json`). Start stack first: `docker compose up -d --build`.
## 3. Ask
"Use doctorops: why is orders.retry backing up?" Tools: list/attach services, sql_explain, queue_describe, eks_pod_status, rds_metrics, jenkins_builds.
