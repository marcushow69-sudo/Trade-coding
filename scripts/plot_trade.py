# Draw one trade: PYTHONPATH=. python scripts/plot_trade.py <row> <out.png> [trades.csv]
import sys, pandas as pd, matplotlib
matplotlib.use("Agg"); import matplotlib.pyplot as plt
plt.rcParams["text.parse_math"] = False
from xauusd_ai.dukascopy import download_minutes
from xauusd_ai.data import resample
t=pd.read_csv(sys.argv[3] if len(sys.argv) > 3 else "reports/breaker_h1/trades.csv",parse_dates=["zone_time","signal_time","entry_time","exit_time"])
candle_mode="zone_candle" in t.columns and pd.notna(t.zone_candle.iloc[0])
c=t.loc[int(sys.argv[1])]
m1=download_minutes(str((c.zone_time-pd.Timedelta(days=9)).date()),str(c.exit_time.date()),verbose=False)
m5=resample(m1,"5min"); h1=resample(m1,"1h")
G,R="#2e7d32","#c62828"
def candles(ax,df,w=0.6):
    for k,(o,h,l,cl) in enumerate(df[["open","high","low","close"]].to_numpy()):
        col=G if cl>=o else R
        ax.vlines(k,l,h,color=col,lw=0.8); ax.add_patch(plt.Rectangle((k-w/2,min(o,cl)),w,max(abs(cl-o),0.03),color=col))
def ticks(ax,df,step,fmt):
    ax.set_xticks(range(0,len(df),step)); ax.set_xticklabels([d.strftime(fmt) for d in df.index[::step]],fontsize=8)
fig,axs=plt.subplots(3,1,figsize=(13,16))
known=h1[h1.index+pd.Timedelta(hours=1)<=c.signal_time]
H=known.tail(60); hi,lo=known.high.to_numpy(),known.low.to_numpy(); s=3; n=len(known)
sh=[j for j in range(s,n-s) if all(hi[j-m]<=hi[j] for m in range(1,s+1)) and all(hi[j+m]<hi[j] for m in range(1,s+1))]
sl=[j for j in range(s,n-s) if all(lo[j-m]>=lo[j] for m in range(1,s+1)) and all(lo[j+m]>lo[j] for m in range(1,s+1))]
ax=axs[0]; candles(ax,H); off=n-len(H)
for lab,j in zip(["older high","HH"],sh[-2:]): ax.annotate(lab,(j-off,hi[j]),xytext=(0,8),textcoords="offset points",ha="center",fontsize=10,color="#1565c0",weight="bold"); ax.plot(j-off,hi[j],"v",color="#1565c0")
for lab,j in zip(["older low","HL"],sl[-2:]): ax.annotate(lab,(j-off,lo[j]),xytext=(0,-16),textcoords="offset points",ha="center",fontsize=10,color="#6a1b9a",weight="bold"); ax.plot(j-off,lo[j],"^",color="#6a1b9a")
ax.set_title(f"1) H1 trend when the signal came: swing highs {hi[sh[-2]]:.1f} → {hi[sh[-1]]:.1f} (higher high), "
             f"swing lows {lo[sl[-2]]:.1f} → {lo[sl[-1]]:.1f} (higher low) = UPTREND, so buys are allowed",fontsize=10)
ticks(ax,H,8,"%b %d %H:%M"); ax.grid(alpha=.2)
W=m5.loc[c.zone_time-pd.Timedelta(hours=2):c.exit_time+pd.Timedelta(minutes=30)]
ax=axs[1]; candles(ax,W)
xi=lambda ts: W.index.get_indexer([ts.floor("5min")])[0]
level=c.broken_level if "broken_level" in t.columns else c.zone_top
swing_t=W[(W.high-level).abs()<1e-6].index; swing_t=swing_t[swing_t<c.zone_time][-1]
z,sw=xi(c.zone_time),xi(swing_t)
top_t=W.loc[c.zone_time:c.signal_time].high.idxmax(); tp_=xi(top_t); e,x2=xi(c.entry_time),xi(c.exit_time)
ax.hlines(level,sw,z,color="#1565c0",lw=1)
ax.annotate(f"A  swing high {level:.2f}\n(3 lower candles each side)",(sw,level),xytext=(-150,25),textcoords="offset points",arrowprops=dict(arrowstyle="->"),fontsize=9)
ax.annotate("C  M5 candle CLOSES above A\n= break of structure",(z,W.close.iloc[z]),xytext=(-170,45),textcoords="offset points",arrowprops=dict(arrowstyle="->"),fontsize=9)
if candle_mode:
    b=xi(pd.Timestamp(c.zone_candle))
    ax.add_patch(plt.Rectangle((b-0.5,c.zone_bottom),len(W)-b,c.zone_top-c.zone_bottom,color="#90a4ae",alpha=0.35))
    ax.add_patch(plt.Rectangle((b-0.45,c.zone_bottom-0.2),0.9,c.zone_top-c.zone_bottom+0.4,fill=False,ec="#ef6c00",lw=2))
    ax.annotate("B  last RED candle before C\n= demand zone (wick to wick)",(b,c.zone_bottom),xytext=(-30,-50),textcoords="offset points",arrowprops=dict(arrowstyle="->",color="#ef6c00"),fontsize=9,color="#ef6c00")
    ax.text(b+1,c.zone_bottom-0.9,f"zone {c.zone_bottom:.2f} – {c.zone_top:.2f}",fontsize=9)
else:
    low_t=W.loc[swing_t:c.zone_time].low.idxmin(); lw=xi(low_t)
    ax.add_patch(plt.Rectangle((sw-0.5,c.zone_bottom),len(W)-sw,c.zone_top-c.zone_bottom,color="#90a4ae",alpha=0.3))
    ax.annotate("B  lowest low between A and C\n= zone bottom",(lw,c.zone_bottom),xytext=(-10,-45),textcoords="offset points",arrowprops=dict(arrowstyle="->"),fontsize=9)
    ax.text(sw+0.5,(c.zone_top+c.zone_bottom)/2,f"breaker zone {c.zone_bottom:.2f} – {c.zone_top:.2f}",fontsize=9,va="center")
ax.annotate("D  new top = take profit",(tp_,c.target),xytext=(20,10),textcoords="offset points",arrowprops=dict(arrowstyle="->"),fontsize=9)
ax.hlines(c.target,tp_,x2+3,color=G,ls="--"); ax.hlines(c.stop,e,x2+3,color=R,ls="--"); ax.hlines(c.entry_price,e,x2+3,color="k")
ax.annotate("E  pullback into zone →\nM1 engulfing → BUY",(e,c.entry_price),xytext=(25,-40),textcoords="offset points",arrowprops=dict(arrowstyle="->"),fontsize=9)
ax.annotate("F  target hit",(x2,c.target),xytext=(10,-25),textcoords="offset points",arrowprops=dict(arrowstyle="->"),fontsize=9)
ax.set_title("2) M5: break of structure, " + ("last red candle = demand zone" if candle_mode else "breaker zone") + ", new top",fontsize=10); ticks(ax,W,6,"%H:%M"); ax.grid(alpha=.2)
M=m1.loc[c.signal_time-pd.Timedelta(minutes=25):c.exit_time+pd.Timedelta(minutes=3)]
ax=axs[2]; candles(ax,M,0.7); mi=lambda ts: M.index.get_indexer([ts])[0]
si,ei=mi(c.signal_time),mi(c.entry_time)
ax.axhspan(c.zone_bottom,c.zone_top,color="#90a4ae",alpha=0.3)
ax.add_patch(plt.Rectangle((si-1.5,M.low.iloc[si-1:si+1].min()-0.3),2,M.high.iloc[si-1:si+1].max()-M.low.iloc[si-1:si+1].min()+0.6,fill=False,ec="#ef6c00",lw=2))
ax.annotate("bullish engulfing: green body covers\nthe previous red body, at the zone",(si,M.high.iloc[si]),xytext=(-200,80),textcoords="offset points",arrowprops=dict(arrowstyle="->",color="#ef6c00"),fontsize=9,color="#ef6c00")
ax.hlines(c.entry_price,ei,len(M),color="k"); ax.text(len(M)-0.5,c.entry_price,f" entry {c.entry_price:.2f}\n (next M1 open + spread)",fontsize=8,va="center")
ax.hlines(c.stop,ei,len(M),color=R,ls="--"); ax.text(len(M)-0.5,c.stop,f" stop {c.stop:.2f}\n (" + ("red candle low" if candle_mode else "zone bottom") + " − 5 pips)",fontsize=8,va="center",color=R)
ax.hlines(c.target,ei,len(M),color=G,ls="--"); ax.text(len(M)-0.5,c.target,f" target {c.target:.2f}\n (new top) = {c.planned_rr}R",fontsize=8,va="center",color=G)
ax.set_xlim(-1,len(M)+7)
ax.set_title(f"3) M1 entry: risk ${c.entry_price-c.stop:.2f}, reward ${c.target-c.entry_price:.2f} = {c.planned_rr}R (at least 2R, so the trade is taken). "
             f"Result: +{c.r_multiple:.2f}R (${c.pnl:,.0f}) in {c.minutes_held} min",fontsize=10)
ticks(ax,M,5,"%H:%M"); ax.grid(alpha=.2)
fig.suptitle(f"XAUUSD buy, {c.entry_time:%d %b %Y} (UTC): " + ("red-candle demand zone" if candle_mode else "breaker zone") + " + H1 trend filter",fontsize=13,weight="bold")
fig.tight_layout(); fig.savefig(sys.argv[2],dpi=110)
