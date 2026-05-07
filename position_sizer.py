#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Position Sizer - Calculate optimal investment amounts based on risk management
"""
import json
import os
from typing import Dict, Optional


class PositionSizer:
    """Calculate position sizes based on portfolio and risk parameters"""

    def __init__(self, settings_file: str = "portfolio_settings.json"):
        self.settings_file = settings_file
        self.settings = self._load_settings()

    def _load_settings(self) -> Dict:
        """Load portfolio settings"""
        default_settings = {
            'portfolio_value': 1000,  # Default $1000 portfolio
            'risk_per_trade_pct': 2.0,  # Risk 2% per trade
            'max_position_pct': 10.0,  # Max 10% of portfolio in one stock
            'min_investment': 50,  # Minimum $50 per trade
            'conservative_mode': False  # More cautious sizing
        }

        if os.path.exists(self.settings_file):
            try:
                with open(self.settings_file, 'r') as f:
                    loaded = json.load(f)
                    # Merge with defaults
                    default_settings.update(loaded)
            except Exception as e:
                print(f"Error loading settings: {e}")

        return default_settings

    def _save_settings(self):
        """Save settings to file"""
        try:
            with open(self.settings_file, 'w') as f:
                json.dump(self.settings, f, indent=2)
        except Exception as e:
            print(f"Error saving settings: {e}")

    def set_portfolio_value(self, value: float):
        """Set total portfolio value"""
        self.settings['portfolio_value'] = value
        self._save_settings()

    def set_risk_per_trade(self, pct: float):
        """Set risk per trade percentage (1-5%)"""
        self.settings['risk_per_trade_pct'] = max(1.0, min(5.0, pct))
        self._save_settings()

    def set_conservative_mode(self, enabled: bool):
        """Enable/disable conservative position sizing"""
        self.settings['conservative_mode'] = enabled
        self._save_settings()

    def calculate_position_size(self, stock_price: float, signal_data: Dict) -> Dict:
        """
        Calculate recommended position size based on:
        - Portfolio value
        - Risk tolerance
        - Stock volatility/risk
        - Signal strength
        """
        portfolio_value = self.settings['portfolio_value']
        risk_per_trade_pct = self.settings['risk_per_trade_pct']
        max_position_pct = self.settings['max_position_pct']
        min_investment = self.settings['min_investment']
        conservative = self.settings['conservative_mode']

        # Get signal metrics
        urgency = signal_data.get('urgency', 5)  # 1-10
        expected_return = signal_data.get('expected_return', 0.10)  # 10% default
        score = signal_data.get('score', 50)  # 0-100
        risk_score = signal_data.get('risk_score', 50)  # 0-100 (higher = riskier)

        # Calculate base position size (based on risk)
        # Risk amount = portfolio * risk_per_trade_pct
        risk_amount = portfolio_value * (risk_per_trade_pct / 100)

        # Stop loss is typically 7%
        stop_loss_pct = 0.07

        # Position size = Risk Amount / Stop Loss %
        base_position = risk_amount / stop_loss_pct

        # Adjust based on signal strength (urgency 7-10 = confidence multiplier)
        confidence_multiplier = min(urgency / 10.0, 1.0)
        adjusted_position = base_position * confidence_multiplier

        # Adjust based on score (higher score = can risk more)
        score_multiplier = score / 100.0
        adjusted_position *= (0.5 + score_multiplier * 0.5)  # 0.5x to 1.0x

        # Adjust for risk score (higher risk = reduce position)
        if risk_score > 70:
            adjusted_position *= 0.6  # High risk: reduce to 60%
        elif risk_score > 50:
            adjusted_position *= 0.8  # Medium-high risk: reduce to 80%

        # Conservative mode: reduce by 30%
        if conservative:
            adjusted_position *= 0.7

        # Apply portfolio maximum (don't put more than 10% in one stock)
        max_position_size = portfolio_value * (max_position_pct / 100)
        adjusted_position = min(adjusted_position, max_position_size)

        # Apply minimum
        adjusted_position = max(adjusted_position, min_investment)

        # Calculate share quantities
        shares_recommended = int(adjusted_position / stock_price)
        shares_min = max(1, int(min_investment / stock_price))
        shares_max = int(max_position_size / stock_price)

        # Calculate actual dollar amounts
        recommended_investment = shares_recommended * stock_price
        min_investment_amount = shares_min * stock_price
        max_investment_amount = shares_max * stock_price

        # Calculate expected profit/loss
        expected_profit = recommended_investment * expected_return
        stop_loss_amount = recommended_investment * stop_loss_pct

        return {
            'recommended_amount': round(recommended_investment, 2),
            'recommended_shares': shares_recommended,
            'min_amount': round(min_investment_amount, 2),
            'min_shares': shares_min,
            'max_amount': round(max_investment_amount, 2),
            'max_shares': shares_max,
            'expected_profit': round(expected_profit, 2),
            'stop_loss_amount': round(stop_loss_amount, 2),
            'risk_reward_ratio': round(expected_return / stop_loss_pct, 2),
            'position_pct_of_portfolio': round((recommended_investment / portfolio_value) * 100, 1)
        }

    def get_settings_summary(self) -> str:
        """Get formatted settings summary"""
        s = self.settings
        conservative_status = "ON" if s['conservative_mode'] else "OFF"

        summary = f"""
*Portfolio Settings*

Portfolio Value: ${s['portfolio_value']:,.2f}
Risk Per Trade: {s['risk_per_trade_pct']:.1f}%
Max Position: {s['max_position_pct']:.1f}%
Min Investment: ${s['min_investment']:.2f}
Conservative Mode: {conservative_status}

*What This Means:*
• Risk per trade: ${s['portfolio_value'] * s['risk_per_trade_pct'] / 100:.2f}
• Max per stock: ${s['portfolio_value'] * s['max_position_pct'] / 100:.2f}
"""
        return summary

    def calculate_kelly_criterion(self, win_rate: float, avg_win: float,
                                  avg_loss: float) -> float:
        """
        Calculate optimal position size using Kelly Criterion
        (optional advanced method)
        """
        if avg_loss == 0:
            return 0

        win_loss_ratio = avg_win / avg_loss
        kelly_pct = (win_rate * win_loss_ratio - (1 - win_rate)) / win_loss_ratio

        # Use fractional Kelly (25% of full Kelly for safety)
        return max(0, kelly_pct * 0.25)
