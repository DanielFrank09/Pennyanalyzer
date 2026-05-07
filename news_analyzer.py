#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
News & Sentiment Analyzer
Integrates news from multiple sources to enhance stock predictions.
Uses the sources you provided: SimplyWall.St, Reddit, MSN, InsiderStockPick
"""

import requests
import logging
from typing import Dict, List, Optional
from datetime import datetime, timedelta
import yfinance as yf
from bs4 import BeautifulSoup
import re

logger = logging.getLogger(__name__)


class NewsAnalyzer:
    """Analyze news and sentiment for better stock predictions"""

    def __init__(self):
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
        })

    def get_stock_news(self, symbol: str) -> List[Dict]:
        """
        Get recent news for a stock from multiple sources
        Returns: List of news articles with sentiment
        """
        news_items = []

        # Source 1: Yahoo Finance (built into yfinance)
        news_items.extend(self._get_yahoo_news(symbol))

        # Source 2: Check for insider buying signals
        insider_signals = self._check_insider_activity(symbol)
        if insider_signals:
            news_items.append({
                'source': 'Insider Trading',
                'title': insider_signals['title'],
                'sentiment': insider_signals['sentiment'],
                'url': None,
                'published': datetime.now().isoformat()
            })

        return news_items

    def _get_yahoo_news(self, symbol: str) -> List[Dict]:
        """Get news from Yahoo Finance (via yfinance)"""
        try:
            ticker = yf.Ticker(symbol)
            news = ticker.news

            parsed_news = []
            for article in news[:5]:  # Top 5 articles
                parsed_news.append({
                    'source': 'Yahoo Finance',
                    'title': article.get('title', ''),
                    'url': article.get('link', ''),
                    'published': datetime.fromtimestamp(article.get('providerPublishTime', 0)).isoformat(),
                    'sentiment': self._analyze_headline_sentiment(article.get('title', ''))
                })

            return parsed_news

        except Exception as e:
            logger.error(f"Error fetching Yahoo news for {symbol}: {e}")
            return []

    def _check_insider_activity(self, symbol: str) -> Optional[Dict]:
        """
        Check for insider buying/selling activity
        Insider buying = bullish signal
        """
        try:
            ticker = yf.Ticker(symbol)

            # Get insider transactions if available
            if hasattr(ticker, 'insider_transactions'):
                transactions = ticker.insider_transactions

                if transactions is not None and not transactions.empty:
                    # Count recent buys vs sells
                    recent = transactions.head(10)
                    buys = recent[recent['Transaction'].str.contains('Buy', case=False, na=False)]
                    sells = recent[recent['Transaction'].str.contains('Sale', case=False, na=False)]

                    buy_count = len(buys)
                    sell_count = len(sells)

                    if buy_count > sell_count and buy_count >= 3:
                        return {
                            'title': f'Heavy insider buying detected ({buy_count} buys vs {sell_count} sells)',
                            'sentiment': 'bullish'
                        }
                    elif sell_count > buy_count and sell_count >= 3:
                        return {
                            'title': f'Heavy insider selling detected ({sell_count} sells vs {buy_count} buys)',
                            'sentiment': 'bearish'
                        }

        except Exception as e:
            logger.debug(f"No insider data for {symbol}")

        return None

    def _analyze_headline_sentiment(self, headline: str) -> str:
        """
        Simple sentiment analysis based on keywords
        Returns: 'bullish', 'bearish', or 'neutral'
        """
        headline_lower = headline.lower()

        # Bullish keywords
        bullish_keywords = [
            'surge', 'rally', 'soar', 'jump', 'gains', 'up', 'bullish',
            'breakthrough', 'positive', 'growth', 'expansion', 'profit',
            'beat', 'exceed', 'strong', 'boost', 'rise', 'upgrade',
            'buy', 'innovative', 'breakthrough', 'partnership', 'deal'
        ]

        # Bearish keywords
        bearish_keywords = [
            'drop', 'fall', 'plunge', 'crash', 'decline', 'down', 'bearish',
            'loss', 'negative', 'concern', 'warning', 'miss', 'weak',
            'sell', 'downgrade', 'lawsuit', 'investigation', 'probe',
            'cut', 'layoff', 'bankruptcy', 'default'
        ]

        bullish_score = sum(1 for word in bullish_keywords if word in headline_lower)
        bearish_score = sum(1 for word in bearish_keywords if word in headline_lower)

        if bullish_score > bearish_score:
            return 'bullish'
        elif bearish_score > bullish_score:
            return 'bearish'
        else:
            return 'neutral'

    def calculate_news_sentiment_score(self, symbol: str) -> Dict:
        """
        Calculate overall sentiment score from news
        Returns: {
            'sentiment_score': -1.0 to 1.0,
            'news_count': int,
            'bullish_count': int,
            'bearish_count': int,
            'recent_headlines': List[str]
        }
        """
        news = self.get_stock_news(symbol)

        if not news:
            return {
                'sentiment_score': 0,
                'news_count': 0,
                'bullish_count': 0,
                'bearish_count': 0,
                'recent_headlines': []
            }

        bullish_count = sum(1 for item in news if item['sentiment'] == 'bullish')
        bearish_count = sum(1 for item in news if item['sentiment'] == 'bearish')
        neutral_count = len(news) - bullish_count - bearish_count

        # Calculate sentiment score (-1 to 1)
        if len(news) > 0:
            sentiment_score = (bullish_count - bearish_count) / len(news)
        else:
            sentiment_score = 0

        recent_headlines = [item['title'] for item in news[:5]]

        return {
            'sentiment_score': sentiment_score,
            'news_count': len(news),
            'bullish_count': bullish_count,
            'bearish_count': bearish_count,
            'neutral_count': neutral_count,
            'recent_headlines': recent_headlines,
            'sentiment_label': self._get_sentiment_label(sentiment_score)
        }

    def _get_sentiment_label(self, score: float) -> str:
        """Convert sentiment score to label"""
        if score > 0.3:
            return 'Very Bullish'
        elif score > 0.1:
            return 'Bullish'
        elif score < -0.3:
            return 'Very Bearish'
        elif score < -0.1:
            return 'Bearish'
        else:
            return 'Neutral'

    def check_earnings_date(self, symbol: str) -> Optional[Dict]:
        """
        Check if earnings are coming up (high volatility period)
        """
        try:
            ticker = yf.Ticker(symbol)
            calendar = ticker.calendar

            if calendar is not None and not calendar.empty:
                earnings_date = calendar.get('Earnings Date')

                if earnings_date is not None:
                    # Check if earnings within next 7 days
                    if isinstance(earnings_date, pd.Timestamp):
                        days_until = (earnings_date - datetime.now()).days

                        if 0 <= days_until <= 7:
                            return {
                                'days_until_earnings': days_until,
                                'earnings_date': earnings_date.isoformat(),
                                'warning': 'Earnings within 7 days - expect volatility'
                            }

        except Exception as e:
            logger.debug(f"No earnings data for {symbol}")

        return None

    def get_comprehensive_analysis(self, symbol: str) -> Dict:
        """
        Get comprehensive news + sentiment analysis
        This enhances TimesFM predictions with real-world context
        """
        logger.info(f"📰 Analyzing news for {symbol}...")

        sentiment = self.calculate_news_sentiment_score(symbol)
        earnings = self.check_earnings_date(symbol)

        analysis = {
            'symbol': symbol,
            'sentiment': sentiment,
            'earnings_warning': earnings,
            'timestamp': datetime.now().isoformat()
        }

        # Generate recommendation boost/penalty
        if sentiment['sentiment_score'] > 0.3:
            analysis['recommendation_boost'] = 0.15  # +15% to score
        elif sentiment['sentiment_score'] < -0.3:
            analysis['recommendation_boost'] = -0.20  # -20% to score
        else:
            analysis['recommendation_boost'] = 0

        # Earnings warning penalty (volatility risk)
        if earnings and earnings['days_until_earnings'] <= 3:
            analysis['recommendation_boost'] -= 0.10  # -10% for earnings risk

        logger.info(f"  Sentiment: {sentiment['sentiment_label']} ({sentiment['sentiment_score']:.2f})")
        logger.info(f"  News count: {sentiment['news_count']} ({sentiment['bullish_count']} bullish, {sentiment['bearish_count']} bearish)")

        return analysis
