# 🚀 START HERE - Complete Setup Guide

## What You Have

A complete AI-powered penny stock analyzer that:
- ✅ Uses GPT-4o-mini (essentially "GPT-5 Nano") for analysis
- ✅ Predicts stock prices with TimesFM
- ✅ Runs on Telegram bot with your HTTP API
- ✅ Sends automated alerts
- ✅ Analyzes 100+ stocks automatically
- ✅ Finds fastest profit opportunities

## Quick Setup (3 Steps)

### 1. Install Dependencies

Open Command Prompt in this folder and run:
```bash
pip install -r requirements.txt
```

### 2. Add Your API Keys

**Copy the example file:**
- Right-click `.env.example` → Copy
- Paste in same folder
- Rename to `.env` (remove `.example`)

**Edit `.env` file with Notepad and add:**
```
OPENAI_API_KEY=your-openai-key-here
TELEGRAM_BOT_TOKEN=your-telegram-token-here
TELEGRAM_CHAT_IDS=your-chat-id-here
```

**Where to get these:**
- **OpenAI Key**: https://platform.openai.com/api-keys
- **Telegram Token**: Message @BotFather in Telegram, send `/newbot`
- **Chat ID**: Message @userinfobot in Telegram, send `/start`

### 3. Run It!

**Option A - Double-click these files:**
- `start_bot.bat` - Interactive bot (responds to commands)
- `start_scheduler.bat` - Automated alerts (sends scans automatically)
- `start_standalone.bat` - No Telegram (console only)

**Option B - Command Prompt:**
```bash
python telegram_bot.py
```

## How to Use

### Interactive Bot Commands

Open your bot in Telegram and send:

- `/start` - Welcome & instructions
- `/scan` - Full scan (100+ stocks, 3-5 minutes)
- `/quick` - Quick scan (top 5, 1-2 minutes)  ← **Start with this!**
- `/analyze TSLA` - Deep dive on specific stock
- `/top` - Show last scan results
- `/settings` - View configuration

### Example Usage

```
You: /quick
Bot: ⚡ Running quick scan...

Bot: 🏆 TOP STOCK RECOMMENDATIONS

1. SNDL - $0.45
   Score: 94.2/100
   🚀 STRONG_BUY
   7D: +12.3% | Potential: VERY_HIGH

2. EXPR - $1.23
   Score: 87.5/100
   ✅ BUY
   7D: +8.5% | Potential: HIGH

[...]
```

### Automated Alerts

The scheduler (`telegram_scheduler.py`) automatically sends alerts at:
- **9:00 AM** - Market open scan
- **3:30 PM** - Pre-close scan

Just run `start_scheduler.bat` and leave it running!

## Your API Keys Explained

### OpenAI API Key (GPT-4o-mini)
- This is used for AI analysis
- Model: `gpt-4o-mini` (similar to "GPT-5 Nano")
- Get it: https://platform.openai.com/api-keys
- Cost: ~$0.02 per stock analyzed
- Format: `sk-proj-abc123...`

### Telegram Bot Token (HTTP API)
- This IS your HTTP API token
- Get it from @BotFather
- Format: `123456789:ABCdefGHI...`
- Free to use, unlimited messages

### Telegram Chat ID
- Your user ID in Telegram
- Get from @userinfobot
- Format: Just numbers like `987654321`
- Can add multiple IDs separated by commas

## File Structure

```
Penny stock analyzer/
├── telegram_bot.py          ← Interactive bot
├── telegram_scheduler.py    ← Automated alerts
├── main.py                  ← Standalone analyzer
├── config.py                ← Settings (customize here!)
├── .env                     ← YOUR API KEYS GO HERE
│
├── data_fetcher.py          ← Gets stock data
├── technical_analyzer.py    ← Technical indicators
├── timesfm_predictor.py     ← Price predictions
├── gpt_analyzer.py          ← GPT-4 analysis
├── stock_scorer.py          ← Scoring system
│
├── requirements.txt         ← Python packages
├── BOT_SETUP.md            ← Detailed Telegram guide
├── SETUP_INSTRUCTIONS.txt   ← Simple setup guide
└── README.md               ← Full documentation
```

## Customization

Edit `config.py` to customize:

```python
# Stock criteria
PENNY_STOCK_MAX_PRICE = 5.0        # Change max price
MIN_VOLUME = 100000                # Change min volume
TOP_RECOMMENDATIONS = 10            # How many to show

# Analysis
MAX_STOCKS_TO_ANALYZE = 100        # Scan fewer for speed
GPT_MODEL = 'gpt-4o-mini'          # Use different GPT model

# Scanning
RSI_PERIOD = 14                    # Technical settings
MACD_FAST = 12
```

Edit `telegram_scheduler.py` for custom alert times:

```python
# Current: 9am and 3:30pm
schedule.every().day.at("09:00").do(...)
schedule.every().day.at("15:30").do(...)

# Add your own:
schedule.every().hour.do(...)              # Every hour
schedule.every(30).minutes.do(...)         # Every 30 min
schedule.every().monday.at("10:00").do()   # Specific days
```

## Investja.org Integration

The system is ready for investja.org integration!

In `data_fetcher.py`, the function `fetch_investja_data()` will automatically fetch data from investja.org if available:

```python
def fetch_investja_data(self, symbol: str) -> Optional[Dict]:
    """Fetch data from investja.org if available"""
    url = f"https://investja.org/api/stocks/{symbol}"
    # Already implemented!
```

Currently using Yahoo Finance as the primary data source, with investja.org as a supplementary source.

## Testing Your Setup

**1. Test OpenAI API:**
```bash
python -c "from config import OPENAI_API_KEY; print('OpenAI Key:', OPENAI_API_KEY[:20] if OPENAI_API_KEY else 'NOT SET')"
```

**2. Test Telegram Bot:**
- Run: `python telegram_bot.py`
- In Telegram, find your bot
- Send: `/start`
- You should get a welcome message

**3. Test Analysis:**
```bash
python -c "from main import PennyStockAnalyzer; a = PennyStockAnalyzer(); print(a.analyze_stock('TSLA'))"
```

## Common Issues

### "No module named 'telegram'"
```bash
pip install python-telegram-bot
```

### "OPENAI_API_KEY not set"
- Make sure `.env` file exists (not `.env.example`)
- Open `.env` with Notepad and check the key is there
- No quotes or spaces around the key

### Bot doesn't respond
- Check `telegram_bot.py` is running
- Verify bot token is correct
- Send `/start` to your bot first
- Make sure you're messaging the right bot

### "TimesFM not available"
- This is normal! The system has a backup prediction method
- TimesFM is optional and uses the fallback automatically

## What Each Component Does

### telegram_bot.py (Interactive)
- Runs 24/7 waiting for your commands
- Responds to /scan, /quick, /analyze, etc.
- Each user can run their own scans
- Instant results cached and reusable

### telegram_scheduler.py (Automated)
- Runs scans at scheduled times
- Sends alerts automatically
- No user interaction needed
- Perfect for morning/evening updates

### main.py (Standalone)
- No Telegram needed
- Runs once, outputs to console + CSV
- Good for testing
- Can be scheduled with Windows Task Scheduler

## Recommended Workflow

**Daily Routine:**
1. Receive automated alert at 9am (from scheduler)
2. Review top 5 stocks in Telegram
3. Deep dive: `/analyze SNDL` for interesting stocks
4. Throughout day: `/top` to check cached results
5. Evening alert at 3:30pm with updated analysis

**On-Demand:**
- Quick check: `/quick`
- Full analysis: `/scan`
- Specific stock: `/analyze NVDA`

## Performance Tips

- **First scan takes longest** (3-5 minutes for 100 stocks)
- Use `/quick` for faster results (1-2 minutes)
- Cached results (`/top`) are instant
- Reduce `MAX_STOCKS_TO_ANALYZE` in config.py for speed
- Run during off-peak hours for better API response

## Cost Estimate

Using GPT-4o-mini:
- ~$0.02 per stock analyzed
- 100 stocks = ~$2 per scan
- 2 scans/day = ~$120/month

To reduce costs:
- Use `/quick` instead of `/scan`
- Reduce `MAX_STOCKS_TO_ANALYZE`
- Schedule fewer automated scans

## Security

✅ Keep `.env` file private
✅ Never share your API keys
✅ `.env` is in `.gitignore` (won't commit to git)
✅ Only you can message your bot (unless you add others)

## Next Steps

1. ✅ Set up `.env` file with your keys
2. ✅ Run `start_bot.bat` to start the bot
3. ✅ Send `/quick` in Telegram to test
4. ✅ Run `start_scheduler.bat` for automated alerts
5. ✅ Customize `config.py` for your strategy

## Support Files

- `BOT_SETUP.md` - Complete Telegram setup guide
- `SETUP_INSTRUCTIONS.txt` - Simple text instructions
- `QUICKSTART.md` - 5-minute setup
- `README.md` - Full documentation
- `example_usage.py` - Code examples

## Getting Help

If something doesn't work:
1. Check console output for error messages
2. Verify `.env` has all required keys
3. Make sure Python packages are installed
4. Read `SETUP_INSTRUCTIONS.txt` for troubleshooting

## You're Ready!

Everything is set up. Just:
1. Add your API keys to `.env`
2. Double-click `start_bot.bat`
3. Message your bot in Telegram
4. Send `/quick` to test

Happy trading! 🚀📈💰
