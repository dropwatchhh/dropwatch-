"""PostgreSQL schema. Prices are integer cents; times are timezone-aware UTC."""

from datetime import UTC, datetime

from sqlalchemy import JSON, BigInteger, DateTime, Integer, String, create_engine
from sqlalchemy.engine import Engine
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column


def utcnow() -> datetime:
    return datetime.now(UTC)


class Base(DeclarativeBase):
    pass


class Market(Base):
    __tablename__ = "markets"
    ticker: Mapped[str] = mapped_column(String(64), primary_key=True)
    series_ticker: Mapped[str] = mapped_column(String(32), index=True)
    open_time: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    close_time: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    result: Mapped[str | None] = mapped_column(String(8))
    raw: Mapped[dict] = mapped_column(JSON)  # type: ignore[type-arg]


class OrderbookSnapshot(Base):
    __tablename__ = "orderbook_snapshots"
    id: Mapped[int] = mapped_column(
        BigInteger().with_variant(Integer, "sqlite"), primary_key=True, autoincrement=True
    )
    ticker: Mapped[str] = mapped_column(String(64), index=True)
    captured_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=utcnow, index=True
    )
    yes_bids: Mapped[list] = mapped_column(JSON)  # type: ignore[type-arg]  # [[price_cents, qty], ...]
    no_bids: Mapped[list] = mapped_column(JSON)  # type: ignore[type-arg]


class AuditLog(Base):
    __tablename__ = "audit_log"
    id: Mapped[int] = mapped_column(
        BigInteger().with_variant(Integer, "sqlite"), primary_key=True, autoincrement=True
    )
    at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow, index=True)
    event: Mapped[str] = mapped_column(String(64))
    detail: Mapped[dict] = mapped_column(JSON, default=dict)  # type: ignore[type-arg]  # never secrets


def make_engine(url: str) -> Engine:
    return create_engine(url, pool_pre_ping=True)
