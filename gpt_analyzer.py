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
                     prediction_data: Dict, fundamentals: Dict = None) -> Dict:
        """
        Use GPT to analyze stock with all available data including fundamentals
        Returns analysis with risk score, opportunity score, and reasoning
        """

        # Prepare context for GPT
        context = self._prepare_context(symbol, stock_info, technical_signals, prediction_data, fundamentals)

        prompt = f"""You are an expert stock analyst combining technical analysis, fundamental analysis, and quantitative methods.

Analyze this stock comprehensively and provide a JSON response with the following structure:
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

Analysis Framework (Prioritize in this order):
1. FUNDAMENTAL HEALTH: Check P/E ratio, debt-to-equity, profit margins, cash flow
   - Red flags: High debt (D/E > 2), negative margins, no cash flow
   - Green flags: Low P/E (<15), positive FCF, strong ROE (>15%)

2. TECHNICAL MOMENTUM: Breakout patterns, volume surges, moving average crossovers
   - Look for confirmation across multiple indicators (RSI, MACD, MA signals)

3. PREDICTED RETURNS: 7-day and 30-day expected returns from time series model
   - Weight short-term predictions more heavily for penny stocks

4. RISK ASSESSMENT: Volatility, distance from 52W high, sector risk, penny stock risks
   - Penny stocks near 52W high = very risky (likely pullback)
   - High debt + low fundamentals = avoid or high risk rating

5. VALUE vs GROWTH: Balance between undervalued (low P/E, P/S) and growth potential
   - Best opportunities combine both value AND growth

CRITICAL RULES:
- Penny stocks are VOLATILE - be conservative with risk scores
- Strong fundamentals reduce risk significantly
- Never recommend stocks with D/E > 3 as "strong_buy"
- Prefer stocks with both technical AND fundamental alignment
- Distance from 52W high matters: <10% = risky, >30% = safer entry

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
                        technical_signals: Dict, prediction_data: Dict, fundamentals: Dict = None) -> str:
        """Prepare comprehensive context string for GPT including fundamentals"""

        # Basic info
        context = f"""
Symbol: {symbol}
Name: {stock_info.get('name', 'N/A')}
Current Price: ${stock_info.get('price', 0):.2f}
Volume: {stock_info.get('volume', 0):,} (Avg: {stock_info.get('avg_volume', 0):,})
Market Cap: ${stock_info.get('market_cap', 0):,}
Sector: {stock_info.get('sector', 'Unknown')}
Industry: {stock_info.get('industry', 'Unknown')}

Price Position:
- 52-Week High: ${stock_info.get('fifty_two_week_high', 0):.2f}
- 52-Week Low: ${stock_info.get('fifty_two_week_low', 0):.2f}
- Distance from 52W High: {stock_info.get('distance_from_high', 0):.1f}%
- Distance from 52W Low: {stock_info.get('distance_from_low', 0):.1f}%
"""

        # Add fundamental analysis if available
        if fundamentals:
            val = fundamentals.get('valuation_metrics', {})
            prof = fundamentals.get('profitability_metrics', {})
            health = fundamentals.get('financial_health', {})
            growth = fundamentals.get('growth_metrics', {})

            context += f"""
Fundamental Analysis:
Valuation Metrics:
- P/E Ratio: {val.get('pe_ratio', 'N/A') if val.get('pe_ratio') else 'N/A'}
- P/S Ratio: {val.get('ps_ratio', 'N/A') if val.get('ps_ratio') else 'N/A'}
- P/B Ratio: {val.get('pb_ratio', 'N/A') if val.get('pb_ratio') else 'N/A'}
- PEG Ratio: {val.get('peg_ratio', 'N/A') if val.get('peg_ratio') else 'N/A'}
- Value Grade: {fundamentals.get('value_grade', 'N/A')}

Profitability:
- Profit Margin: {prof.get('profit_margin', 'N/A') if prof.get('profit_margin') else 'N/A'}
- Operating Margin: {prof.get('operating_margin', 'N/A') if prof.get('operating_margin') else 'N/A'}
- ROE: {prof.get('roe', 'N/A') if prof.get('roe') else 'N/A'}
- ROA: {prof.get('roa', 'N/A') if prof.get('roa') else 'N/A'}

Financial Health:
- Debt-to-Equity: {health.get('debt_to_equity', 'N/A') if health.get('debt_to_equity') is not None else 'N/A'}
- Current Ratio: {health.get('current_ratio', 'N/A') if health.get('current_ratio') else 'N/A'}
- Free Cash Flow: ${health.get('free_cash_flow', 0):,} if health.get('free_cash_flow') else 'N/A'

Growth:
- Revenue Growth: {growth.get('revenue_growth', 'N/A') if growth.get('revenue_growth') else 'N/A'}
- Earnings Growth: {growth.get('earnings_growth', 'N/A') if growth.get('earnings_growth') else 'N/A'}
- Growth Grade: {fundamentals.get('growth_grade', 'N/A')}

Overall Fundamental Score: {fundamentals.get('fundamental_score', 50):.0f}/100
"""

        # Technical signals
        context += f"""
Technical Signals:
- Overall Signal: {technical_signals.get('overall_signal', 0):.2f}
- RSI Signal: {technical_signals.get('rsi_signal', 0):.2f}
- MACD Signal: {technical_signals.get('macd_signal', 0):.2f}
- Moving Average Signal: {technical_signals.get('ma_signal', 0):.2f}
- Volume Signal: {technical_signals.get('volume_signal', 0):.2f}
- Momentum Signal: {technical_signals.get('momentum_signal', 0):.2f}

Price Predictions (TimesFM Model):
- 7-Day Expected Return: {prediction_data.get('expected_return_7d', 0)*100:.2f}%
- 30-Day Expected Return: {prediction_data.get('expected_return_30d', 0)*100:.2f}%
- Max Predicted Gain: {prediction_data.get('max_predicted_gain', 0)*100:.2f}%
- Prediction Trend: {prediction_data.get('prediction_trend', 'neutral')}
- Model Confidence: {prediction_data.get('confidence', 0):.2f}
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
