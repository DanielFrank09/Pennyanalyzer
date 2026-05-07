# Quick Start Guide - Enhanced Penny Stock Analyzer

## 🚀 Getting Started

### 1. Install/Update Dependencies
```bash
pip install -r requirements.txt --upgrade
```

### 2. Set Up Environment Variables
Make sure your `.env` file contains:
```bash
OPENAI_API_KEY=your_api_key_here
TELEGRAM_BOT_TOKEN=your_bot_token  # Optional
TELEGRAM_CHAT_IDS=your_chat_ids    # Optional
```

### 3. Run the Analyzer
```bash
python main.py
```

---

## 🔍 What's New?

### Fundamental Analysis
Every stock now gets scored on:
- **Valuation**: P/E, P/S, P/B ratios
- **Profitability**: Margins, ROE, ROA
- **Financial Health**: Debt levels, cash flow
- **Growth**: Revenue and earnings growth

### Portfolio Diversification
After analysis, you'll see:
- Sector distribution chart
- Concentration risk warnings
- Rebalancing recommendations
- Overall diversification score

### Enhanced Scoring
Stocks are now ranked using 6 factors:
1. GPT-4o AI Analysis (25%)
2. Technical Signals (20%)
3. Price Predictions (20%)
4. **Fundamentals (20%)** ← NEW
5. Volume/Momentum (10%)
6. Risk Adjustment (5%)

---

## 📊 Reading Your Results

### Overall Score (0-100)
- **90-100**: Exceptional opportunity
- **80-89**: Strong buy candidate
- **70-79**: Good opportunity
- **60-69**: Moderate opportunity
- **Below 60**: Avoid or high risk

### Fundamental Score (0-100)
- **80-100**: Excellent fundamentals
- **60-79**: Good fundamentals
- **40-59**: Fair fundamentals
- **Below 40**: Weak fundamentals (risky)

### Value Grade (A+ to F)
- **A/A+**: Significantly undervalued
- **B**: Good value
- **C**: Fair value
- **D/F**: Overvalued

### Growth Grade (A+ to F)
- **A/A+**: High growth (>30% annually)
- **B**: Strong growth (>20%)
- **C**: Moderate growth (>10%)
- **D/F**: Low/negative growth

### Risk Score (0-100)
- **0-30**: Low risk (good)
- **31-50**: Moderate risk
- **51-70**: High risk
- **71-100**: Very high risk (avoid)

---

## 🎯 Investment Strategy Tips

### Best Opportunities
Look for stocks with:
✅ Overall Score > 80  
✅ Fundamental Score > 60  
✅ Value Grade: A or B  
✅ Risk Score < 50  
✅ Distance from 52W high > 20%  

### Red Flags to Avoid
❌ Debt-to-Equity > 2.0  
❌ Negative profit margins  
❌ Risk Score > 70  
❌ Within 10% of 52W high  
❌ Fundamental Score < 40  

### Diversification Rules
- **Aim for 5-8 different sectors**
- **No sector > 30% of portfolio**
- **Total: 5-10 stocks** (sweet spot)
- **Balance value + growth stocks**

---

## 🔧 Configuration Tweaks

### Edit `config.py` to adjust:

#### Analysis Scope
```python
MAX_STOCKS_TO_ANALYZE = 100  # How many to scan
TOP_RECOMMENDATIONS = 10      # How many to display
```

#### Risk Tolerance
```python
MIN_FUNDAMENTAL_SCORE = 40    # Lower = more risky stocks
MAX_DEBT_TO_EQUITY = 2.0      # Higher = allow more debt
```

#### Model Selection
```python
GPT_MODEL = 'gpt-4o'          # Use 'gpt-4o-mini' for faster/cheaper
GPT_TEMPERATURE = 0.2         # Lower = more conservative
```

---

## 📈 Understanding the Output

### Section 1: Top Stocks Table
Quick overview with key metrics:
- Symbol, Name, Price
- Overall Score
- P/E Ratio
- Fundamental Score
- Value & Growth Grades
- Recommendation
- Expected Returns

### Section 2: Detailed Recommendations
For each top stock:
- **Fundamentals**: Valuation ratios, debt levels, grades
- **Technical & Predictions**: Expected returns, 52W position
- **Recommendation**: Buy/sell/hold with reasoning
- **Risk Assessment**: Profit potential and risk score

### Section 3: Portfolio Diversification
- **Sector Distribution**: Visual bar chart
- **Concentration Risks**: Warnings about overexposure
- **Recommendations**: How to rebalance
- **Diversification Score & Grade**

---

## 💡 Pro Tips

### 1. **Combine Signals**
Best trades have:
- High fundamental score (>70)
- Strong technical signals
- Positive predictions
- Good entry point (>30% below 52W high)

### 2. **Watch for Alignment**
When fundamentals + technicals + predictions all agree = high conviction

### 3. **Respect Risk Scores**
Don't ignore high risk scores just because predictions are good. Risk is real.

### 4. **Diversify Across Sectors**
Follow the portfolio analyzer recommendations. Don't put all eggs in one basket.

### 5. **Use Entry Points Wisely**
Stocks near 52W highs are risky. Wait for pullbacks or find stocks further below highs.

### 6. **Monitor Debt Levels**
High debt (D/E > 2) can be dangerous in market downturns. Prefer lower debt stocks.

### 7. **Balance Value + Growth**
Best portfolios have both undervalued stocks AND high-growth stocks.

---

## 🔄 Running Different Analyses

### Fast Mode (No GPT)
```python
# In main.py, line 175
ranked_stocks, diversification = analyzer.run_full_scan(
    include_high_growth=True,
    use_gpt=False  # Set to False
)
```

### Analyze Specific Stocks
```python
# Create a custom list
my_stocks = ['TSLA', 'NVDA', 'AMD']
for symbol in my_stocks:
    result = analyzer.analyze_stock(symbol, use_gpt=True)
    # Process result...
```

### Change Stock Universe
Edit `data_fetcher.py`:
```python
def get_penny_stocks_list(self):
    # Add your own stock list here
    return ['YOUR', 'STOCK', 'SYMBOLS']
```

---

## 🐛 Troubleshooting

### "No data available"
- Stock might be delisted or symbol is incorrect
- Try a different symbol

### "Rate limit exceeded"
- GPT-4o API rate limits hit
- Wait 1 minute or reduce `MAX_STOCKS_TO_ANALYZE`
- Or switch to `use_gpt=False` mode

### "Fundamental score is 50 (default)"
- Stock data is incomplete in yfinance
- Fundamental analysis couldn't fetch data
- Score defaults to neutral 50

### Slow analysis
- Fundamental analysis takes time (fetches lots of data)
- Normal: ~5-10 seconds per stock
- Speed up: Use `use_gpt=False` or reduce stock count

---

## 📞 Need Help?

Check these files:
- **[UPGRADE_SUMMARY.md](UPGRADE_SUMMARY.md)**: Detailed feature documentation
- **[config.py](config.py)**: All configuration options
- **[fundamental_analyzer.py](fundamental_analyzer.py)**: Fundamental analysis logic
- **[portfolio_analyzer.py](portfolio_analyzer.py)**: Diversification logic

---

## 🎓 Learning Resources

**Investment Principles:**
- Humphrey Yang's Stock Market Guide (video you watched)
- GetSmarterAboutMoney.ca - Stock market basics
- Washington DFI - Investing fundamentals

**Technical Analysis:**
- Your current `technical_analyzer.py` uses standard TA indicators
- Learn about RSI, MACD, Bollinger Bands

**Fundamental Analysis:**
- Learn to read financial statements
- Understand P/E, P/S ratios
- Study cash flow statements

---

## ⚡ Quick Command Reference

```bash
# Install/update
pip install -r requirements.txt --upgrade

# Run full analysis
python main.py

# Test connection
python test_bot.py

# Get Telegram chat ID
python get_chat_id.py

# Check example usage
python example_usage.py
```

---

**Remember:** This tool assists with analysis but doesn't guarantee profits. Always:
- Do your own research
- Diversify your portfolio
- Never invest more than you can afford to lose
- Consider consulting a financial advisor

**Happy Investing! 📈**
