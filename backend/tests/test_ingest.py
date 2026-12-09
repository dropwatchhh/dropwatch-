import httpx
import pytest
import respx
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.db import Base, Market, OrderbookSnapshot, make_engine
from app.ingest import parse_orderbook, poll_once
from app.kalshi.client import KalshiReadOnlyClient

BASE = "https://demo-api.kalshi.co/trade-api/v2"


def test_parse_rejects_unknown_shape() -> None:
    with pytest.raises(ValueError):
        parse_orderbook({"nope": 1})


@respx.mock
async def test_poll_once_stores_snapshot_and_skips_failures() -> None:
    respx.get(f"{BASE}/markets").mock(
        return_value=httpx.Response(
            200,
            json={
                "markets": [
                    {"ticker": "A", "close_time": "2026-01-01T00:15:00Z"},
                    {"ticker": "B"},
                ]
            },
        )
    )
    respx.get(f"{BASE}/markets/A/orderbook").mock(
        return_value=httpx.Response(200, json={"orderbook": {"yes": [[40, 3]], "no": [[55, 2]]}})
    )
    respx.get(f"{BASE}/markets/B/orderbook").mock(return_value=httpx.Response(500))
    engine = make_engine("sqlite+pysqlite:///:memory:")
    Base.metadata.create_all(engine)
    client = KalshiReadOnlyClient(BASE)
    with Session(engine) as s:
        assert await poll_once(client, s, "KXBTC15M") == 1
        snap = s.scalars(select(OrderbookSnapshot)).one()
        assert snap.ticker == "A" and snap.yes_bids == [[40, 3]]
        assert len(s.scalars(select(Market)).all()) == 2
    await client.aclose()
