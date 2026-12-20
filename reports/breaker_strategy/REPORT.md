# Breaker-zone strategy (M5 structure, M1 engulfing): backtest

Data: Dukascopy spot XAUUSD (BID) 1-minute candles, 2025-11-02 to 2026-11-17. Spread $0.3/oz. Start balance $10,000, 1% risk per trade.

Rules: M5 close beyond the last swing high/low = break of structure; zone = broken level to the low (high) that started the move; target = the new top (bottom) made after the break; entry on the first M1 engulfing candle at the zone; stop 5 pips beyond the zone; trade only if reward >= 2R; setup cancelled on an M5 close through the zone or after 1 day.

|                |   with $7/lot commission |   spread only |
|:---------------|-------------------------:|--------------:|
| total_return_% |                   -50.6  |        -41.46 |
| max_drawdown_% |                   -69.6  |        -66.48 |
| sharpe         |                    -0.82 |         -0.55 |
| trades         |                  1018    |       1018    |
| win_rate_%     |                    22.69 |         22.69 |
| profit_factor  |                     0.93 |          0.95 |
| avg_R          |                    -0.05 |         -0.03 |
| avg_planned_rr |                     4.05 |          4.05 |
| target_exits   |                   230    |        230    |
| stop_exits     |                   787    |        787    |
| breaks         |                  5308    |       5308    |
| armed          |                  5135    |       5135    |
| engulf_signals |                 12858    |      12858    |
| skipped_low_rr |                 11840    |      11840    |
| cancelled      |                  3226    |       3226    |
| expired        |                  1059    |       1059    |

![equity](equity.png)

Every trade is in `trades.csv`.