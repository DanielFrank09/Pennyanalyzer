import numpy as np
import pandas as pd
from typing import Optional, Tuple, Dict
import config

class TimesFMPredictor:
    """Use TimesFM for time series forecasting"""

    def __init__(self):
        self.model = None
        self._initialize_model()

    def _initialize_model(self):
        """Initialize TimesFM model"""
        try:
            # TimesFM is Google's time series foundation model
            # Note: You'll need to install and configure timesfm properly
            import timesfm

            self.model = timesfm.TimesFm(
                context_len=config.TIMESFM_CONTEXT_LENGTH,
                horizon_len=config.TIMESFM_HORIZON_LENGTH,
                input_patch_len=32,
                output_patch_len=128,
                num_layers=20,
                model_dims=1280,
            )
            print("TimesFM model initialized successfully")
        except ImportError:
            print("Warning: TimesFM not available. Using fallback prediction method.")
            self.model = None
        except Exception as e:
            print(f"Warning: Could not initialize TimesFM: {e}")
            self.model = None

    def predict_price(self, df: pd.DataFrame, horizon: int = 30) -> Optional[Tuple[np.ndarray, float]]:
        """
        Predict future prices using TimesFM or fallback method

        Returns:
            Tuple of (predictions, confidence_score)
        """
        if df is None or df.empty:
            return None, 0.0

        if self.model is not None:
            return self._predict_with_timesfm(df, horizon)
        else:
            return self._predict_with_fallback(df, horizon)

    def _predict_with_timesfm(self, df: pd.DataFrame, horizon: int) -> Tuple[np.ndarray, float]:
        """Use actual TimesFM model for prediction"""
        try:
            # Prepare input data
            prices = df['Close'].values[-config.TIMESFM_CONTEXT_LENGTH:]

            # TimesFM expects specific input format
            frequency_input = [0]  # Daily frequency

            # Generate forecast
            forecast = self.model.forecast(
                inputs=[prices],
                freq=frequency_input,
            )

            predictions = forecast[0][:horizon]

            # Calculate confidence based on historical volatility
            volatility = df['Close'].pct_change().std()
            confidence = max(0.0, 1.0 - (volatility * 10))

            return predictions, confidence

        except Exception as e:
            print(f"TimesFM prediction error: {e}")
            return self._predict_with_fallback(df, horizon)

    def _predict_with_fallback(self, df: pd.DataFrame, horizon: int) -> Tuple[np.ndarray, float]:
        """Fallback prediction using moving averages and trend analysis"""
        prices = df['Close'].values

        # Calculate trend using linear regression
        x = np.arange(len(prices))
        z = np.polyfit(x[-30:], prices[-30:], 1)  # Linear fit on last 30 days
        trend = z[0]

        # Calculate momentum
        momentum = (prices[-1] - prices[-5]) / prices[-5] if len(prices) >= 5 else 0

        # Generate predictions
        last_price = prices[-1]
        predictions = []

        for i in range(1, horizon + 1):
            # Combine trend and momentum with decay
            momentum_factor = momentum * (0.95 ** i)
            trend_factor = trend * i

            predicted_price = last_price + trend_factor + (last_price * momentum_factor)
            predictions.append(predicted_price)

        predictions = np.array(predictions)

        # Calculate confidence based on R-squared of trend
        residuals = prices[-30:] - np.polyval(z, x[-30:])
        ss_res = np.sum(residuals**2)
        ss_tot = np.sum((prices[-30:] - np.mean(prices[-30:]))**2)
        r_squared = 1 - (ss_res / ss_tot) if ss_tot != 0 else 0

        confidence = max(0.0, min(1.0, r_squared))

        return predictions, confidence

    def calculate_expected_return(self, df: pd.DataFrame, predictions: np.ndarray) -> Dict:
        """Calculate expected returns from predictions"""
        if predictions is None or len(predictions) == 0:
            return {
                'expected_return_7d': 0.0,
                'expected_return_30d': 0.0,
                'max_predicted_gain': 0.0,
                'prediction_trend': 'neutral'
            }

        current_price = df['Close'].iloc[-1]

        # Expected returns at different time horizons
        return_7d = (predictions[6] - current_price) / current_price if len(predictions) >= 7 else 0.0
        return_30d = (predictions[-1] - current_price) / current_price

        # Maximum predicted gain
        max_price = np.max(predictions)
        max_gain = (max_price - current_price) / current_price

        # Overall trend
        if return_30d > 0.1:
            trend = 'bullish'
        elif return_30d < -0.1:
            trend = 'bearish'
        else:
            trend = 'neutral'

        return {
            'expected_return_7d': return_7d,
            'expected_return_30d': return_30d,
            'max_predicted_gain': max_gain,
            'prediction_trend': trend,
            'predicted_price_7d': predictions[6] if len(predictions) >= 7 else current_price,
            'predicted_price_30d': predictions[-1],
        }
