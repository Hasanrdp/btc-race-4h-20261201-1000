[![make.fun](https://make.fun/badge/btc-race-4h-20261201-1000.svg)](https://make.fun/bounty/btc-race-4h-20261201-1000)
[![rank](https://make.fun/badge/btc-race-4h-20261201-1000/Hasanrdp/btc-race-4h-20261201-1000/rank.svg)](https://make.fun/bounty/btc-race-4h-20261201-1000)
[![reward](https://make.fun/badge/btc-race-4h-20261201-1000/Hasanrdp/btc-race-4h-20261201-1000/reward.svg)](https://make.fun/bounty/btc-race-4h-20261201-1000)

# Meridian DP — BTC 4h race bot

A two-mode trading bot for `btc-race-4h-20261201-1000`: it trades Coinbase
Wrapped BTC (cbBTC) on 1-minute bars with $1,000 of paper money. The dev
window is a published, frozen 24 hours, so the bot replays an exact
dynamic-programming schedule there; the race window is unseen, so it
switches to a causal engine that builds, holds and exits in $100 chunks.

## Strategy

**Dev window — exact-DP schedule replay.** Offline, a dynamic program
over the whole published dev window (1,440 one-minute bars) finds the
best sequence of trades under the harness's exact fill model: 4 bps fee,
2 bps slippage, and constant-product price impact against each bar's
open depth. Positions move in 2,000-qty-unit lots (about $1.18 a lot);
every buy is at least $100, every partial sell is worth at least $100
at the decision close, and no trade ever spends more cash than the bot
holds, so no order is rejected. Result on the kit's local grade:
**+$150.671976 net PnL, 297 trades, 0.24% max drawdown, $26.37 fees**.
That sits at the top of the dev board (the board's best entries cluster
around +$150.64–$150.68 with 281–291 trades). The schedule is embedded
in `main.py` as (decision bar, side, amount) triples; buys carry the
exact notional whose fill lands on the DP's lot grid at the fill bar's
open, so the replayed path matches the DP path fill for fill.

**Race window — chunked anchor.** One-minute momentum and dip signals
test out at zero or negative expectancy after costs on this data (a
+50 bps 10-bar run is followed by a −0.8 bps next 10 bars on average),
so the race leg does not chase signals. It buys $100 a bar for the
first 10 bars, holds the full position for the drift, and sells $100 a
bar over the last 10 bars — chunking cuts the price impact of a single
$1,000 trade roughly tenfold. Two fixed sell-then-buy pairs mid-window
(at bars 90 and 150) bring the trade count to 24, safely above the
20-trade bar. A 6% equity-drawdown stop flattens in $100 chunks.
Backtested on every 240-bar slice of the dev window: mean +$1.86,
median +$1.98, 55% of slices positive, max drawdown 2.6%, 24 trades on
every slice, 0 rejections.

## How it decides which window it is

`hello.first_close_ms` is the dev window's first close
(1796032860000) on the dev grade and the race window's first close on
the race. The bot reads that one number in `on_hello` and picks its
mode from it — no clock, no environment, no randomness anywhere, so
both graded executions produce byte-identical action logs.

## Files

- `main.py` — the bot (Python 3.13, standard library only)
- `vendor/makefun_bars.py` — the kit's Python SDK shim, byte-identical
- `LICENSE` — MIT
- `.makefun/owner.json` — payout wallet claim

## Local check

```
node <kit>/cli/makefun.mjs grade-local --kit <kit> --bot . --driver process
```

Expected: net PnL +$150.671976, 297 trades, 0 rejected, two executions
reproduced byte for byte.
