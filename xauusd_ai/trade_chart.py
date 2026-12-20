"""Three-panel chart of one breaker-strategy trade: H1 trend, M5 setup, M1 entry. Buys and sells."""

from __future__ import annotations

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd

from .data import resample

plt.rcParams["text.parse_math"] = False
G, R, BLUE, PURPLE, ORANGE = "#2e7d32", "#c62828", "#1565c0", "#6a1b9a", "#ef6c00"


def _candles(ax, df, w=0.6):
    for k, (o, h, l, c) in enumerate(df[["open", "high", "low", "close"]].to_numpy()):
        col = G if c >= o else R
        ax.vlines(k, l, h, color=col, lw=0.8)
        ax.add_patch(plt.Rectangle((k - w / 2, min(o, c)), w, max(abs(c - o), 0.03), color=col))


def _ticks(ax, df, step, fmt):
    ax.set_xticks(range(0, len(df), step))
    ax.set_xticklabels([d.strftime(fmt) for d in df.index[::step]], fontsize=8)


def _swings(x, s, high):
    n = len(x)
    if high:
        return [j for j in range(s, n - s) if all(x[j - m] <= x[j] for m in range(1, s + 1))
                and all(x[j + m] < x[j] for m in range(1, s + 1))]
    return [j for j in range(s, n - s) if all(x[j - m] >= x[j] for m in range(1, s + 1))
            and all(x[j + m] > x[j] for m in range(1, s + 1))]


def plot_trade(c: pd.Series, m1: pd.DataFrame, out: str, h1_strength: int = 3) -> None:
    """``c`` is one row of a breaker trades.csv (with parsed times); ``m1`` covers a few days before it."""
    d = int(c.direction)
    buy = d == 1
    candle_mode = "zone_candle" in c.index and pd.notna(c.zone_candle)
    for k in ("zone_time", "signal_time", "entry_time", "exit_time"):
        c[k] = pd.Timestamp(c[k])
    m5, h1 = resample(m1, "5min"), resample(m1, "1h")
    side, zone_word = ("BUY", "demand") if buy else ("SELL", "supply")
    opp_word = "RED" if buy else "GREEN"
    top_word = "new top" if buy else "new bottom"
    fig, axs = plt.subplots(3, 1, figsize=(13, 16))

    # ---- 1) H1 trend
    known = h1[h1.index + pd.Timedelta(hours=1) <= c.signal_time]
    H = known.tail(60)
    hi, lo, off = known.high.to_numpy(), known.low.to_numpy(), len(known) - len(H)
    sh, sl = _swings(hi, h1_strength, True), _swings(lo, h1_strength, False)
    ax = axs[0]
    _candles(ax, H)
    hl = ("older high", "HH" if buy else "LH")
    ll = ("older low", "HL" if buy else "LL")
    for lab, j in zip(hl, sh[-2:]):
        if j >= off:
            ax.plot(j - off, hi[j], "v", color=BLUE)
            ax.annotate(lab, (j - off, hi[j]), xytext=(0, 8), textcoords="offset points", ha="center",
                        fontsize=10, color=BLUE, weight="bold")
    for lab, j in zip(ll, sl[-2:]):
        if j >= off:
            ax.plot(j - off, lo[j], "^", color=PURPLE)
            ax.annotate(lab, (j - off, lo[j]), xytext=(0, -16), textcoords="offset points", ha="center",
                        fontsize=10, color=PURPLE, weight="bold")
    if len(sh) >= 2 and len(sl) >= 2:
        trend = ("UPTREND, so buys are allowed" if buy else "DOWNTREND, so sells are allowed")
        ax.set_title(f"1) H1 trend when the signal came: swing highs {hi[sh[-2]]:.1f} → {hi[sh[-1]]:.1f}, "
                     f"swing lows {lo[sl[-2]]:.1f} → {lo[sl[-1]]:.1f} = {trend}", fontsize=10)
    _ticks(ax, H, 8, "%b %d %H:%M")
    ax.grid(alpha=.2)

    # ---- 2) M5 setup
    W = m5.loc[c.zone_time - pd.Timedelta(hours=2):c.exit_time + pd.Timedelta(minutes=30)]
    ax = axs[1]
    _candles(ax, W)
    xi = lambda ts: int(W.index.get_indexer([pd.Timestamp(ts).floor("5min")])[0])
    level = c.broken_level if "broken_level" in c.index and pd.notna(c.broken_level) else (c.zone_top if buy else c.zone_bottom)
    col = W.high if buy else W.low
    cand = W[(col - level).abs() < 1e-6].index
    cand = cand[cand < c.zone_time]
    z, e, x2 = xi(c.zone_time), xi(c.entry_time), xi(c.exit_time)
    if len(cand):
        sw = xi(cand[-1])
        ax.hlines(level, sw, z, color=BLUE, lw=1)
        ax.annotate(f"A  swing {'high' if buy else 'low'} {level:.2f}\n(3 {'lower' if buy else 'higher'} candles each side)",
                    (sw, level), xytext=(-150, 25 if buy else -40), textcoords="offset points",
                    arrowprops=dict(arrowstyle="->"), fontsize=9)
    else:
        sw = max(z - 6, 0)
    ax.annotate(f"C  M5 candle CLOSES {'above' if buy else 'below'} A\n= break of structure", (z, W.close.iloc[z]),
                xytext=(-170, 45 if buy else -55), textcoords="offset points", arrowprops=dict(arrowstyle="->"), fontsize=9)
    if candle_mode:
        b = xi(c.zone_candle)
        ax.add_patch(plt.Rectangle((b - 0.5, c.zone_bottom), len(W) - b, c.zone_top - c.zone_bottom, color="#90a4ae", alpha=0.35))
        ax.add_patch(plt.Rectangle((b - 0.45, c.zone_bottom - 0.2), 0.9, c.zone_top - c.zone_bottom + 0.4, fill=False, ec=ORANGE, lw=2))
        ax.annotate(f"B  last {opp_word} candle before C\n= {zone_word} zone {c.zone_bottom:.2f} – {c.zone_top:.2f}",
                    (b, c.zone_bottom if buy else c.zone_top), xytext=(-30, -50 if buy else 40), textcoords="offset points",
                    arrowprops=dict(arrowstyle="->", color=ORANGE), fontsize=9, color=ORANGE)
    else:
        ax.add_patch(plt.Rectangle((sw - 0.5, c.zone_bottom), len(W) - sw, c.zone_top - c.zone_bottom, color="#90a4ae", alpha=0.3))
        ax.text(sw + 0.5, (c.zone_top + c.zone_bottom) / 2, f"breaker zone {c.zone_bottom:.2f} – {c.zone_top:.2f}", fontsize=9, va="center")
    ext = W.loc[c.zone_time:c.signal_time]
    tp_ = xi(ext.high.idxmax() if buy else ext.low.idxmin())
    ax.annotate(f"D  {top_word} = take profit", (tp_, c.target), xytext=(20, 10 if buy else -20), textcoords="offset points",
                arrowprops=dict(arrowstyle="->"), fontsize=9)
    ax.hlines(c.target, tp_, x2 + 3, color=G, ls="--")
    ax.hlines(c.stop, e, x2 + 3, color=R, ls="--")
    ax.hlines(c.entry_price, e, x2 + 3, color="k")
    ax.annotate(f"E  pullback into zone →\nM1 engulfing → {side}", (e, c.entry_price), xytext=(25, -40 if buy else 40),
                textcoords="offset points", arrowprops=dict(arrowstyle="->"), fontsize=9)
    exit_lab = {"target": "F  target hit", "stop": "F  stopped out", "end": "F  still open at end of data"}.get(c.exit_reason, c.exit_reason)
    ax.annotate(exit_lab, (x2, c.exit_price), xytext=(10, -25), textcoords="offset points", arrowprops=dict(arrowstyle="->"), fontsize=9)
    ax.set_title(f"2) M5: break of structure, " + (f"last {opp_word.lower()} candle = {zone_word} zone" if candle_mode else "breaker zone")
                 + f", {top_word}", fontsize=10)
    _ticks(ax, W, 6, "%H:%M")
    ax.grid(alpha=.2)

    # ---- 3) M1 entry
    M = m1.loc[c.signal_time - pd.Timedelta(minutes=25):c.exit_time + pd.Timedelta(minutes=3)]
    if len(M) > 400:                                   # long trades: show the entry part only
        M = m1.loc[c.signal_time - pd.Timedelta(minutes=25):c.signal_time + pd.Timedelta(minutes=120)]
    ax = axs[2]
    _candles(ax, M, 0.7)
    mi = lambda ts: int(M.index.get_indexer([ts])[0])
    si, ei = mi(c.signal_time), mi(c.entry_time)
    ax.axhspan(c.zone_bottom, c.zone_top, color="#90a4ae", alpha=0.3)
    lo2, hi2 = M.low.iloc[si - 1:si + 1].min(), M.high.iloc[si - 1:si + 1].max()
    ax.add_patch(plt.Rectangle((si - 1.5, lo2 - 0.3), 2, hi2 - lo2 + 0.6, fill=False, ec=ORANGE, lw=2))
    ax.annotate(("bullish engulfing: green body covers\nthe previous red body" if buy else
                 "bearish engulfing: red body covers\nthe previous green body") + ", at the zone",
                (si, hi2 if buy else lo2), xytext=(-200, 80 if buy else -80), textcoords="offset points",
                arrowprops=dict(arrowstyle="->", color=ORANGE), fontsize=9, color=ORANGE)
    n = len(M)
    ax.hlines(c.entry_price, ei, n, color="k")
    ax.text(n - 0.5, c.entry_price, f" entry {c.entry_price:.2f}\n (next M1 open{' + spread' if buy else ''})", fontsize=8, va="center")
    ax.hlines(c.stop, ei, n, color=R, ls="--")
    ax.text(n - 0.5, c.stop, f" stop {c.stop:.2f}\n (5 pips {'below' if buy else 'above'} zone)", fontsize=8, va="center", color=R)
    ax.hlines(c.target, ei, n, color=G, ls="--")
    ax.text(n - 0.5, c.target, f" target {c.target:.2f}\n ({top_word}) = {c.planned_rr}R", fontsize=8, va="center", color=G)
    ax.set_xlim(-1, n + 7)
    risk, reward = abs(c.entry_price - c.stop), abs(c.target - c.entry_price)
    ax.set_title(f"3) M1 entry: risk ${risk:.2f}, reward ${reward:.2f} = {c.planned_rr}R (at least 2R, so the trade is taken). "
                 f"Result: {c.r_multiple:+.2f}R (${c.pnl:+,.0f}), {c.exit_reason} after {c.minutes_held} min", fontsize=10)
    _ticks(ax, M, max(5, len(M) // 12), "%H:%M")
    ax.grid(alpha=.2)

    fig.suptitle(f"XAUUSD {side.lower()}, {c.entry_time:%d %b %Y %H:%M} UTC: "
                 + (f"{opp_word.lower()}-candle {zone_word} zone" if candle_mode else "breaker zone") + " + H1 trend filter",
                 fontsize=13, weight="bold")
    fig.tight_layout()
    fig.savefig(out, dpi=110)
    plt.close(fig)
