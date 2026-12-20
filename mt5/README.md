# SupplyDemandStructure: MT5 Expert Advisor

This Expert Advisor (EA) automates your XAUUSD strategy: H1 market structure for the trend,
M5 supply and demand zones for entries.

## Install

1. In MT5, open **File → Open Data Folder**, then go to `MQL5/Experts/`.
2. Copy `SupplyDemandStructure.mq5` into that folder.
3. In MT5, open **Tools → MetaQuotes Language Editor** (F4), open the file and press **Compile** (F7).
   You should see `0 errors`. If there are any, send me the error lines.
4. Back in MT5, the EA appears in **Navigator → Expert Advisors**.

## Backtest in the Strategy Tester

1. Open **View → Strategy Tester** (Ctrl+R).
2. Expert: `SupplyDemandStructure`. Symbol: `XAUUSD` (or your broker's gold symbol, e.g. `XAUUSDm`, `GOLD`).
3. Timeframe: **M5**. The EA reads H1 by itself.
4. Modelling: **Every tick based on real ticks**. This matters because entries happen the moment
   price touches a zone, and breakeven at 1R is also intrabar.
5. Date range: start with the last 1–2 years. Deposit: e.g. 10,000 USD.
6. Press **Start**. Afterwards check the **Backtest**, **Graph** and **Trades** tabs.
   Tick **Visual mode** to watch the zones being drawn and traded.

## How each rule is coded

| Your rule | How the EA does it | Setting |
|---|---|---|
| H1 trend by market structure | Swing highs/lows need 3 H1 candles on each side. The last two swing highs and lows give **HH + HL = bullish**, **LH + LL = bearish**, anything else = no trades. An H1 close below the last HL (or above the last LH) cancels the trend until structure re-forms. | `InpSwingStrength`, `InpBreakCancelsTrend` |
| M5 demand zone | The **last down candle before a strong move up** of 1–3 up candles that closes at least **1.5× ATR** above that candle's high. The zone runs from the candle's low to its high (wick to wick). | `InpImpulseMaxCandles`, `InpImpulseATRMult`, `InpZoneUseBody` |
| M5 supply zone | Mirror image: the last up candle before a strong move down. | same |
| Buy / sell setup | Buy only at demand zones while H1 is bullish; sell only at supply zones while H1 is bearish. | – |
| Entry | Market order the moment price **first touches** the zone. | – |
| First touch only | The zone is used up on its first touch, even if no trade was taken (e.g. the trend didn't agree). | – |
| Stop loss | **5 pips beyond the zone candle's wick**. 1 pip = $0.10 on gold, so the stop is $0.50 below the low (buys) or above the high (sells). | `InpSLBufferPips`, `InpPipSize` |
| Take profit | **2R**, closing the whole trade at once. | `InpRewardRisk` |
| Breakeven | At **1R**, the stop moves to the entry price. | `InpBreakevenAtR` |
| Risk | **1% of balance**. The lot size is calculated from the stop distance; if even the broker's minimum lot would risk more than 1%, the trade is skipped. | `InpRiskPercent` |
| Max trades | Unlimited. | `InpMaxOpenTrades` (0 = unlimited) |
| Session | All sessions. | `InpSessionStartHour`, `InpSessionEndHour` (broker server time) |
| Zone lifetime | A zone expires after 1 day (288 M5 bars) if it is never touched. | `InpZoneMaxAgeBars` |

Things to check against your own trading. Each is an input you can change:

* **Pip size:** most brokers count 1 pip on gold as $0.10. If yours uses $0.01, set `InpPipSize = 0.01`.
* **Zone definition:** if your zones are drawn body-to-wick, set `InpZoneUseBody = true`.
  If you want more zones, lower `InpImpulseATRMult` (e.g. 1.0); for fewer, cleaner ones, raise it.
* **Very tall zones** (more than 3× ATR) are skipped because the stop would be huge. Set `InpZoneMaxHeightATR = 0` to allow them.

## Before going live

Run it on a **demo account** for a few weeks first, and compare its trades with the ones you would
have taken by hand.

---

# BreakerEngulfing: second Expert Advisor (from your video)

File: `BreakerEngulfing.mq5`. Install it the same way as above. Attach it to an **M1** chart; it reads M5 by itself.
In the Strategy Tester use timeframe **M1** and **Every tick based on real ticks**.

| Step | What the EA does | Setting |
|---|---|---|
| Break of structure | An M5 candle **closes** above the last M5 swing high (3 candles each side), or below the last swing low for sells. | `InpSwingStrength` |
| Zone | **The last red M5 candle before the breaking candle**, wick to wick (last green candle for sells). Set `InpZoneMode = ZONE_BREAKER_RANGE` for the wider zone: broken swing high down to the low of the move. | `InpZoneMode` |
| New top | The highest high price makes after the break, before it pulls back to the zone. This is the take profit. | – |
| Entry | After price touches the zone top, the first **M1 bullish engulfing** candle at the zone (body engulfs the previous red body). Bearish engulfing for sells. | `InpEntryWindowMin` |
| Stop loss | **5 pips** ($0.50) beyond the zone (below the red candle's low for buys). | `InpSLBufferPips`, `InpPipSize` |
| 2R minimum | If the new top is less than **2R** away, the signal is skipped and the EA keeps watching for a better engulfing candle lower in the zone. | `InpMinRR` |
| Cancel | An M5 close through the far side of the zone, or 1 day without a trade. One trade per zone. | `InpSetupMaxAgeBars` |
| H1 trend filter | Buys only while H1 makes higher highs + higher lows, sells only while it makes lower highs + lower lows (same rules as the first EA). On by default. | `InpUseTrendFilter`, `InpTrendSwingStrength` |
| Risk | 1% of balance, one open trade at a time. | `InpRiskPercent`, `InpMaxOpenTrades` |

Python version for backtesting: `python -m xauusd_ai.breaker_strategy --start 2025-11-01 --h1-filter`.

## Run BreakerEngulfing on a demo account

1. **Open a demo account.** In MT5: **File → Open an Account**, pick your broker, choose **Open a demo account**.
   Use the same broker you plan to trade with, so spread and server time match.
2. **Install the EA.** Copy `BreakerEngulfing.mq5` into `MQL5/Experts/` (**File → Open Data Folder**), open it in
   MetaEditor (F4) and press **Compile** (F7). It should say `0 errors`. If not, send me the error lines.
3. **Turn on Algo Trading.** Click the **Algo Trading** button on the toolbar (it turns green).
4. **Open a chart:** XAUUSD (or your broker's gold symbol), timeframe **M1**.
5. **Attach the EA:** drag `BreakerEngulfing` from **Navigator → Expert Advisors** onto the chart.
   On the **Common** tab tick **Allow Algo Trading**. On the **Inputs** tab keep the defaults:
   `InpZoneMode = ZONE_LAST_CANDLE`, `InpUseTrendFilter = true`, `InpRiskPercent = 1`, `InpLog = true`.
   Press OK. A small hat icon at the top right of the chart means it is running.
6. **Leave MT5 open.** The EA only trades while MT5 is running and connected. Use a VPS if your computer sleeps.

### Checking the rules

* **Experts tab** (bottom of the Toolbox, Ctrl+T): every step is explained, for example:
  ```
  [Breaker] BUY SETUP: M5 candle 2026.05.29 04:20 closed above the swing high 4505.22. Zone 4501.56-4503.31, new top so far 4510.40
  [Breaker] BUY zone 4501.56-4503.31 touched by M1 candle 05:38. Waiting for an engulfing candle; target 4515.27
  [Breaker] BUY engulfing M1 candle 05:41 at zone 4501.56-4503.31
  [Breaker]   TRADE BUY 0.33 lots at 4504.56, stop 4501.06, target 4515.27 (3.07R), risk 1.00% of balance
  ```
  You will also see why a signal was skipped (H1 trend, less than 2R, trade already open) and when a zone is cancelled.
* **On the chart:** blue boxes are buy zones, pink boxes are sell zones, the dashed green line is the target (new top).
  Boxes disappear when the zone is traded or cancelled.
* **History tab:** every trade with its entry, stop and target. The order comment shows the planned R.

The EA starts with no zones: it only reacts to candles that close after you attach it.
Times in the journal are your broker's server time.
