import yfinance as yf
import requests
import pandas as pd
from typing import List, Dict, Optional
from datetime import datetime, timedelta
import config

class DataFetcher:
    """Fetch stock data from multiple sources"""

    def __init__(self):
        self.session = requests.Session()

    def get_penny_stocks_list(self) -> List[str]:
        """Get list of penny stocks from various sources"""
        symbols = []

        # Yahoo Finance penny stock screener
        # Note: This is a simplified version. In production, you'd use a proper screener API
        common_penny_stocks = [
            'SNDL', 'NAKD', 'EXPR', 'GNUS', 'SHIP', 'FUEL', 'CTRM',
            'IDEX', 'GEVO', 'NNDM', 'BNGO', 'JAGX', 'OCGN', 'SENS',
            'TSNP', 'ALPP', 'ABML', 'HCMC', 'OZSC', 'AITX'
        ]
        symbols.extend(common_penny_stocks)

        return list(set(symbols))

    def get_high_momentum_stocks(self) -> List[str]:
        """Get stocks with high momentum regardless of price"""
        # S&P 500 subset for scanning
        sp500_sample = [
            'NVDA', 'TSLA', 'AMD', 'PLTR', 'COIN', 'SOFI', 'RIVN',
            'LCID', 'NIO', 'BABA', 'DKNG', 'UPST', 'HOOD', 'RBLX'
        ]
        return sp500_sample

    def fetch_stock_data(self, symbol: str, period: str = '3mo') -> Optional[pd.DataFrame]:
        """Fetch historical stock data"""
        try:
            ticker = yf.Ticker(symbol)
            df = ticker.history(period=period)

            if df.empty:
                return None

            # Add symbol column
            df['Symbol'] = symbol
            return df
        except Exception as e:
            print(f"Error fetching {symbol}: {e}")
            return None

    def get_stock_info(self, symbol: str) -> Optional[Dict]:
        """Get detailed stock information with 52-week high/low"""
        try:
            ticker = yf.Ticker(symbol)
            info = ticker.info

            # Get current price
            current_price = info.get('currentPrice', info.get('regularMarketPrice', 0))

            # Get 52-week high/low
            fifty_two_week_high = info.get('fiftyTwoWeekHigh', 0)
            fifty_two_week_low = info.get('fiftyTwoWeekLow', 0)

            # Calculate distance from 52-week high
            if fifty_two_week_high and current_price:
                distance_from_high = ((fifty_two_week_high - current_price) / fifty_two_week_high) * 100
            else:
                distance_from_high = None

            return {
                'symbol': symbol,
                'name': info.get('longName', symbol),
                'price': current_price,
                'volume': info.get('volume', 0),
                'market_cap': info.get('marketCap', 0),
                'pe_ratio': info.get('trailingPE', None),
                'sector': info.get('sector', 'Unknown'),
                'industry': info.get('industry', 'Unknown'),
                'fifty_two_week_high': fifty_two_week_high,
                'fifty_two_week_low': fifty_two_week_low,
                'distance_from_high': distance_from_high,  # % below 52W high
            }
        except Exception as e:
            print(f"Error fetching info for {symbol}: {e}")
            return None

    def fetch_investja_data(self, symbol: str) -> Optional[Dict]:
        """
        Fetch data from investja.org if available
        Note: Only using Yahoo Finance and TimesFM for predictions
        """
        try:
            url = f"{config.INVESTJA_BASE_URL}/api/stocks/{symbol}"
            response = self.session.get(url, timeout=10)

            if response.status_code == 200:
                return response.json()
        except Exception as e:
            # Silent fail - we rely on Yahoo Finance as primary source
            pass

        return None

    def filter_by_criteria(self, stocks_info: List[Dict]) -> tuple[List[Dict], List[Dict]]:
        """Separate penny stocks from high-growth stocks"""
        penny_stocks = []
        high_growth_stocks = []

        for info in stocks_info:
            if info is None:
                continue

            price = info.get('price', 0)
            volume = info.get('volume', 0)
            market_cap = info.get('market_cap', 0)

            # Filter by volume and market cap
            if volume < config.MIN_VOLUME:
                continue

            if price <= config.PENNY_STOCK_MAX_PRICE:
                penny_stocks.append(info)
            elif market_cap > 0:  # Any non-penny with data
                high_growth_stocks.append(info)

        return penny_stocks, high_growth_stocks
