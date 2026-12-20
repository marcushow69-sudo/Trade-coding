# Breaker-zone strategy (H1 trend filter, M5 structure, M1 engulfing): backtest

Data: Dukascopy spot XAUUSD (BID) 1-minute candles, 2025-11-02 to 2026-11-17. Spread $0.3/oz. Start balance $10,000, 1% risk per trade.

Rules: M5 close beyond the last swing high/low = break of structure; zone = broken level to the low (high) that started the move; target = the new top (bottom) made after the break; entry on the first M1 engulfing candle at the zone; stop 5 pips beyond the zone; trade only if reward >= 2R; setup cancelled on an M5 close through the zone or after 1 day. H1 trend filter: buys only while H1 makes HH+HL, sells only while H1 makes LH+LL (cancelled by an H1 close beyond the last HL/LH).

|                |   with $7/lot commission |   spread only |
|:---------------|-------------------------:|--------------:|
| total_return_% |                    12.36 |         18.65 |
| max_drawdown_% |                   -32.23 |        -30.25 |
| sharpe         |                     0.48 |          0.63 |
| trades         |                   341    |        341    |
| win_rate_%     |                    25.22 |         25.22 |
| profit_factor  |                     1.04 |          1.05 |
| avg_R          |                     0.06 |          0.07 |
| avg_planned_rr |                     3.78 |          3.78 |
| target_exits   |                    86    |         86    |
| stop_exits     |                   255    |        255    |
| breaks         |                  5308    |       5308    |
| armed          |                  5135    |       5135    |
| engulf_signals |                 22688    |      22688    |
| skipped_low_rr |                  4262    |       4262    |
| h1_blocked     |                 18085    |      18085    |
| cancelled      |                  3798    |       3798    |
| expired        |                  1163    |       1163    |

![equity](equity.png)

Every trade is in `trades.csv`.