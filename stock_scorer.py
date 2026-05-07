import pandas as pd
from typing import Dict, List
import numpy as np

class StockScorer:
    """Score and rank stocks for fastest profit potential"""

    def __init__(self):
        pass

    def calculate_composite_score(self, stock_data: Dict) -> float:
        """
        Calculate composite score for fastest profit potential

        Weights:
        - GPT opportunity score: 30%
        - Technical signals: 25%
        - Predicted returns: 25%
        - Volume/momentum: 15%
        - Risk-adjusted: 5%
        """

        gpt_analysis = stock_data.get('gpt_analysis', {})
        technical_signals = stock_data.get('technical_signals', {})
        predictions = stock_data.get('predictions', {})
        info = stock_data.get('info', {})

        # GPT Opportunity Score (0-100)
        gpt_score = gpt_analysis.get('opportunity_score', 0) * 0.3

        # Technical Signals Score (normalize -1 to 1 → 0 to 100)
        technical_score = (technical_signals.get('overall_signal', 0) + 1) * 50 * 0.25

        # Prediction Score (based on expected returns)
        return_7d = predictions.get('expected_return_7d', 0)
        return_30d = predictions.get('expected_return_30d', 0)

        # Weight short-term returns more for "fastest profit"
        prediction_score = (return_7d * 100 * 0.7 + return_30d * 100 * 0.3) * 0.25
        prediction_score = max(0, prediction_score)  # No negative scores

        # Volume/Momentum Score
        volume_signal = technical_signals.get('volume_signal', 0)
        momentum_signal = technical_signals.get('momentum_signal', 0)
        volume_momentum_score = ((volume_signal + momentum_signal + 2) / 4) * 100 * 0.15

        # Risk adjustment (lower risk = higher score)
        risk_score = gpt_analysis.get('risk_score', 50)
        risk_adjusted_score = (100 - risk_score) * 0.05

        # Composite score
        composite = (
            gpt_score +
            technical_score +
            prediction_score +
            volume_momentum_score +
            risk_adjusted_score
        )

        # Bonus multipliers
        if gpt_analysis.get('profit_potential') == 'very_high':
            composite *= 1.2
        elif gpt_analysis.get('profit_potential') == 'high':
            composite *= 1.1

        if gpt_analysis.get('recommendation') == 'strong_buy':
            composite *= 1.15

        # NEW: Penalty for stocks near 52-week high (risky!)
        distance_from_high = info.get('distance_from_high')
        if distance_from_high is not None:
            if distance_from_high < 5:  # Within 5% of 52W high
                composite *= 0.70  # -30% penalty (too risky at top)
            elif distance_from_high < 10:  # Within 10% of 52W high
                composite *= 0.85  # -15% penalty
            elif distance_from_high < 15:  # Within 15% of 52W high
                composite *= 0.95  # -5% penalty

        return min(composite, 100)  # Cap at 100

    def rank_stocks(self, analyzed_stocks: List[Dict]) -> List[Dict]:
        """Rank stocks by composite score"""

        for stock in analyzed_stocks:
            stock['composite_score'] = self.calculate_composite_score(stock)

        # Sort by composite score (descending)
        ranked = sorted(analyzed_stocks, key=lambda x: x['composite_score'], reverse=True)

        return ranked

    def generate_report(self, ranked_stocks: List[Dict], top_n: int = 10) -> pd.DataFrame:
        """Generate a report DataFrame of top stocks"""

        report_data = []

        for stock in ranked_stocks[:top_n]:
            info = stock.get('info', {})
            gpt = stock.get('gpt_analysis', {})
            pred = stock.get('predictions', {})

            report_data.append({
                'Symbol': stock.get('symbol', 'N/A'),
                'Name': info.get('name', 'N/A'),
                'Price': f"${info.get('price', 0):.2f}",
                'Score': f"{stock.get('composite_score', 0):.1f}",
                'Recommendation': gpt.get('recommendation', 'N/A').upper(),
                'Profit Potential': gpt.get('profit_potential', 'N/A').upper(),
                '7D Return': f"{pred.get('expected_return_7d', 0)*100:.1f}%",
                '30D Return': f"{pred.get('expected_return_30d', 0)*100:.1f}%",
                'Risk Score': f"{gpt.get('risk_score', 0):.0f}",
                'Volume': f"{info.get('volume', 0):,}",
                'Reasoning': gpt.get('reasoning', 'N/A')
            })

        df = pd.DataFrame(report_data)
        return df

    def export_results(self, df: pd.DataFrame, filename: str = 'stock_analysis_results.csv'):
        """Export results to CSV"""
        df.to_csv(filename, index=False)
        print(f"Results exported to {filename}")
