# Investja Competition Rules

Your bot now enforces the official Investja competition rules automatically!

## 🚨 Rule 1: Minimum $2 Stock Price

**What it means:**
- You can ONLY buy stocks priced at $2.00 or higher
- Stocks under $2 are automatically blocked

**How it works:**

### When Investja Mode is ON:
```
/invested SNDL 0.45 100

❌ INVESTJA RULE VIOLATION

Cannot buy SNDL at $0.45

⚠️ Investja competition requires stocks to be $2.00 or higher.

Find stocks above $2 with /bestpick
```

### Stock Recommendations:
- `/bestpick` automatically filters out stocks under $2
- Only shows Investja-compliant stocks
- Shows price in recommendation

---

## ⏰ Rule 2: 1-Hour Holding Period

**What it means:**
- You MUST hold stocks for at least 1 hour before selling
- Early sell attempts are blocked

**How it works:**

### If you try to sell too early:
```
/sold PLTR 26.50

⚠️ INVESTJA RULE: Must hold for 1 hour

Time held: 35 minutes
Time remaining: 25 minutes

You can sell at: 2:45 PM
```

### After 1 hour:
```
/sold PLTR 26.50

POSITION CLOSED

Stock: PLTR
Sell Price: $26.50
Profit/Loss: $180 (+7.1%)

Nice profit! 🎉
```

---

## How to Enable Investja Mode

### Enable for your region:
```
/investja ON    # Ontario
/investja BC    # British Columbia
/investja AB    # Alberta
/investja SK    # Saskatchewan
/investja NS    # Nova Scotia
/investja NL    # Newfoundland
```

### Check status:
```
/investja       # Show current settings
/marketstatus   # Check if market is open
```

### Disable:
```
/investja off   # Turn off rules
```

---

## What Changes When Investja Mode is ON

### 1. Stock Recommendations
**Before (Normal Mode):**
```
/bestpick
→ SNDL at $0.45 ✅
```

**After (Investja Mode):**
```
/bestpick
→ PLTR at $25.30 ✅
→ SNDL filtered out (under $2)
```

### 2. Buying Stocks
**Normal Mode:**
```
/invested SNDL 0.45 100
✅ Investment tracked
```

**Investja Mode:**
```
/invested SNDL 0.45 100
❌ Cannot buy - under $2 minimum

/invested PLTR 25.30 10
✅ Investment tracked
⚠️ INVESTJA RULE: You must hold for 1 hour before selling
```

### 3. Selling Stocks
**Within 1 hour:**
```
/sold PLTR 26.50
❌ Must hold for 1 hour
Time remaining: 25 minutes
```

**After 1 hour:**
```
/sold PLTR 26.50
✅ Position closed
Profit: $12 (+4.7%)
```

---

## Investja Mode Features

### What it does:
1. ✅ Blocks stocks under $2
2. ✅ Enforces 1-hour holding period
3. ✅ Filters recommendations for $2+ stocks
4. ✅ Avoids 52-week highs (risky)
5. ✅ Targets 15%+ monthly gains
6. ✅ Pauses alerts outside trading hours
7. ✅ Shows time remaining when you try to sell early

### What it doesn't affect:
- ❌ Analysis commands still work for any stock
- ❌ Scanning still includes all stocks
- ❌ You can still `/analyze SNDL` (just can't buy it)

---

## Trading Hours by Region

When Investja mode is ON, alerts pause outside trading hours:

| Region | Timezone | Market Hours |
|--------|----------|--------------|
| BC | PST | 6:35 AM - 1:00 PM |
| AB | MST | 7:35 AM - 2:00 PM |
| SK | CST | 8:35 AM - 3:00 PM |
| ON | EST | 9:35 AM - 4:00 PM |
| NS | AST | 10:35 AM - 5:00 PM |
| NL | NST | 11:05 AM - 5:30 PM |

---

## Example Workflow

### Day 1 - Morning:
```
# 1. Enable Investja mode
/investja ON

# 2. Get best pick
/bestpick
→ PLTR at $25.30 (Investja compliant)

# 3. Buy
/invested PLTR 25.30 10
✅ Tracked (must hold 1 hour)

# 4. Try to sell too early (45 min later)
/sold PLTR 26.50
❌ Must wait 15 more minutes
```

### Day 1 - 1 Hour Later:
```
# 5. Sell after 1 hour
/sold PLTR 26.50
✅ Position closed
Profit: $12 (+4.7%)
```

---

## Technical Details

### Files Changed:
1. **investja_mode.py** - Added $2 minimum check
2. **investment_tracker.py** - Added 1-hour holding check
3. **telegram_bot.py** - Integrated both rules

### How it checks the 1-hour rule:
```python
buy_time = datetime.fromisoformat(inv['buy_date'])
time_held = datetime.now() - buy_time
hours_held = time_held.total_seconds() / 3600

if hours_held < 1.0:
    # Block the sale
    minutes_remaining = 60 - (time_held.total_seconds() / 60)
    return False, f"Must wait {minutes_remaining:.0f} more minutes"
```

### How it blocks stocks under $2:
```python
if investja_mode_active and price < 2.00:
    return False, "Price below $2 minimum (Investja rule)"
```

---

## Benefits

### For Competition:
✅ **No rule violations** - Bot enforces automatically
✅ **Better picks** - Only shows $2+ stocks
✅ **Forced discipline** - Can't panic sell within 1 hour
✅ **Fair play** - Same rules for everyone

### For You:
✅ **No mistakes** - Can't accidentally break rules
✅ **Clear feedback** - Bot tells you exactly why you can't trade
✅ **Time tracking** - Shows exactly when you can sell
✅ **Safe recommendations** - Only suggests compliant stocks

---

## Testing

### Test the $2 minimum:
```bash
# Enable Investja mode
/investja ON

# Try to buy under $2
/invested SNDL 0.45 100
# Should show: ❌ Cannot buy - under $2 minimum

# Buy above $2
/invested PLTR 25.30 10
# Should show: ✅ Investment tracked
```

### Test the 1-hour rule:
```bash
# Buy a stock
/invested PLTR 25.30 10

# Try to sell immediately
/sold PLTR 26.50
# Should show: ❌ Must hold for 1 hour
#              Time remaining: ~60 minutes

# Wait 1 hour, try again
/sold PLTR 26.50
# Should show: ✅ Position closed
```

---

## Troubleshooting

### "Why can't I buy SNDL?"
**Answer:** SNDL is under $2. Investja rules require $2 minimum.
**Solution:** Use `/bestpick` to find stocks above $2.

### "Why can't I sell yet?"
**Answer:** You must hold for 1 hour. Check the error message for time remaining.
**Solution:** Wait until the time shown, then `/sold` will work.

### "How do I turn off these rules?"
**Answer:** Disable Investja mode.
**Solution:** `/investja off`

### "Can I still analyze stocks under $2?"
**Answer:** Yes! Analysis commands work for any stock.
**Solution:** `/analyze SNDL` still works, just can't `/invested` it.

---

## Summary

✅ **$2 minimum enforced** - No violations
✅ **1-hour holding enforced** - Automatic tracking
✅ **Clear error messages** - Know exactly why you can't trade
✅ **Time tracking** - See minutes remaining
✅ **Better picks** - Only $2+ recommendations
✅ **Competition ready** - Compliant with all rules

**No more rule violations! Bot handles everything automatically.** 🎉

---

## Quick Reference

| Action | Normal Mode | Investja Mode |
|--------|-------------|---------------|
| Buy $0.45 stock | ✅ Allowed | ❌ Blocked |
| Buy $25 stock | ✅ Allowed | ✅ Allowed |
| Sell after 30 min | ✅ Allowed | ❌ Blocked |
| Sell after 1 hour | ✅ Allowed | ✅ Allowed |
| Recommendations | All stocks | $2+ only |
| Alerts | 24/7 | Trading hours only |

**Push to GitHub:** https://github.com/DanielFrank09/Pennyanalyzer

**Restart your bot to enable these rules!**
