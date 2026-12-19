from fastapi import FastAPI, HTTPException
from fastapi.concurrency import run_in_threadpool
from pydantic import BaseModel, Field

from coordination.orchestrator import MultiAgentCoordinator
from database.db import (
    delete_workflow,
    get_all_workflows,
    get_workflow_statistics,
    initialize_database,
)


app = FastAPI(
    title="AGENTRA",
    description="Reliable Multi-Agent AI Coordination System",
    version="1.0.0",
)


class WorkflowRequest(BaseModel):
    task: str = Field(..., min_length=1, max_length=10000)


@app.on_event("startup")
def startup():
    # Create the SQLite schema before serving API requests.
    initialize_database()


@app.get("/")
def home():
    return {
        "project": "AGENTRA",
        "message": "Multi-Agent AI Coordination System is running!",
        "status": "active",
    }


@app.get("/health")
def health_check():
    return {"status": "healthy"}


@app.post("/api/workflows")
async def create_workflow(request: WorkflowRequest):
    task = request.task.strip()
    if not task:
        raise HTTPException(status_code=422, detail="Task cannot be empty.")

    try:
        coordinator = MultiAgentCoordinator()
        # Run the existing multi-agent workflow without blocking the event loop.
        result = await run_in_threadpool(coordinator.run_workflow, task)
        return result
    except Exception as error:
        raise HTTPException(
            status_code=500,
            detail=f"Workflow execution failed: {str(error)}",
        ) from error


@app.get("/api/workflows")
def list_workflows():
    try:
        return get_all_workflows()
    except Exception as error:
        raise HTTPException(
            status_code=500,
            detail="Could not retrieve workflow history.",
        ) from error


@app.get("/api/workflows/stats")
def workflow_statistics():
    try:
        return get_workflow_statistics()
    except Exception as error:
        raise HTTPException(
            status_code=500,
            detail="Could not retrieve workflow statistics.",
        ) from error


@app.delete("/api/workflows/{workflow_id}")
def remove_workflow(workflow_id: int):
    try:
        deleted = delete_workflow(workflow_id)
        if not deleted:
            raise HTTPException(
                status_code=404,
                detail="Workflow not found.",
            )
        return {"deleted": True, "workflow_id": workflow_id}
    except HTTPException:
        raise
    except Exception as error:
        raise HTTPException(
            status_code=500,
            detail="Could not delete workflow.",
        ) from error
