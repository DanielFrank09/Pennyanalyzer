"""
Portfolio Diversification Analyzer
Analyzes sector exposure, diversification, and portfolio risk
Based on three-fund portfolio concept and diversification principles
"""

import pandas as pd
from typing import Dict, List
from collections import defaultdict


class PortfolioAnalyzer:
    """Analyze portfolio diversification and sector exposure"""

    def __init__(self):
        self.sector_weights = {}
        self.industry_weights = {}

    def analyze_diversification(self, stocks: List[Dict]) -> Dict:
        """
        Analyze portfolio diversification across sectors and industries
        Returns diversification metrics and recommendations
        """
        if not stocks:
            return self._empty_portfolio()

        # Calculate sector distribution
        sector_distribution = self._calculate_sector_distribution(stocks)
        industry_distribution = self._calculate_industry_distribution(stocks)

        # Calculate diversification score
        diversification_score = self._calculate_diversification_score(
            sector_distribution, industry_distribution
        )

        # Identify concentration risks
        concentration_risks = self._identify_concentration_risks(
            sector_distribution, industry_distribution
        )

        # Generate recommendations
        recommendations = self._generate_diversification_recommendations(
            sector_distribution, concentration_risks, len(stocks)
        )

        return {
            'sector_distribution': sector_distribution,
            'industry_distribution': industry_distribution,
            'diversification_score': diversification_score,
            'concentration_risks': concentration_risks,
            'recommendations': recommendations,
            'total_stocks': len(stocks)
        }

    def _calculate_sector_distribution(self, stocks: List[Dict]) -> Dict:
        """Calculate percentage distribution across sectors"""
        sector_counts = defaultdict(int)
        sector_scores = defaultdict(float)

        for stock in stocks:
            info = stock.get('info', {})
            sector = info.get('sector', 'Unknown')
            composite_score = stock.get('composite_score', 0)

            sector_counts[sector] += 1
            sector_scores[sector] += composite_score

        total_stocks = len(stocks)
        distribution = {}

        for sector, count in sector_counts.items():
            percentage = (count / total_stocks) * 100
            avg_score = sector_scores[sector] / count

            distribution[sector] = {
                'count': count,
                'percentage': percentage,
                'avg_score': avg_score
            }

        # Sort by count descending
        return dict(sorted(distribution.items(), key=lambda x: x[1]['count'], reverse=True))

    def _calculate_industry_distribution(self, stocks: List[Dict]) -> Dict:
        """Calculate percentage distribution across industries"""
        industry_counts = defaultdict(int)

        for stock in stocks:
            info = stock.get('info', {})
            industry = info.get('industry', 'Unknown')
            industry_counts[industry] += 1

        total_stocks = len(stocks)
        distribution = {}

        for industry, count in industry_counts.items():
            percentage = (count / total_stocks) * 100
            distribution[industry] = {
                'count': count,
                'percentage': percentage
            }

        return dict(sorted(distribution.items(), key=lambda x: x[1]['count'], reverse=True))

    def _calculate_diversification_score(self, sector_dist: Dict, industry_dist: Dict) -> float:
        """
        Calculate diversification score (0-100)
        Higher score = better diversification

        Based on:
        - Number of sectors (more is better, up to a point)
        - Balance across sectors (even distribution is better)
        - Concentration risk (penalty for over-concentration)
        """
        if not sector_dist:
            return 0

        num_sectors = len(sector_dist)
        num_industries = len(industry_dist)

        # Sector diversity score (0-40 points)
        # Ideal: 5-8 sectors
        if num_sectors >= 5:
            sector_diversity = min(40, num_sectors * 5)
        else:
            sector_diversity = num_sectors * 8

        # Balance score (0-40 points)
        # Measure how evenly distributed stocks are across sectors
        percentages = [s['percentage'] for s in sector_dist.values()]
        ideal_percentage = 100 / num_sectors
        balance_deviation = sum(abs(p - ideal_percentage) for p in percentages) / len(percentages)
        balance_score = max(0, 40 - balance_deviation)

        # Concentration penalty (0-20 points)
        # Penalty if any sector has > 40% concentration
        max_concentration = max(s['percentage'] for s in sector_dist.values())
        if max_concentration > 40:
            concentration_score = max(0, 20 - (max_concentration - 40))
        else:
            concentration_score = 20

        total_score = sector_diversity + balance_score + concentration_score

        return min(100, total_score)

    def _identify_concentration_risks(self, sector_dist: Dict, industry_dist: Dict) -> List[str]:
        """Identify concentration risks in the portfolio"""
        risks = []

        # Check sector concentration
        for sector, data in sector_dist.items():
            if data['percentage'] > 50:
                risks.append(f"CRITICAL: {sector} sector over-concentrated ({data['percentage']:.1f}%)")
            elif data['percentage'] > 40:
                risks.append(f"WARNING: {sector} sector highly concentrated ({data['percentage']:.1f}%)")
            elif data['percentage'] > 30:
                risks.append(f"CAUTION: {sector} sector moderately concentrated ({data['percentage']:.1f}%)")

        # Check for lack of diversification
        if len(sector_dist) < 3:
            risks.append(f"WARNING: Only {len(sector_dist)} sectors - insufficient diversification")

        # Check industry concentration
        for industry, data in list(industry_dist.items())[:3]:  # Top 3 industries
            if data['percentage'] > 30:
                risks.append(f"CAUTION: {industry} industry concentrated ({data['percentage']:.1f}%)")

        return risks if risks else ["No significant concentration risks detected"]

    def _generate_diversification_recommendations(self, sector_dist: Dict,
                                                  concentration_risks: List[str],
                                                  total_stocks: int) -> List[str]:
        """Generate actionable diversification recommendations"""
        recommendations = []

        # Based on three-fund portfolio concept adapted for stocks
        if len(sector_dist) < 5:
            recommendations.append(
                "DIVERSIFY: Add stocks from different sectors (target: 5-8 sectors)"
            )

        # Identify overweight sectors
        for sector, data in sector_dist.items():
            if data['percentage'] > 30:
                recommendations.append(
                    f"REBALANCE: Reduce {sector} exposure (currently {data['percentage']:.1f}%, target: <30%)"
                )

        # Identify underrepresented sectors
        key_sectors = ['Technology', 'Healthcare', 'Financial Services', 'Consumer Cyclical', 'Energy']
        missing_sectors = [s for s in key_sectors if s not in sector_dist]

        if missing_sectors:
            recommendations.append(
                f"EXPAND: Consider adding exposure to {', '.join(missing_sectors[:3])}"
            )

        # Portfolio size recommendations
        if total_stocks < 5:
            recommendations.append(
                f"SIZE: Portfolio too small ({total_stocks} stocks) - target at least 5-10 stocks for diversification"
            )
        elif total_stocks > 20:
            recommendations.append(
                f"SIZE: Portfolio large ({total_stocks} stocks) - consider consolidating top performers"
            )

        # If well-diversified
        if not recommendations:
            recommendations.append(
                "GOOD: Portfolio is well-diversified across sectors and industries"
            )

        return recommendations

    def _empty_portfolio(self) -> Dict:
        """Return empty portfolio analysis"""
        return {
            'sector_distribution': {},
            'industry_distribution': {},
            'diversification_score': 0,
            'concentration_risks': ["No stocks in portfolio"],
            'recommendations': ["Add stocks to begin portfolio analysis"],
            'total_stocks': 0
        }

    def generate_diversification_report(self, analysis: Dict) -> str:
        """Generate a formatted diversification report"""
        report = []

        report.append("=" * 60)
        report.append("PORTFOLIO DIVERSIFICATION ANALYSIS")
        report.append("=" * 60)

        # Overall score
        score = analysis['diversification_score']
        report.append(f"\nDiversification Score: {score:.1f}/100")

        if score >= 80:
            grade = "EXCELLENT"
        elif score >= 60:
            grade = "GOOD"
        elif score >= 40:
            grade = "FAIR"
        else:
            grade = "POOR"

        report.append(f"Grade: {grade}\n")

        # Sector distribution
        report.append("SECTOR DISTRIBUTION:")
        report.append("-" * 60)

        sector_dist = analysis['sector_distribution']
        for sector, data in sector_dist.items():
            bar = "█" * int(data['percentage'] / 2)  # Visual bar chart
            report.append(
                f"{sector:30} | {data['count']:2} stocks | {data['percentage']:5.1f}% | Avg Score: {data['avg_score']:4.1f} | {bar}"
            )

        # Concentration risks
        report.append("\nCONCENTRATION RISKS:")
        report.append("-" * 60)
        for risk in analysis['concentration_risks']:
            report.append(f"  • {risk}")

        # Recommendations
        report.append("\nRECOMMENDATIONS:")
        report.append("-" * 60)
        for i, rec in enumerate(analysis['recommendations'], 1):
            report.append(f"  {i}. {rec}")

        report.append("\n" + "=" * 60)

        return "\n".join(report)

    def compare_with_benchmark(self, sector_dist: Dict) -> Dict:
        """
        Compare portfolio sector distribution with S&P 500 benchmark
        S&P 500 approximate sector weights (2024)
        """
        sp500_weights = {
            'Technology': 28.5,
            'Financial Services': 13.0,
            'Healthcare': 12.5,
            'Consumer Cyclical': 11.0,
            'Communication Services': 9.0,
            'Industrials': 8.5,
            'Consumer Defensive': 6.5,
            'Energy': 4.0,
            'Real Estate': 2.5,
            'Basic Materials': 2.0,
            'Utilities': 2.5
        }

        comparison = {}

        for sector in set(list(sector_dist.keys()) + list(sp500_weights.keys())):
            portfolio_weight = sector_dist.get(sector, {}).get('percentage', 0)
            benchmark_weight = sp500_weights.get(sector, 0)
            difference = portfolio_weight - benchmark_weight

            comparison[sector] = {
                'portfolio': portfolio_weight,
                'benchmark': benchmark_weight,
                'difference': difference,
                'status': 'Overweight' if difference > 5 else 'Underweight' if difference < -5 else 'Aligned'
            }

        return comparison
