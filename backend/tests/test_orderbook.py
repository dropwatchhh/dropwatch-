import pytest

from app.orderbook import OrderBook


def book() -> OrderBook:
    return OrderBook.from_levels([[40, 10], [42, 5]], [[55, 20], [50, 1]])


def test_sorted_and_derived_asks() -> None:
    b = book()
    assert b.best_yes_bid == 42
    assert b.best_yes_ask == 45  # 100 - best NO bid 55
    assert b.spread == 3 and b.mid_x2() == 87 and not b.is_crossed


def test_imbalance_and_microprice() -> None:
    b = book()
    assert b.imbalance(1) == pytest.approx((5 - 20) / 25)
    # bid 42 (qty 5), ask 45 (qty 20): heavier ask side pulls price toward the bid
    assert b.microprice() == pytest.approx((42 * 20 + 45 * 5) / 25)


def test_empty_and_one_sided() -> None:
    e = OrderBook.from_levels(None, [])
    assert e.spread is None and e.imbalance() is None and e.microprice() is None
    assert OrderBook.from_levels([[40, 1]], None).best_yes_ask is None


def test_crossed_detected_and_bad_price_rejected() -> None:
    assert OrderBook.from_levels([[60, 1]], [[45, 1]]).is_crossed  # ask 55 < bid 60
    with pytest.raises(ValueError):
        OrderBook.from_levels([[0, 1]], None)


def test_zero_qty_dropped() -> None:
    assert OrderBook.from_levels([[40, 0]], None).yes_bids == ()
