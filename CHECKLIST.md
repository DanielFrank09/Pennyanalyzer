# Setup Checklist ✅

## Data Sources (Simplified)

✅ **Yahoo Finance** - No API key needed (FREE)  
✅ **TimesFM** - Runs locally (FREE)  
✅ **GPT-5.0 Nano** - Needs OpenAI API key  
❌ **Alpha Vantage** - REMOVED (not needed)  
❌ **Finnhub** - REMOVED (not needed)

---

## Your .env File Should Have:

```bash
# 1. OpenAI API Key (for GPT-5.0 Nano)
OPENAI_API_KEY=sk-your-actual-key

# 2. Telegram Bot Token (from @BotFather)
TELEGRAM_BOT_TOKEN=123456789:ABCdefGHI...

# 3. Your Telegram Chat ID (from @userinfobot)
TELEGRAM_CHAT_IDS=987654321
```

**That's it! Only 3 values needed.**

---

## Setup Steps

- [ ] 1. Install packages: `pip install -r requirements.txt`
- [ ] 2. Get OpenAI API key from https://platform.openai.com/api-keys
- [ ] 3. Get Telegram bot token from @BotFather (send `/newbot`)
- [ ] 4. Get your Chat ID from @userinfobot (send `/start`)
- [ ] 5. Add all 3 values to `.env` file
- [ ] 6. Save `.env` file
- [ ] 7. Run: `python telegram_bot.py` (or double-click `start_bot.bat`)
- [ ] 8. Check console says "🤖 Telegram Stock Bot is running!"
- [ ] 9. Open Telegram and find your bot
- [ ] 10. Send `/start` to your bot
- [ ] 11. Bot should respond with welcome message
- [ ] 12. Test with `/quick` command

---

## Test Commands

Once bot is running, send these in Telegram:

1. **`/start`** - Should get welcome message
2. **`/quick`** - Quick scan (2 min) ← Start here!
3. **`/scan`** - Full scan (5 min)
4. **`/analyze TSLA`** - Test single stock

---

## What Each Component Does

| Component | Purpose | API Key? | Cost |
|-----------|---------|----------|------|
| Yahoo Finance | Gets stock prices & data | No | FREE |
| TimesFM | Predicts future prices | No | FREE |
| GPT-5.0 Nano | AI analysis | Yes | ~$0.02/stock |
| Telegram | Sends you alerts | Bot token | FREE |

---

## Troubleshooting

### Bot not responding?
- ✅ Check `telegram_bot.py` is running
- ✅ Check `.env` has correct bot token
- ✅ Send `/start` to bot first

### "OPENAI_API_KEY not set"?
- ✅ Check `.env` file exists
- ✅ Check key starts with `sk-`
- ✅ No quotes around the key

### Slow scans?
- ✅ Normal! 100 stocks = 3-5 minutes
- ✅ Use `/quick` for faster results

---

## Ready to Start?

1. ✅ Your `.env` file has all 3 values
2. ✅ Run: `python telegram_bot.py`
3. ✅ Send `/quick` in Telegram

**Done!** 🚀📈
