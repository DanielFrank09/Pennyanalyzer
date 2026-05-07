#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Investment Tracker - Monitor positions and send sell alerts
"""
import json
import os
from datetime import datetime
from typing import Dict, List, Optional

class InvestmentTracker:
    """Track user investments and monitor for sell signals"""

    def __init__(self, storage_file: str = "investments.json"):
        self.storage_file = storage_file
        self.investments = self._load_investments()

    def _load_investments(self) -> Dict:
        """Load investments from file"""
        if os.path.exists(self.storage_file):
            try:
                with open(self.storage_file, 'r') as f:
                    return json.load(f)
            except Exception as e:
                print(f"Error loading investments: {e}")
                return {}
        return {}

    def _save_investments(self):
        """Save investments to file"""
        try:
            with open(self.storage_file, 'w') as f:
                json.dump(self.investments, f, indent=2)
        except Exception as e:
            print(f"Error saving investments: {e}")

    def add_investment(self, chat_id: str, symbol: str, buy_price: float,
                      shares: float = 1.0, notes: str = "") -> Dict:
        """Add a new investment"""
        chat_id = str(chat_id)

        if chat_id not in self.investments:
            self.investments[chat_id] = []

        investment = {
            'symbol': symbol.upper(),
            'buy_price': buy_price,
            'buy_date': datetime.now().isoformat(),
            'shares': shares,
            'notes': notes,
            'status': 'active',
            'alerts_sent': []
        }

        self.investments[chat_id].append(investment)
        self._save_investments()

        return investment

    def get_active_investments(self, chat_id: str) -> List[Dict]:
        """Get all active investments for a user"""
        chat_id = str(chat_id)
        if chat_id not in self.investments:
            return []

        return [inv for inv in self.investments[chat_id] if inv['status'] == 'active']

    def close_investment(self, chat_id: str, symbol: str, sell_price: float,
                        investja_mode_active: bool = False) -> tuple[bool, str]:
        """
        Mark investment as closed
        Returns: (success, message)
        """
        chat_id = str(chat_id)

        if chat_id not in self.investments:
            return False, "No investments found"

        for inv in self.investments[chat_id]:
            if inv['symbol'] == symbol.upper() and inv['status'] == 'active':
                # INVESTJA RULE: Check 1-hour holding period
                if investja_mode_active:
                    buy_time = datetime.fromisoformat(inv['buy_date'])
                    time_held = datetime.now() - buy_time
                    hours_held = time_held.total_seconds() / 3600

                    if hours_held < 1.0:
                        minutes_held = time_held.total_seconds() / 60
                        minutes_remaining = 60 - minutes_held
                        return False, f"⚠️ INVESTJA RULE: Must hold for 1 hour\n\n" \
                                     f"Time held: {minutes_held:.0f} minutes\n" \
                                     f"Time remaining: {minutes_remaining:.0f} minutes\n\n" \
                                     f"You can sell at: {(buy_time.replace(hour=buy_time.hour+1)).strftime('%I:%M %p')}"

                inv['status'] = 'closed'
                inv['sell_price'] = sell_price
                inv['sell_date'] = datetime.now().isoformat()

                # Calculate profit/loss
                buy_value = inv['buy_price'] * inv['shares']
                sell_value = sell_price * inv['shares']
                inv['profit_loss'] = sell_value - buy_value
                inv['profit_pct'] = ((sell_price - inv['buy_price']) / inv['buy_price']) * 100

                self._save_investments()
                return True, "Position closed successfully"

        return False, f"No active investment found for {symbol}"

    def check_sell_signals(self, symbol: str, current_price: float,
                          analysis: Dict) -> Dict:
        """Check if stock should be sold based on various signals"""
        signals = {
            'should_sell': False,
            'reasons': [],
            'urgency': 'low'
        }

        # Get prediction data
        predictions = analysis.get('predictions', {})
        technical_signals = analysis.get('technical_signals', {})
        gpt_analysis = analysis.get('gpt_analysis', {})

        # 1. Check TimesFM predictions (bearish forecast)
        expected_return_7d = predictions.get('expected_return_7d', 0)
        if expected_return_7d < -0.05:  # -5% predicted drop
            signals['should_sell'] = True
            signals['reasons'].append(f"TimesFM predicts {expected_return_7d*100:.1f}% drop in 7 days")
            signals['urgency'] = 'high'

        # 2. Technical signals turned negative
        overall_signal = technical_signals.get('overall_signal', 0)
        if overall_signal < -0.3:
            signals['should_sell'] = True
            signals['reasons'].append(f"Technical signals are negative ({overall_signal:.2f})")
            if overall_signal < -0.5:
                signals['urgency'] = 'high'

        # 3. Recommendation is SELL
        recommendation = gpt_analysis.get('recommendation', '').upper()
        if recommendation in ['SELL', 'STRONG_SELL']:
            signals['should_sell'] = True
            signals['reasons'].append(f"Recommendation: {recommendation}")
            if recommendation == 'STRONG_SELL':
                signals['urgency'] = 'urgent'

        # 4. RSI overbought (might correct down)
        rsi_signal = technical_signals.get('rsi_signal', 0)
        if rsi_signal < -0.5:  # Very overbought
            signals['should_sell'] = True
            signals['reasons'].append("Stock is overbought (RSI indicator)")

        return signals

    def check_profit_targets(self, buy_price: float, current_price: float,
                            target_profit: float = 0.10,
                            stop_loss: float = -0.07) -> Dict:
        """Check if profit target or stop loss hit"""
        change_pct = (current_price - buy_price) / buy_price

        result = {
            'should_sell': False,
            'reason': '',
            'profit_pct': change_pct * 100
        }

        if change_pct >= target_profit:
            result['should_sell'] = True
            result['reason'] = f"TARGET HIT: +{change_pct*100:.1f}% profit!"
            result['urgency'] = 'high'
        elif change_pct <= stop_loss:
            result['should_sell'] = True
            result['reason'] = f"STOP LOSS: {change_pct*100:.1f}% loss"
            result['urgency'] = 'urgent'

        return result

    def get_portfolio_summary(self, chat_id: str) -> Dict:
        """Get summary of all investments"""
        chat_id = str(chat_id)
        active = self.get_active_investments(chat_id)

        if not active:
            return {'total_investments': 0, 'active': []}

        return {
            'total_investments': len(active),
            'active': active,
            'symbols': [inv['symbol'] for inv in active]
        }
