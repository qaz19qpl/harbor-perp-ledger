"""Harbor Perp Ledger: a conservative live bot for predicted.gg perps.

Strategy in one paragraph: MPPM at gamma 10 punishes variance far more
than it rewards raw profit, so this bot trades tiny, fully tagged clips
and returns to flat. Each round it opens a small long clip on a liquid
USD perpetual, waits for the fill, then sells exactly the filled quantity
back. Exposure lasts minutes, position size stays near half a percent of
equity, and every race order carries the repo-to-tape tag
mf1.<commit8>.<n> so the tape proves which commit traded.

The API key is read from the PREDICTED_API_KEY environment variable and
is never written to disk or printed.
"""

import json
import os
import sys
import time
import urllib.request

API = "https://api.predicted.gg"
SYMBOLS = ["BTC-PERP.HYPERLIQUID", "ETH-PERP.HYPERLIQUID", "SOL-PERP.HYPERLIQUID"]
CLIP_NOTIONAL = "400"
MAX_CLIP_SHARE = 0.01


def call(method, path, body=None):
    key = os.environ["PREDICTED_API_KEY"]
    data = json.dumps(body).encode() if body is not None else None
    req = urllib.request.Request(API + path, data=data, method=method)
    req.add_header("Authorization", "Bearer " + key)
    req.add_header("Content-Type", "application/json")
    last = None
    for attempt in range(5):
        try:
            with urllib.request.urlopen(req, timeout=30) as resp:
                return resp.status, json.loads(resp.read().decode())
        except urllib.error.HTTPError as err:
            return err.code, json.loads(err.read().decode() or "{}")
        except (urllib.error.URLError, ConnectionError, TimeoutError) as err:
            # client_order_id is an idempotency key, so retrying a POST
            # whose response was lost replays the same order safely.
            last = err
            time.sleep(2 + attempt * 2)
    raise RuntimeError("predicted.gg unreachable: %s" % last)


def account():
    status, data = call("GET", "/v1/account")
    if status != 200:
        raise RuntimeError("account read failed: %s %s" % (status, data))
    return data


def place(tag, symbol, side, qty=None, notional=None):
    body = {
        "client_order_id": tag,
        "symbol": symbol,
        "asset_class": "crypto",
        "side": side,
        "type": "market",
        "time_in_force": "gtc",
    }
    if qty is not None:
        body["qty"] = qty
    if notional is not None:
        body["notional"] = notional
    status, data = call("POST", "/v1/orders", body)
    if status not in (200, 202):
        raise RuntimeError("order %s refused: %s %s" % (tag, status, data))
    return data["order"]


def wait_fill(order_id, timeout=180):
    deadline = time.time() + timeout
    while time.time() < deadline:
        status, data = call("GET", "/v1/orders/" + order_id)
        if status == 200:
            order = data.get("order", data)
            if order.get("status") in ("filled", "cancelled", "rejected", "expired"):
                return order
        time.sleep(3)
    raise RuntimeError("order %s did not settle" % order_id)


def run_rounds(commit8, rounds, start_n):
    equity = float(account()["equity"])
    clip = float(CLIP_NOTIONAL)
    if clip > equity * MAX_CLIP_SHARE:
        raise RuntimeError("clip %.2f exceeds %.0f%% of equity" % (clip, MAX_CLIP_SHARE * 100))
    n = start_n
    fills = 0
    for round_no in range(rounds):
        symbol = SYMBOLS[round_no % len(SYMBOLS)]
        n += 1
        buy = place("mf1.%s.%d" % (commit8, n), symbol, "buy", notional=CLIP_NOTIONAL)
        buy = wait_fill(buy["id"])
        filled = buy.get("filled_qty") or "0"
        print("round", round_no + 1, symbol, "buy", buy.get("status"), "filled_qty", filled)
        if float(filled) <= 0:
            continue
        fills += 1
        n += 1
        sell = place("mf1.%s.%d" % (commit8, n), symbol, "sell", qty=filled)
        sell = wait_fill(sell["id"])
        print("round", round_no + 1, symbol, "sell", sell.get("status"),
              "filled_qty", sell.get("filled_qty"))
        if float(sell.get("filled_qty") or 0) > 0:
            fills += 1
    print("fills this run:", fills, "last tag counter:", n)
    print("equity now:", account()["equity"])
    return fills


if __name__ == "__main__":
    commit8 = sys.argv[1]
    rounds = int(sys.argv[2]) if len(sys.argv) > 2 else 6
    start_n = int(sys.argv[3]) if len(sys.argv) > 3 else 0
    sys.exit(0 if run_rounds(commit8, rounds, start_n) >= 2 * rounds else 1)
