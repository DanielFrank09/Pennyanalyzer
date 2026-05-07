# Data Sources Configuration

## Active Data Sources

### 1. Yahoo Finance (Primary)
**Status:** ✅ Active  
**Purpose:** Real-time stock data, historical prices, volume, market cap  
**Library:** `yfinance`  
**No API Key Required**

Features:
- Historical price data
- Real-time quotes
- Volume and market cap
- Company information
- Sector and industry data

### 2. TimesFM (Predictions)
**Status:** ✅ Active  
**Purpose:** Time series forecasting for price predictions  
**Model:** Google's TimesFM foundation model  
**No API Key Required**

Features:
- 7-day price predictions
- 30-day price predictions
- Confidence scores
- Trend analysis
- Expected returns calculation

### 3. GPT-5.0 Nano (GPT-4o-mini)
**Status:** ✅ Active  
**Purpose:** AI analysis and pattern recognition  
**API Key Required:** Yes (OpenAI)

Features:
- Sentiment analysis
- Pattern recognition
- Risk assessment
- Opportunity scoring
- Trade recommendations

### 4. Investja.org (Optional)
**Status:** ⚠️ Optional  
**Purpose:** Supplementary Jamaican market data  
**No API Key Required**

Features:
- Additional market insights
- Local market data
- Supplementary analysis

**Note:** System works perfectly without investja.org - it's only used if available.

## Removed Data Sources

### Alpha Vantage
**Status:** ❌ Removed  
**Reason:** Not needed - Yahoo Finance provides all required data

### Finnhub
**Status:** ❌ Removed  
**Reason:** Not needed - Yahoo Finance provides all required data

## Data Flow

```
[Yahoo Finance] ──┐
                  ├──> [Historical Data] ──> [Technical Indicators]
[Investja.org] ───┘                                    │
                                                       │
                                                       ▼
                                              [TimesFM Predictor]
                                                       │
                                                       ▼
                                              [GPT-5.0 Nano Analysis]
                                                       │
                                                       ▼
                                              [Stock Scorer & Ranking]
```

## Configuration

All data source settings are in `config.py`:

```python
# Primary Data Source
# Yahoo Finance - no configuration needed

# TimesFM Settings
TIMESFM_CONTEXT_LENGTH = 512
TIMESFM_HORIZON_LENGTH = 30
TIMESFM_FREQUENCY = 'D'

# GPT-5.0 Nano Settings
GPT_MODEL = 'gpt-4o-mini'
GPT_MAX_TOKENS = 1000
GPT_TEMPERATURE = 0.3

# Investja (Optional)
INVESTJA_BASE_URL = 'https://investja.org'
```

## API Keys Required

Only **ONE** API key is required:

1. **OpenAI API Key** (for GPT-5.0 Nano)
   - Get it: https://platform.openai.com/api-keys
   - Add to `.env`: `OPENAI_API_KEY=sk-...`

That's it! No other API keys needed.

## Data Update Frequency

- **Yahoo Finance:** Real-time (fetched on each scan)
- **TimesFM Predictions:** Generated on each analysis
- **GPT Analysis:** Generated on each analysis

## Reliability

- ✅ **Yahoo Finance:** Highly reliable, no rate limits for basic use
- ✅ **TimesFM:** Local model, no external dependencies
- ✅ **GPT-5.0 Nano:** Reliable, subject to OpenAI API limits
- ⚠️ **Investja.org:** Optional, may be unavailable

## Performance

Average analysis time per stock:
- Data fetching (Yahoo): ~0.5-1s
- Technical indicators: ~0.1s
- TimesFM prediction: ~0.2-0.5s
- GPT analysis: ~1-2s
- **Total: ~2-4 seconds per stock**

For 100 stocks: ~3-5 minutes total
