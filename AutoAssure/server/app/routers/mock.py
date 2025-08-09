from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from ..core.db import get_session
from ..schemas.mock_rule import MockRuleCreate, MockRuleOut, MockRuleUpdate
from ..services.mock_store import MockStore

router = APIRouter()


def get_store(session: Session = Depends(get_session)) -> MockStore:
    return MockStore(session)


@router.get("/", response_model=list[MockRuleOut])
def list_rules(store: MockStore = Depends(get_store)):
    return store.list_rules()


@router.post("/", response_model=MockRuleOut)
def create_rule(payload: MockRuleCreate, store: MockStore = Depends(get_store)):
    return store.create_rule(payload)


@router.get("/{rule_id}", response_model=MockRuleOut)
def get_rule(rule_id: int, store: MockStore = Depends(get_store)):
    rule = store.get_rule(rule_id)
    if not rule:
        raise HTTPException(status_code=404, detail="Rule not found")
    return rule


@router.patch("/{rule_id}", response_model=MockRuleOut)
def update_rule(rule_id: int, payload: MockRuleUpdate, store: MockStore = Depends(get_store)):
    rule = store.update_rule(rule_id, payload)
    if not rule:
        raise HTTPException(status_code=404, detail="Rule not found")
    return rule


@router.delete("/{rule_id}")
def delete_rule(rule_id: int, store: MockStore = Depends(get_store)):
    ok = store.delete_rule(rule_id)
    if not ok:
        raise HTTPException(status_code=404, detail="Rule not found")
    return {"ok": True}