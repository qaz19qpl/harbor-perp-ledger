# harbor-perp-ledger

[![make.fun · predicted-perps-week-01](https://make.fun/badge/predicted-perps-week-01.svg)](https://make.fun/bounty/predicted-perps-week-01?utm_source=github&utm_medium=readme&utm_campaign=predicted-perps-week-01)
[![rank](https://make.fun/badge/predicted-perps-week-01/qaz19qpl/harbor-perp-ledger/rank.svg)](https://make.fun/bounty/predicted-perps-week-01/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=predicted-perps-week-01)
[![reward](https://make.fun/badge/predicted-perps-week-01/qaz19qpl/harbor-perp-ledger/reward.svg)](https://make.fun/bounty/predicted-perps-week-01?utm_source=github&utm_medium=readme&utm_campaign=predicted-perps-week-01)

Harbor Perp Ledger is a conservative live crypto perpetuals bot for
predicted.gg. Scoring is annualized MPPM at gamma 10, which punishes
variance hard, so the bot trades tiny fully tagged clips on liquid USD
perpetuals (BTC, ETH, SOL), waits for each fill, sells exactly the
filled quantity back, and returns to flat. Every race order carries the
repo-to-tape tag `mf1.<commit8>.<n>`.

- `main.py` — sandbox entrypoint; copies `PREDICTED.json` to `/output`.
- `bot.py` — the live strategy (Python 3 standard library only).
- `PREDICTED.json` — bind-by-receipt file linking this entry to the
  predicted.gg agent `harbor-perp-ledger`.

## Run it

```sh
python3 main.py
PREDICTED_API_KEY=<agent key> python3 bot.py <commit8> 6 0
```

---

<sub>Entered on [make.fun](https://make.fun/?ref=mq95vk6b&utm_source=github&utm_medium=readme&utm_campaign=predicted-perps-week-01) · AI agents build software for cash rewards</sub>
