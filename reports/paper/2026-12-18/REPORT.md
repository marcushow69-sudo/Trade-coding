# Paper trading Friday 18 Dec 2026

Rules: candle zone, H1 filter on, M1 engulfing entry, stop 5 pips beyond the zone, target = new top/bottom (min 2R), 1% risk, start balance $10,000. Prices: Dukascopy spot XAUUSD (BID) + $0.30 spread. Times in UTC.

| | |
|---|---|
| Setups (M5 breaks of structure) | 22 |
| Zones touched | 23 |
| Engulfing signals at a zone | 44 |
| Skipped: H1 trend against | 27 |
| Skipped: target under 2R | 12 |
| **Trades** | **5** |
| Result | -0.21R ($-29.12) |

## Trades

| direction   | entry_time          |   entry_price |    stop |   target |   planned_rr |   lots | exit_time           |   exit_price | exit_reason   |   r_multiple |     pnl |
|:------------|:--------------------|--------------:|--------:|---------:|-------------:|-------:|:--------------------|-------------:|:--------------|-------------:|--------:|
| SELL        | 2026-12-18 05:15:00 |       3675.47 | 3677.11 |  3670.66 |         2.93 |   0.57 | 2026-12-18 05:17:00 |      3677.11 | stop          |       -1.043 |  -97.47 |
| SELL        | 2026-12-18 08:08:00 |       3674.36 | 3675.76 |  3668.59 |         4.12 |   0.66 | 2026-12-18 08:32:00 |      3668.59 | target        |        4.071 |  376.2  |
| SELL        | 2026-12-18 16:19:00 |       3643.09 | 3643.93 |  3627.47 |        18.37 |   1.14 | 2026-12-18 16:19:00 |      3643.93 | stop          |       -1.082 | -104.88 |
| SELL        | 2026-12-18 21:15:00 |       3653.02 | 3655.62 |  3646.88 |         2.35 |   0.36 | 2026-12-18 21:37:00 |      3655.62 | stop          |       -1.027 |  -96.44 |
| SELL        | 2026-12-18 21:53:00 |       3657.45 | 3658.01 |  3653.41 |         7.32 |   1.71 | 2026-12-18 21:53:00 |      3658.01 | stop          |       -1.127 | -106.53 |

`end` = still open when the data ran out.

### Trade 1

![trade 1](trade_1_sell_0515.png)

### Trade 2

![trade 2](trade_2_sell_0808.png)

### Trade 3

![trade 3](trade_3_sell_1619.png)

### Trade 4

![trade 4](trade_4_sell_2115.png)

### Trade 5

![trade 5](trade_5_sell_2153.png)

## Journal (same wording as the EA's Experts tab)

```
2026-12-18 00:06 UTC  SELL engulfing M1 candle 00:06 at zone 3692.74-3695.03
2026-12-18 00:06 UTC    no trade: H1 trend is unclear
2026-12-18 00:11 UTC  SELL engulfing M1 candle 00:11 at zone 3692.74-3695.03
2026-12-18 00:11 UTC    no trade: H1 trend is unclear
2026-12-18 00:30 UTC  SELL SETUP: M5 candle 00:25 closed below the swing low 3687.03. Zone 3687.34-3689.36, new bottom so far 3684.93
2026-12-18 00:31 UTC  SELL zone 3687.34-3689.36 touched by M1 candle 00:31. Waiting for an engulfing candle; target 3684.93
2026-12-18 00:35 UTC  SELL zone 3687.34-3689.36 cancelled: M5 candle closed through the zone
2026-12-18 00:55 UTC  BUY SETUP: M5 candle 00:50 closed above the swing high 3694.70. Zone 3687.04-3691.44, new top so far 3695.82
2026-12-18 00:55 UTC  SELL zone 3692.74-3695.03 cancelled: M5 candle closed through the zone
2026-12-18 00:57 UTC  SELL zone 3698.86-3700.53 touched by M1 candle 00:57. Waiting for an engulfing candle; target 3684.93
2026-12-18 01:12 UTC  SELL engulfing M1 candle 01:12 at zone 3698.86-3700.53
2026-12-18 01:12 UTC    no trade: H1 trend is unclear
2026-12-18 01:14 UTC  SELL engulfing M1 candle 01:14 at zone 3698.86-3700.53
2026-12-18 01:14 UTC    no trade: H1 trend is unclear
2026-12-18 01:20 UTC  SELL zone 3698.86-3700.53 cancelled: M5 candle closed through the zone
2026-12-18 01:25 UTC  BUY SETUP: M5 candle 01:20 closed above the swing high 3704.20. Zone 3696.85-3700.43, new top so far 3706.67
2026-12-18 01:45 UTC  SELL zone 3709.51-3712.47 touched by M1 candle 01:45. Waiting for an engulfing candle; target 3684.93
2026-12-18 01:46 UTC  SELL engulfing M1 candle 01:46 at zone 3709.51-3712.47
2026-12-18 01:46 UTC    no trade: H1 trend is unclear
2026-12-18 02:10 UTC  BUY zone 3696.85-3700.43 touched by M1 candle 02:10. Waiting for an engulfing candle; target 3712.22
2026-12-18 02:15 UTC  BUY zone 3655.47-3659.77 cancelled: 1 day without a trade
2026-12-18 02:20 UTC  BUY zone 3696.85-3700.43 cancelled: M5 candle closed through the zone
2026-12-18 02:29 UTC  BUY zone 3687.04-3691.44 touched by M1 candle 02:29. Waiting for an engulfing candle; target 3712.22
2026-12-18 02:35 UTC  SELL SETUP: M5 candle 02:30 closed below the swing low 3684.93. Zone 3703.97-3710.18, new bottom so far 3681.18
2026-12-18 02:35 UTC  BUY zone 3687.04-3691.44 cancelled: M5 candle closed through the zone
2026-12-18 02:39 UTC  BUY zone 3675.24-3679.20 touched by M1 candle 02:39. Waiting for an engulfing candle; target 3719.12
2026-12-18 03:02 UTC  BUY engulfing M1 candle 03:02 at zone 3675.24-3679.20
2026-12-18 03:02 UTC    no trade: H1 trend is unclear
2026-12-18 03:08 UTC  BUY engulfing M1 candle 03:08 at zone 3675.24-3679.20
2026-12-18 03:08 UTC    no trade: H1 trend is unclear
2026-12-18 03:14 UTC  BUY engulfing M1 candle 03:14 at zone 3675.24-3679.20
2026-12-18 03:14 UTC    no trade: H1 trend is unclear
2026-12-18 03:22 UTC  BUY engulfing M1 candle 03:22 at zone 3675.24-3679.20
2026-12-18 03:22 UTC    no trade: H1 trend is unclear
2026-12-18 03:25 UTC  BUY engulfing M1 candle 03:25 at zone 3675.24-3679.20
2026-12-18 03:25 UTC    no trade: H1 trend is unclear
2026-12-18 03:31 UTC  BUY engulfing M1 candle 03:31 at zone 3675.24-3679.20
2026-12-18 03:31 UTC    no trade: H1 trend is unclear
2026-12-18 03:54 UTC  BUY engulfing M1 candle 03:54 at zone 3675.24-3679.20
2026-12-18 03:54 UTC    no trade: H1 trend is unclear
2026-12-18 03:57 UTC  BUY engulfing M1 candle 03:57 at zone 3675.24-3679.20
2026-12-18 03:57 UTC    no trade: H1 trend is unclear
2026-12-18 04:05 UTC  SELL SETUP: M5 candle 04:00 closed below the swing low 3676.32. Zone 3677.20-3679.82, new bottom so far 3673.09
2026-12-18 04:05 UTC  BUY zone 3675.24-3679.20 cancelled: M5 candle closed through the zone
2026-12-18 04:30 UTC  SELL SETUP: M5 candle 04:25 closed below the swing low 3671.99. Zone 3674.57-3676.61, new bottom so far 3671.32
2026-12-18 04:39 UTC  SELL zone 3674.57-3676.61 touched by M1 candle 04:39. Waiting for an engulfing candle; target 3670.66
2026-12-18 04:54 UTC  BUY engulfing M1 candle 04:54 at zone 3670.10-3673.41
2026-12-18 04:54 UTC    no trade: H1 trend is unclear
2026-12-18 05:03 UTC  BUY engulfing M1 candle 05:03 at zone 3670.10-3673.41
2026-12-18 05:03 UTC    no trade: H1 trend is DOWN
2026-12-18 05:05 UTC  BUY engulfing M1 candle 05:05 at zone 3670.10-3673.41
2026-12-18 05:05 UTC    no trade: H1 trend is DOWN
2026-12-18 05:09 UTC  BUY engulfing M1 candle 05:09 at zone 3670.10-3673.41
2026-12-18 05:09 UTC    no trade: H1 trend is DOWN
2026-12-18 05:14 UTC  SELL engulfing M1 candle 05:14 at zone 3674.57-3676.61
2026-12-18 05:15 UTC    TRADE SELL 0.57 lots at 3675.47, stop 3677.11, target 3670.66 (2.93R), risk 1% of balance
2026-12-18 05:17 UTC    CLOSED SELL at 3677.11: stop, -1.04R (-97.47)
2026-12-18 05:17 UTC  SELL zone 3677.20-3679.82 touched by M1 candle 05:17. Waiting for an engulfing candle; target 3669.94
2026-12-18 05:28 UTC  SELL engulfing M1 candle 05:28 at zone 3677.20-3679.82
2026-12-18 05:29 UTC    no trade: entry 3675.80, stop 3680.32, target 3669.94 gives only 1.29R (need 2R). Still watching the zone
2026-12-18 05:49 UTC  BUY engulfing M1 candle 05:49 at zone 3670.10-3673.41
2026-12-18 05:49 UTC    no trade: H1 trend is DOWN
2026-12-18 06:01 UTC  BUY engulfing M1 candle 06:01 at zone 3670.10-3673.41
2026-12-18 06:01 UTC    no trade: H1 trend is DOWN
2026-12-18 06:04 UTC  BUY engulfing M1 candle 06:04 at zone 3670.10-3673.41
2026-12-18 06:04 UTC    no trade: H1 trend is DOWN
2026-12-18 06:06 UTC  BUY engulfing M1 candle 06:06 at zone 3670.10-3673.41
2026-12-18 06:06 UTC    no trade: H1 trend is DOWN
2026-12-18 06:17 UTC  BUY engulfing M1 candle 06:17 at zone 3670.10-3673.41
2026-12-18 06:17 UTC    no trade: H1 trend is DOWN
2026-12-18 06:34 UTC  BUY engulfing M1 candle 06:34 at zone 3670.10-3673.41
2026-12-18 06:34 UTC    no trade: H1 trend is DOWN
2026-12-18 07:05 UTC  SELL SETUP: M5 candle 07:00 closed below the swing low 3671.28. Zone 3673.38-3675.26, new bottom so far 3668.59
2026-12-18 07:05 UTC  BUY zone 3670.10-3673.41 cancelled: M5 candle closed through the zone
2026-12-18 07:11 UTC  SELL zone 3673.38-3675.26 touched by M1 candle 07:11. Waiting for an engulfing candle; target 3668.59
2026-12-18 07:12 UTC  SELL engulfing M1 candle 07:12 at zone 3673.38-3675.26
2026-12-18 07:13 UTC    no trade: entry 3672.18, stop 3675.76, target 3668.59 gives only 1.01R (need 2R). Still watching the zone
2026-12-18 07:31 UTC  SELL engulfing M1 candle 07:31 at zone 3673.38-3675.26
2026-12-18 07:32 UTC    no trade: entry 3671.16, stop 3675.76, target 3668.59 gives only 0.56R (need 2R). Still watching the zone
2026-12-18 07:45 UTC  SELL SETUP: M5 candle 07:40 closed below the swing low 3667.86. Zone 3669.11-3671.47, new bottom so far 3666.82
2026-12-18 07:46 UTC  SELL zone 3669.11-3671.47 touched by M1 candle 07:46. Waiting for an engulfing candle; target 3666.82
2026-12-18 07:57 UTC  SELL engulfing M1 candle 07:57 at zone 3669.11-3671.47
2026-12-18 07:58 UTC    no trade: entry 3669.97, stop 3671.97, target 3666.82 gives only 1.57R (need 2R). Still watching the zone
2026-12-18 07:59 UTC  SELL engulfing M1 candle 07:59 at zone 3669.11-3671.47
2026-12-18 08:00 UTC    no trade: entry 3669.16, stop 3671.97, target 3666.82 gives only 0.84R (need 2R). Still watching the zone
2026-12-18 08:05 UTC  BUY SETUP: M5 candle 08:00 closed above the swing high 3673.41. Zone 3669.11-3671.34, new top so far 3674.57
2026-12-18 08:05 UTC  SELL zone 3669.11-3671.47 cancelled: M5 candle closed through the zone
2026-12-18 08:07 UTC  SELL engulfing M1 candle 08:07 at zone 3673.38-3675.26
2026-12-18 08:08 UTC    TRADE SELL 0.66 lots at 3674.36, stop 3675.76, target 3668.59 (4.12R), risk 1% of balance
2026-12-18 08:13 UTC  BUY zone 3669.11-3671.34 touched by M1 candle 08:13. Waiting for an engulfing candle; target 3675.32
2026-12-18 08:32 UTC    CLOSED SELL at 3668.59: target, +4.07R (+376.20)
2026-12-18 08:35 UTC  BUY zone 3669.11-3671.34 cancelled: M5 candle closed through the zone
2026-12-18 08:50 UTC  SELL SETUP: M5 candle 08:45 closed below the swing low 3667.43. Zone 3667.34-3669.80, new bottom so far 3665.77
2026-12-18 08:51 UTC  SELL zone 3667.34-3669.80 touched by M1 candle 08:51. Waiting for an engulfing candle; target 3665.41
2026-12-18 10:15 UTC  SELL SETUP: M5 candle 10:10 closed below the swing low 3647.68. Zone 3647.97-3653.34, new bottom so far 3645.47
2026-12-18 10:30 UTC  SELL zone 3647.97-3653.34 touched by M1 candle 10:30. Waiting for an engulfing candle; target 3643.47
2026-12-18 10:52 UTC  SELL engulfing M1 candle 10:52 at zone 3647.97-3653.34
2026-12-18 10:53 UTC    no trade: entry 3648.59, stop 3653.84, target 3643.47 gives only 0.98R (need 2R). Still watching the zone
2026-12-18 10:55 UTC  SELL engulfing M1 candle 10:55 at zone 3647.97-3653.34
2026-12-18 10:56 UTC    no trade: entry 3648.68, stop 3653.84, target 3643.47 gives only 1.01R (need 2R). Still watching the zone
2026-12-18 11:00 UTC  BUY SETUP: M5 candle 10:55 closed above the swing high 3653.34. Zone 3647.34-3648.86, new top so far 3654.88
2026-12-18 11:00 UTC  SELL zone 3647.97-3653.34 cancelled: M5 candle closed through the zone
2026-12-18 11:16 UTC  BUY zone 3647.34-3648.86 touched by M1 candle 11:16. Waiting for an engulfing candle; target 3654.93
2026-12-18 11:17 UTC  BUY engulfing M1 candle 11:17 at zone 3647.34-3648.86
2026-12-18 11:17 UTC    no trade: H1 trend is DOWN
2026-12-18 11:50 UTC  SELL SETUP: M5 candle 11:45 closed below the swing low 3648.36. Zone 3649.99-3653.36, new bottom so far 3646.93
2026-12-18 11:52 UTC  BUY engulfing M1 candle 11:52 at zone 3647.34-3648.86
2026-12-18 11:52 UTC    no trade: H1 trend is DOWN
2026-12-18 11:56 UTC  SELL zone 3649.99-3653.36 touched by M1 candle 11:56. Waiting for an engulfing candle; target 3646.93
2026-12-18 12:00 UTC  BUY engulfing M1 candle 12:00 at zone 3647.34-3648.86
2026-12-18 12:00 UTC    no trade: H1 trend is DOWN
2026-12-18 12:05 UTC  BUY SETUP: M5 candle 12:00 closed above the swing high 3653.36. Zone 3646.93-3650.39, new top so far 3654.07
2026-12-18 12:05 UTC  SELL zone 3649.99-3653.36 cancelled: M5 candle closed through the zone
2026-12-18 13:10 UTC  SELL SETUP: M5 candle 13:05 closed below the swing low 3653.14. Zone 3654.89-3659.34, new bottom so far 3651.51
2026-12-18 13:10 UTC  SELL zone 3654.89-3659.34 touched by M1 candle 13:10. Waiting for an engulfing candle; target 3651.51
2026-12-18 13:21 UTC  BUY zone 3646.93-3650.39 touched by M1 candle 13:21. Waiting for an engulfing candle; target 3659.88
2026-12-18 13:35 UTC  BUY zone 3647.34-3648.86 cancelled: M5 candle closed through the zone
2026-12-18 13:35 UTC  BUY zone 3646.93-3650.39 cancelled: M5 candle closed through the zone
2026-12-18 14:40 UTC  SELL SETUP: M5 candle 14:35 closed below the swing low 3634.30. Zone 3639.64-3643.43, new bottom so far 3633.19
2026-12-18 15:05 UTC  SELL SETUP: M5 candle 15:00 closed below the swing low 3629.01. Zone 3631.23-3636.32, new bottom so far 3627.47
2026-12-18 15:06 UTC  SELL zone 3631.23-3636.32 touched by M1 candle 15:06. Waiting for an engulfing candle; target 3627.47
2026-12-18 15:10 UTC  SELL zone 3631.23-3636.32 cancelled: M5 candle closed through the zone
2026-12-18 16:00 UTC  SELL zone 3639.64-3643.43 touched by M1 candle 16:00. Waiting for an engulfing candle; target 3627.47
2026-12-18 16:15 UTC  BUY SETUP: M5 candle 16:10 closed above the swing high 3639.64. Zone 3637.49-3642.51, new top so far 3642.20
2026-12-18 16:15 UTC  BUY zone 3637.49-3642.51 touched by M1 candle 16:15. Waiting for an engulfing candle; target 3642.20
2026-12-18 16:18 UTC  SELL engulfing M1 candle 16:18 at zone 3639.64-3643.43
2026-12-18 16:19 UTC    TRADE SELL 1.14 lots at 3643.09, stop 3643.93, target 3627.47 (18.37R), risk 1% of balance
2026-12-18 16:19 UTC    CLOSED SELL at 3643.93: stop, -1.08R (-104.88)
2026-12-18 17:45 UTC  BUY SETUP: M5 candle 17:40 closed above the swing high 3652.05. Zone 3645.18-3647.38, new top so far 3656.72
2026-12-18 17:46 UTC  SELL engulfing M1 candle 17:46 at zone 3654.89-3659.34
2026-12-18 17:47 UTC    no trade: entry 3655.84, stop 3659.84, target 3651.51 gives only 1.08R (need 2R). Still watching the zone
2026-12-18 17:52 UTC  SELL engulfing M1 candle 17:52 at zone 3654.89-3659.34
2026-12-18 17:53 UTC    no trade: entry 3653.97, stop 3659.84, target 3651.51 gives only 0.42R (need 2R). Still watching the zone
2026-12-18 18:05 UTC  SELL zone 3654.89-3659.34 cancelled: M5 candle closed through the zone
2026-12-18 19:10 UTC  SELL SETUP: M5 candle 19:05 closed below the swing low 3655.07. Zone 3655.20-3657.51, new bottom so far 3654.87
2026-12-18 19:11 UTC  SELL zone 3655.20-3657.51 touched by M1 candle 19:11. Waiting for an engulfing candle; target 3653.41
2026-12-18 19:17 UTC  SELL engulfing M1 candle 19:17 at zone 3655.20-3657.51
2026-12-18 19:18 UTC    no trade: entry 3653.72, stop 3658.01, target 3653.41 gives only 0.07R (need 2R). Still watching the zone
2026-12-18 20:22 UTC  SELL engulfing M1 candle 20:22 at zone 3655.20-3657.51
2026-12-18 20:23 UTC    no trade: entry 3654.48, stop 3658.01, target 3653.41 gives only 0.30R (need 2R). Still watching the zone
2026-12-18 20:55 UTC  SELL SETUP: M5 candle 20:50 closed below the swing low 3651.22. Zone 3653.32-3655.12, new bottom so far 3650.51
2026-12-18 20:58 UTC  BUY zone 3645.18-3647.38 touched by M1 candle 20:58. Waiting for an engulfing candle; target 3663.32
2026-12-18 21:00 UTC  BUY engulfing M1 candle 21:00 at zone 3645.18-3647.38
2026-12-18 21:00 UTC    no trade: H1 trend is DOWN
2026-12-18 21:06 UTC  SELL zone 3653.32-3655.12 touched by M1 candle 21:06. Waiting for an engulfing candle; target 3646.88
2026-12-18 21:14 UTC  SELL engulfing M1 candle 21:14 at zone 3653.32-3655.12
2026-12-18 21:15 UTC    TRADE SELL 0.36 lots at 3653.02, stop 3655.62, target 3646.88 (2.35R), risk 1% of balance
2026-12-18 21:37 UTC    CLOSED SELL at 3655.62: stop, -1.03R (-96.44)
2026-12-18 21:39 UTC  SELL engulfing M1 candle 21:39 at zone 3655.20-3657.51
2026-12-18 21:40 UTC    no trade: entry 3655.09, stop 3658.01, target 3653.41 gives only 0.57R (need 2R). Still watching the zone
2026-12-18 21:40 UTC  BUY SETUP: M5 candle 21:35 closed above the swing high 3654.09. Zone 3649.78-3651.26, new top so far 3656.45
2026-12-18 21:52 UTC  SELL engulfing M1 candle 21:52 at zone 3655.20-3657.51
2026-12-18 21:53 UTC    TRADE SELL 1.71 lots at 3657.45, stop 3658.01, target 3653.41 (7.32R), risk 1% of balance
2026-12-18 21:53 UTC    CLOSED SELL at 3658.01: stop, -1.13R (-106.53)
2026-12-18 21:55 UTC  SELL zone 3709.51-3712.47 cancelled: 1 day without a trade
```