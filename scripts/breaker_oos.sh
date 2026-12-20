#!/usr/bin/env bash
# Out-of-sample check: download Nov 2024 - Oct 2025 M1 data and backtest the breaker strategy on it.
cd "$(dirname "$0")/.."
timeout "${1:-105}m" python -c "from xauusd_ai.dukascopy import download_minutes; download_minutes('2024-11-01','2025-10-31',workers=2)" > data/oos_download.log 2>&1
git add -f data/cache >/dev/null 2>&1
git commit -qm "Cache XAUUSD M1 data for Nov 2024 - Oct 2025

Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>
Claude-Session: https://claude.ai/code/session_01SpPLV63jGtPB3qzpSiZem8" >/dev/null 2>&1
n=$(ls data/cache/XAUUSD/2024110*.bi5 data/cache/XAUUSD/2024111*.bi5 data/cache/XAUUSD/2024112*.bi5 data/cache/XAUUSD/202412*.bi5 data/cache/XAUUSD/2025*.bi5 2>/dev/null | awk -F/ '{print $NF}' | awk '$0>="20241101" && $0<"20251101"' | wc -l)
if [ "$n" -lt 310 ] || grep -q skipped data/oos_download.log; then echo "OOS DOWNLOAD INCOMPLETE ($n days)"; exit 0; fi
python -m xauusd_ai.breaker_strategy --start 2024-11-01 --end 2025-10-31 --h1-filter --out reports/breaker_h1_oos > data/oos_run.log 2>&1
python -m xauusd_ai.breaker_strategy --start 2024-11-01 --end 2025-10-31 --out reports/breaker_oos_nofilter >> data/oos_run.log 2>&1
git add reports/breaker_h1_oos reports/breaker_oos_nofilter
git commit -qm "Out-of-sample backtest of the breaker strategy, Nov 2024 - Oct 2025

Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>
Claude-Session: https://claude.ai/code/session_01SpPLV63jGtPB3qzpSiZem8"
echo "OOS DONE"
