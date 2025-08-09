from typing import Any, Optional
from fastapi import APIRouter, HTTPException

from ..services.runner_service import RunnerService

router = APIRouter()


@router.post("/run")
def run_flow(flow: dict[str, Any]):
    try:
        service = RunnerService()
        report = service.run_flow(flow)
        return {"ok": True, "report": report}
    except Exception as exc:
        raise HTTPException(status_code=400, detail=str(exc))