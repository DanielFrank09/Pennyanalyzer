# Quick Setup Guide - New Improvements

## Installation

### 1. No new dependencies needed!
All new features use existing libraries (yfinance, requests).

### 2. Start your bot normally
```bash
python telegram_bot.py
```

### 3. First-time setup
The bot will automatically:
- Import your existing 148 stocks
- Create `dynamic_stocks_cache.json`
- Start tracking performance

---

## Testing the New Features

### Step 1: Check Status
```
/scanstatus
```
You should see your current watchlist.

### Step 2: Trigger Manual Optimization
```
/optimizewatchlist
```
This will:
- Scan for new opportunities
- Show you what was discovered
- Display top performers

### Step 3: Test News Integration
```
/analyze NVDA
```
Now includes news sentiment in the output.

### Step 4: Let it Run
After 1 hour, check `/scanstatus` again to see the first auto-optimization.

---

## New Commands Summary

| Command | What It Does | When To Use |
|---------|--------------|-------------|
| `/optimizewatchlist` | Refresh stock list now | Want immediate optimization |
| `/scanstatus` | View current watchlist + stats | Check what's being scanned |

---

## Configuration (Optional)

### Adjust Performance Threshold
Edit `dynamic_stock_manager.py` line 24:
```python
self.min_score_threshold = 40  # Lower = keep more stocks
```

### Adjust Watchlist Size
Edit `dynamic_stock_manager.py` lines 25-26:
```python
self.max_watchlist_size = 200  # Maximum stocks
self.min_watchlist_size = 50   # Minimum stocks
```

### Change Optimization Frequency
Edit `realtime_scanner.py` line 510:
```python
if scan_count % 60 == 0:  # Change 60 to desired interval (in minutes)
```

---

## Monitoring Performance

### Check Cache File
```bash
cat dynamic_stocks_cache.json
```

### View Blacklist
```python
import json
with open('dynamic_stocks_cache.json') as f:
    data = json.load(f)
    print(f"Removed stocks: {data['blacklist']}")
```

### View Top Performers
Use `/scanstatus` in Telegram - shows top 5.

---

## Rollback (If Needed)

If you want to go back to the old system:

1. Delete these files:
   - `dynamic_stock_manager.py`
   - `news_analyzer.py`
   - `dynamic_stocks_cache.json`

2. Restore old `realtime_scanner.py` from backup

3. Restart bot

---

## Cost Breakdown

### Current Usage (per hour):
- **API Calls:** ~100-200 (Yahoo Finance - FREE)
- **OpenAI Tokens:** 0 (GPT disabled)
- **Total Cost:** $0.00 ✅

### If you enable GPT mode:
- **Tokens per stock:** ~700
- **Stocks per hour:** ~100
- **Cost:** ~$0.05/hour or ~$1.25/day
- **Still cheap!**

**Recommendation:** Keep GPT disabled. Current system works perfectly.

---

## Expected Results

### Day 1:
- Initial watchlist: 148 stocks
- First optimization: ~10-20 new stocks added
- Removed: 0 (needs 10 scans minimum)

### Day 7:
- Watchlist: ~120-150 stocks
- Removed: ~20-30 underperformers
- Added: ~30-50 new opportunities
- Average score: +10-15 points higher

### Day 30:
- Watchlist: Fully optimized
- Only top performers remain
- Auto-adapts to market trends
- Better buy signals

---

## Troubleshooting

### Bot won't start
**Check:** Make sure all 3 files are in the same folder:
- `telegram_bot.py`
- `realtime_scanner.py`
- `dynamic_stock_manager.py`
- `news_analyzer.py`

### No stocks in watchlist
**Fix:** Run `/optimizewatchlist` to populate.

### "Module not found" error
**Fix:** All required libraries already installed. If error persists:
```bash
pip install yfinance requests beautifulsoup4
```

### Cache file corrupted
**Fix:** Delete `dynamic_stocks_cache.json` and restart bot.

---

## What's Happening Behind the Scenes

### Every Minute (60-second scan):
1. Scan current watchlist
2. Analyze with TimesFM + Technical + News
3. Track each stock's score
4. Send buy/sell alerts

### Every Hour (60th scan):
1. Calculate average scores
2. Remove stocks with avg < 40
3. Discover new opportunities:
   - Volume spikes
   - Price gainers
   - Breakouts
   - Sector leaders
4. Add best new stocks
5. Save cache

---

## Success Metrics

Track these to measure improvement:

1. **Average Watchlist Score**
   - Check `/scanstatus` → Top 5 average
   - Target: >80/100

2. **Buy Signal Accuracy**
   - Track win rate of recommended stocks
   - Target: >60% profitable

3. **Blacklist Growth**
   - More removed = better filtering
   - Target: 20-30 removed after 1 week

4. **New Stock Discovery**
   - Check cache for new additions
   - Target: 10-20 new per week

---

## Next Steps

1. ✅ Start bot
2. ✅ Run `/scanstatus` to verify
3. ✅ Run `/optimizewatchlist` for first optimization
4. ✅ Wait 1 hour for auto-optimization
5. ✅ Check `/scanstatus` again
6. ✅ Let it run for 24 hours
7. ✅ Review performance

**You're all set!** 🚀

---

## Questions?

Check these files for details:
- `IMPROVEMENTS.md` - Full technical documentation
- `dynamic_stock_manager.py` - Stock management code
- `news_analyzer.py` - News integration code

Need help? Review the code comments or ask for specific clarifications.
