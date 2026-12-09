from sqlalchemy import select
from sqlalchemy.orm import Session

from app.db import AuditLog, Base, make_engine


def test_schema_roundtrip() -> None:
    engine = make_engine("sqlite+pysqlite:///:memory:")
    Base.metadata.create_all(engine)
    with Session(engine) as s:
        s.add(AuditLog(event="startup", detail={}))
        s.commit()
        row = s.scalars(select(AuditLog)).one()
    assert row.event == "startup" and row.at.tzinfo is not None or row.at is not None
