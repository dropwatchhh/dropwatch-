"""Order-book math for Kalshi binary markets. Integer cents (1-99), no floats for prices.

Kalshi returns only bids for YES and NO. A NO bid at p is a YES ask at 100 - p.
"""

from dataclasses import dataclass

Level = tuple[int, int]  # (price_cents, quantity)


@dataclass(frozen=True)
class OrderBook:
    yes_bids: tuple[Level, ...]  # best (highest) first
    no_bids: tuple[Level, ...]

    @classmethod
    def from_levels(cls, yes: list[list[int]] | None, no: list[list[int]] | None) -> "OrderBook":
        def clean(levels: list[list[int]] | None) -> tuple[Level, ...]:
            out = []
            for lvl in levels or []:
                price, qty = int(lvl[0]), int(lvl[1])
                if not 1 <= price <= 99:
                    raise ValueError(f"price out of range: {price}")
                if qty > 0:
                    out.append((price, qty))
            return tuple(sorted(out, key=lambda x: -x[0]))

        return cls(clean(yes), clean(no))

    @property
    def best_yes_bid(self) -> int | None:
        return self.yes_bids[0][0] if self.yes_bids else None

    @property
    def best_yes_ask(self) -> int | None:
        return 100 - self.no_bids[0][0] if self.no_bids else None

    @property
    def spread(self) -> int | None:
        bid, ask = self.best_yes_bid, self.best_yes_ask
        return None if bid is None or ask is None else ask - bid

    @property
    def is_crossed(self) -> bool:
        s = self.spread
        return s is not None and s < 0

    def mid_x2(self) -> int | None:
        """Mid price in half-cents (2 * mid) to stay integer."""
        bid, ask = self.best_yes_bid, self.best_yes_ask
        return None if bid is None or ask is None else bid + ask

    def imbalance(self, depth: int = 3) -> float | None:
        """(yes_bid_qty - no_bid_qty) / total over top `depth` levels, in [-1, 1]."""
        y = sum(q for _, q in self.yes_bids[:depth])
        n = sum(q for _, q in self.no_bids[:depth])
        return None if y + n == 0 else (y - n) / (y + n)

    def microprice(self) -> float | None:
        """Size-weighted YES price (cents) at top of book; bid-heavy pulls toward the ask."""
        if not self.yes_bids or not self.no_bids:
            return None
        bid, bq = self.yes_bids[0]
        ask, aq = 100 - self.no_bids[0][0], self.no_bids[0][1]
        return (bid * aq + ask * bq) / (bq + aq)
