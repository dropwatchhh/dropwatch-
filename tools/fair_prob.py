#!/usr/bin/env python3
"""Fair probability for a Kalshi-style "BTC up/down vs target at expiry" market.

Model: price follows a driftless random walk, so the final price is normal
with sd = vol_15m * sqrt(minutes_left / 15). P(Up) = P(final > target).

Usage:
  python3 fair_prob.py --price 46786.09 --target 46692.49 --minutes 10 \
      --vol 0.35 --market-up 68 [--fee 0.02]

--vol is the typical 15-minute move in PERCENT (1 std dev). Estimate it from
recent candles (see --closes) or use ~0.3-0.4 as a rough default for BTC.
--closes: comma-separated recent 15m closes; vol is estimated from their
log returns and overrides --vol.
"""
import argparse, math, statistics


def norm_cdf(x):
    return 0.5 * (1 + math.erf(x / math.sqrt(2)))


def vol_from_closes(closes):
    rets = [math.log(b / a) for a, b in zip(closes, closes[1:])]
    if len(rets) < 5:
        raise SystemExit("need at least 6 closes to estimate vol")
    return statistics.stdev(rets) * 100  # percent per 15m


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--price", type=float, required=True, help="current price")
    p.add_argument("--target", type=float, required=True, help="target (strike) price")
    p.add_argument("--minutes", type=float, required=True, help="minutes left")
    p.add_argument("--vol", type=float, default=0.35, help="1-sd 15m move, percent (default 0.35)")
    p.add_argument("--closes", type=str, help="comma-separated recent 15m closes to estimate vol")
    p.add_argument("--market-up", type=float, help="market's Up price in cents/percent (e.g. 68)")
    p.add_argument("--fee", type=float, default=0.02, help="per-contract fee as fraction of $1 (default 0.02)")
    a = p.parse_args()

    vol = vol_from_closes([float(x) for x in a.closes.split(",")]) if a.closes else a.vol
    if a.minutes <= 0:
        up = 1.0 if a.price > a.target else 0.0
        sd = 0.0
    else:
        sd = a.price * (vol / 100) * math.sqrt(a.minutes / 15)
        up = norm_cdf((a.price - a.target) / sd)

    print(f"Price {a.price:,.2f} | Target {a.target:,.2f} | Gap {a.price - a.target:+,.2f}")
    print(f"Minutes left {a.minutes} | 15m vol {vol:.3f}% | sd to expiry ${sd:,.2f}")
    print(f"Fair  Up {up*100:5.1f}%   Down {(1-up)*100:5.1f}%")

    if a.market_up is not None:
        m = a.market_up / 100
        print(f"Market Up {m*100:5.1f}%   Down {(1-m)*100:5.1f}%")
        # Expected profit per $1 contract, before and after fee
        for side, fair, cost in (("Up", up, m), ("Down", 1 - up, 1 - m)):
            ev = fair - cost
            ev_fee = ev - a.fee
            print(f"  Buy {side}: cost {cost:.2f}, EV {ev:+.3f}, after fee {ev_fee:+.3f}")
        best = max((up - m, "Up"), ((1 - up) - (1 - m), "Down"))
        if best[0] - a.fee > 0.03:
            print(f"-> Model sees edge on {best[1]} after fees. Check inputs; model is crude.")
        else:
            print("-> No meaningful edge after fees. Pass.")
    print("Note: crude random-walk model, ignores jumps/fat tails and stale inputs.")


if __name__ == "__main__":
    main()
