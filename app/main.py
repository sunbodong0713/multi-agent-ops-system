from __future__ import annotations

from pathlib import Path

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import HTMLResponse
from fastapi.staticfiles import StaticFiles

from app.core.models import WorkflowRequest
from app.core.orchestrator import OperationsOrchestrator
from app.services.bootstrap import load_templates
from app.services.storage import WorkflowStorage

BASE_DIR = Path(__file__).resolve().parent.parent
WEB_DIR = BASE_DIR / "web"
DATA_DIR = BASE_DIR / "data"

storage = WorkflowStorage(DATA_DIR / "workflow_runs.json")
orchestrator = OperationsOrchestrator(storage=storage)

app = FastAPI(
    title="Multi-Agent Operations Automation",
    description="多 Agent 协同运营自动化系统示例",
    version="1.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.mount("/assets", StaticFiles(directory=WEB_DIR), name="assets")


@app.get("/", response_class=HTMLResponse)
async def index() -> str:
    return (WEB_DIR / "index.html").read_text(encoding="utf-8")


@app.get("/api/health")
async def health() -> dict[str, str]:
    return {"status": "ok"}


@app.get("/api/templates")
async def templates() -> list[dict]:
    return [template.model_dump(mode="json") for template in load_templates()]


@app.get("/api/workflows")
async def list_workflows() -> list[dict]:
    return [run.model_dump(mode="json") for run in storage.list_runs()]


@app.get("/api/workflows/{workflow_id}")
async def get_workflow(workflow_id: str) -> dict:
    run = storage.get_run(workflow_id)
    if run is None:
        raise HTTPException(status_code=404, detail="Workflow not found")
    return run.model_dump(mode="json")


@app.post("/api/workflows/run")
async def run_workflow(request: WorkflowRequest) -> dict:
    result = orchestrator.run(request)
    return result.model_dump(mode="json")
