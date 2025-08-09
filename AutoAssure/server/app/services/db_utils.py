from typing import Any
from sqlalchemy import create_engine, text


def execute_sql(dsn: str, sql: str, params: dict[str, Any] | None = None) -> list[dict[str, Any]]:
    engine = create_engine(dsn, future=True)
    with engine.connect() as conn:
        result = conn.execute(text(sql), params or {})
        if result.returns_rows:
            rows = [dict(row._mapping) for row in result.fetchall()]
        else:
            rows = []
        conn.commit()
    engine.dispose()
    return rows