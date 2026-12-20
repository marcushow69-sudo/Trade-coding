# Breaker-zone strategy (H1 trend filter, M5 structure, M1 engulfing): backtest

Data: Dukascopy spot XAUUSD (BID) 1-minute candles, 2025-11-02 to 2026-11-17. Spread $0.3/oz. Start balance $10,000, 1% risk per trade.

Rules: M5 close beyond the last swing high/low = break of structure; zone = the last red (buys) / green (sells) M5 candle before the break, wick to wick; target = the new top (bottom) made after the break; entry on the first M1 engulfing candle at the zone; stop 5 pips beyond the zone; trade only if reward >= 2R; setup cancelled on an M5 close through the zone or after 1 day. H1 trend filter: buys only while H1 makes HH+HL, sells only while H1 makes LH+LL (cancelled by an H1 close beyond the last HL/LH).

|                |   with $7/lot commission |   spread only |
|:---------------|-------------------------:|--------------:|
| total_return_% |                   -57.26 |        -54.11 |
| max_drawdown_% |                   -61.53 |        -59.9  |
| sharpe         |                    -1.59 |         -1.44 |
| trades         |                   491    |        491    |
| win_rate_%     |                    18.74 |         18.74 |
| profit_factor  |                     0.81 |          0.82 |
| avg_R          |                    -0.16 |         -0.14 |
| avg_planned_rr |                     5.18 |          5.18 |
| target_exits   |                    92    |         92    |
| stop_exits     |                   399    |        399    |
| breaks         |                  5308    |       5308    |
| armed          |                  4870    |       4870    |
| engulf_signals |                  7109    |       7109    |
| skipped_low_rr |                  1006    |       1006    |
| h1_blocked     |                  5612    |       5612    |
| cancelled      |                  3911    |       3911    |
| expired        |                   902    |        902    |

![equity](equity.png)

Every trade is in `trades.csv`.