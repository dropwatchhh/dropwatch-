"""Read-only Kalshi client. Deliberately exposes GET market data only: no order methods exist."""

from typing import Any

import httpx

from app.kalshi.auth import KalshiSigner


class KalshiReadOnlyClient:
    def __init__(
        self,
        base_url: str,
        signer: KalshiSigner | None = None,
        transport: httpx.AsyncBaseTransport | None = None,
        timeout: float = 10.0,
    ) -> None:
        self._base_url = base_url.rstrip("/")
        self._signer = signer
        self._http = httpx.AsyncClient(timeout=timeout, transport=transport)

    async def aclose(self) -> None:
        await self._http.aclose()

    async def _get(self, path: str, params: dict[str, Any] | None = None) -> dict[str, Any]:
        url = f"{self._base_url}{path}"
        headers = self._signer.headers("GET", url) if self._signer else {}
        resp = await self._http.get(url, params=params, headers=headers)
        if resp.status_code >= 400:
            # Do not include request headers or body in the error.
            raise KalshiHTTPError(resp.status_code, path)
        data: dict[str, Any] = resp.json()
        return data

    async def list_open_markets(self, series_ticker: str) -> list[dict[str, Any]]:
        data = await self._get("/markets", {"series_ticker": series_ticker, "status": "open"})
        markets: list[dict[str, Any]] = data.get("markets", [])
        return markets

    async def get_orderbook(self, ticker: str) -> dict[str, Any]:
        return await self._get(f"/markets/{ticker}/orderbook")


class KalshiHTTPError(Exception):
    def __init__(self, status: int, path: str) -> None:
        super().__init__(f"Kalshi request failed: {status} {path}")
        self.status = status
