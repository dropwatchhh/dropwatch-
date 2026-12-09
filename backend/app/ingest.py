"""Read-only polling ingestion of KXBTC15M markets and order books (demo by default)."""

import asyncio
import logging
from datetime import datetime
from typing import Any

from sqlalchemy.orm import Session

from app.config import get_settings
from app.db import Market, OrderbookSnapshot, make_engine
from app.kalshi.auth import KalshiSigner
from app.kalshi.client import KalshiHTTPError, KalshiReadOnlyClient
from app.orderbook import OrderBook

log = logging.getLogger(__name__)


def _ts(value: Any) -> datetime | None:
    return datetime.fromisoformat(value.replace("Z", "+00:00")) if isinstance(value, str) else None


def parse_orderbook(payload: dict[str, Any]) -> OrderBook:
    """Accepts {"orderbook": {"yes": [[p, q]...], "no": [...]}}. Schema must be checked against
    the official docs; unknown shapes raise rather than silently producing an empty book."""
    ob = payload.get("orderbook")
    if not isinstance(ob, dict):
        raise ValueError("unexpected orderbook payload shape")
    return OrderBook.from_levels(ob.get("yes"), ob.get("no"))


async def poll_once(client: KalshiReadOnlyClient, session: Session, series: str) -> int:
    markets = await client.list_open_markets(series)
    stored = 0
    for m in markets:
        ticker = m["ticker"]
        session.merge(
            Market(
                ticker=ticker,
                series_ticker=series,
                open_time=_ts(m.get("open_time")),
                close_time=_ts(m.get("close_time")),
                result=m.get("result") or None,
                raw=m,
            )
        )
        try:
            book = parse_orderbook(await client.get_orderbook(ticker))
        except (KalshiHTTPError, ValueError) as exc:
            log.warning("skipping %s: %s", ticker, exc)
            continue
        if book.is_crossed:
            log.warning("crossed book for %s; stored anyway for inspection", ticker)
        session.add(
            OrderbookSnapshot(
                ticker=ticker,
                yes_bids=[list(x) for x in book.yes_bids],
                no_bids=[list(x) for x in book.no_bids],
            )
        )
        stored += 1
    session.commit()
    return stored


async def run_forever(interval_s: float = 5.0, max_backoff_s: float = 60.0) -> None:
    s = get_settings()
    signer = None
    if s.kalshi_key_id and s.kalshi_private_key_path:
        signer = KalshiSigner.from_pem_file(
            s.kalshi_key_id.get_secret_value(), s.kalshi_private_key_path
        )
    client = KalshiReadOnlyClient(s.kalshi_base_url, signer)
    engine = make_engine(s.database_url.get_secret_value())
    delay = interval_s
    try:
        while True:
            try:
                with Session(engine) as session:
                    n = await poll_once(client, session, s.kalshi_series_ticker)
                log.info("stored %d snapshots", n)
                delay = interval_s
            except Exception:
                log.exception("poll failed")
                delay = min(delay * 2, max_backoff_s)
            await asyncio.sleep(delay)
    finally:
        await client.aclose()


if __name__ == "__main__":
    from app.logging_setup import setup_logging

    setup_logging(get_settings().log_level)
    asyncio.run(run_forever())
