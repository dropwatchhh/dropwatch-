#!/usr/bin/env python3
"""Backtest the fair_prob random-walk model on historical Bitstamp BTC/USD data.

Each 15-minute window (aligned to :00/:15/:30/:45) is a market: target = window
open, resolves Up if the final close > target. At each checkpoint (minutes
elapsed) we predict P(Up) from the current price, the target, time left and
trailing volatility, then score against the real outcome.

Limits: no historical Kalshi prices are available, so this tests CALIBRATION
and accuracy, not profit against the market.
"""
import argparse, json, math, os, statistics, sys, time, urllib.request


def fetch_1m(days, cache):
    if os.path.exists(cache):
        return {int(k): v for k, v in json.load(open(cache)).items()}
    end = int(time.time()) // 60 * 60
    start = end - days * 86400
    data, cur = {}, end
    while cur > start:
        url = f"https://www.bitstamp.net/api/v2/ohlc/btcusd/?step=60&limit=1000&end={cur}"
        for attempt in range(4):
            try:
                rows = json.load(urllib.request.urlopen(url, timeout=20))["data"]["ohlc"]
                break
            except Exception as e:
                time.sleep(1 + attempt)
        else:
            sys.exit("fetch failed")
        if not rows:
            break
        for r in rows:
            data[int(r["timestamp"])] = float(r["close"])
        cur = int(rows[0]["timestamp"]) - 60
        time.sleep(0.15)
    json.dump(data, open(cache, "w"))
    return data


def ncdf(x):
    return 0.5 * (1 + math.erf(x / math.sqrt(2)))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--days", type=int, default=60)
    ap.add_argument("--cache", default="/tmp/claude-0/s/597454175278/scratchpad/btc1m.json")
    ap.add_argument("--lookback-bars", type=int, default=96, help="trailing 15m bars for vol")
    a = ap.parse_args()

    px = fetch_1m(a.days, a.cache)
    ts = sorted(px)
    print(f"{len(ts)} one-minute closes, {time.strftime('%Y-%m-%d', time.gmtime(ts[0]))} to {time.strftime('%Y-%m-%d', time.gmtime(ts[-1]))}")

    # 15m close series on the :00/:15/:30/:45 grid
    grid = [t for t in ts if t % 900 == 0]
    gclose = {t: px[t] for t in grid}
    checkpoints = [3, 5, 8, 10, 12]  # minutes elapsed
    results = {c: [] for c in checkpoints}
    results_fixed = {c: [] for c in checkpoints}

    for i, t0 in enumerate(grid):
        t_end = t0 + 900
        if t_end not in px or i < a.lookback_bars + 1:
            continue
        hist = [gclose[g] for g in grid[i - a.lookback_bars:i + 1] if g in gclose]
        if len(hist) < a.lookback_bars * 0.9:
            continue
        rets = [math.log(b / a_) for a_, b in zip(hist, hist[1:])]
        vol = statistics.stdev(rets)  # per-15m, fraction
        target = px[t0]
        outcome = 1 if px[t_end] > target else 0
        for c in checkpoints:
            tm = t0 + c * 60
            if tm not in px:
                continue
            price = px[tm]
            left = 15 - c
            for store, v in ((results, vol), (results_fixed, 0.0035)):
                sd = price * v * math.sqrt(left / 15)
                p = ncdf((price - target) / sd)
                store[c].append((min(max(p, 1e-4), 1 - 1e-4), outcome))

    def metrics(rows):
        n = len(rows)
        brier = sum((p - o) ** 2 for p, o in rows) / n
        ll = -sum(o * math.log(p) + (1 - o) * math.log(1 - p) for p, o in rows) / n
        acc = sum((p > 0.5) == bool(o) for p, o in rows) / n
        return n, brier, ll, acc

    # baseline: always predict the base rate
    allrows = results[checkpoints[0]]
    base = sum(o for _, o in allrows) / len(allrows)
    print(f"\nBase rate Up: {base:.3f}  (coin flip Brier 0.250, logloss 0.693)")
    print(f"\n{'elapsed':>7} {'n':>6} | {'Brier(trail vol)':>16} {'logloss':>8} {'acc':>6} | {'Brier(fixed .35%)':>17} {'logloss':>8}")
    for c in checkpoints:
        n, b, l, acc = metrics(results[c])
        _, bf, lf, _ = metrics(results_fixed[c])
        print(f"{c:>5}m {n:>6} | {b:>16.4f} {l:>8.4f} {acc:>6.3f} | {bf:>17.4f} {lf:>8.4f}")

    # calibration at 5 min elapsed (10 left, matches the screenshot)
    c = 5
    print(f"\nCalibration at {c} min elapsed ({15-c} left), trailing vol:")
    print(f"{'pred bin':>10} {'n':>6} {'mean pred':>10} {'actual Up':>10}")
    bins = [(0, .1), (.1, .2), (.2, .3), (.3, .4), (.4, .5), (.5, .6), (.6, .7), (.7, .8), (.8, .9), (.9, 1.0001)]
    for lo, hi in bins:
        rows = [(p, o) for p, o in results[c] if lo <= p < hi]
        if rows:
            print(f"{lo:.1f}-{min(hi,1):.1f} {len(rows):>6} {sum(p for p,_ in rows)/len(rows):>10.3f} {sum(o for _,o in rows)/len(rows):>10.3f}")

    # Screenshot-like case: gap ~ +0.2% above target w/ 10 left
    rows = [(p, o) for p, o in results[5] if 0.70 <= p <= 0.80]
    if rows:
        print(f"\nWhen model said 70-80% Up at 10 min left: actual Up {sum(o for _,o in rows)/len(rows):.3f} over {len(rows)} windows")


if __name__ == "__main__":
    main()
