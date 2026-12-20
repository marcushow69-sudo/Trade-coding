"""Paper-trade one day with the breaker strategy and explain every step.

    python -m xauusd_ai.paper_day 2026-12-21

Downloads that day's Dukascopy M1 prices (plus ``--warmup`` days before it so the H1 trend and
M5 swings exist), runs the same rules as mt5/BreakerEngulfing.mq5 (red/green-candle zone,
H1 trend filter, M1 engulfing entry, 5-pip stop, target = new top/bottom, min 2R, 1% risk)
and writes reports/paper/<date>/: REPORT.md, journal.txt, trades.csv and one chart per trade.
Times are UTC. Your broker's MT5 server time is usually UTC+2 (UTC+3 in summer).
"""

from __future__ import annotations

import argparse
from datetime import datetime, timedelta, timezone
from pathlib import Path

import pandas as pd

from .breaker_strategy import BreakerConfig, run_breaker_backtest
from .dukascopy import download_minutes
from .trade_chart import plot_trade


def main(argv=None):
    p = argparse.ArgumentParser(prog="xauusd_ai.paper_day")
    p.add_argument("date", nargs="?", help="day to trade, YYYY-MM-DD (default: yesterday UTC)")
    p.add_argument("--warmup", type=int, default=10, help="days of history before the day")
    p.add_argument("--zone", default="candle", choices=["candle", "candles", "range"])
    p.add_argument("--no-h1-filter", action="store_true")
    p.add_argument("--balance", type=float, default=10_000)
    p.add_argument("--out", default="reports/paper")
    a = p.parse_args(argv)

    day = pd.Timestamp(a.date) if a.date else pd.Timestamp(datetime.now(timezone.utc).date() - timedelta(days=1))
    start = day - pd.Timedelta(days=a.warmup)
    m1 = download_minutes(str(start.date()), str(day.date()), verbose=False)
    m1 = m1[m1.index < day + pd.Timedelta(days=1)]
    today = m1[m1.index >= day]
    out = Path(a.out) / f"{day:%Y-%m-%d}"
    out.mkdir(parents=True, exist_ok=True)
    if today.empty:
        msg = f"No XAUUSD prices for {day:%A %d %b %Y} (market closed or data not published yet)."
        (out / "REPORT.md").write_text(f"# Paper trading {day:%Y-%m-%d}\n\n{msg}\n")
        print(msg)
        return

    cfg = BreakerConfig(zone_mode=a.zone, h1_filter=not a.no_h1_filter, initial_capital=a.balance)
    events: list = []
    r = run_breaker_backtest(m1, cfg, events=events)
    t = r.trades
    if len(t):
        t["entry_time"] = pd.to_datetime(t["entry_time"])
        t = t[t.entry_time >= day].reset_index(drop=True)
    day_events = [(ts, m) for ts, m in events if ts >= day]

    journal = "\n".join(f"{ts:%Y-%m-%d %H:%M} UTC  {m}" for ts, m in day_events) or "(nothing happened)"
    (out / "journal.txt").write_text(journal + "\n")
    t.to_csv(out / "trades.csv", index=False)

    charts = []
    for i, row in t.iterrows():
        f = out / f"trade_{i + 1}_{'buy' if row.direction == 1 else 'sell'}_{row.entry_time:%H%M}.png"
        try:
            plot_trade(row.copy(), m1, str(f))
            charts.append(f.name)
        except Exception as e:                       # a chart must never stop the report
            charts.append(None)
            print(f"chart for trade {i + 1} failed: {e}")

    n_set = sum("SETUP:" in m for _, m in day_events)
    n_touch = sum("touched by" in m for _, m in day_events)
    n_eng = sum("engulfing M1" in m for _, m in day_events)
    n_h1 = sum("H1 trend is" in m for _, m in day_events)
    n_rr = sum("gives only" in m for _, m in day_events)
    pnl = float(t.pnl.sum()) if len(t) else 0.0
    md = [f"# Paper trading {day:%A %d %b %Y}",
          "",
          f"Rules: {a.zone} zone, H1 filter {'on' if cfg.h1_filter else 'off'}, M1 engulfing entry, stop 5 pips beyond the zone, "
          f"target = new top/bottom (min {cfg.min_rr:g}R), {cfg.risk_pct:g}% risk, start balance ${a.balance:,.0f}. "
          "Prices: Dukascopy spot XAUUSD (BID) + $0.30 spread. Times in UTC.",
          "",
          "| | |", "|---|---|",
          f"| Setups (M5 breaks of structure) | {n_set} |",
          f"| Zones touched | {n_touch} |",
          f"| Engulfing signals at a zone | {n_eng} |",
          f"| Skipped: H1 trend against | {n_h1} |",
          f"| Skipped: target under 2R | {n_rr} |",
          f"| **Trades** | **{len(t)}** |",
          f"| Result | {t.r_multiple.sum() if len(t) else 0:+.2f}R (${pnl:+,.2f}) |",
          ""]
    if len(t):
        cols = ["direction", "entry_time", "entry_price", "stop", "target", "planned_rr", "lots",
                "exit_time", "exit_price", "exit_reason", "r_multiple", "pnl"]
        show = t[cols].copy()
        show["direction"] = show.direction.map({1: "BUY", -1: "SELL"})
        md += ["## Trades", "", show.to_markdown(index=False), ""]
        md += ["`end` = still open when the data ran out.", ""]
        for i, ch in enumerate(charts):
            if ch:
                md += [f"### Trade {i + 1}", "", f"![trade {i + 1}]({ch})", ""]
    md += ["## Journal (same wording as the EA's Experts tab)", "", "```", journal, "```"]
    (out / "REPORT.md").write_text("\n".join(md))
    print("\n".join(md[:14]))
    print(f"\nReport: {out / 'REPORT.md'}")


if __name__ == "__main__":
    main()
