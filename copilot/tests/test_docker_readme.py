import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]

def test_compose_images():
    s = (ROOT / "docker-compose.yml").read_text()
    for img in ("doctorops-backend:latest", "doctorops-copilot:latest", "doctorops-frontend:latest"):
        assert img in s
    assert "restart: unless-stopped" in s

def test_dockerfiles_exist():
    for d in ("backend", "copilot", "frontend"):
        assert (ROOT / d / "Dockerfile").exists()

def test_readme_docker_mcp():
    r = (ROOT / "README.md").read_text()
    assert "docker compose up --build" in r
    assert "localhost:3000" in r
    assert "examples/docker-mcp.json" in r
    assert "DoctorLens.git" in r

def test_docker_mcp_example():
    cfg = json.loads((ROOT / "examples/docker-mcp.json").read_text())
    srv = cfg["mcpServers"]["doctorops"]
    assert srv["command"] == "docker"
    assert "app.mcp_server" in srv["args"]
