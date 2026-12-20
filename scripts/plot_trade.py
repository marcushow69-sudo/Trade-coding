# Draw one trade: PYTHONPATH=. python scripts/plot_trade.py <row> <out.png> [trades.csv]
import sys

import pandas as pd

from xauusd_ai.dukascopy import download_minutes
from xauusd_ai.trade_chart import plot_trade

t = pd.read_csv(sys.argv[3] if len(sys.argv) > 3 else "reports/breaker_h1/trades.csv",
                parse_dates=["zone_time", "signal_time", "entry_time", "exit_time"])
c = t.loc[int(sys.argv[1])].copy()
m1 = download_minutes(str((c.zone_time - pd.Timedelta(days=9)).date()), str(c.exit_time.date()), verbose=False)
plot_trade(c, m1, sys.argv[2])
