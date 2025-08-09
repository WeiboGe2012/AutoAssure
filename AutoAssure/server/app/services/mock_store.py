from typing import Optional
from sqlalchemy import select, and_, desc
from sqlalchemy.orm import Session

from ..models.mock_rule import MockRule
from ..schemas.mock_rule import MockRuleCreate, MockRuleUpdate


class MockStore:
    def __init__(self, session: Session):
        self.session = session

    def list_rules(self) -> list[MockRule]:
        stmt = select(MockRule).order_by(desc(MockRule.priority), MockRule.id)
        return list(self.session.execute(stmt).scalars())

    def create_rule(self, payload: MockRuleCreate) -> MockRule:
        rule = MockRule(
            method=payload.method.upper(),
            path=payload.path,
            status=payload.status,
            headers=payload.headers,
            body=payload.body,
            enabled=payload.enabled,
            priority=payload.priority,
        )
        self.session.add(rule)
        self.session.commit()
        self.session.refresh(rule)
        return rule

    def get_rule(self, rule_id: int) -> Optional[MockRule]:
        return self.session.get(MockRule, rule_id)

    def update_rule(self, rule_id: int, payload: MockRuleUpdate) -> Optional[MockRule]:
        rule = self.session.get(MockRule, rule_id)
        if not rule:
            return None
        for field, value in payload.model_dump(exclude_unset=True).items():
            setattr(rule, field, value)
        self.session.commit()
        self.session.refresh(rule)
        return rule

    def delete_rule(self, rule_id: int) -> bool:
        rule = self.session.get(MockRule, rule_id)
        if not rule:
            return False
        self.session.delete(rule)
        self.session.commit()
        return True

    def find_match(self, method: str, path: str) -> Optional[MockRule]:
        stmt = (
            select(MockRule)
            .where(and_(MockRule.enabled == True, MockRule.method == method, MockRule.path == path))
            .order_by(desc(MockRule.priority), MockRule.id)
        )
        return self.session.execute(stmt).scalars().first()