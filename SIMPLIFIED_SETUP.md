# Simplified Setup - TimesFM + Yahoo Finance Only

## What This System Uses

✅ **Yahoo Finance** - Stock data (free, no API key needed)  
✅ **TimesFM** - Price predictions (Google's AI model)  
✅ **GPT-5.0 Nano** (GPT-4o-mini) - AI analysis  
✅ **Telegram Bot** - Get alerts on your phone

**That's it!** No Alpha Vantage, no Finnhub - just these 3 components.

## Quick Setup

### 1. Install Dependencies
```bash
pip install -r requirements.txt
```

### 2. Add Only 1 API Key

Edit `.env` file and add your OpenAI API key:

```bash
OPENAI_API_KEY=sk-your-key-here
TELEGRAM_BOT_TOKEN=your-bot-token-here
TELEGRAM_CHAT_IDS=your-chat-id-here
```

**Get OpenAI Key:** https://platform.openai.com/api-keys

### 3. Run It
```bash
python telegram_bot.py
```

## How It Works

1. **Yahoo Finance** fetches stock prices and data
2. **TimesFM** predicts future prices (7-day, 30-day)
3. **GPT-5.0 Nano** analyzes everything and gives recommendations
4. **Telegram Bot** sends you the results

## What You Get

```
🏆 TOP STOCKS

1. SNDL - $0.45
   🚀 STRONG_BUY
   Score: 94/100
   TimesFM Prediction: +12.3% in 7 days
   GPT-5.0 Analysis: Strong momentum, high volume

2. EXPR - $1.23
   ✅ BUY
   Score: 87/100
   TimesFM Prediction: +8.5% in 7 days
   GPT-5.0 Analysis: Breakout pattern detected
```

## Commands

- `/quick` - Fast scan (2 min, top 5 stocks)
- `/scan` - Full scan (5 min, 100 stocks)
- `/analyze TSLA` - Deep dive on any stock

## System Architecture

```
Yahoo Finance
    │
    ├── Fetches: Price, Volume, Market Cap
    │
    ▼
Technical Indicators
    │
    ├── Calculates: RSI, MACD, Bollinger Bands
    │
    ▼
TimesFM Predictor
    │
    ├── Predicts: 7-day price, 30-day price
    │
    ▼
GPT-5.0 Nano
    │
    ├── Analyzes: Risk, Opportunity, Recommendation
    │
    ▼
Telegram Bot
    │
    └── Sends: Top stocks to your phone
```

## No Other API Keys Needed!

- ❌ No Alpha Vantage
- ❌ No Finnhub  
- ❌ No other services
- ✅ Just OpenAI + Yahoo Finance (free) + TimesFM (local)

## Cost

- Yahoo Finance: **FREE**
- TimesFM: **FREE** (runs locally)
- GPT-5.0 Nano: **~$0.02 per stock**

100 stocks = ~$2 per scan

## Test It

```bash
# Make sure your .env has your OpenAI key
python telegram_bot.py

# In Telegram, send:
/quick
```

Done! 🚀
