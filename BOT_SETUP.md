# Telegram Bot Setup Guide

Complete guide to set up your Penny Stock Analyzer Telegram bot.

## Step 1: Get Your API Keys

### OpenAI API Key
1. Go to https://platform.openai.com/api-keys
2. Click "Create new secret key"
3. Copy the key (starts with `sk-...`)

### Telegram Bot Token
1. Open Telegram and search for `@BotFather`
2. Send `/newbot` command
3. Follow instructions to create your bot
4. Copy the HTTP API token (looks like `123456789:ABCdefGHIjklMNOpqrsTUVwxyz`)

### Get Your Telegram Chat ID
1. Search for `@userinfobot` in Telegram
2. Send `/start`
3. It will reply with your Chat ID (a number like `123456789`)

## Step 2: Configure Environment Variables

Create a `.env` file in the project directory:

```bash
cp .env.example .env
```

Edit `.env` and add your keys:

```bash
# OpenAI API Key (for GPT-4o-mini / GPT-5 Nano)
OPENAI_API_KEY=sk-your-actual-openai-key-here

# Telegram Bot Configuration
TELEGRAM_BOT_TOKEN=123456789:ABCdefGHIjklMNOpqrsTUVwxyz
TELEGRAM_CHAT_IDS=123456789

# Optional: Multiple chat IDs (comma-separated)
# TELEGRAM_CHAT_IDS=123456789,987654321
```

**Important:** 
- No quotes needed around values
- Keep this file secure - never commit to git
- `.env` is already in `.gitignore`

## Step 3: Install Dependencies

```bash
pip install -r requirements.txt
```

This installs the Telegram bot library along with all other dependencies.

## Step 4: Choose Your Bot Mode

### Option A: Interactive Bot (Responds to Commands)

Run the interactive bot that responds to user commands:

```bash
python telegram_bot.py
```

**Available Commands:**
- `/start` - Welcome message
- `/help` - Show all commands
- `/scan` - Full market scan (100+ stocks)
- `/quick` - Quick scan (top 5)
- `/analyze TSLA` - Analyze specific stock
- `/top` - Show last scan results
- `/settings` - View current settings

**Usage:**
1. Start the bot: `python telegram_bot.py`
2. Open your bot in Telegram
3. Send `/start` to begin
4. Use commands to get stock analysis

### Option B: Automated Alerts (Scheduled Scans)

Run automated scans that send alerts at scheduled times:

```bash
python telegram_scheduler.py
```

**Default Schedule:**
- Daily at 09:00 (market open)
- Daily at 15:30 (before market close)

**To customize schedule**, edit `telegram_scheduler.py`:

```python
# Add your custom schedules
schedule.every().hour.do(lambda: asyncio.run(self.run_scheduled_scan()))
schedule.every().monday.at("10:00").do(lambda: asyncio.run(self.run_scheduled_scan()))
schedule.every(30).minutes.do(lambda: asyncio.run(self.run_scheduled_scan()))
```

### Option C: Both (Recommended)

Run both in separate terminal windows:

**Terminal 1:**
```bash
python telegram_bot.py
```

**Terminal 2:**
```bash
python telegram_scheduler.py
```

## Step 5: Test Your Bot

1. Open Telegram
2. Search for your bot by username (the one you created with BotFather)
3. Send `/start`
4. Try a quick scan: `/quick`

You should receive:
- Welcome message
- Analysis results with top stock recommendations

## Bot Features

### Interactive Bot Commands

```
/scan - Full Market Scan
├── Analyzes 100+ stocks
├── Uses GPT-4 + TimesFM
├── Takes 2-5 minutes
└── Returns top 10 stocks

/quick - Quick Scan
├── Analyzes 50 stocks
├── Takes 1-2 minutes
└── Returns top 5 stocks

/analyze <SYMBOL>
├── Deep dive on one stock
├── Technical indicators
├── Price predictions
└── AI recommendation

/top - Last Scan Results
└── Shows cached results instantly
```

### Automated Alerts

The scheduler sends automatic updates:

```
🔍 Starting automated market scan...
📊 Automated Stock Alert

🏆 TOP OPPORTUNITIES:

1. SNDL $0.45
   🚀 STRONG_BUY | Score: 94
   Expected 7D: +12.3%

2. EXPR $1.23
   ✅ BUY | Score: 87
   Expected 7D: +8.5%

[...]

Analyzed 100 total stocks
```

## Multiple Users / Groups

To send alerts to multiple users or groups:

1. Get each Chat ID (using @userinfobot)
2. For groups: Add your bot to the group, then use @userinfobot in the group
3. Add all IDs to `.env` (comma-separated):

```bash
TELEGRAM_CHAT_IDS=123456789,987654321,111222333
```

## Troubleshooting

### "TELEGRAM_BOT_TOKEN not set"
- Check `.env` file exists
- Verify token is correct (from BotFather)
- No quotes needed around token

### "Chat not found"
- Verify Chat ID is correct
- Send `/start` to your bot first
- For groups: Make sure bot is admin

### Bot doesn't respond
- Check if bot is running (`python telegram_bot.py`)
- Verify bot username is correct
- Check internet connection
- Look for errors in console

### "OpenAI API Error"
- Verify API key is valid
- Check account has credits
- May need to add payment method

### Scans are slow
- Normal for 100+ stocks (2-5 minutes)
- Use `/quick` for faster results
- Reduce `MAX_STOCKS_TO_ANALYZE` in `config.py`

## Running 24/7 (Production)

### On Linux/Mac (using screen):
```bash
# Start interactive bot
screen -S stock-bot
python telegram_bot.py
# Ctrl+A then D to detach

# Start scheduler
screen -S stock-scheduler
python telegram_scheduler.py
# Ctrl+A then D to detach
```

### On Windows (using Task Scheduler):
1. Open Task Scheduler
2. Create Basic Task
3. Trigger: "When I log on"
4. Action: "Start a program"
5. Program: `python`
6. Arguments: `C:\path\to\telegram_bot.py`
7. Repeat for `telegram_scheduler.py`

### Using Docker (Advanced):
```dockerfile
FROM python:3.11
WORKDIR /app
COPY requirements.txt .
RUN pip install -r requirements.txt
COPY . .
CMD ["python", "telegram_bot.py"]
```

## Security Best Practices

✅ **DO:**
- Keep `.env` file secure
- Use environment variables for secrets
- Restrict bot to known chat IDs
- Monitor bot activity

❌ **DON'T:**
- Commit `.env` to git
- Share your bot token publicly
- Give bot unnecessary permissions
- Run bot with admin credentials

## Advanced Configuration

### Custom Messages

Edit message templates in `telegram_bot.py`:

```python
welcome_message = """
🤖 Your Custom Welcome Message
"""
```

### Rate Limiting

Add rate limiting to prevent spam:

```python
from telegram.ext import MessageRateLimit

self.app = Application.builder()
    .token(config.TELEGRAM_BOT_TOKEN)
    .rate_limiter(MessageRateLimit())
    .build()
```

### Custom Schedules

In `telegram_scheduler.py`:

```python
# Every 4 hours during trading hours
schedule.every(4).hours.do(...)

# Only on weekdays
if datetime.now().weekday() < 5:
    schedule.every().hour.do(...)
```

## Example Usage Flow

1. **Morning:** Receive automated scan at 09:00
2. **Review:** Check top 5 recommendations
3. **Deep Dive:** Send `/analyze SNDL` for specific stock
4. **Track:** Send `/top` throughout day for cached results
5. **Evening:** Receive automated scan at 15:30

## Support

If you need help:
1. Check console output for errors
2. Verify all environment variables are set
3. Test OpenAI API separately
4. Ensure bot has proper Telegram permissions

## Next Steps

- Customize scanning schedules
- Add price alerts
- Set up multiple bots for different strategies
- Create custom filters (sector, market cap, etc.)
- Add backtesting features

---

Happy trading! 🚀📈
