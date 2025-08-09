import json
from pathlib import Path
from typing import Optional

from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse, HTMLResponse, Response
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates

from .core.config import settings
from .core.db import init_db, get_session
from .routers.environments import router as environments_router
from .routers.files import router as files_router
from .routers.runner import router as runner_router
from .routers.mock import router as mock_router
from .services.mock_store import MockStore

BASE_DIR = Path(__file__).resolve().parent.parent

app = FastAPI(title="AutoAssure", version="0.1.0")

# Static and templates
static_dir = BASE_DIR / "static"
static_dir.mkdir(parents=True, exist_ok=True)
app.mount("/static", StaticFiles(directory=str(static_dir)), name="static")

templates = Jinja2Templates(directory=str(BASE_DIR / "templates"))


@app.on_event("startup")
async def on_startup() -> None:
    init_db()


@app.get("/", response_class=HTMLResponse)
async def index(request: Request):
    return templates.TemplateResponse("index.html", {"request": request})


# Routers
app.include_router(environments_router, prefix="/api/environments", tags=["environments"])
app.include_router(files_router, prefix="/api/files", tags=["files"])
app.include_router(runner_router, prefix="/api/runner", tags=["runner"])
app.include_router(mock_router, prefix="/api/mocks", tags=["mocks"])


# Mock gateway under /mock/* allows dynamic mocking without redeploy
@app.api_route("/mock/{full_path:path}", methods=["GET", "POST", "PUT", "PATCH", "DELETE", "OPTIONS", "HEAD"])
async def mock_gateway(request: Request, full_path: str):
    method = request.method.upper()
    store = MockStore(get_session())
    rule = store.find_match(method=method, path=f"/{full_path}")
    if not rule:
        return JSONResponse({"detail": "No mock matched"}, status_code=404)

    status_code = rule.status
    headers = rule.headers or {}
    body = rule.body

    # If body is dict/list, return JSON
    if isinstance(body, (dict, list)):
        return JSONResponse(content=body, status_code=status_code, headers=headers)
    # Otherwise return raw text
    return Response(content=str(body) if body is not None else "", media_type=headers.get("content-type", "text/plain"), status_code=status_code, headers=headers)