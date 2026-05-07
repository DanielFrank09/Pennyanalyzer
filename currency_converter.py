#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Currency Converter - Convert USD stock prices to other currencies
"""
import json
import os
import requests
from datetime import datetime, timedelta
from typing import Dict, Optional


class CurrencyConverter:
    """Convert USD to various currencies with caching"""

    def __init__(self, settings_file: str = "currency_settings.json"):
        self.settings_file = settings_file
        self.settings = self._load_settings()
        self.rates_cache = {}
        self.last_update = None

    def _load_settings(self) -> Dict:
        """Load currency settings"""
        default_settings = {
            'default_currency': 'CAD',  # Default to Canadian dollars
            'available_currencies': ['CAD', 'USD', 'EUR', 'GBP', 'AUD', 'JPY']
        }

        if os.path.exists(self.settings_file):
            try:
                with open(self.settings_file, 'r') as f:
                    loaded = json.load(f)
                    default_settings.update(loaded)
            except Exception as e:
                print(f"Error loading currency settings: {e}")

        return default_settings

    def _save_settings(self):
        """Save settings to file"""
        try:
            with open(self.settings_file, 'w') as f:
                json.dump(self.settings, f, indent=2)
        except Exception as e:
            print(f"Error saving currency settings: {e}")

    def set_default_currency(self, currency: str):
        """Set default currency"""
        currency = currency.upper()
        if currency in self.settings['available_currencies']:
            self.settings['default_currency'] = currency
            self._save_settings()
            return True
        return False

    def get_default_currency(self) -> str:
        """Get default currency"""
        return self.settings['default_currency']

    def _fetch_exchange_rates(self) -> bool:
        """Fetch exchange rates from free API"""
        try:
            # Use exchangerate-api.com (free tier: 1500 requests/month)
            # Alternative: frankfurter.app (no key needed, EU-based)
            url = "https://api.frankfurter.app/latest?from=USD"

            response = requests.get(url, timeout=5)
            if response.status_code == 200:
                data = response.json()
                self.rates_cache = data.get('rates', {})
                self.rates_cache['USD'] = 1.0  # Base currency
                self.last_update = datetime.now()
                return True
        except Exception as e:
            print(f"Error fetching exchange rates: {e}")

        # Fallback to hardcoded rates if API fails
        if not self.rates_cache:
            self.rates_cache = {
                'USD': 1.0,
                'CAD': 1.36,  # Approximate rates as fallback
                'EUR': 0.92,
                'GBP': 0.79,
                'AUD': 1.52,
                'JPY': 149.50
            }
            self.last_update = datetime.now()

        return False

    def _should_update_rates(self) -> bool:
        """Check if rates need updating (every 12 hours)"""
        if not self.last_update:
            return True

        time_since_update = datetime.now() - self.last_update
        return time_since_update > timedelta(hours=12)

    def get_exchange_rate(self, from_currency: str = 'USD',
                         to_currency: str = None) -> float:
        """Get exchange rate from USD to target currency"""
        if to_currency is None:
            to_currency = self.settings['default_currency']

        to_currency = to_currency.upper()

        # No conversion needed
        if to_currency == 'USD':
            return 1.0

        # Update rates if needed
        if self._should_update_rates():
            self._fetch_exchange_rates()

        return self.rates_cache.get(to_currency, 1.0)

    def convert(self, amount: float, from_currency: str = 'USD',
                to_currency: str = None) -> float:
        """Convert amount from one currency to another"""
        if to_currency is None:
            to_currency = self.settings['default_currency']

        rate = self.get_exchange_rate(from_currency, to_currency)
        return amount * rate

    def format_price(self, usd_amount: float, currency: str = None,
                    include_symbol: bool = True) -> str:
        """Format price in target currency with symbol"""
        if currency is None:
            currency = self.settings['default_currency']

        converted = self.convert(usd_amount, 'USD', currency)

        # Currency symbols
        symbols = {
            'USD': '$',
            'CAD': 'C$',
            'EUR': '€',
            'GBP': '£',
            'AUD': 'A$',
            'JPY': '¥'
        }

        if include_symbol:
            symbol = symbols.get(currency, currency + ' ')
            return f"{symbol}{converted:,.2f}"
        else:
            return f"{converted:,.2f}"

    def get_currency_info(self) -> Dict:
        """Get current currency info"""
        currency = self.settings['default_currency']
        rate = self.get_exchange_rate('USD', currency)

        return {
            'currency': currency,
            'rate': rate,
            'last_update': self.last_update.strftime('%Y-%m-%d %H:%M') if self.last_update else 'Never',
            'is_live': (datetime.now() - self.last_update).total_seconds() < 43200 if self.last_update else False
        }

    def format_dual_currency(self, usd_amount: float) -> str:
        """Format showing both USD and converted currency"""
        currency = self.settings['default_currency']

        if currency == 'USD':
            return f"${usd_amount:,.2f}"

        converted = self.convert(usd_amount, 'USD', currency)
        symbols = {
            'USD': '$',
            'CAD': 'C$',
            'EUR': '€',
            'GBP': '£',
            'AUD': 'A$',
            'JPY': '¥'
        }

        symbol = symbols.get(currency, currency + ' ')
        return f"{symbol}{converted:,.2f} (${usd_amount:,.2f} USD)"
