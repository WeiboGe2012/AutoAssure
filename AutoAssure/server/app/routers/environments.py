from typing import Any
import yaml
from fastapi import APIRouter, HTTPException
from ..core.config import settings

router = APIRouter()


def _load_envs() -> dict[str, Any]:
    if settings.envs_file.exists():
        return yaml.safe_load(settings.envs_file.read_text()) or {}
    return {}


def _save_envs(data: dict[str, Any]) -> None:
    yaml.safe_dump(data, settings.envs_file.open("w"), sort_keys=True, allow_unicode=True)


@router.get("/")
def list_envs():
    return _load_envs()


@router.put("/{name}")
def upsert_env(name: str, body: dict[str, Any]):
    data = _load_envs()
    data[name] = body
    _save_envs(data)
    return {"ok": True}


@router.delete("/{name}")
def delete_env(name: str):
    data = _load_envs()
    if name not in data:
        raise HTTPException(status_code=404, detail="Environment not found")
    del data[name]
    _save_envs(data)
    return {"ok": True}