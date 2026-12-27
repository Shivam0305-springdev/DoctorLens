# DoctorOps

> **Renamed:** DoctorOps was previously called OpsLens. Environment variables now use the `DOCTOROPS_` prefix; legacy `OPSLENS_` variables are still honoured as fallbacks.

**One dashboard to manage your backend infrastructure — with an AI copilot that does root-cause analysis across your database, queues, CI and Kubernetes.**

Managing PostgreSQL/RDS, RabbitMQ, Jenkins and EKS usually means juggling separate heavy apps and browser tabs. DoctorOps puts them in one workbench: connect in under a minute, explore read-only by default, and ask the copilot *"why is the orders.retry queue backing up?"* — it checks queue depth, pod status, slow queries and recent builds, then answers with a root cause and suggested next steps.

Built by [Shivam Rao](https://github.com/Shivam0305-springdev) — Java backend engineer (Spring Boot microservices on AWS, payments at 1,500 TPS, production AI agents with Spring AI/RAG/MCP). DoctorOps is the open-source version of the RCA/CI-CD agent work I do in production.

## Quick start (zero setup, demo mode)

```bash
git clone https://github.com/Shivam0305-springdev/DoctorLens.git
cd DoctorLens
docker compose up --build
```

This builds three local Docker images — `doctorops-frontend:latest`, `doctorops-backend:latest`, `doctorops-copilot:latest` (plus `ollama/ollama`) — and runs them as containers. No local Java/Python/Node install needed, only Docker Desktop / Docker Engine with Compose v2.

```bash
docker compose ps          # check all containers are up/healthy
docker compose logs -f     # follow logs
docker compose down        # stop (keeps Ollama model volume)
docker compose up -d --build   # rebuild after pulling new code
```

Open http://localhost:3000 — demo data is seeded (PostgreSQL orders, RabbitMQ queues, Jenkins builds, AWS RDS + EKS), so the full workbench and copilot work with **no credentials and no LLM key**.

The copilot defaults to a **local open-source Llama model via Ollama** (free, private, no API key): `docker compose exec ollama ollama pull llama3.1`. Switch provider/model anytime in **AI Settings** in the UI or via env (`AI_PROVIDER`, `AI_MODEL`, `AI_BASE_URL`, `AI_API_KEY`): Ollama, OpenAI, any OpenAI-compatible endpoint (Groq, Together, vLLM…), Anthropic, or the built-in rule-based RCA engine (automatic fallback if no LLM is reachable).


## Live demo (Vercel, free)

The React frontend deploys standalone on Vercel's free tier with seeded demo data (no backend needed to explore the UI):

1. Vercel → **Add New → Project → Import** `Shivam0305-springdev/DoctorLens`
2. Root Directory: leave as repo root (root `vercel.json` builds `frontend/`) — or set Root Directory to `frontend` (its own `vercel.json` applies). Framework: Vite. No env vars needed.
3. Deploy. Every push to `main` redeploys.

> **Demo deployment:** seeded data only. The full stack — live PostgreSQL/RabbitMQ/Jenkins/AWS connections and the LangChain AI copilot — needs the Spring Boot backend + Python copilot services: run `docker compose up --build` locally, or deploy backend/copilot on a server (Render/Railway/AWS) and point `/api` + `/copilot` rewrites at them.

## What v0.1 does

- **Simple onboarding** — Add Connection wizard: pick type → enter host/credentials or AWS region → **Test Connection** → save. Demo connections included.
- **Connectors** — PostgreSQL (incl. AWS RDS), RabbitMQ (management API), Jenkins, AWS (RDS describe + CloudWatch metrics, EKS cluster/node/pod status via AWS SDK, read-only), MongoDB (collections).
- **Workbench UI** — explorer sidebar, query editor, results grid, overview stats, AI copilot panel. Dark devtool theme.
- **AI RCA copilot** (Python + LangChain) — metadata-only tools: `sql_explain`, `queue_describe`, `eks_pod_status`, `rds_metrics`, `jenkins_builds`. Answers with root cause + suggested next steps + tools used.
- **Safety first** — read-only enforced by default; write queries blocked unless explicitly confirmed; **PROD** badge + write-confirmation modal; passwords are write-only (never returned by the API, never logged); copilot sees metadata only, never row data.

## Architecture

```
┌─────────────┐   /api/*      ┌──────────────────┐   JDBC / HTTP / AWS SDK   ┌────────────────────┐
│ React UI    │ ────────────▶ │ Spring Boot API  │ ─────────────────────────▶ │ PostgreSQL / RDS   │
│ (workbench) │               │ (Java 21)        │                            │ RabbitMQ · Jenkins │
│             │   /copilot/*  └──────────────────┘                            │ AWS EKS · MongoDB  │
│             │ ────────────▶ ┌──────────────────┐   tools (metadata only)    └────────────────────┘
└─────────────┘               │ LangChain copilot│ ──▶ backend API / demo tools
                              │ (Python FastAPI) │
                              └──────────────────┘
```

| Service | Stack | Port |
|---|---|---|
| `frontend/` | React + TypeScript + Vite | 3000 |
| `backend/` | Java 21, Spring Boot 3.3, AWS SDK v2 | 8080 |
| `copilot/` | Python, FastAPI, LangChain | 8000 |

## MCP (Copilot / Claude, no API key)

No API key: the model is your Copilot/Claude subscription, DoctorOps only exposes read-only tools. With the Docker stack running, connect either way:

1. **HTTP (easiest, Docker):** point your MCP client at `POST http://localhost:8000/mcp`.
2. **Stdio via Docker image:** `docker compose run --rm -T copilot python -m app.mcp_server` — see `examples/docker-mcp.json`.
3. **Stdio local Python:** `examples/vscode-mcp.json` (VS Code Copilot) / `examples/claude-mcp.json` (Claude).

Attach services via the UI **+ Add Connection** wizard, `scripts/attach_service.py`, `doctorops.services.json`, or ask your MCP client to call `doctorops_attach_service`. Full guide: [docs/mcp-and-onboarding.md](docs/mcp-and-onboarding.md).

## Connecting real infrastructure

- **PostgreSQL / RDS** — host, port, database, username, password. Use a read-only DB user; DoctorOps enforces read-only on top.
- **RabbitMQ** — management URL + credentials (monitoring user is enough).
- **Jenkins** — base URL + user/API token.
- **AWS** — region only; credentials come from the standard AWS credential chain (env vars / IAM role). Attach a read-only policy (`ReadOnlyAccess` or scoped RDS/EKS/CloudWatch describe+get).
- **MongoDB** — connection URI (read-only user recommended).

Credentials are supplied via environment variables / connection config and are never committed. See `.env.example`.

## Safety story

1. **Read-only by default** at three layers: UI badge, API guard (write keywords rejected), and recommended read-only credentials.
2. **Prod protection** — PROD connections are badged; any write requires explicit confirmation.
3. **Metadata-only AI** — the copilot's tools return schemas, queue depths, pod states and metrics — never table rows or secrets. Connection strings are redacted before any LLM call.
4. **No silent writes** — the copilot suggests next steps; a human executes them.
5. **Guardrails** — PII/secret redaction before any LLM call, read-only tool allowlist (only metadata tools are callable), prompt-injection defence on tool outputs (treated as untrusted data), and output validation (no executable write commands without explicit human confirmation).
6. **Evals** — golden RCA scenarios with tool-call accuracy and false-action rate (target 0): `cd copilot && python -m evals.run_evals`. Latest results in `copilot/evals/results.md`.

## Testing with Floci (local AWS emulator)

[Floci](https://github.com/floci-io/floci) is a free local AWS emulator (drop-in LocalStack replacement) on `http://localhost:4566`. DoctorOps honours the standard `AWS_ENDPOINT_URL` convention, so RDS/EKS/CloudWatch calls can point at Floci instead of real AWS — no account, any non-empty test credentials:

```bash
docker compose -f docker-compose.yml -f docker-compose.floci.yml up --build
# or against a Floci you already run:
AWS_ENDPOINT_URL=http://localhost:4566 AWS_ACCESS_KEY_ID=test AWS_SECRET_ACCESS_KEY=test docker compose up
```

You can also set an **Endpoint URL** per AWS connection in the Add Connection wizard (blank = real AWS).

## Projects & environments

Connections belong to a named **project + environment** (e.g. `Doctor Desk Prod`, `Doctor Desk Staging`), so one DoctorOps instance manages many systems. **First real deployment target: Doctor Desk** (WhatsApp booking for clinics) — its Spring Boot service, PostgreSQL/RDS, RabbitMQ and EKS workloads will be connected as the `Doctor Desk Prod` project.

## Roadmap

- [ ] Kubernetes log streaming + `kubectl`-style pod describe in UI
- [ ] Redis, Kafka, Elasticsearch connectors
- [ ] Saved queries, query history, EXPLAIN visualiser
- [ ] Alert rules (queue depth, pod restarts, RDS CPU) → Slack/WhatsApp
- [x] MCP server exposing DoctorOps tools to any AI client (Copilot/Claude, see docs/mcp-and-onboarding.md)
- [ ] Copilot eval harness (golden RCA scenarios, false-fix rate)
- [ ] Multi-user auth + encrypted credential vault
- [ ] Helm chart for EKS deployment

## Screenshots

> Screenshots coming with the first tagged release. Run `docker compose up` to see the live workbench with demo data.

## Development

```bash
# Backend (Java 21)
cd backend && mvn spring-boot:run
# Copilot (Python 3.11+)
cd copilot && pip install -r requirements.txt && uvicorn app.main:app --reload --port 8000
# Frontend
cd frontend && npm install && npm run dev
```

## License

MIT
