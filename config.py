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

# Risk Management
MAX_STOCKS_TO_ANALYZE = 100
TOP_RECOMMENDATIONS = 10

# TimesFM Settings
TIMESFM_CONTEXT_LENGTH = 512
TIMESFM_HORIZON_LENGTH = 30  # Predict 30 periods ahead
TIMESFM_FREQUENCY = 'D'  # Daily

# GPT Settings - Using GPT-4o-mini as "GPT-5.0 Nano"
GPT_MODEL = 'gpt-4o-mini'  # GPT-5.0 Nano
GPT_MAX_TOKENS = 1000
GPT_TEMPERATURE = 0.3

# Technical Indicators
RSI_PERIOD = 14
MACD_FAST = 12
MACD_SLOW = 26
MACD_SIGNAL = 9
BB_PERIOD = 20
BB_STD = 2

# Investja Settings
INVESTJA_BASE_URL = 'https://investja.org'
