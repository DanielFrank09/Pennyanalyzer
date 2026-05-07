import openai
from typing import Dict, Optional
import json
import time
import config

class GPTAnalyzer:
    """Use GPT for sentiment analysis and pattern recognition"""

    def __init__(self):
        openai.api_key = config.OPENAI_API_KEY
        self.client = openai.OpenAI(api_key=config.OPENAI_API_KEY)

    def analyze_stock(self, symbol: str, stock_info: Dict, technical_signals: Dict,
                     prediction_data: Dict) -> Dict:
        """
        Use GPT to analyze stock with all available data
        Returns analysis with risk score, opportunity score, and reasoning
        """

        # Prepare context for GPT
        context = self._prepare_context(symbol, stock_info, technical_signals, prediction_data)

        prompt = f"""You are an expert stock analyst specializing in penny stocks and high-growth opportunities.

Analyze this stock and provide a JSON response with the following structure:
{{
    "opportunity_score": <float 0-100>,
    "risk_score": <float 0-100>,
    "time_horizon": "<short|medium|long>",
    "key_signals": ["signal1", "signal2", ...],
    "concerns": ["concern1", "concern2", ...],
    "recommendation": "<strong_buy|buy|hold|sell|strong_sell>",
    "reasoning": "<2-3 sentence explanation>",
    "profit_potential": "<low|medium|high|very_high>"
}}

Stock Data:
{context}

Focus on:
1. Speed to profit (we want FAST gains)
2. Technical momentum and breakout patterns
3. Volume surge indicators
4. Risk vs reward ratio
5. Predicted price movement

Respond ONLY with valid JSON, no other text."""

        # Retry logic for rate limiting
        max_retries = 3
        retry_delay = 2

        for attempt in range(max_retries):
            try:
                response = self.client.chat.completions.create(
                    model=config.GPT_MODEL,
                    messages=[
                        {"role": "system", "content": "You are a quantitative stock analyst. Always respond with valid JSON only."},
                        {"role": "user", "content": prompt}
                    ],
                    temperature=config.GPT_TEMPERATURE,
                    max_tokens=config.GPT_MAX_TOKENS,
                    response_format={"type": "json_object"}
                )

                result = json.loads(response.choices[0].message.content)
                return result

            except openai.RateLimitError as e:
                if attempt < max_retries - 1:
                    wait_time = retry_delay * (2 ** attempt)
                    print(f"Rate limit hit for {symbol}, waiting {wait_time}s... (attempt {attempt + 1}/{max_retries})")
                    time.sleep(wait_time)
                else:
                    print(f"Rate limit exceeded for {symbol}, using fallback analysis")
                    return self._fallback_analysis(technical_signals, prediction_data)

            except Exception as e:
                print(f"GPT analysis error for {symbol}: {e}")
                return self._fallback_analysis(technical_signals, prediction_data)

    def _prepare_context(self, symbol: str, stock_info: Dict,
                        technical_signals: Dict, prediction_data: Dict) -> str:
        """Prepare context string for GPT"""

        context = f"""
Symbol: {symbol}
Name: {stock_info.get('name', 'N/A')}
Current Price: ${stock_info.get('price', 0):.2f}
Volume: {stock_info.get('volume', 0):,}
Market Cap: ${stock_info.get('market_cap', 0):,}
Sector: {stock_info.get('sector', 'Unknown')}

Technical Signals:
- Overall Signal: {technical_signals.get('overall_signal', 0):.2f}
- RSI Signal: {technical_signals.get('rsi_signal', 0):.2f}
- MACD Signal: {technical_signals.get('macd_signal', 0):.2f}
- Moving Average Signal: {technical_signals.get('ma_signal', 0):.2f}
- Volume Signal: {technical_signals.get('volume_signal', 0):.2f}
- Momentum Signal: {technical_signals.get('momentum_signal', 0):.2f}

Price Predictions:
- 7-Day Expected Return: {prediction_data.get('expected_return_7d', 0)*100:.2f}%
- 30-Day Expected Return: {prediction_data.get('expected_return_30d', 0)*100:.2f}%
- Max Predicted Gain: {prediction_data.get('max_predicted_gain', 0)*100:.2f}%
- Trend: {prediction_data.get('prediction_trend', 'neutral')}
"""
        return context

    def _fallback_analysis(self, technical_signals: Dict, prediction_data: Dict) -> Dict:
        """Fallback analysis if GPT fails"""

        overall_signal = technical_signals.get('overall_signal', 0)
        expected_return = prediction_data.get('expected_return_30d', 0)

        # Calculate opportunity score
        opportunity_score = (
            (overall_signal + 1) * 25 +  # Technical signals (0-50)
            (expected_return * 100)       # Predicted returns (0-50+)
        )
        opportunity_score = max(0, min(100, opportunity_score))

        # Calculate risk score (inverse of confidence and volatility)
        risk_score = 50.0  # Default medium risk

        # Determine recommendation
        if opportunity_score > 70 and overall_signal > 0.5:
            recommendation = "strong_buy"
            profit_potential = "very_high"
        elif opportunity_score > 50 and overall_signal > 0:
            recommendation = "buy"
            profit_potential = "high"
        elif opportunity_score > 30:
            recommendation = "hold"
            profit_potential = "medium"
        else:
            recommendation = "sell"
            profit_potential = "low"

        return {
            "opportunity_score": opportunity_score,
            "risk_score": risk_score,
            "time_horizon": "short",
            "key_signals": ["Technical momentum", "Price prediction"],
            "concerns": ["Volatility risk"],
            "recommendation": recommendation,
            "reasoning": "Automated analysis based on technical indicators and price predictions.",
            "profit_potential": profit_potential
        }

    def batch_analyze(self, stocks_data: list) -> list:
        """Analyze multiple stocks (with rate limiting)"""
        results = []

        for i, stock_data in enumerate(stocks_data):
            try:
                # Add delay between requests to avoid rate limits
                if i > 0:
                    time.sleep(1)  # 1 second delay between API calls

                analysis = self.analyze_stock(
                    stock_data['symbol'],
                    stock_data['info'],
                    stock_data['signals'],
                    stock_data['predictions']
                )
                results.append({
                    'symbol': stock_data['symbol'],
                    'analysis': analysis
                })
            except Exception as e:
                print(f"Error analyzing {stock_data.get('symbol', 'unknown')}: {e}")
                continue

        return results
