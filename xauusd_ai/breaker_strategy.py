"""Breaker-zone strategy (from the user's video): M5 break of structure, M1 engulfing entry.

Rules (buy side; sells are the mirror image)
--------------------------------------------
1. M5 swing highs/lows are confirmed with ``swing_strength`` candles on each side.
2. Break of structure: an M5 candle CLOSES above the most recent unbroken swing high.
3. Breaker zone: top = that broken swing high, bottom = the lowest low between the
   swing high and the breaking candle (the low that started the move).
4. Price keeps going up; the highest high after the break is the "new top" (the target).
5. When price pulls back and touches the top of the zone, the setup is armed.
6. Entry: the first M1 bullish engulfing candle that touches the zone
   (bullish body engulfs the previous bearish body). Market order at the next M1 open.
7. Stop: 5 pips ($0.50) below the bottom of the zone.
8. Take profit: the new top. If that gives less than ``min_rr`` (2R), skip the signal
   and keep waiting for a better engulfing candle lower in the zone.
9. Cancelled if an M5 candle closes below the zone, or after ``setup_max_age_m5`` M5 bars
   (1 day). One trade per zone. No breakeven.

Fills: BID candles; buys pay the spread (ask = bid + spread), shorts exit at ask.
If one M1 candle touches both stop and target, the stop wins.
"""

from __future__ import annotations

from dataclasses import dataclass, field

import numpy as np
import pandas as pd

from .backtest import BacktestConfig, compute_metrics
from .data import resample
from .sd_strategy import _daily_equity, h1_trend


@dataclass
class BreakerConfig:
    swing_strength: int = 3
    setup_max_age_m5: int = 288        # 1 day of M5 bars
    entry_window_min: int = 0          # minutes after the first touch to wait for the engulfing (0 = until expiry)
    pip: float = 0.10
    sl_buffer_pips: float = 5.0
    min_rr: float = 2.0
    zone_mode: str = "candle"          # candles = the whole run of red/green candles; candle = last opposite candle before the break (wick to wick); range = broken level to the low of the move
    h1_filter: bool = False             # only buy in an H1 uptrend (HH+HL), sell in a downtrend (LH+LL)
    h1_swing_strength: int = 3
    h1_break_cancels: bool = True       # H1 close beyond the last HL/LH cancels the trend
    risk_pct: float = 1.0
    spread: float = 0.30
    commission_per_lot: float = 7.0
    contract_size: float = 100.0
    initial_capital: float = 10_000.0
    min_lots: float = 0.01
    max_lots: float = 50.0


@dataclass
class _Setup:
    dir: int
    top: float
    bottom: float
    created: int          # M5 bar index of the break
    target: float         # running extreme since the break ("new top")
    armed: bool = False
    armed_at: int = -1    # M1 index of the first touch
    base: int = -1        # M5 index of the zone candle (candle mode)
    level: float = np.nan # the swing high/low that was broken


@dataclass
class BreakerResult:
    trades: pd.DataFrame
    equity: pd.Series
    metrics: dict
    stats: dict
    cfg: BreakerConfig = field(repr=False)


def is_engulfing(o1, c1, o0, c0, d: int) -> bool:
    """Candle 0 engulfs candle 1 (previous) in direction ``d`` (body to body)."""
    if d == 1:
        return c1 < o1 and c0 > o0 and c0 >= o1 and o0 <= c1
    return c1 > o1 and c0 < o0 and c0 <= o1 and o0 >= c1


def _last_opposite_candle(O, C, X, swing_idx, k, d, extra=10):
    """Last red candle (d=1) / green candle (d=-1) before the breaking candle ``k``.

    Searched back from k-1 to the extreme of the move (lowest low for buys), then up to
    ``extra`` candles further back if the move itself had no opposite candle.
    """
    seg = X[swing_idx:k + 1]
    ext = swing_idx + (int(np.argmin(seg)) if d == 1 else int(np.argmax(seg)))
    for j in range(k - 1, max(ext - extra, 0) - 1, -1):
        if (d == 1 and C[j] < O[j]) or (d == -1 and C[j] > O[j]):
            return j
    return None


def _run_start(O, C, j, d):
    """First candle of the unbroken run of red (d=1) / green (d=-1) candles ending at ``j``."""
    while j > 0 and ((d == 1 and C[j - 1] < O[j - 1]) or (d == -1 and C[j - 1] > O[j - 1])):
        j -= 1
    return j


def run_breaker_backtest(m1: pd.DataFrame, cfg: BreakerConfig | None = None,
                         events: list | None = None) -> BreakerResult:
    """Run the strategy. Pass a list as ``events`` to collect (time, message) lines like the EA's journal."""
    cfg = cfg or BreakerConfig()

    def ev(ts, msg):
        if events is not None:
            events.append((pd.Timestamp(ts), msg))

    side = {1: "BUY", -1: "SELL"}
    m5 = resample(m1, "5min")
    O5, H5, L5, C5 = (m5[k].to_numpy() for k in ("open", "high", "low", "close"))
    m5_ready = (m5.index + pd.Timedelta(minutes=5)).to_numpy()   # an M5 bar is known once it closes

    o, h, l, c = (m1[k].to_numpy() for k in ("open", "high", "low", "close"))
    t = m1.index
    tv = t.to_numpy()
    n = len(m1)
    sp, buf, s = cfg.spread, cfg.sl_buffer_pips * cfg.pip, cfg.swing_strength

    balance = cfg.initial_capital
    trades: list[dict] = []
    setups: list[_Setup] = []
    pos = None                       # one open position at a time
    pending = None                   # (setup, signal bar) -> filled at next M1 open
    sh = sl_ = None                  # last unbroken swing high / low: (price, m5 index)
    st = dict(breaks=0, armed=0, engulf_signals=0, skipped_low_rr=0, cancelled=0, expired=0)
    k5 = 0                           # next M5 bar to process
    if cfg.h1_filter:
        tr = h1_trend(resample(m1, "1h"), cfg.h1_swing_strength, cfg.h1_break_cancels)
        tr.index = tr.index + pd.Timedelta(hours=1)          # known once the H1 candle closes
        trend = tr.reindex(m1.index, method="ffill").fillna(0).astype(int).to_numpy()
    else:
        trend = None
    st["h1_blocked"] = 0

    def close_pos(px: float, i: int, reason: str):
        nonlocal balance, pos
        p = pos
        pnl = (px - p["entry"]) * p["dir"] * p["lots"] * cfg.contract_size - cfg.commission_per_lot * p["lots"]
        balance += pnl
        ev(t[i], f"  CLOSED {side[p['dir']]} at {px:.2f}: {reason}, {pnl / (p['risk'] * p['lots'] * cfg.contract_size):+.2f}R ({pnl:+,.2f})")
        trades.append(dict(direction=p["dir"], zone_time=p["zone_time"], zone_candle=p["zone_candle"], broken_level=round(p["broken_level"], 3), signal_time=p["signal_time"], entry_time=p["time"],
                           entry_price=round(p["entry"], 3), stop=round(p["sl"], 3), target=round(p["tp"], 3),
                           planned_rr=round(p["rr"], 2), zone_top=round(p["top"], 3),
                           zone_bottom=round(p["bottom"], 3), lots=p["lots"], exit_time=t[i],
                           exit_price=round(px, 3), exit_reason=reason, pnl=round(pnl, 2),
                           r_multiple=round(pnl / (p["risk"] * p["lots"] * cfg.contract_size), 3),
                           minutes_held=int((t[i] - p["time"]) / pd.Timedelta(minutes=1)),
                           balance=round(balance, 2)))
        pos = None

    for i in range(n):
        # ---- A) fill a pending engulfing signal at this bar's open
        if pending is not None:
            z, sig_i = pending
            pending = None
            if pos is None and z in setups:
                d = z.dir
                entry = o[i] + sp if d == 1 else o[i]
                stop = z.bottom - buf if d == 1 else z.top + buf
                tp = z.target
                risk = (entry - stop) * d
                reward = (tp - entry) * d
                rr = reward / risk if risk > 0 else -1
                if risk <= 0 or rr < cfg.min_rr:
                    st["skipped_low_rr"] += 1           # keep the setup armed, wait for a better candle
                    ev(t[i], f"  no trade: entry {entry:.2f}, stop {stop:.2f}, target {tp:.2f} gives only {rr:.2f}R "
                             f"(need {cfg.min_rr:g}R). Still watching the zone")
                else:
                    lots = np.floor(balance * cfg.risk_pct / 100 / (risk * cfg.contract_size) * 100) / 100
                    lots = min(lots, cfg.max_lots)
                    if lots >= cfg.min_lots:
                        pos = dict(dir=d, entry=entry, sl=stop, tp=tp, risk=risk, rr=rr, lots=lots, time=t[i],
                                   signal_time=t[sig_i], top=z.top, bottom=z.bottom,
                                   zone_time=m5.index[z.created],
                                   zone_candle=m5.index[z.base] if z.base >= 0 else pd.NaT,
                                   broken_level=z.level)
                        setups.remove(z)                 # one trade per zone
                        ev(t[i], f"  TRADE {side[d]} {lots:.2f} lots at {entry:.2f}, stop {stop:.2f}, target {tp:.2f} "
                                 f"({rr:.2f}R), risk {cfg.risk_pct:g}% of balance")

        # ---- B) manage the open position on this bar (stop first)
        if pos is not None:
            d = pos["dir"]
            if d == 1:
                if l[i] <= pos["sl"]:
                    close_pos(min(o[i], pos["sl"]), i, "stop")
                elif h[i] >= pos["tp"]:
                    close_pos(max(o[i], pos["tp"]), i, "target")
            else:
                if h[i] + sp >= pos["sl"]:
                    close_pos(max(o[i] + sp, pos["sl"]), i, "stop")
                elif l[i] + sp <= pos["tp"]:
                    close_pos(min(o[i] + sp, pos["tp"]), i, "target")

        # ---- C) process every M5 bar that has closed by the start of this M1 bar
        while k5 < len(m5) and m5_ready[k5] <= tv[i]:
            k = k5
            k5 += 1
            j = k - s                                    # swing candidate confirmed by this close
            if j - s >= 0:
                if all(H5[j - m] <= H5[j] for m in range(1, s + 1)) and all(H5[j + m] < H5[j] for m in range(1, s + 1)):
                    sh = (H5[j], j)
                if all(L5[j - m] >= L5[j] for m in range(1, s + 1)) and all(L5[j + m] > L5[j] for m in range(1, s + 1)):
                    sl_ = (L5[j], j)
            # break of structure
            if sh is not None and C5[k] > sh[0]:
                st["breaks"] += 1
                if cfg.zone_mode == "range":
                    setups.append(_Setup(1, sh[0], L5[sh[1]:k + 1].min(), k, H5[k], level=sh[0]))
                else:
                    j = _last_opposite_candle(O5, C5, L5, sh[1], k, 1)
                    if j is not None:
                        j0 = _run_start(O5, C5, j, 1) if cfg.zone_mode == "candles" else j
                        setups.append(_Setup(1, H5[j0:j + 1].max(), L5[j0:j + 1].min(), k, H5[k], base=j0, level=sh[0]))
                if setups and setups[-1].created == k and setups[-1].dir == 1:
                    z = setups[-1]
                    ev(m5_ready[k], f"BUY SETUP: M5 candle {m5.index[k]:%H:%M} closed above the swing high {sh[0]:.2f}. "
                                    f"Zone {z.bottom:.2f}-{z.top:.2f}, new top so far {z.target:.2f}")
                sh = None
            if sl_ is not None and C5[k] < sl_[0]:
                st["breaks"] += 1
                if cfg.zone_mode == "range":
                    setups.append(_Setup(-1, H5[sl_[1]:k + 1].max(), sl_[0], k, L5[k], level=sl_[0]))
                else:
                    j = _last_opposite_candle(O5, C5, H5, sl_[1], k, -1)
                    if j is not None:
                        j0 = _run_start(O5, C5, j, -1) if cfg.zone_mode == "candles" else j
                        setups.append(_Setup(-1, H5[j0:j + 1].max(), L5[j0:j + 1].min(), k, L5[k], base=j0, level=sl_[0]))
                if setups and setups[-1].created == k and setups[-1].dir == -1:
                    z = setups[-1]
                    ev(m5_ready[k], f"SELL SETUP: M5 candle {m5.index[k]:%H:%M} closed below the swing low {sl_[0]:.2f}. "
                                    f"Zone {z.bottom:.2f}-{z.top:.2f}, new bottom so far {z.target:.2f}")
                sl_ = None
            # cancel / expire on M5 closes
            keep = []
            for z in setups:
                if (z.dir == 1 and C5[k] < z.bottom) or (z.dir == -1 and C5[k] > z.top):
                    st["cancelled"] += 1
                    ev(m5_ready[k], f"{side[z.dir]} zone {z.bottom:.2f}-{z.top:.2f} cancelled: M5 candle closed through the zone")
                elif k - z.created > cfg.setup_max_age_m5:
                    st["expired"] += 1
                    ev(m5_ready[k], f"{side[z.dir]} zone {z.bottom:.2f}-{z.top:.2f} cancelled: 1 day without a trade")
                else:
                    keep.append(z)
            setups = keep

        # ---- D) this M1 bar: update targets, arm on touch, look for engulfing
        if i == 0:
            continue
        for z in list(setups):
            if z.armed and cfg.entry_window_min and i - z.armed_at > cfg.entry_window_min:
                setups.remove(z)
                st["expired"] += 1
                continue
            if z.dir == 1:
                if not z.armed:
                    if l[i] <= z.top:
                        z.armed, z.armed_at = True, i
                        st["armed"] += 1
                        ev(t[i], f"{side[z.dir]} zone {z.bottom:.2f}-{z.top:.2f} touched by M1 candle {t[i]:%H:%M}. "
                                 f"Waiting for an engulfing candle; target {z.target:.2f}")
                    else:
                        z.target = max(z.target, h[i])   # new top keeps extending until the pullback
                        continue
                if (pending is None and pos is None and is_engulfing(o[i - 1], c[i - 1], o[i], c[i], 1)
                        and min(l[i], l[i - 1]) <= z.top and c[i] > z.bottom):
                    st["engulf_signals"] += 1
                    ev(t[i], f"BUY engulfing M1 candle {t[i]:%H:%M} at zone {z.bottom:.2f}-{z.top:.2f}")
                    if trend is not None and trend[i] != 1:
                        st["h1_blocked"] += 1
                        ev(t[i], "  no trade: H1 trend is " + {1: "UP", -1: "DOWN", 0: "unclear"}[int(trend[i])])
                    else:
                        pending = (z, i)
            else:
                if not z.armed:
                    if h[i] >= z.bottom:
                        z.armed, z.armed_at = True, i
                        st["armed"] += 1
                        ev(t[i], f"{side[z.dir]} zone {z.bottom:.2f}-{z.top:.2f} touched by M1 candle {t[i]:%H:%M}. "
                                 f"Waiting for an engulfing candle; target {z.target:.2f}")
                    else:
                        z.target = min(z.target, l[i])
                        continue
                if (pending is None and pos is None and is_engulfing(o[i - 1], c[i - 1], o[i], c[i], -1)
                        and max(h[i], h[i - 1]) >= z.bottom and c[i] < z.top):
                    st["engulf_signals"] += 1
                    ev(t[i], f"SELL engulfing M1 candle {t[i]:%H:%M} at zone {z.bottom:.2f}-{z.top:.2f}")
                    if trend is not None and trend[i] != -1:
                        st["h1_blocked"] += 1
                        ev(t[i], "  no trade: H1 trend is " + {1: "UP", -1: "DOWN", 0: "unclear"}[int(trend[i])])
                    else:
                        pending = (z, i)

    if pos is not None:
        close_pos(c[-1] if pos["dir"] == 1 else c[-1] + sp, n - 1, "end")

    tdf = pd.DataFrame(trades)
    eq = _daily_equity(tdf, m1.index, cfg.initial_capital)
    metrics = compute_metrics(eq, tdf, BacktestConfig(initial_capital=cfg.initial_capital))
    if len(tdf):
        metrics["target_exits"] = int((tdf.exit_reason == "target").sum())
        metrics["stop_exits"] = int((tdf.exit_reason == "stop").sum())
        metrics["avg_planned_rr"] = round(float(tdf.planned_rr.mean()), 2)
    metrics.update(st)
    return BreakerResult(tdf, eq, metrics, st, cfg)


# ---------------------------------------------------------------- command line
def main(argv=None):
    """python -m xauusd_ai.breaker_strategy --start 2025-11-01 [--end 2026-11-17] [--csv m1.csv]"""
    import argparse
    import json
    from pathlib import Path

    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    from .data import load_csv

    p = argparse.ArgumentParser(prog="xauusd_ai.breaker_strategy")
    p.add_argument("--csv", help="M1 XAUUSD file (default: Dukascopy)")
    p.add_argument("--start", default="2025-11-01")
    p.add_argument("--end", default=None)
    p.add_argument("--spread", type=float, default=0.30)
    p.add_argument("--commission", type=float, default=7.0)
    p.add_argument("--min-rr", type=float, default=2.0)
    p.add_argument("--zone", choices=["candle", "candles", "range"], default="candle",
                   help="candles = all red (buys) / green (sells) candles in a row before the break; candle = last red (buys) / green (sells) candle before the break; range = broken level to the low")
    p.add_argument("--h1-filter", action="store_true", help="trade only with the H1 market-structure trend")
    p.add_argument("--entry-window", type=int, default=0, help="minutes after first touch (0 = until expiry)")
    p.add_argument("--out", default="reports/breaker_strategy")
    a = p.parse_args(argv)

    if a.csv:
        m1, desc = load_csv(a.csv), a.csv
    else:
        from .dukascopy import download_minutes
        m1, desc = download_minutes(a.start, a.end), "Dukascopy spot XAUUSD (BID) 1-minute candles"
    m1 = m1[m1.index >= a.start]
    if a.end:
        m1 = m1[m1.index < pd.Timestamp(a.end) + pd.Timedelta(days=1)]

    results, rows = {}, {}
    for label, comm in ((f"with ${a.commission:g}/lot commission", a.commission), ("spread only", 0.0)):
        r = run_breaker_backtest(m1, BreakerConfig(spread=a.spread, commission_per_lot=comm, min_rr=a.min_rr,
                                                 entry_window_min=a.entry_window, h1_filter=a.h1_filter,
                                                 zone_mode=a.zone))
        results[label], rows[label] = r, r.metrics

    out = Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    main_r = next(iter(results.values()))
    main_r.trades.to_csv(out / "trades.csv", index=False)
    table = pd.DataFrame(rows).T
    table.to_csv(out / "metrics.csv")
    (out / "metrics.json").write_text(json.dumps(rows, indent=2, default=str))

    fig, ax = plt.subplots(2, 1, figsize=(12, 7), sharex=True, gridspec_kw={"height_ratios": [2, 1]})
    for label, r in results.items():
        ax[0].plot(r.equity.index, r.equity.values, lw=1.4, label=label)
    ax[0].axhline(main_r.cfg.initial_capital, color="grey", lw=0.8, ls="--")
    ax[0].set_title(("H1 trend + " if a.h1_filter else "") + f"Breaker zone: M5 break of structure, M1 engulfing entry, target = new top (min {a.min_rr:g}R), 1% risk")
    ax[0].set_ylabel("Balance ($)")
    ax[0].legend(frameon=False)
    ax[1].plot(m1.index[::5], m1.close.to_numpy()[::5], color="goldenrod", lw=0.8)
    ax[1].set_ylabel("XAUUSD")
    for x in ax:
        x.grid(alpha=0.25)
        x.spines[["top", "right"]].set_visible(False)
    fig.tight_layout()
    fig.savefig(out / "equity.png", dpi=120)
    plt.close(fig)

    keys = ["total_return_%", "max_drawdown_%", "sharpe", "trades", "win_rate_%", "profit_factor", "avg_R",
            "avg_planned_rr", "target_exits", "stop_exits", "breaks", "armed", "engulf_signals",
            "skipped_low_rr", "h1_blocked", "cancelled", "expired"]
    shown = table[[k for k in keys if k in table.columns]].T
    md = [
        "# Breaker-zone strategy (" + ("H1 trend filter, " if a.h1_filter else "") + "M5 structure, M1 engulfing): backtest",
        "",
        f"Data: {desc}, {m1.index[0]:%Y-%m-%d} to {m1.index[-1]:%Y-%m-%d}. Spread ${a.spread}/oz. "
        f"Start balance ${main_r.cfg.initial_capital:,.0f}, 1% risk per trade.",
        "",
        "Rules: M5 close beyond the last swing high/low = break of structure; zone = " + {"candle": "the last red (buys) / green (sells) M5 candle before the break, wick to wick", "candles": "all the red (buys) / green (sells) M5 candles in a row before the break, highest high to lowest low", "range": "broken level to the low (high) that started the move"}[a.zone] + ";"
        " target = the new top (bottom) made after the break; "
        "entry on the first M1 engulfing candle at the zone; stop 5 pips beyond the zone; "
        f"trade only if reward >= {a.min_rr:g}R; setup cancelled on an M5 close through the zone or after 1 day."
        + (" H1 trend filter: buys only while H1 makes HH+HL, sells only while H1 makes LH+LL "
           "(cancelled by an H1 close beyond the last HL/LH)." if a.h1_filter else ""),
        "",
        shown.to_markdown(),
        "",
        "![equity](equity.png)",
        "",
        "Every trade is in `trades.csv`.",
    ]
    (out / "REPORT.md").write_text("\n".join(md))
    print(shown.to_string())
    print(f"\nReport: {out / 'REPORT.md'}")


if __name__ == "__main__":
    main()
