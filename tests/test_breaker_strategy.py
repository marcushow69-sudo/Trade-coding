import numpy as np
import pandas as pd

from xauusd_ai.breaker_strategy import BreakerConfig, is_engulfing, run_breaker_backtest
from xauusd_ai.data import synthetic_xauusd

# M5 candles (open, high, low, close): a swing high at 2010 (bar 3), a dip to 2000,
# a close above 2010 (bar 8 = break of structure), a rally to a new top, then a pullback.
M5 = [
    (2004, 2005, 2003, 2004), (2005, 2006, 2004, 2005), (2006, 2007, 2005, 2006),
    (2008, 2010, 2008, 2009),                                   # swing high 2010
    (2007, 2008, 2006, 2007), (2006, 2007, 2005, 2006), (2005, 2006, 2004, 2005),
    (2004, 2005, 2000, 2002),                                   # low of the move 2000
    (2002, 2013, 2001, 2012),                                   # closes above 2010 -> zone 2000-2010
    (2012, None, 2011, None),                                   # rally to the new top (filled per test)
    (None, None, 2012, 2013),                                   # pullback, not yet in the zone
]


def _frame(new_top: float, entry_bars, after_bars):
    rows = []
    m5 = [list(b) for b in M5]
    m5[9][1], m5[9][3] = new_top, new_top - 1
    m5[10][0], m5[10][1] = new_top - 1, new_top - 1
    for o, h, l, c in m5:
        rows += [(o, h, l, c)] * 5                              # five identical M1 candles per M5
    rows += entry_bars + after_bars
    idx = pd.date_range("2025-01-06", periods=len(rows), freq="1min")
    df = pd.DataFrame(rows, index=idx, columns=["open", "high", "low", "close"], dtype=float)
    df["volume"] = 1.0
    return df


TOUCH_AND_ENGULF = [
    (2011.0, 2011.0, 2009.5, 2009.6),                           # bearish M1 into the zone top
    (2009.5, 2011.6, 2009.4, 2011.5),                           # bullish engulfing
]


def test_engulfing_definition():
    assert is_engulfing(10, 9, 8.9, 10.2, 1)
    assert not is_engulfing(10, 9, 9.5, 10.2, 1)                # opens above the previous close
    assert is_engulfing(9, 10, 10.1, 8.8, -1)


def test_long_trade_from_breaker_zone():
    after = [(2011.5, 2020, 2011, 2019), (2019, 2046, 2018, 2045)]
    r = run_breaker_backtest(_frame(2045, TOUCH_AND_ENGULF, after), BreakerConfig(commission_per_lot=0, zone_mode="range"))
    assert len(r.trades) == 1
    t = r.trades.iloc[0]
    assert t.direction == 1
    assert t.zone_top == 2010 and t.zone_bottom == 2000
    assert np.isclose(t.entry_price, 2011.8)                    # next M1 open + 0.30 spread
    assert np.isclose(t.stop, 1999.5)                           # 5 pips below the zone
    assert np.isclose(t.target, 2045)                           # the new top
    assert t.exit_reason == "target"
    assert t.planned_rr >= 2


def test_skips_when_new_top_gives_less_than_2r():
    after = [(2011.5, 2020, 2011, 2019), (2019, 2031, 2018, 2030)]
    r = run_breaker_backtest(_frame(2030, TOUCH_AND_ENGULF, after), BreakerConfig(zone_mode="range"))
    assert r.trades.empty
    assert r.stats["skipped_low_rr"] == 1


def test_runs_on_synthetic_data():
    m1 = synthetic_xauusd(n_bars=20_000, freq="1min", seed=3)
    r = run_breaker_backtest(m1, BreakerConfig())
    assert r.stats["breaks"] > 0
    if len(r.trades):
        assert (r.trades.planned_rr >= 2).all()


def test_h1_filter_only_trades_with_the_trend():
    m1 = synthetic_xauusd(n_bars=30_000, freq="1min", seed=5)
    plain = run_breaker_backtest(m1, BreakerConfig())
    filt = run_breaker_backtest(m1, BreakerConfig(h1_filter=True))
    assert len(filt.trades) <= len(plain.trades)
    assert filt.stats["h1_blocked"] > 0


def test_candle_zone_uses_last_red_candle_before_the_break():
    # bar 7 (2004/2005/2000/2002) is the last red M5 candle before the break -> zone 2000-2005
    touch = [(2006.0, 2006.2, 2004.5, 2004.6), (2004.5, 2006.6, 2004.4, 2006.5)]
    after = [(2006.5, 2020, 2006, 2019), (2019, 2046, 2018, 2045)]
    r = run_breaker_backtest(_frame(2045, touch, after), BreakerConfig(commission_per_lot=0))
    assert len(r.trades) == 1
    t = r.trades.iloc[0]
    assert t.zone_top == 2005 and t.zone_bottom == 2000
    assert np.isclose(t.stop, 1999.5)
    assert np.isclose(t.entry_price, 2006.8)
    assert t.exit_reason == "target"
