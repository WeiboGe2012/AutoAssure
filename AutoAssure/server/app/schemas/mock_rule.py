from pydantic import BaseModel, Field
from typing import Any, Optional


class MockRuleCreate(BaseModel):
    method: str
    path: str
    status: int = 200
    headers: Optional[dict] = None
    body: Optional[Any] = None
    enabled: bool = True
    priority: int = 0


class MockRuleUpdate(BaseModel):
    status: Optional[int] = None
    headers: Optional[dict] = None
    body: Optional[Any] = None
    enabled: Optional[bool] = None
    priority: Optional[int] = None


class MockRuleOut(BaseModel):
    id: int
    method: str
    path: str
    status: int
    headers: Optional[dict]
    body: Optional[Any]
    enabled: bool
    priority: int

    class Config:
        from_attributes = True