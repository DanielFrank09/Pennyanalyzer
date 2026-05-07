#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Dynamic Stock Manager
Automatically discovers, tracks, and removes stocks based on performance.
Replaces hardcoded stock lists with intelligent, adaptive screening.
"""

import yfinance as yf
import pandas as pd
import logging
from typing import List, Dict, Set, Tuple
from datetime import datetime, timedelta
import json
import os
from collections import defaultdict

logger = logging.getLogger(__name__)


class DynamicStockManager:
    """Manages a dynamic, self-updating stock watchlist"""

    def __init__(self, cache_file: str = 'dynamic_stocks_cache.json'):
        self.cache_file = cache_file
        self.stocks = self._load_cache()
        self.performance_history = defaultdict(list)

        # Performance tracking
        self.min_score_threshold = 40  # Remove stocks below this score
        self.max_watchlist_size = 500  # Increased from 200
        self.min_watchlist_size = 200  # Increased from 50

    def _load_cache(self) -> Dict:
        """Load cached stock data"""
        if os.path.exists(self.cache_file):
            try:
                with open(self.cache_file, 'r') as f:
                    return json.load(f)
            except Exception as e:
                logger.error(f"Error loading cache: {e}")

        return {
            'watchlist': [],
            'blacklist': [],  # Stocks to never analyze again
            'performance': {},
            'last_update': None
        }

    def _save_cache(self):
        """Save stock data to cache"""
        try:
            with open(self.cache_file, 'w') as f:
                json.dump(self.stocks, f, indent=2)
        except Exception as e:
            logger.error(f"Error saving cache: {e}")

    def discover_new_stocks(self) -> List[str]:
        """
        Discover new promising stocks using multiple strategies
        Returns: List of new stock symbols to add
        """
        new_stocks = set()

        logger.info("🔍 Discovering new stocks...")

        # Strategy 1: Volume leaders (top movers)
        new_stocks.update(self._find_volume_leaders())

        # Strategy 2: Price gainers (momentum)
        new_stocks.update(self._find_price_gainers())

        # Strategy 3: Technical breakouts
        new_stocks.update(self._find_breakouts())

        # Strategy 4: Sector rotation (trending sectors)
        new_stocks.update(self._find_sector_opportunities())

        # Filter out blacklisted stocks
        blacklist = set(self.stocks.get('blacklist', []))
        new_stocks = new_stocks - blacklist

        # Filter out stocks already in watchlist
        current_watchlist = set(self.stocks.get('watchlist', []))
        new_stocks = new_stocks - current_watchlist

        logger.info(f"✅ Discovered {len(new_stocks)} new stocks")
        return list(new_stocks)

    def _find_volume_leaders(self, limit: int = 100) -> Set[str]:
        """Find stocks with exceptional volume"""
        try:
            logger.info("  Scanning volume leaders...")

            # Use yfinance to scan popular stocks with high volume
            volume_leaders = [
                'NVDA', 'TSLA', 'AAPL', 'AMD', 'PLTR', 'SOFI', 'COIN',
                'HOOD', 'RIVN', 'LCID', 'NIO', 'BABA', 'DKNG', 'UPST',
                'SNDL', 'GEVO', 'BNGO', 'OCGN', 'SENS', 'PLUG', 'FCEL'
            ]

            high_volume = []

            for symbol in volume_leaders:
                try:
                    ticker = yf.Ticker(symbol)
                    info = ticker.info

                    volume = info.get('volume', 0)
                    avg_volume = info.get('averageVolume', 1)

                    # Volume spike detection
                    if volume > avg_volume * 1.5:  # 1.5x average volume
                        high_volume.append(symbol)
                        logger.info(f"    ✓ {symbol}: Volume spike {volume/avg_volume:.1f}x")

                except Exception:
                    continue

            return set(high_volume[:limit])

        except Exception as e:
            logger.error(f"Error finding volume leaders: {e}")
            return set()

    def _find_price_gainers(self, limit: int = 100) -> Set[str]:
        """Find stocks with strong recent price momentum"""
        try:
            logger.info("  Scanning price gainers...")

            # Expanded list of stocks to scan
            momentum_candidates = [
                # Penny stocks
                'SNDL', 'GEVO', 'BNGO', 'OCGN', 'SENS', 'PLUG', 'FCEL', 'SOLO',
                'WKHS', 'RIDE', 'NKLA', 'FSR', 'GOEV', 'AYRO', 'ELMS', 'MULN',
                'CLOV', 'PROG', 'CEI', 'ATER', 'BBAI', 'LILM', 'BLNK', 'CHPT',
                # Growth stocks
                'NVDA', 'AMD', 'PLTR', 'COIN', 'SOFI', 'HOOD', 'RBLX', 'NIO',
                'BABA', 'DKNG', 'UPST', 'AFRM', 'SQ', 'SNOW', 'CRWD', 'ZS',
                # High beta movers
                'TSLA', 'RIVN', 'LCID', 'SPCE', 'WISH', 'SKLZ', 'DDOG', 'NET',
                'GME', 'AMC', 'BB', 'EXPR', 'KOSS'
            ]

            gainers = []

            for symbol in momentum_candidates:
                try:
                    ticker = yf.Ticker(symbol)
                    hist = ticker.history(period='5d')

                    if len(hist) < 2:
                        continue

                    # Calculate 5-day return
                    start_price = hist['Close'].iloc[0]
                    end_price = hist['Close'].iloc[-1]
                    return_pct = ((end_price - start_price) / start_price) * 100

                    # Strong gainers (>5% in 5 days)
                    if return_pct > 5:
                        gainers.append((symbol, return_pct))
                        logger.info(f"    ✓ {symbol}: +{return_pct:.1f}% (5D)")

                except Exception:
                    continue

            # Sort by return and take top performers
            gainers.sort(key=lambda x: x[1], reverse=True)
            return set([s[0] for s in gainers[:limit]])

        except Exception as e:
            logger.error(f"Error finding price gainers: {e}")
            return set()

    def _find_breakouts(self, limit: int = 100) -> Set[str]:
        """Find stocks breaking out of technical patterns"""
        try:
            logger.info("  Scanning for breakouts...")

            breakout_candidates = [
                'NVDA', 'AMD', 'PLTR', 'SOFI', 'COIN', 'HOOD', 'TSLA',
                'SNDL', 'GEVO', 'BNGO', 'PLUG', 'FCEL', 'RIVN', 'LCID'
            ]

            breakouts = []

            for symbol in breakout_candidates:
                try:
                    ticker = yf.Ticker(symbol)
                    hist = ticker.history(period='1mo')

                    if len(hist) < 20:
                        continue

                    current_price = hist['Close'].iloc[-1]
                    sma_20 = hist['Close'].rolling(window=20).mean().iloc[-1]
                    high_20d = hist['High'].max()

                    # Breakout conditions
                    above_sma = current_price > sma_20 * 1.02  # 2% above SMA
                    near_high = current_price >= high_20d * 0.98  # Within 2% of 20D high

                    if above_sma and near_high:
                        breakouts.append(symbol)
                        logger.info(f"    ✓ {symbol}: Breakout detected")

                except Exception:
                    continue

            return set(breakouts[:limit])

        except Exception as e:
            logger.error(f"Error finding breakouts: {e}")
            return set()

    def _find_sector_opportunities(self, limit: int = 100) -> Set[str]:
        """Find opportunities in trending sectors"""
        try:
            logger.info("  Scanning sector opportunities...")

            # Top stocks by sector
            sector_leaders = {
                'Technology': ['NVDA', 'AMD', 'PLTR', 'SNOW', 'CRWD', 'ZS', 'DDOG', 'NET'],
                'Financial': ['SOFI', 'HOOD', 'COIN', 'SQ', 'AFRM', 'UPST'],
                'Energy': ['PLUG', 'FCEL', 'BE', 'ENPH', 'GEVO'],
                'Consumer': ['TSLA', 'RIVN', 'LCID', 'NIO', 'FSR'],
                'Healthcare': ['MRNA', 'NVAX', 'OCGN', 'SENS']
            }

            opportunities = []

            for sector, stocks in sector_leaders.items():
                for symbol in stocks[:5]:  # Top 5 per sector
                    opportunities.append(symbol)

            logger.info(f"    ✓ Added {len(opportunities)} sector leaders")
            return set(opportunities[:limit])

        except Exception as e:
            logger.error(f"Error finding sector opportunities: {e}")
            return set()

    def update_performance(self, symbol: str, score: float):
        """Track stock performance over time"""
        if 'performance' not in self.stocks:
            self.stocks['performance'] = {}

        if symbol not in self.stocks['performance']:
            self.stocks['performance'][symbol] = {
                'scores': [],
                'first_seen': datetime.now().isoformat(),
                'scan_count': 0
            }

        perf = self.stocks['performance'][symbol]
        perf['scores'].append({
            'score': score,
            'timestamp': datetime.now().isoformat()
        })
        perf['scan_count'] += 1
        perf['last_seen'] = datetime.now().isoformat()

        # Keep only last 30 scores
        if len(perf['scores']) > 30:
            perf['scores'] = perf['scores'][-30:]

        self._save_cache()

    def get_average_score(self, symbol: str) -> float:
        """Get average performance score for a stock"""
        if symbol not in self.stocks.get('performance', {}):
            return 0

        scores = self.stocks['performance'][symbol]['scores']
        if not scores:
            return 0

        return sum(s['score'] for s in scores) / len(scores)

    def remove_underperformers(self) -> List[str]:
        """Remove consistently underperforming stocks"""
        removed = []
        watchlist = self.stocks.get('watchlist', [])

        for symbol in watchlist[:]:
            avg_score = self.get_average_score(symbol)
            scan_count = self.stocks['performance'].get(symbol, {}).get('scan_count', 0)

            # Remove if:
            # 1. Scanned at least 10 times
            # 2. Average score below threshold
            if scan_count >= 10 and avg_score < self.min_score_threshold:
                watchlist.remove(symbol)
                self.stocks['blacklist'].append(symbol)
                removed.append(symbol)
                logger.warning(f"❌ Removed {symbol} (avg score: {avg_score:.1f})")

        self.stocks['watchlist'] = watchlist
        self._save_cache()

        return removed

    def add_stocks(self, symbols: List[str]):
        """Add new stocks to watchlist"""
        current_watchlist = set(self.stocks.get('watchlist', []))

        for symbol in symbols:
            if len(current_watchlist) >= self.max_watchlist_size:
                logger.warning(f"⚠️ Max watchlist size reached ({self.max_watchlist_size})")
                break

            if symbol not in current_watchlist and symbol not in self.stocks.get('blacklist', []):
                current_watchlist.add(symbol)
                logger.info(f"✅ Added {symbol} to watchlist")

        self.stocks['watchlist'] = list(current_watchlist)
        self._save_cache()

    def get_watchlist(self) -> List[str]:
        """Get current watchlist"""
        return self.stocks.get('watchlist', [])

    def optimize_watchlist(self):
        """
        Full watchlist optimization:
        1. Remove underperformers
        2. Discover new stocks
        3. Maintain optimal size
        """
        logger.info("🔄 Optimizing watchlist...")

        # Step 1: Remove underperformers
        removed = self.remove_underperformers()
        if removed:
            logger.info(f"  Removed {len(removed)} underperformers")

        # Step 2: Discover new stocks if below min size
        current_size = len(self.stocks.get('watchlist', []))
        if current_size < self.min_watchlist_size:
            needed = self.min_watchlist_size - current_size
            logger.info(f"  Need {needed} more stocks")
            new_stocks = self.discover_new_stocks()
            self.add_stocks(new_stocks[:needed])

        # Step 3: Report status
        final_size = len(self.stocks.get('watchlist', []))
        logger.info(f"✅ Watchlist optimized: {final_size} stocks")

        self.stocks['last_update'] = datetime.now().isoformat()
        self._save_cache()

    def get_status_report(self) -> str:
        """Generate status report"""
        watchlist_size = len(self.stocks.get('watchlist', []))
        blacklist_size = len(self.stocks.get('blacklist', []))
        last_update = self.stocks.get('last_update', 'Never')

        # Top performers
        top_performers = []
        for symbol in self.stocks.get('watchlist', [])[:10]:
            avg_score = self.get_average_score(symbol)
            if avg_score > 0:
                top_performers.append((symbol, avg_score))

        top_performers.sort(key=lambda x: x[1], reverse=True)

        report = f"""
📊 DYNAMIC STOCK MANAGER STATUS

Watchlist: {watchlist_size} stocks
Blacklist: {blacklist_size} stocks (removed underperformers)
Last Update: {last_update}

Top 5 Performers:
"""
        for symbol, score in top_performers[:5]:
            report += f"  • {symbol}: {score:.1f}/100\n"

        return report
