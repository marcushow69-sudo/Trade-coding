//+------------------------------------------------------------------+
//| BreakerEngulfing.mq5                                             |
//| Breaker-zone strategy: M5 break of structure, M1 engulfing entry |
//|                                                                  |
//| BUY (SELL is the mirror image)                                   |
//| 1. An M5 candle CLOSES above the last confirmed M5 swing high.   |
//| 2. Zone = the last RED M5 candle before the breaking candle,     |
//|    wick to wick (InpZoneMode can switch to the wider range).     |
//| 3. The highest high after the break is the "new top" = target.   |
//| 4. Price pulls back and touches the top of the zone.             |
//| 5. Enter on the first M1 bullish engulfing candle at the zone.   |
//| 6. SL 5 pips below the zone. TP = new top. Skip the signal if    |
//|    reward < 2R (keep waiting for a better candle in the zone).   |
//| 7. Setup cancelled on an M5 close below the zone or after 1 day. |
//| 8. H1 filter: buy only if H1 makes HH+HL, sell only if LH+LL.    |
//|    One trade per zone. No breakeven.                             |
//|                                                                  |
//| Python twin for backtesting: xauusd_ai/breaker_strategy.py       |
//| Attach to any chart of the symbol (M1 recommended).              |
//+------------------------------------------------------------------+
#property copyright "Trade-coding"
#property version   "1.00"
#property description "M5 break of structure -> breaker zone -> M1 engulfing entry, target = new top (min 2R)"

#include <Trade/Trade.mqh>

input group "Structure (M5)"
input ENUM_TIMEFRAMES InpStructureTF   = PERIOD_M5; // Structure / zone timeframe
input ENUM_TIMEFRAMES InpEntryTF       = PERIOD_M1; // Engulfing entry timeframe
input int    InpSwingStrength          = 3;      // Candles on each side to confirm a swing high/low
enum ZONE_MODE { ZONE_LAST_CANDLE = 0, // Last red (buy) / green (sell) candle before the break
                ZONE_BREAKER_RANGE = 1 // Broken level down to the low of the move
              };
input ZONE_MODE InpZoneMode            = ZONE_LAST_CANDLE; // How the zone is drawn
input int    InpSetupMaxAgeBars        = 288;    // Cancel setup after N structure bars (288 x M5 = 1 day)
input int    InpEntryWindowMin         = 0;      // Minutes after first touch to wait for engulfing (0 = until expiry)

input group "H1 trend filter"
input bool   InpUseTrendFilter         = true;      // Only buy in an H1 uptrend (HH+HL), sell in a downtrend (LH+LL)
input ENUM_TIMEFRAMES InpTrendTF       = PERIOD_H1; // Trend timeframe
input int    InpTrendSwingStrength     = 3;         // H1 candles on each side to confirm a swing
input int    InpTrendLookback          = 300;       // H1 candles searched for swings
input bool   InpTrendBreakCancels      = true;      // H1 close beyond the last HL/LH cancels the trend

input group "Risk & exits"
input double InpRiskPercent            = 1.0;    // Risk per trade (% of balance)
input double InpPipSize                = 0.10;   // 1 pip in price (gold: usually 0.10)
input double InpSLBufferPips           = 5.0;    // SL distance beyond the zone (pips)
input double InpMinRR                  = 2.0;    // Only trade if the new top gives at least this R
input int    InpMaxOpenTrades          = 1;      // Max open trades (0 = unlimited)
input double InpMaxSpreadPips          = 0.0;    // Skip entries if spread is wider (0 = off)

input group "Session (broker server time)"
input int    InpSessionStartHour       = 0;      // Start hour (inclusive)
input int    InpSessionEndHour         = 24;     // End hour (exclusive); 0-24 = all sessions

input group "Other"
input ulong  InpMagic                  = 261220; // Magic number
input bool   InpDraw                   = true;   // Draw zones and targets on the chart
input bool   InpLog                    = true;   // Explain every step in the Experts journal

struct Setup
  {
   int      dir;        // +1 buy, -1 sell
   double   top;
   double   bottom;
   datetime created;    // open time of the breaking structure candle
   double   target;     // new top / new bottom
   bool     armed;
   datetime armedAt;
  };

CTrade   trade;
Setup    setups[];
double   swingHigh = 0, swingLow = 0;       // last unbroken swings (0 = none)
datetime swingHighTime = 0, swingLowTime = 0;
datetime lastStructBar = 0, lastEntryBar = 0;
const string PREFIX = "BRK_";

//+------------------------------------------------------------------+
int OnInit()
  {
   if(InpSwingStrength < 1 || InpRiskPercent <= 0 || InpMinRR <= 0)
      return INIT_PARAMETERS_INCORRECT;
   if(PeriodSeconds(InpEntryTF) >= PeriodSeconds(InpStructureTF))
     {
      Print("Entry timeframe must be lower than the structure timeframe");
      return INIT_PARAMETERS_INCORRECT;
     }
   trade.SetExpertMagicNumber(InpMagic);
   trade.SetDeviationInPoints(50);
   ArrayResize(setups, 0);
   lastStructBar = iTime(_Symbol, InpStructureTF, 1);   // only react to candles that close from now on
   lastEntryBar  = iTime(_Symbol, InpEntryTF, 0);
   return INIT_SUCCEEDED;
  }

void OnDeinit(const int reason)
  {
   ObjectsDeleteAll(0, PREFIX);
  }

//+------------------------------------------------------------------+
//| Work once per new entry-timeframe candle (M1)                    |
//+------------------------------------------------------------------+
void OnTick()
  {
   datetime e0 = iTime(_Symbol, InpEntryTF, 0);
   if(e0 == 0 || e0 == lastEntryBar)
      return;
   lastEntryBar = e0;

   CheckEntryCandle();      // M1 candle that just closed: arm / engulfing -> trade
   ProcessStructure();      // M5 candles that just closed: swings, breaks, cancellations
  }

//+------------------------------------------------------------------+
//| M5: swings, break of structure, cancel/expire                    |
//+------------------------------------------------------------------+
void ProcessStructure()
  {
   datetime s1 = iTime(_Symbol, InpStructureTF, 1);
   if(s1 == 0 || s1 == lastStructBar)
      return;
   lastStructBar = s1;
   int s = InpSwingStrength;

   // swing candidate whose right side has just completed (shift s+1)
   int j = s + 1;
   if(iBars(_Symbol, InpStructureTF) > 2 * s + 2)
     {
      if(IsSwing(j, true))
        {
         swingHigh = iHigh(_Symbol, InpStructureTF, j);
         swingHighTime = iTime(_Symbol, InpStructureTF, j);
        }
      if(IsSwing(j, false))
        {
         swingLow = iLow(_Symbol, InpStructureTF, j);
         swingLowTime = iTime(_Symbol, InpStructureTF, j);
        }
     }

   double c1 = iClose(_Symbol, InpStructureTF, 1);

   // bullish break of structure
   if(swingHigh > 0 && c1 > swingHigh)
     {
      int sh = iBarShift(_Symbol, InpStructureTF, swingHighTime);
      int lo = iLowest(_Symbol, InpStructureTF, MODE_LOW, sh, 1);
      if(sh >= 1 && lo >= 0)
        {
         if(InpZoneMode == ZONE_BREAKER_RANGE)
            AddSetup(1, swingHigh, iLow(_Symbol, InpStructureTF, lo), s1, iHigh(_Symbol, InpStructureTF, 1));
         else
           {
            int b = LastOppositeCandle(lo, 1);
            if(b > 0)
               AddSetup(1, iHigh(_Symbol, InpStructureTF, b), iLow(_Symbol, InpStructureTF, b), s1, iHigh(_Symbol, InpStructureTF, 1));
           }
        }
      swingHigh = 0;
     }
   // bearish break of structure
   if(swingLow > 0 && c1 < swingLow)
     {
      int sl = iBarShift(_Symbol, InpStructureTF, swingLowTime);
      int hi = iHighest(_Symbol, InpStructureTF, MODE_HIGH, sl, 1);
      if(sl >= 1 && hi >= 0)
        {
         if(InpZoneMode == ZONE_BREAKER_RANGE)
            AddSetup(-1, iHigh(_Symbol, InpStructureTF, hi), swingLow, s1, iLow(_Symbol, InpStructureTF, 1));
         else
           {
            int b = LastOppositeCandle(hi, -1);
            if(b > 0)
               AddSetup(-1, iHigh(_Symbol, InpStructureTF, b), iLow(_Symbol, InpStructureTF, b), s1, iLow(_Symbol, InpStructureTF, 1));
           }
        }
      swingLow = 0;
     }

   // cancel on a close through the zone, expire after N bars
   long maxAge = (long)InpSetupMaxAgeBars * PeriodSeconds(InpStructureTF);
   for(int i = ArraySize(setups) - 1; i >= 0; i--)
     {
      bool through = (setups[i].dir == 1 && c1 < setups[i].bottom) || (setups[i].dir == -1 && c1 > setups[i].top);
      if(through || s1 - setups[i].created > maxAge)
        {
         Log(StringFormat("%s zone %s-%s cancelled: %s", Side(setups[i].dir), P(setups[i].bottom), P(setups[i].top),
                          through ? "M5 candle closed through the zone" : "1 day without a trade"));
         RemoveSetup(i);
        }
     }
  }

// Last red candle (buys) / green candle (sells) before the breaking candle (shift 1),
// searched back to the extreme of the move and up to 10 candles further.
int LastOppositeCandle(int extremeShift, int dir)
  {
   for(int j = 2; j <= extremeShift + 10; j++)
     {
      double o = iOpen(_Symbol, InpStructureTF, j), c = iClose(_Symbol, InpStructureTF, j);
      if((dir == 1 && c < o) || (dir == -1 && c > o))
         return j;
     }
   return -1;
  }

bool IsSwing(int j, bool high)
  {
   double v = high ? iHigh(_Symbol, InpStructureTF, j) : iLow(_Symbol, InpStructureTF, j);
   for(int m = 1; m <= InpSwingStrength; m++)
     {
      double older = high ? iHigh(_Symbol, InpStructureTF, j + m) : iLow(_Symbol, InpStructureTF, j + m);
      double newer = high ? iHigh(_Symbol, InpStructureTF, j - m) : iLow(_Symbol, InpStructureTF, j - m);
      if(high  && (older > v || newer >= v)) return false;
      if(!high && (older < v || newer <= v)) return false;
     }
   return true;
  }

void AddSetup(int dir, double top, double bottom, datetime created, double target)
  {
   if(top <= bottom)
      return;
   int n = ArraySize(setups);
   ArrayResize(setups, n + 1);
   setups[n].dir = dir;
   setups[n].top = top;
   setups[n].bottom = bottom;
   setups[n].created = created;
   setups[n].target = target;
   setups[n].armed = false;
   setups[n].armedAt = 0;
   Draw(setups[n]);
   Log(StringFormat("%s SETUP: M5 candle %s closed %s the swing %s %s. Zone %s-%s, new %s so far %s",
                    Side(dir), TimeToString(created, TIME_DATE | TIME_MINUTES), dir == 1 ? "above" : "below",
                    dir == 1 ? "high" : "low", P(dir == 1 ? swingHigh : swingLow), P(bottom), P(top),
                    dir == 1 ? "top" : "bottom", P(target)));
  }

void Log(string msg)
  {
   if(InpLog)
      Print("[Breaker] ", msg);
  }

string Side(int dir) { return dir == 1 ? "BUY" : "SELL"; }
string P(double v)   { return DoubleToString(v, _Digits); }

void RemoveSetup(int i)
  {
   string id = IntegerToString((long)setups[i].created) + (setups[i].dir == 1 ? "B" : "S");
   ObjectDelete(0, PREFIX + "Z" + id);
   ObjectDelete(0, PREFIX + "T" + id);
   int n = ArraySize(setups);
   for(int k = i; k < n - 1; k++)
      setups[k] = setups[k + 1];
   ArrayResize(setups, n - 1);
  }

//+------------------------------------------------------------------+
//| M1: extend target, arm on touch, engulfing entry                 |
//+------------------------------------------------------------------+
void CheckEntryCandle()
  {
   double o1 = iOpen(_Symbol, InpEntryTF, 1), c1 = iClose(_Symbol, InpEntryTF, 1);
   double h1 = iHigh(_Symbol, InpEntryTF, 1), l1 = iLow(_Symbol, InpEntryTF, 1);
   double o2 = iOpen(_Symbol, InpEntryTF, 2), c2 = iClose(_Symbol, InpEntryTF, 2);
   double h2 = iHigh(_Symbol, InpEntryTF, 2), l2 = iLow(_Symbol, InpEntryTF, 2);
   datetime t1 = iTime(_Symbol, InpEntryTF, 1);
   if(t1 == 0 || o2 == 0)
      return;
   int  trend = InpUseTrendFilter ? TrendDirection() : 0;
   bool bullEngulf = (c2 < o2 && c1 > o1 && c1 >= o2 && o1 <= c2);
   bool bearEngulf = (c2 > o2 && c1 < o1 && c1 <= o2 && o1 >= c2);

   for(int i = ArraySize(setups) - 1; i >= 0; i--)
     {
      if(t1 < setups[i].created + PeriodSeconds(InpStructureTF))
         continue;                                   // candle is older than the break itself
      if(setups[i].armed && InpEntryWindowMin > 0 && t1 - setups[i].armedAt > InpEntryWindowMin * 60)
        {
         RemoveSetup(i);
         continue;
        }
      int d = setups[i].dir;
      if(!setups[i].armed)
        {
         if((d == 1 && l1 <= setups[i].top) || (d == -1 && h1 >= setups[i].bottom))
           {
            setups[i].armed = true;
            setups[i].armedAt = t1;
            Log(StringFormat("%s zone %s-%s touched by M1 candle %s. Waiting for an engulfing candle; target %s",
                             Side(d), P(setups[i].bottom), P(setups[i].top), TimeToString(t1, TIME_MINUTES), P(setups[i].target)));
           }
         else
           {
            setups[i].target = (d == 1) ? MathMax(setups[i].target, h1) : MathMin(setups[i].target, l1);
            Draw(setups[i]);
            continue;
           }
        }
      bool signal = (d == 1)
                    ? bullEngulf && MathMin(l1, l2) <= setups[i].top && c1 > setups[i].bottom
                    : bearEngulf && MathMax(h1, h2) >= setups[i].bottom && c1 < setups[i].top;
      if(signal)
         Log(StringFormat("%s engulfing M1 candle %s at zone %s-%s", Side(d), TimeToString(t1, TIME_MINUTES),
                          P(setups[i].bottom), P(setups[i].top)));
      if(signal && InpUseTrendFilter && trend != d)
        {
         Log(StringFormat("  no trade: H1 trend is %s", trend == 1 ? "UP" : trend == -1 ? "DOWN" : "unclear"));
         continue;                                    // H1 trend disagrees: keep the setup, no trade
        }
      if(signal && !CanOpenTrade())
        {
         Log("  no trade: a trade is already open, spread too wide, or outside the session");
         continue;
        }
      if(signal && TryTrade(setups[i]))
        {
         RemoveSetup(i);                              // one trade per zone
         if(InpMaxOpenTrades > 0 && CountMyPositions() >= InpMaxOpenTrades)
            return;
        }
     }
  }

bool TryTrade(const Setup &z)
  {
   bool   buy   = (z.dir == 1);
   double price = buy ? SymbolInfoDouble(_Symbol, SYMBOL_ASK) : SymbolInfoDouble(_Symbol, SYMBOL_BID);
   double buf   = InpSLBufferPips * InpPipSize;
   double sl    = buy ? z.bottom - buf : z.top + buf;
   double tp    = z.target;
   double risk  = buy ? price - sl : sl - price;
   double reward = buy ? tp - price : price - tp;
   if(risk <= 0 || reward <= 0)
      return false;
   if(reward / risk < InpMinRR)
     {
      Log(StringFormat("  no trade: entry %s, stop %s, target %s gives only %.2fR (need %.2fR). Still watching the zone",
                       P(price), P(sl), P(tp), reward / risk, InpMinRR));
      return false;                                   // keep the setup, wait for a better candle
     }
   double minDist = (double)SymbolInfoInteger(_Symbol, SYMBOL_TRADE_STOPS_LEVEL) * _Point;
   if(risk < minDist || reward < minDist)
      return false;

   ENUM_ORDER_TYPE type = buy ? ORDER_TYPE_BUY : ORDER_TYPE_SELL;
   double lots = LotsForRisk(type, price, sl);
   if(lots <= 0)
      return false;
   sl = NormalizeDouble(sl, _Digits);
   tp = NormalizeDouble(tp, _Digits);
   string comment = StringFormat("Breaker %s %.1fR", buy ? "buy" : "sell", reward / risk);
   bool ok = buy ? trade.Buy(lots, _Symbol, 0, sl, tp, comment)
                 : trade.Sell(lots, _Symbol, 0, sl, tp, comment);
   if(!ok)
      PrintFormat("Order failed: %d %s", trade.ResultRetcode(), trade.ResultRetcodeDescription());
   else
      Log(StringFormat("  TRADE %s %.2f lots at %s, stop %s, target %s (%.2fR), risk %.2f%% of balance",
                       Side(z.dir), lots, P(price), P(sl), P(tp), reward / risk, InpRiskPercent));
   return ok;
  }

//+------------------------------------------------------------------+
//| H1 trend from market structure (same rules as the first EA)      |
//+------------------------------------------------------------------+
bool IsTrendSwing(int i, bool high)
  {
   double v = high ? iHigh(_Symbol, InpTrendTF, i) : iLow(_Symbol, InpTrendTF, i);
   for(int k = 1; k <= InpTrendSwingStrength; k++)
     {
      double newer = high ? iHigh(_Symbol, InpTrendTF, i - k) : iLow(_Symbol, InpTrendTF, i - k);
      double older = high ? iHigh(_Symbol, InpTrendTF, i + k) : iLow(_Symbol, InpTrendTF, i + k);
      if(high  && (newer >= v || older > v)) return false;
      if(!high && (newer <= v || older < v)) return false;
     }
   return true;
  }

int TrendDirection()
  {
   double sh[2], sl[2];
   int nh = 0, nl = 0;
   int maxBar = MathMin(InpTrendLookback, iBars(_Symbol, InpTrendTF) - InpTrendSwingStrength - 1);
   for(int i = InpTrendSwingStrength + 1; i < maxBar && (nh < 2 || nl < 2); i++)
     {
      if(nh < 2 && IsTrendSwing(i, true))
         sh[nh++] = iHigh(_Symbol, InpTrendTF, i);
      if(nl < 2 && IsTrendSwing(i, false))
         sl[nl++] = iLow(_Symbol, InpTrendTF, i);
     }
   if(nh < 2 || nl < 2)
      return 0;
   int t = 0;
   if(sh[0] > sh[1] && sl[0] > sl[1]) t = 1;          // HH + HL
   if(sh[0] < sh[1] && sl[0] < sl[1]) t = -1;         // LH + LL
   if(InpTrendBreakCancels && t != 0)
     {
      double c = iClose(_Symbol, InpTrendTF, 1);
      if((t == 1 && c < sl[0]) || (t == -1 && c > sh[0]))
         t = 0;
     }
   return t;
  }

//+------------------------------------------------------------------+
//| Helpers                                                          |
//+------------------------------------------------------------------+
bool InSession()
  {
   if(InpSessionStartHour <= 0 && InpSessionEndHour >= 24)
      return true;
   MqlDateTime t;
   TimeToStruct(TimeCurrent(), t);
   if(InpSessionStartHour <= InpSessionEndHour)
      return t.hour >= InpSessionStartHour && t.hour < InpSessionEndHour;
   return t.hour >= InpSessionStartHour || t.hour < InpSessionEndHour;
  }

int CountMyPositions()
  {
   int n = 0;
   for(int i = PositionsTotal() - 1; i >= 0; i--)
     {
      ulong ticket = PositionGetTicket(i);
      if(ticket > 0 && PositionGetString(POSITION_SYMBOL) == _Symbol &&
         (ulong)PositionGetInteger(POSITION_MAGIC) == InpMagic)
         n++;
     }
   return n;
  }

bool CanOpenTrade()
  {
   if(!InSession())
      return false;
   if(InpMaxOpenTrades > 0 && CountMyPositions() >= InpMaxOpenTrades)
      return false;
   if(InpMaxSpreadPips > 0 &&
      SymbolInfoDouble(_Symbol, SYMBOL_ASK) - SymbolInfoDouble(_Symbol, SYMBOL_BID) > InpMaxSpreadPips * InpPipSize)
      return false;
   return true;
  }

double LotsForRisk(ENUM_ORDER_TYPE type, double entry, double sl)
  {
   double money = AccountInfoDouble(ACCOUNT_BALANCE) * InpRiskPercent / 100.0;
   double pnl = 0;
   if(!OrderCalcProfit(type, _Symbol, 1.0, entry, sl, pnl) || pnl >= 0)
      return 0;
   double step = SymbolInfoDouble(_Symbol, SYMBOL_VOLUME_STEP);
   double vmin = SymbolInfoDouble(_Symbol, SYMBOL_VOLUME_MIN);
   double vmax = SymbolInfoDouble(_Symbol, SYMBOL_VOLUME_MAX);
   double lots = MathFloor(money / -pnl / step) * step;
   if(lots < vmin)
     {
      PrintFormat("Skip: %.2f%% risk needs %.3f lots, below broker minimum %.2f", InpRiskPercent, money / -pnl, vmin);
      return 0;
     }
   lots = MathMin(lots, vmax);
   double margin = 0;
   while(lots >= vmin && OrderCalcMargin(type, _Symbol, lots, entry, margin) &&
         margin > AccountInfoDouble(ACCOUNT_MARGIN_FREE))
      lots -= step;
   if(lots < vmin)
      return 0;
   int digits = (int)MathMax(0, MathCeil(-MathLog10(step)));
   return NormalizeDouble(lots, digits);
  }

void Draw(const Setup &z)
  {
   if(!InpDraw)
      return;
   string id = IntegerToString((long)z.created) + (z.dir == 1 ? "B" : "S");
   datetime t2 = z.created + (long)InpSetupMaxAgeBars * PeriodSeconds(InpStructureTF);
   string zn = PREFIX + "Z" + id, tn = PREFIX + "T" + id;
   if(ObjectFind(0, zn) < 0)
     {
      ObjectCreate(0, zn, OBJ_RECTANGLE, 0, z.created, z.top, t2, z.bottom);
      ObjectSetInteger(0, zn, OBJPROP_COLOR, z.dir == 1 ? clrLightSteelBlue : clrMistyRose);
      ObjectSetInteger(0, zn, OBJPROP_FILL, true);
      ObjectSetInteger(0, zn, OBJPROP_BACK, true);
     }
   if(ObjectFind(0, tn) < 0)
     {
      ObjectCreate(0, tn, OBJ_TREND, 0, z.created, z.target, t2, z.target);
      ObjectSetInteger(0, tn, OBJPROP_COLOR, clrSeaGreen);
      ObjectSetInteger(0, tn, OBJPROP_STYLE, STYLE_DASH);
      ObjectSetInteger(0, tn, OBJPROP_RAY_RIGHT, false);
     }
   ObjectSetDouble(0, tn, OBJPROP_PRICE, 0, z.target);
   ObjectSetDouble(0, tn, OBJPROP_PRICE, 1, z.target);
  }
//+------------------------------------------------------------------+
