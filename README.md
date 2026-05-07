# Penny Stock Analyzer

Automated stock analysis system that uses GPT-4 and TimesFM to predict penny stocks with the fastest profit potential.

## Features

- 🤖 **GPT-5.0 Nano (GPT-4o-mini)**: AI-powered sentiment and pattern recognition
- 📊 **TimesFM Predictions**: Google's time series foundation model for price forecasting
- 📈 **Technical Analysis**: 15+ technical indicators (RSI, MACD, Bollinger Bands, etc.)
- 🎯 **Smart Scoring**: Composite scoring algorithm for fastest profit potential
- 🔍 **Yahoo Finance Data**: Real-time market data and historical prices
- ⚡ **Fast Scanning**: Analyzes 100+ stocks automatically

## Installation

1. **Clone or download this repository**

2. **Install Python dependencies**:
```bash
pip install -r requirements.txt
```

3. **Set up your API keys**:
   - Copy `.env.example` to `.env`
   - Add your OpenAI API key to `.env`:
```
OPENAI_API_KEY=your_openai_api_key_here
```

## Usage

### Basic Scan

Run a full market scan:

```bash
python main.py
```

This will:
1. Scan penny stocks (under $5)
2. Scan high-momentum stocks
3. Analyze each with technical indicators
4. Generate price predictions with TimesFM
5. Use GPT-4 for final analysis
6. Rank by profit potential
7. Export results to CSV

### Custom Analysis

You can also use the analyzer programmatically:

```python
from main import PennyStockAnalyzer

analyzer = PennyStockAnalyzer()

# Analyze a single stock
result = analyzer.analyze_stock('SNDL')

# Run full scan
ranked_stocks = analyzer.run_full_scan()

# Display top 10 results
analyzer.display_results(ranked_stocks, top_n=10)
```

## Configuration

Edit `config.py` to customize:

- **Stock Criteria**: Max penny stock price, minimum volume, market cap
- **Analysis Parameters**: Technical indicator periods, prediction horizons
- **Scanning Limits**: Number of stocks to analyze
- **Model Settings**: GPT model, temperature, tokens

## Output

The analyzer produces:

1. **Console Output**: Real-time progress and top recommendations
2. **CSV Export**: `stock_analysis_results.csv` with detailed metrics
3. **Scoring**: Each stock gets a composite score (0-100) based on:
   - GPT opportunity score (30%)
   - Technical signals (25%)
   - Predicted returns (25%)
   - Volume/momentum (15%)
   - Risk adjustment (5%)

## How It Works

### 1. Data Collection
- Fetches historical price data
- Gets current stock information
- Checks investja.org for additional data

### 2. Technical Analysis
- Calculates 15+ technical indicators
- Generates trading signals
- Identifies momentum and breakout patterns

### 3. Price Prediction (TimesFM)
- Uses Google's TimesFM model
- Predicts 7-day and 30-day price movements
- Calculates confidence scores

### 4. GPT Analysis
- Synthesizes all data points
- Evaluates opportunity vs risk
- Provides reasoning and recommendations

### 5. Scoring & Ranking
- Calculates composite score
- Ranks by fastest profit potential
- Generates detailed reports

## Requirements

- Python 3.8+
- OpenAI API key (for GPT-4o-mini)
- Internet connection (for stock data)

## Notes

- **TimesFM**: If TimesFM is not available, the system uses a sophisticated fallback prediction method
- **Data Sources**: Currently uses Yahoo Finance; investja.org integration is ready for API endpoints
- **Rate Limits**: Be mindful of API rate limits for OpenAI and data sources
- **Disclaimer**: This tool is for educational purposes. Always do your own research before investing.

## Disclaimer

⚠️ **IMPORTANT**: This software is for educational and informational purposes only. It does not constitute financial advice. Stock trading involves risk of loss. Always conduct your own research and consult with a licensed financial advisor before making investment decisions.

## License

MIT License - Feel free to modify and use as needed.

## Support

For issues or questions:
1. Check the configuration in `config.py`
2. Verify your API keys in `.env`
3. Check console output for error messages

## Future Enhancements

- [ ] Real-time streaming data
- [ ] Investja.org full API integration
- [ ] Backtesting framework
- [ ] Discord/Telegram notifications
- [ ] Web dashboard
- [ ] More data sources (Alpha Vantage, Finnhub, etc.)
- [ ] Portfolio optimization
- [ ] Risk management features
