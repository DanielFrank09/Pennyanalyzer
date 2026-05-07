import pandas as pd
import numpy as np
from typing import Dict
from ta.momentum import RSIIndicator, StochasticOscillator
from ta.trend import MACD, EMAIndicator, SMAIndicator
from ta.volatility import BollingerBands, AverageTrueRange
from ta.volume import OnBalanceVolumeIndicator, VolumeWeightedAveragePrice
import config

class TechnicalAnalyzer:
    """Calculate technical indicators and generate signals"""

    def __init__(self):
        pass

    def add_indicators(self, df: pd.DataFrame) -> pd.DataFrame:
        """Add all technical indicators to dataframe"""
        if df is None or df.empty:
            return df

        df = df.copy()

        # Momentum Indicators
        df = self._add_rsi(df)
        df = self._add_stochastic(df)

        # Trend Indicators
        df = self._add_macd(df)
        df = self._add_ema(df)
        df = self._add_sma(df)

        # Volatility Indicators
        df = self._add_bollinger_bands(df)
        df = self._add_atr(df)

        # Volume Indicators
        df = self._add_obv(df)

        # Custom Indicators
        df = self._add_price_momentum(df)
        df = self._add_volume_momentum(df)

        return df

    def _add_rsi(self, df: pd.DataFrame) -> pd.DataFrame:
        """Relative Strength Index"""
        rsi = RSIIndicator(close=df['Close'], window=config.RSI_PERIOD)
        df['RSI'] = rsi.rsi()
        return df

    def _add_stochastic(self, df: pd.DataFrame) -> pd.DataFrame:
        """Stochastic Oscillator"""
        stoch = StochasticOscillator(
            high=df['High'],
            low=df['Low'],
            close=df['Close'],
            window=14,
            smooth_window=3
        )
        df['Stoch_K'] = stoch.stoch()
        df['Stoch_D'] = stoch.stoch_signal()
        return df

    def _add_macd(self, df: pd.DataFrame) -> pd.DataFrame:
        """MACD Indicator"""
        macd = MACD(
            close=df['Close'],
            window_fast=config.MACD_FAST,
            window_slow=config.MACD_SLOW,
            window_sign=config.MACD_SIGNAL
        )
        df['MACD'] = macd.macd()
        df['MACD_Signal'] = macd.macd_signal()
        df['MACD_Diff'] = macd.macd_diff()
        return df

    def _add_ema(self, df: pd.DataFrame) -> pd.DataFrame:
        """Exponential Moving Averages"""
        for period in [9, 21, 50]:
            ema = EMAIndicator(close=df['Close'], window=period)
            df[f'EMA_{period}'] = ema.ema_indicator()
        return df

    def _add_sma(self, df: pd.DataFrame) -> pd.DataFrame:
        """Simple Moving Averages"""
        for period in [20, 50, 200]:
            sma = SMAIndicator(close=df['Close'], window=period)
            df[f'SMA_{period}'] = sma.sma_indicator()
        return df

    def _add_bollinger_bands(self, df: pd.DataFrame) -> pd.DataFrame:
        """Bollinger Bands"""
        bb = BollingerBands(
            close=df['Close'],
            window=config.BB_PERIOD,
            window_dev=config.BB_STD
        )
        df['BB_High'] = bb.bollinger_hband()
        df['BB_Mid'] = bb.bollinger_mavg()
        df['BB_Low'] = bb.bollinger_lband()
        df['BB_Width'] = bb.bollinger_wband()
        return df

    def _add_atr(self, df: pd.DataFrame) -> pd.DataFrame:
        """Average True Range"""
        atr = AverageTrueRange(
            high=df['High'],
            low=df['Low'],
            close=df['Close'],
            window=14
        )
        df['ATR'] = atr.average_true_range()
        return df

    def _add_obv(self, df: pd.DataFrame) -> pd.DataFrame:
        """On Balance Volume"""
        obv = OnBalanceVolumeIndicator(close=df['Close'], volume=df['Volume'])
        df['OBV'] = obv.on_balance_volume()
        return df

    def _add_price_momentum(self, df: pd.DataFrame) -> pd.DataFrame:
        """Price momentum over various periods"""
        df['Momentum_1d'] = df['Close'].pct_change(1)
        df['Momentum_5d'] = df['Close'].pct_change(5)
        df['Momentum_10d'] = df['Close'].pct_change(10)
        df['Momentum_20d'] = df['Close'].pct_change(20)
        return df

    def _add_volume_momentum(self, df: pd.DataFrame) -> pd.DataFrame:
        """Volume momentum"""
        df['Volume_SMA_20'] = df['Volume'].rolling(window=20).mean()
        df['Volume_Ratio'] = df['Volume'] / df['Volume_SMA_20']
        return df

    def generate_signals(self, df: pd.DataFrame) -> Dict[str, float]:
        """Generate trading signals from indicators"""
        if df is None or df.empty:
            return {}

        latest = df.iloc[-1]
        signals = {}

        # RSI Signal (0-100 scale, looking for oversold/overbought)
        rsi = latest.get('RSI', 50)
        if rsi < 30:
            signals['rsi_signal'] = 1.0  # Oversold - Buy signal
        elif rsi > 70:
            signals['rsi_signal'] = -1.0  # Overbought - Sell signal
        else:
            signals['rsi_signal'] = 0.0

        # MACD Signal
        macd_diff = latest.get('MACD_Diff', 0)
        signals['macd_signal'] = 1.0 if macd_diff > 0 else -1.0

        # Moving Average Crossover
        price = latest.get('Close', 0)
        ema_9 = latest.get('EMA_9', 0)
        ema_21 = latest.get('EMA_21', 0)

        if ema_9 > ema_21 and price > ema_9:
            signals['ma_signal'] = 1.0
        elif ema_9 < ema_21 and price < ema_9:
            signals['ma_signal'] = -1.0
        else:
            signals['ma_signal'] = 0.0

        # Bollinger Bands Signal
        bb_high = latest.get('BB_High', 0)
        bb_low = latest.get('BB_Low', 0)

        if price < bb_low:
            signals['bb_signal'] = 1.0  # Below lower band - potential buy
        elif price > bb_high:
            signals['bb_signal'] = -1.0  # Above upper band - potential sell
        else:
            signals['bb_signal'] = 0.0

        # Volume Signal
        volume_ratio = latest.get('Volume_Ratio', 1.0)
        signals['volume_signal'] = min(volume_ratio / 2.0, 1.0)  # Normalize to 0-1

        # Momentum Signal
        momentum_5d = latest.get('Momentum_5d', 0)
        signals['momentum_signal'] = np.clip(momentum_5d * 10, -1, 1)

        # Overall Signal (weighted average)
        weights = {
            'rsi_signal': 0.2,
            'macd_signal': 0.2,
            'ma_signal': 0.2,
            'bb_signal': 0.15,
            'volume_signal': 0.15,
            'momentum_signal': 0.1
        }

        overall_signal = sum(signals.get(k, 0) * v for k, v in weights.items())
        signals['overall_signal'] = overall_signal

        return signals
