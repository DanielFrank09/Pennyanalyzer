# Quick Start Guide

Get your Penny Stock Analyzer running in 5 minutes!

## Step 1: Install Dependencies

```bash
pip install -r requirements.txt
```

## Step 2: Configure API Key

1. Copy the example environment file:
```bash
cp .env.example .env
```

2. Edit `.env` and add your OpenAI API key:
```
OPENAI_API_KEY=sk-your-actual-api-key-here
```

**Get an OpenAI API key**: https://platform.openai.com/api-keys

## Step 3: Run the Analyzer

```bash
python main.py
```

That's it! The analyzer will:
- Scan 100+ penny stocks and high-growth stocks
- Analyze each with technical indicators
- Generate AI-powered predictions
- Rank by fastest profit potential
- Export results to CSV

## What You'll Get

### Console Output
```
TOP 10 STOCKS FOR FASTEST PROFIT
================================================================
Symbol  Name              Price    Score  Recommendation  7D Return
SNDL    Sundial Growers   $0.45    94.2   STRONG_BUY     +12.3%
...
```

### CSV Export
`stock_analysis_results.csv` with full details for all analyzed stocks

### Detailed Recommendations
For each top stock:
- Composite score (0-100)
- AI recommendation (STRONG_BUY, BUY, HOLD, SELL)
- Expected 7-day and 30-day returns
- Profit potential rating
- Risk score
- Detailed reasoning

## Configuration

Edit `config.py` to customize:

```python
# Stock criteria
PENNY_STOCK_MAX_PRICE = 5.0      # Max price for penny stocks
MIN_VOLUME = 100000              # Minimum daily volume
TOP_RECOMMENDATIONS = 10         # Number of top stocks to show

# Analysis settings
MAX_STOCKS_TO_ANALYZE = 100      # Total stocks to scan
GPT_MODEL = 'gpt-4o-mini'        # AI model to use
```

## Advanced Usage

### Analyze a Single Stock
```python
from main import PennyStockAnalyzer

analyzer = PennyStockAnalyzer()
result = analyzer.analyze_stock('TSLA')
print(result)
```

### Custom Stock List
```python
analyzer = PennyStockAnalyzer()
custom_stocks = ['AAPL', 'NVDA', 'AMD']

analyzed = []
for symbol in custom_stocks:
    result = analyzer.analyze_stock(symbol)
    if result:
        analyzed.append(result)

ranked = analyzer.stock_scorer.rank_stocks(analyzed)
analyzer.display_results(ranked)
```

### Penny Stocks Only
```python
analyzer = PennyStockAnalyzer()
ranked = analyzer.run_full_scan(include_high_growth=False)
analyzer.display_results(ranked, top_n=5)
```

## Troubleshooting

### "OPENAI_API_KEY not set"
- Make sure you created `.env` file
- Check that your API key is correct
- No quotes needed around the key in `.env`

### "No data available"
- Some stocks may not have data
- The analyzer will skip them automatically
- Check your internet connection

### TimesFM Import Error
- TimesFM is optional
- The system uses a fallback prediction method
- You can install TimesFM separately if needed

### Slow Performance
- Reduce `MAX_STOCKS_TO_ANALYZE` in `config.py`
- Run during off-peak hours
- Consider upgrading to faster GPT model

## Understanding the Scores

**Composite Score (0-100)**
- 90-100: Exceptional opportunity
- 70-89: Strong buy signal
- 50-69: Moderate opportunity
- 30-49: Weak signal
- 0-29: Avoid

**Risk Score (0-100)**
- 0-30: Low risk
- 31-60: Moderate risk
- 61-80: High risk
- 81-100: Very high risk

**Profit Potential**
- VERY_HIGH: Expected returns >20%
- HIGH: Expected returns 10-20%
- MEDIUM: Expected returns 5-10%
- LOW: Expected returns <5%

## Tips for Best Results

1. **Run during trading hours** for most accurate data
2. **Check results daily** - market conditions change fast
3. **Combine with your research** - this is a tool, not financial advice
4. **Start with top 3-5 stocks** - don't spread too thin
5. **Monitor risk scores** - balance opportunity with safety

## Support

Having issues? Check:
1. Python version (3.8+ required)
2. All dependencies installed
3. API key is valid and has credits
4. Internet connection is stable

## Next Steps

- Review the `README.md` for detailed documentation
- Check `example_usage.py` for more code examples
- Modify `config.py` to suit your strategy
- Set up automated scanning with cron/Task Scheduler

## Disclaimer

⚠️ This tool is for educational purposes only. Not financial advice. Trade at your own risk.

---

Happy trading! 🚀📈
