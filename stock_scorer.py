import pandas as pd
from typing import Dict, List
import numpy as np


class StockScorer:
    """Score and rank stocks for fastest profit potential with fundamental analysis"""

    def __init__(self):
        pass

    def calculate_composite_score(self, stock_data: Dict) -> float:
        """
        Calculate composite score for fastest profit potential with fundamental analysis

        Weights:
        - GPT opportunity score: 25%
        - Technical signals: 20%
        - Predicted returns: 20%
        - Fundamental analysis: 20%
        - Volume/momentum: 10%
        - Risk-adjusted: 5%
        """

        gpt_analysis = stock_data.get('gpt_analysis', {})
        technical_signals = stock_data.get('technical_signals', {})
        predictions = stock_data.get('predictions', {})
        fundamentals = stock_data.get('fundamentals', {})
        info = stock_data.get('info', {})

        # GPT Opportunity Score (0-100) - 25%
        gpt_score = gpt_analysis.get('opportunity_score', 0) * 0.25

        # Technical Signals Score (normalize -1 to 1 → 0 to 100) - 20%
        technical_score = (technical_signals.get('overall_signal', 0) + 1) * 50 * 0.20

        # Prediction Score (based on expected returns) - 20%
        return_7d = predictions.get('expected_return_7d', 0)
        return_30d = predictions.get('expected_return_30d', 0)

        # Weight short-term returns more for "fastest profit"
        prediction_score = (return_7d * 100 * 0.7 + return_30d * 100 * 0.3) * 0.20
        prediction_score = max(0, prediction_score)  # No negative scores

        # Fundamental Analysis Score (0-100) - 20%
        fundamental_score = fundamentals.get('fundamental_score', 50) * 0.20

        # Volume/Momentum Score - 10%
        volume_signal = technical_signals.get('volume_signal', 0)
        momentum_signal = technical_signals.get('momentum_signal', 0)
        volume_momentum_score = ((volume_signal + momentum_signal + 2) / 4) * 100 * 0.10

        # Risk adjustment (lower risk = higher score) - 5%
        risk_score = gpt_analysis.get('risk_score', 50)
        risk_adjusted_score = (100 - risk_score) * 0.05

        # Composite score
        composite = (
            gpt_score +
            technical_score +
            prediction_score +
            fundamental_score +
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

        # Penalty for stocks near 52-week high (risky for penny stocks!)
        distance_from_high = info.get('distance_from_high')
        if distance_from_high is not None:
            if distance_from_high < 5:  # Within 5% of 52W high
                composite *= 0.70  # -30% penalty (too risky at top)
            elif distance_from_high < 10:  # Within 10% of 52W high
                composite *= 0.85  # -15% penalty
            elif distance_from_high < 15:  # Within 15% of 52W high
                composite *= 0.95  # -5% penalty

        # Bonus for strong fundamentals + technical alignment
        if fundamental_score > 70 and technical_score > 15:
            composite *= 1.10  # 10% bonus for aligned signals

        # Bonus for value + growth combination
        value_grade = fundamentals.get('value_grade', 'N/A')
        growth_grade = fundamentals.get('growth_grade', 'N/A')
        if value_grade in ['A', 'A+', 'B'] and growth_grade in ['A', 'A+', 'B']:
            composite *= 1.15  # 15% bonus for value + growth

        # Warning for poor financial health
        financial_health = fundamentals.get('financial_health', {})
        debt_to_equity = financial_health.get('debt_to_equity')
        if debt_to_equity and debt_to_equity > 2.0:
            composite *= 0.85  # -15% penalty for high debt

        return min(composite, 100)  # Cap at 100

    def rank_stocks(self, analyzed_stocks: List[Dict]) -> List[Dict]:
        """Rank stocks by composite score"""

        for stock in analyzed_stocks:
            stock['composite_score'] = self.calculate_composite_score(stock)

        # Sort by composite score (descending)
        ranked = sorted(analyzed_stocks, key=lambda x: x['composite_score'], reverse=True)

        return ranked

    def generate_report(self, ranked_stocks: List[Dict], top_n: int = 10) -> pd.DataFrame:
        """Generate a comprehensive report DataFrame with fundamentals"""

        report_data = []

        for stock in ranked_stocks[:top_n]:
            info = stock.get('info', {})
            gpt = stock.get('gpt_analysis', {})
            pred = stock.get('predictions', {})
            fundamentals = stock.get('fundamentals', {})

            # Format P/E ratio
            pe_ratio = info.get('pe_ratio')
            pe_str = f"{pe_ratio:.1f}" if pe_ratio and pe_ratio > 0 else "N/A"

            # Format fundamental score
            fund_score = fundamentals.get('fundamental_score', 0)

            report_data.append({
                'Symbol': stock.get('symbol', 'N/A'),
                'Name': info.get('name', 'N/A')[:30],  # Truncate long names
                'Price': f"${info.get('price', 0):.2f}",
                'Score': f"{stock.get('composite_score', 0):.1f}",
                'P/E': pe_str,
                'Fund Score': f"{fund_score:.0f}",
                'Value': fundamentals.get('value_grade', 'N/A'),
                'Growth': fundamentals.get('growth_grade', 'N/A'),
                'Recommendation': gpt.get('recommendation', 'N/A').upper()[:10],
                'Profit Potential': gpt.get('profit_potential', 'N/A').upper(),
                '7D Return': f"{pred.get('expected_return_7d', 0)*100:.1f}%",
                '30D Return': f"{pred.get('expected_return_30d', 0)*100:.1f}%",
                'Risk': f"{gpt.get('risk_score', 0):.0f}",
                'Sector': info.get('sector', 'Unknown')[:15],
                'Reasoning': gpt.get('reasoning', 'N/A')[:100]
            })

        df = pd.DataFrame(report_data)
        return df

    def export_results(self, df: pd.DataFrame, filename: str = 'stock_analysis_results.csv'):
        """Export results to CSV"""
        df.to_csv(filename, index=False)
        print(f"Results exported to {filename}")
