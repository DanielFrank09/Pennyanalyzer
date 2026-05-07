#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Investja Competition Mode - Optimized for stock market competition
- Avoids all-time high stocks
- Respects trading hours by region
- Uses value investing principles
- 31-day strategy focus
"""
import json
import os
from datetime import datetime, time
from typing import Dict, Optional, List
import pytz


class InvestjaMode:
    """Competition mode for investja.org stock market game"""

    def __init__(self, settings_file: str = "investja_settings.json"):
        self.settings_file = settings_file
        self.settings = self._load_settings()

        # Canadian trading hours by region
        self.trading_hours = {
            'BC': {  # British Columbia, Yukon (PST)
                'timezone': 'America/Vancouver',
                'market_open': time(6, 35),  # 6:35 AM PST
                'market_close': time(13, 0)   # 1:00 PM PST
            },
            'AB': {  # Alberta, NWT, Nunavut (MST)
                'timezone': 'America/Edmonton',
                'market_open': time(7, 35),
                'market_close': time(14, 0)
            },
            'SK': {  # Saskatchewan, Manitoba, Nunavut (CST)
                'timezone': 'America/Winnipeg',
                'market_open': time(8, 35),
                'market_close': time(15, 0)
            },
            'ON': {  # Ontario, Quebec, Nunavut (EST)
                'timezone': 'America/Toronto',
                'market_open': time(9, 35),
                'market_close': time(16, 0)
            },
            'NS': {  # Nova Scotia, PEI, NB (AST)
                'timezone': 'America/Halifax',
                'market_open': time(10, 35),
                'market_close': time(17, 0)
            },
            'NL': {  # Newfoundland & Labrador (NST)
                'timezone': 'America/St_Johns',
                'market_open': time(11, 5),
                'market_close': time(17, 30)
            }
        }

    def _load_settings(self) -> Dict:
        """Load investja settings"""
        default_settings = {
            'enabled': False,
            'region': 'ON',  # Default Ontario
            'competition_start_capital': 100000,  # $100k CAD
            'days_remaining': 31,
            'strategy': 'aggressive_growth',  # vs 'conservative'
            'pause_alerts_outside_hours': True
        }

        if os.path.exists(self.settings_file):
            try:
                with open(self.settings_file, 'r') as f:
                    loaded = json.load(f)
                    default_settings.update(loaded)
            except Exception as e:
                print(f"Error loading investja settings: {e}")

        return default_settings

    def _save_settings(self):
        """Save settings"""
        try:
            with open(self.settings_file, 'w') as f:
                json.dump(self.settings, f, indent=2)
        except Exception as e:
            print(f"Error saving investja settings: {e}")

    def enable(self, region: str = 'ON'):
        """Enable investja competition mode"""
        region = region.upper()
        if region not in self.trading_hours:
            return False, f"Invalid region. Valid: {', '.join(self.trading_hours.keys())}"

        self.settings['enabled'] = True
        self.settings['region'] = region
        self._save_settings()
        return True, f"Investja mode enabled for {region}"

    def disable(self):
        """Disable investja mode"""
        self.settings['enabled'] = False
        self._save_settings()
        return True, "Investja mode disabled"

    def is_enabled(self) -> bool:
        """Check if mode is enabled"""
        return self.settings.get('enabled', False)

    def is_market_open(self) -> bool:
        """Check if market is open in user's region"""
        if not self.is_enabled():
            return True  # Always open if not in competition mode

        region = self.settings['region']
        hours = self.trading_hours[region]

        # Get current time in user's timezone
        tz = pytz.timezone(hours['timezone'])
        now = datetime.now(tz)
        current_time = now.time()
        current_day = now.weekday()  # 0=Monday, 6=Sunday

        # Check if it's a weekday (Mon-Fri)
        if current_day > 4:  # Saturday or Sunday
            return False

        # Check if within trading hours
        if hours['market_open'] <= current_time <= hours['market_close']:
            return True

        return False

    def get_market_status(self) -> Dict:
        """Get detailed market status"""
        if not self.is_enabled():
            return {
                'open': True,
                'message': 'Investja mode not active'
            }

        region = self.settings['region']
        hours = self.trading_hours[region]
        tz = pytz.timezone(hours['timezone'])
        now = datetime.now(tz)
        current_time = now.time()
        current_day = now.weekday()

        is_open = self.is_market_open()

        if current_day > 4:
            return {
                'open': False,
                'message': f'Market closed - Weekend',
                'next_open': 'Monday morning'
            }

        if is_open:
            close_time = hours['market_close']
            return {
                'open': True,
                'message': f'Market OPEN until {close_time.strftime("%I:%M %p")}',
                'region': region
            }
        else:
            open_time = hours['market_open']
            return {
                'open': False,
                'message': f'Market closed - Opens at {open_time.strftime("%I:%M %p")}',
                'region': region
            }

    def should_send_alert(self) -> bool:
        """Check if alerts should be sent (respects trading hours)"""
        if not self.is_enabled():
            return True

        if not self.settings.get('pause_alerts_outside_hours', True):
            return True  # User disabled hour restrictions

        return self.is_market_open()

    def is_stock_suitable_for_competition(self, analysis: Dict) -> Dict:
        """
        Evaluate if stock is suitable for 31-day competition
        Filters out:
        - All-time high stocks (likely to drop)
        - Stocks under $2 (Investja rule)
        - Overvalued stocks
        - Low momentum stocks
        """
        info = analysis.get('info', {})
        predictions = analysis.get('predictions', {})
        signals = analysis.get('technical_signals', {})
        gpt = analysis.get('gpt_analysis', {})

        price = info.get('price', 0)
        volume = info.get('volume', 0)

        # Get 52-week high/low (if available from yfinance)
        fifty_two_week_high = info.get('fiftyTwoWeekHigh', price * 1.5)
        fifty_two_week_low = info.get('fiftyTwoWeekLow', price * 0.5)

        score = analysis.get('composite_score', 50)
        expected_return_30d = predictions.get('expected_return_30d', 0)
        momentum_signal = signals.get('momentum_signal', 0)
        overall_signal = signals.get('overall_signal', 0)

        reasons_unsuitable = []
        reasons_suitable = []
        competition_score = 0

        # Calculate distance from 52-week high
        if fifty_two_week_high > 0:
            distance_from_high = ((fifty_two_week_high - price) / fifty_two_week_high) * 100
        else:
            distance_from_high = 50

        # UNSUITABLE CONDITIONS:

        # 0. INVESTJA RULE: Stock must be $2 or above
        if price < 2.00:
            reasons_unsuitable.append(f"Price ${price:.2f} below $2 minimum (Investja rule)")
            competition_score -= 100  # Auto-disqualify
            return {
                'suitable': False,
                'competition_score': -100,
                'reasons_suitable': [],
                'reasons_unsuitable': reasons_unsuitable,
                'distance_from_52w_high': distance_from_high,
                'recommendation': 'AVOID - Under $2'
            }

        # 1. At or near all-time high (within 5%)
        if distance_from_high < 5:
            reasons_unsuitable.append("Near 52-week high - likely to drop")
            competition_score -= 30

        # 2. Weak 30-day prediction (need strong gains for competition)
        if expected_return_30d < 0.08:  # Less than 8% in 30 days
            reasons_unsuitable.append(f"Weak 30D prediction: {expected_return_30d*100:.1f}%")
            competition_score -= 20

        # 3. Negative momentum
        if momentum_signal < 0:
            reasons_unsuitable.append("Negative momentum")
            competition_score -= 15

        # 4. Low volume (hard to exit)
        if volume < 500000:
            reasons_unsuitable.append("Low volume - liquidity risk")
            competition_score -= 10

        # SUITABLE CONDITIONS (31-day strategy):

        # 1. Good distance from 52-week high (room to grow)
        if 20 <= distance_from_high <= 60:
            reasons_suitable.append(f"Good entry: {distance_from_high:.0f}% below 52w high")
            competition_score += 25

        # 2. Strong 30-day prediction
        if expected_return_30d > 0.15:  # 15%+ in 30 days
            reasons_suitable.append(f"Strong prediction: +{expected_return_30d*100:.1f}% (30D)")
            competition_score += 30

        # 3. Strong momentum + technical signals
        if momentum_signal > 0.5 and overall_signal > 0.5:
            reasons_suitable.append("Strong momentum + technicals")
            competition_score += 20

        # 4. High analysis score
        if score > 75:
            reasons_suitable.append(f"High score: {score:.0f}/100")
            competition_score += 15

        # 5. Recent pullback (value opportunity)
        if 10 <= distance_from_high <= 30:
            reasons_suitable.append("Recent pullback - value entry")
            competition_score += 10

        # 6. High volume (easy to trade)
        if volume > 5000000:
            reasons_suitable.append("High volume - liquid")
            competition_score += 10

        # Final verdict
        is_suitable = competition_score > 20 and len(reasons_unsuitable) <= 1

        return {
            'suitable': is_suitable,
            'competition_score': competition_score,
            'reasons_suitable': reasons_suitable,
            'reasons_unsuitable': reasons_unsuitable,
            'distance_from_52w_high': distance_from_high,
            'recommendation': 'STRONG_BUY' if competition_score > 50 else 'BUY' if is_suitable else 'AVOID'
        }

    def get_info_message(self) -> str:
        """Get formatted info message"""
        if not self.is_enabled():
            return "Investja mode: DISABLED"

        region = self.settings['region']
        hours = self.trading_hours[region]
        status = self.get_market_status()

        message = f"""
*INVESTJA COMPETITION MODE*

Status: ACTIVE
Region: {region}
Market: {status['message']}

Trading Hours:
{hours['market_open'].strftime('%I:%M %p')} - {hours['market_close'].strftime('%I:%M %p')}

Strategy: 31-Day Competition
Capital: ${self.settings['competition_start_capital']:,} CAD

*INVESTJA RULES:*
🚨 Stocks MUST be $2.00 or higher
⏰ Must hold for 1 HOUR before selling

*Competition Filters:*
• Avoids 52-week highs
• Targets 15%+ monthly gains
• Requires strong momentum
• High volume stocks only
• Value entry points preferred
• Only stocks $2+ recommended

Alerts: {"PAUSED outside hours" if self.settings['pause_alerts_outside_hours'] else "24/7"}
"""
        return message

    def set_days_remaining(self, days: int):
        """Update days remaining in competition"""
        self.settings['days_remaining'] = days
        self._save_settings()
