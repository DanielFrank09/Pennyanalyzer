import os
from dotenv import load_dotenv

load_dotenv()

# API Keys
OPENAI_API_KEY = os.getenv('OPENAI_API_KEY')

# Telegram Bot
TELEGRAM_BOT_TOKEN = os.getenv('TELEGRAM_BOT_TOKEN')
TELEGRAM_CHAT_IDS = os.getenv('TELEGRAM_CHAT_IDS', '').split(',')

# Penny Stock Criteria
PENNY_STOCK_MAX_PRICE = 5.0  # USD
MIN_VOLUME = 100000  # Minimum daily volume
MIN_MARKET_CAP = 10_000_000  # $10M minimum

# High Growth Stock Criteria
HIGH_GROWTH_MIN_MOMENTUM = 0.05  # 5% minimum momentum score
HIGH_GROWTH_MIN_VOLUME_SPIKE = 1.5  # 1.5x average volume

# Fundamental Analysis Thresholds
IDEAL_PE_RATIO = 15  # P/E below this = undervalued
MAX_PE_RATIO = 40  # P/E above this = overvalued
IDEAL_DEBT_TO_EQUITY = 1.0  # D/E below this = healthy
MAX_DEBT_TO_EQUITY = 2.0  # D/E above this = risky
MIN_PROFIT_MARGIN = 0.10  # 10% minimum profit margin
MIN_ROE = 0.15  # 15% minimum return on equity
MIN_REVENUE_GROWTH = 0.10  # 10% minimum revenue growth

# Risk Management (Enhanced)
MAX_DISTANCE_FROM_52W_HIGH = 10  # % - stocks within this are risky
IDEAL_DISTANCE_FROM_52W_HIGH = 30  # % - ideal entry point
MIN_FUNDAMENTAL_SCORE = 40  # Minimum fundamental score to consider

# Risk Management
MAX_STOCKS_TO_ANALYZE = 100
TOP_RECOMMENDATIONS = 10

# TimesFM Settings
TIMESFM_CONTEXT_LENGTH = 512
TIMESFM_HORIZON_LENGTH = 30  # Predict 30 periods ahead
TIMESFM_FREQUENCY = 'D'  # Daily

# GPT Settings - Using GPT-4o for better analysis
GPT_MODEL = 'gpt-4o'  # Latest GPT-4 Turbo model (more accurate than mini)
GPT_MAX_TOKENS = 1500  # Increased for comprehensive analysis
GPT_TEMPERATURE = 0.2  # Lower temperature for more consistent analysis

# Technical Indicators
RSI_PERIOD = 14
MACD_FAST = 12
MACD_SLOW = 26
MACD_SIGNAL = 9
BB_PERIOD = 20
BB_STD = 2

# Investja Settings
INVESTJA_BASE_URL = 'https://investja.org'
