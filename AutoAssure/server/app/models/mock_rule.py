from sqlalchemy import Integer, String, Boolean
from sqlalchemy.orm import Mapped, mapped_column
from sqlalchemy.types import JSON

from ..core.db import Base


class MockRule(Base):
    __tablename__ = "mock_rules"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    method: Mapped[str] = mapped_column(String(16), index=True)
    path: Mapped[str] = mapped_column(String(512), index=True)
    status: Mapped[int] = mapped_column(Integer, default=200)
    headers: Mapped[dict | None] = mapped_column(JSON, nullable=True)
    body: Mapped[dict | list | str | None] = mapped_column(JSON, nullable=True)
    enabled: Mapped[bool] = mapped_column(Boolean, default=True)
    priority: Mapped[int] = mapped_column(Integer, default=0)