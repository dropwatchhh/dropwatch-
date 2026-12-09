import httpx
import pytest
import respx

from app.kalshi.client import KalshiHTTPError, KalshiReadOnlyClient

BASE = "https://demo-api.kalshi.co/trade-api/v2"


@respx.mock
async def test_list_open_markets() -> None:
    route = respx.get(f"{BASE}/markets").mock(
        return_value=httpx.Response(200, json={"markets": [{"ticker": "KXBTC15M-X"}]})
    )
    client = KalshiReadOnlyClient(BASE)
    out = await client.list_open_markets("KXBTC15M")
    await client.aclose()
    assert out == [{"ticker": "KXBTC15M-X"}]
    assert route.calls[0].request.url.params["series_ticker"] == "KXBTC15M"


@respx.mock
async def test_error_does_not_leak_headers() -> None:
    respx.get(f"{BASE}/markets/T/orderbook").mock(
        return_value=httpx.Response(401, text="secret body")
    )
    client = KalshiReadOnlyClient(BASE)
    with pytest.raises(KalshiHTTPError) as e:
        await client.get_orderbook("T")
    await client.aclose()
    assert "secret" not in str(e.value) and e.value.status == 401


def test_client_has_no_order_methods() -> None:
    names = {n for n in dir(KalshiReadOnlyClient) if not n.startswith("_")}
    assert not any(
        w in n for n in names for w in ("order_create", "place", "cancel", "post", "delete")
    )
