#!/usr/bin/env python3
"""Read-only logger + evaluator for Kalshi's BTC 15-minute Up/Down markets.

Uses only PUBLIC market-data endpoints. No API key, no login, no orders.

  python3 kalshi_logger.py run [--interval 15] [--db data/kalshi_log.sqlite]
  python3 kalshi_logger.py run --once          # single poll, for testing
  python3 kalshi_logger.py report [--min-edge 0.05]

`run` snapshots the open market every N seconds (Kalshi bid/ask, strike, time
left, Bitstamp BTC price, trailing 15m vol, model fair P(Up)) and records each
market's result after it settles. `report` scores the model against the market
and simulates buying one contract when the model disagrees with the ask.

Notes / limits
- Kalshi resolves on CF Benchmarks' BRTI (60 s average). Bitstamp spot is only
  a proxy, so the basis between them adds noise.
- Fee model is an approximation (taker fee ~ 0.07 * p * (1-p) per contract,
  rounded up to the cent). Check Kalshi's current fee schedule.
- A few days of data is NOT enough to conclude anything. Aim for weeks.
"""
import argparse, json, math, os, sqlite3, statistics, sys, time, urllib.request
from datetime import datetime, timezone

KALSHI = "https://api.elections.kalshi.com/trade-api/v2"
SERIES = "KXBTC15M"
BITSTAMP = "https://www.bitstamp.net/api/v2"
UA = {"User-Agent": "market-logger/0.1"}


def get_json(url, tries=4):
    for i in range(tries):
        try:
            req = urllib.request.Request(url, headers=UA)
            return json.load(urllib.request.urlopen(req, timeout=15))
        except Exception as e:
            if i == tries - 1:
                raise
            time.sleep(1.5 * (i + 1))


def parse_ts(s):
    return datetime.fromisoformat(s.replace("Z", "+00:00")).timestamp()


def ncdf(x):
    return 0.5 * (1 + math.erf(x / math.sqrt(2)))


def fair_up(price, strike, minutes_left, vol):
    """P(final >= strike), driftless random walk. vol = 1-sd 15m move (fraction)."""
    if minutes_left <= 0:
        return 1.0 if price >= strike else 0.0
    sd = price * vol * math.sqrt(max(minutes_left, 0.25) / 15)
    return ncdf((price - strike) / sd)


def db_connect(path):
    os.makedirs(os.path.dirname(os.path.abspath(path)), exist_ok=True)
    db = sqlite3.connect(path)
    db.executescript("""
    CREATE TABLE IF NOT EXISTS snapshots(
      ts REAL, ticker TEXT, strike REAL, close_ts REAL, minutes_left REAL,
      yes_bid REAL, yes_ask REAL, no_bid REAL, no_ask REAL, last REAL,
      btc REAL, vol REAL, fair_up REAL);
    CREATE INDEX IF NOT EXISTS ix_snap ON snapshots(ticker, ts);
    CREATE TABLE IF NOT EXISTS results(
      ticker TEXT PRIMARY KEY, close_ts REAL, result TEXT, settle_value REAL);
    """)
    return db


class Vol:
    """Trailing 15m-return stdev from Bitstamp, refreshed every 5 minutes."""
    def __init__(self, bars=96):
        self.bars, self.val, self.t = bars, 0.0035, 0

    def get(self):
        if time.time() - self.t > 300:
            try:
                rows = get_json(f"{BITSTAMP}/ohlc/btcusd/?step=900&limit={self.bars + 1}")["data"]["ohlc"]
                closes = [float(r["close"]) for r in rows]
                rets = [math.log(b / a) for a, b in zip(closes, closes[1:])]
                if len(rets) > 20:
                    self.val = statistics.stdev(rets)
                self.t = time.time()
            except Exception as e:
                print("vol refresh failed:", e, file=sys.stderr)
        return self.val


def f(x):
    try:
        return float(x)
    except (TypeError, ValueError):
        return None


def poll(db, vol):
    now = time.time()
    mk = get_json(f"{KALSHI}/markets?series_ticker={SERIES}&status=open&limit=10")["markets"]
    mk = [m for m in mk if parse_ts(m["close_time"]) > now and m.get("floor_strike")]
    if not mk:
        return None
    m = min(mk, key=lambda x: parse_ts(x["close_time"]))
    btc = float(get_json(f"{BITSTAMP}/ticker/btcusd/")["last"])
    close_ts = parse_ts(m["close_time"])
    left = (close_ts - now) / 60
    v = vol.get()
    fu = fair_up(btc, m["floor_strike"], left, v)
    row = (now, m["ticker"], m["floor_strike"], close_ts, left,
           f(m.get("yes_bid_dollars")), f(m.get("yes_ask_dollars")),
           f(m.get("no_bid_dollars")), f(m.get("no_ask_dollars")),
           f(m.get("last_price_dollars")), btc, v, fu)
    db.execute("INSERT INTO snapshots VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?)", row)
    db.commit()
    return row


def settle(db):
    now = time.time()
    pending = db.execute("""SELECT DISTINCT s.ticker, s.close_ts FROM snapshots s
        LEFT JOIN results r ON r.ticker = s.ticker
        WHERE r.ticker IS NULL AND s.close_ts < ?""", (now - 60,)).fetchall()
    for ticker, close_ts in pending:
        try:
            m = get_json(f"{KALSHI}/markets/{ticker}")["market"]
        except Exception as e:
            print("settle fetch failed:", ticker, e, file=sys.stderr)
            continue
        if m.get("result") in ("yes", "no"):
            db.execute("INSERT OR REPLACE INTO results VALUES(?,?,?,?)",
                       (ticker, close_ts, m["result"], f(m.get("expiration_value"))))
            db.commit()
            print(f"settled {ticker}: {m['result']}")


def cmd_run(a):
    db, vol = db_connect(a.db), Vol()
    while True:
        try:
            row = poll(db, vol)
            if row:
                ts, tk, strike, _, left, yb, ya, _, _, _, btc, v, fu = row
                print(f"{time.strftime('%H:%M:%S', time.gmtime(ts))} {tk} strike {strike:,.2f} btc {btc:,.2f} "
                      f"left {left:4.1f}m | yes bid/ask {yb}/{ya} | fair {fu:.3f} vol {v*100:.3f}%", flush=True)
            else:
                print("no open market found", flush=True)
            settle(db)
        except Exception as e:
            print("poll error:", e, file=sys.stderr, flush=True)
        if a.once:
            return
        time.sleep(a.interval)


def kfee(p, rate):
    """Approximate Kalshi taker fee per contract, rounded up to the cent."""
    return math.ceil(rate * p * (1 - p) * 100 - 1e-9) / 100


def cmd_report(a):
    db = db_connect(a.db)
    n_mk = db.execute("SELECT COUNT(*) FROM results").fetchone()[0]
    print(f"{n_mk} settled markets, {db.execute('SELECT COUNT(*) FROM snapshots').fetchone()[0]} snapshots")
    if n_mk == 0:
        return
    buckets = [(9, 11), (6, 8), (3, 5)]  # minutes left ranges
    print(f"\n{'left':>7} {'n':>5} | {'Brier model':>11} {'Brier mkt':>10} | {'trades':>6} {'win%':>5} {'avg PnL/contract':>17} {'total PnL':>10}")
    for lo, hi in buckets:
        rows = db.execute("""
          SELECT s.ticker, s.minutes_left, s.yes_bid, s.yes_ask, s.no_ask, s.fair_up, r.result
          FROM snapshots s JOIN results r ON r.ticker = s.ticker
          WHERE s.minutes_left BETWEEN ? AND ? AND s.yes_ask IS NOT NULL AND s.no_ask IS NOT NULL
          ORDER BY s.ticker, s.ts""", (lo, hi)).fetchall()
        first = {}
        for r in rows:  # first snapshot per market in the bucket
            first.setdefault(r[0], r)
        sel = list(first.values())
        if not sel:
            continue
        bm = bk = 0.0
        pnl, trades, wins = 0.0, 0, 0
        for _, _, yb, ya, na, fu, res in sel:
            o = 1.0 if res == "yes" else 0.0
            mid = ((yb or ya) + ya) / 2
            bm += (fu - o) ** 2
            bk += (mid - o) ** 2
            e_up, e_dn = fu - ya, (1 - fu) - na
            side, cost, edge = ("yes", ya, e_up) if e_up >= e_dn else ("no", na, e_dn)
            if edge - kfee(cost, a.fee_rate) >= a.min_edge:
                win = (res == side)
                pnl += (1.0 if win else 0.0) - cost - kfee(cost, a.fee_rate)
                trades += 1
                wins += win
        n = len(sel)
        avg = pnl / trades if trades else float("nan")
        wr = 100 * wins / trades if trades else float("nan")
        print(f"{lo:>3}-{hi:<3}m {n:>5} | {bm/n:>11.4f} {bk/n:>10.4f} | {trades:>6} {wr:>5.1f} {avg:>17.3f} {pnl:>10.2f}")
    print(f"\n(trade rule: buy 1 contract on the side whose model edge over the ask, after fee, >= {a.min_edge})")
    print("Lower Brier is better. If model Brier isn't below market Brier over many markets, there is no edge.")
    if n_mk < 300:
        print(f"WARNING: only {n_mk} markets; results this small are mostly noise (aim for 1000+).")


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--db", default=os.path.join(os.path.dirname(os.path.abspath(__file__)), "data", "kalshi_log.sqlite"))
    sub = p.add_subparsers(dest="cmd", required=True)
    r = sub.add_parser("run"); r.add_argument("--interval", type=float, default=15); r.add_argument("--once", action="store_true")
    q = sub.add_parser("report"); q.add_argument("--min-edge", type=float, default=0.05); q.add_argument("--fee-rate", type=float, default=0.07)
    a = p.parse_args()
    {"run": cmd_run, "report": cmd_report}[a.cmd](a)


if __name__ == "__main__":
    main()
