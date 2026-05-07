"""
Fundamental Analysis Module
Analyzes company fundamentals: P/E ratio, P/S ratio, EPS growth, free cash flow,
debt-to-equity, ROE, profit margins, and value investing metrics
"""

import pandas as pd
import numpy as np
from typing import Dict, Optional
import yfinance as yf


class FundamentalAnalyzer:
    """Analyze stock fundamentals for value and growth potential"""

    def __init__(self):
        pass

    def analyze_fundamentals(self, symbol: str, ticker_info: Dict) -> Dict:
        """
        Comprehensive fundamental analysis
        Returns scores and metrics for value investing
        """
        try:
            ticker = yf.Ticker(symbol)

            # Get financial statements
            financials = self._safe_get_financials(ticker)
            balance_sheet = self._safe_get_balance_sheet(ticker)
            cash_flow = self._safe_get_cash_flow(ticker)

            # Calculate fundamental metrics
            fundamentals = {
                'valuation_metrics': self._calculate_valuation_metrics(ticker_info, financials),
                'profitability_metrics': self._calculate_profitability_metrics(ticker_info, financials),
                'financial_health': self._calculate_financial_health(ticker_info, balance_sheet, cash_flow),
                'growth_metrics': self._calculate_growth_metrics(ticker_info, financials),
                'fundamental_score': 0,  # Will be calculated below
                'value_grade': 'N/A',
                'growth_grade': 'N/A'
            }

            # Calculate composite fundamental score
            fundamentals['fundamental_score'] = self._calculate_fundamental_score(fundamentals)
            fundamentals['value_grade'] = self._assign_value_grade(fundamentals)
            fundamentals['growth_grade'] = self._assign_growth_grade(fundamentals)

            return fundamentals

        except Exception as e:
            print(f"Error in fundamental analysis for {symbol}: {e}")
            return self._fallback_fundamentals()

    def _safe_get_financials(self, ticker) -> Optional[pd.DataFrame]:
        """Safely get income statement"""
        try:
            return ticker.financials
        except:
            return None

    def _safe_get_balance_sheet(self, ticker) -> Optional[pd.DataFrame]:
        """Safely get balance sheet"""
        try:
            return ticker.balance_sheet
        except:
            return None

    def _safe_get_cash_flow(self, ticker) -> Optional[pd.DataFrame]:
        """Safely get cash flow statement"""
        try:
            return ticker.cashflow
        except:
            return None

    def _calculate_valuation_metrics(self, info: Dict, financials: Optional[pd.DataFrame]) -> Dict:
        """
        Calculate valuation metrics:
        - P/E Ratio (Price-to-Earnings)
        - P/S Ratio (Price-to-Sales)
        - P/B Ratio (Price-to-Book)
        - PEG Ratio (P/E to Growth)
        """
        metrics = {}

        # P/E Ratio
        pe_ratio = info.get('trailingPE') or info.get('forwardPE')
        metrics['pe_ratio'] = pe_ratio if pe_ratio and pe_ratio > 0 else None

        # P/S Ratio
        ps_ratio = info.get('priceToSalesTrailing12Months')
        metrics['ps_ratio'] = ps_ratio if ps_ratio and ps_ratio > 0 else None

        # P/B Ratio
        pb_ratio = info.get('priceToBook')
        metrics['pb_ratio'] = pb_ratio if pb_ratio and pb_ratio > 0 else None

        # PEG Ratio
        peg_ratio = info.get('pegRatio')
        metrics['peg_ratio'] = peg_ratio if peg_ratio and peg_ratio > 0 else None

        # EV/EBITDA
        ev_ebitda = info.get('enterpriseToEbitda')
        metrics['ev_ebitda'] = ev_ebitda if ev_ebitda and ev_ebitda > 0 else None

        return metrics

    def _calculate_profitability_metrics(self, info: Dict, financials: Optional[pd.DataFrame]) -> Dict:
        """
        Calculate profitability metrics:
        - Profit Margin
        - Operating Margin
        - ROE (Return on Equity)
        - ROA (Return on Assets)
        """
        metrics = {}

        # Profit Margin
        profit_margin = info.get('profitMargins')
        metrics['profit_margin'] = profit_margin if profit_margin else None

        # Operating Margin
        operating_margin = info.get('operatingMargins')
        metrics['operating_margin'] = operating_margin if operating_margin else None

        # ROE (Return on Equity)
        roe = info.get('returnOnEquity')
        metrics['roe'] = roe if roe else None

        # ROA (Return on Assets)
        roa = info.get('returnOnAssets')
        metrics['roa'] = roa if roa else None

        # Gross Margin
        gross_margin = info.get('grossMargins')
        metrics['gross_margin'] = gross_margin if gross_margin else None

        return metrics

    def _calculate_financial_health(self, info: Dict, balance_sheet: Optional[pd.DataFrame],
                                   cash_flow: Optional[pd.DataFrame]) -> Dict:
        """
        Calculate financial health metrics:
        - Debt-to-Equity Ratio
        - Current Ratio
        - Quick Ratio
        - Free Cash Flow
        """
        metrics = {}

        # Debt-to-Equity
        debt_to_equity = info.get('debtToEquity')
        metrics['debt_to_equity'] = debt_to_equity / 100 if debt_to_equity else None

        # Current Ratio
        current_ratio = info.get('currentRatio')
        metrics['current_ratio'] = current_ratio if current_ratio else None

        # Quick Ratio
        quick_ratio = info.get('quickRatio')
        metrics['quick_ratio'] = quick_ratio if quick_ratio else None

        # Free Cash Flow
        free_cash_flow = info.get('freeCashflow')
        metrics['free_cash_flow'] = free_cash_flow if free_cash_flow else None

        # Operating Cash Flow
        operating_cash_flow = info.get('operatingCashflow')
        metrics['operating_cash_flow'] = operating_cash_flow if operating_cash_flow else None

        return metrics

    def _calculate_growth_metrics(self, info: Dict, financials: Optional[pd.DataFrame]) -> Dict:
        """
        Calculate growth metrics:
        - Revenue Growth
        - Earnings Growth
        - EPS Growth
        """
        metrics = {}

        # Revenue Growth
        revenue_growth = info.get('revenueGrowth')
        metrics['revenue_growth'] = revenue_growth if revenue_growth else None

        # Earnings Growth
        earnings_growth = info.get('earningsGrowth')
        metrics['earnings_growth'] = earnings_growth if earnings_growth else None

        # Quarterly Revenue Growth
        quarterly_revenue_growth = info.get('revenueQuarterlyGrowth')
        metrics['quarterly_revenue_growth'] = quarterly_revenue_growth if quarterly_revenue_growth else None

        # Quarterly Earnings Growth
        quarterly_earnings_growth = info.get('earningsQuarterlyGrowth')
        metrics['quarterly_earnings_growth'] = quarterly_earnings_growth if quarterly_earnings_growth else None

        return metrics

    def _calculate_fundamental_score(self, fundamentals: Dict) -> float:
        """
        Calculate composite fundamental score (0-100)
        Combines valuation, profitability, financial health, and growth
        """
        score = 0
        weight_sum = 0

        # Valuation Score (0-25 points)
        valuation_score = self._score_valuation(fundamentals['valuation_metrics'])
        score += valuation_score * 0.25
        weight_sum += 0.25

        # Profitability Score (0-25 points)
        profitability_score = self._score_profitability(fundamentals['profitability_metrics'])
        score += profitability_score * 0.25
        weight_sum += 0.25

        # Financial Health Score (0-25 points)
        health_score = self._score_financial_health(fundamentals['financial_health'])
        score += health_score * 0.25
        weight_sum += 0.25

        # Growth Score (0-25 points)
        growth_score = self._score_growth(fundamentals['growth_metrics'])
        score += growth_score * 0.25
        weight_sum += 0.25

        return score if weight_sum > 0 else 50  # Default to neutral if no data

    def _score_valuation(self, metrics: Dict) -> float:
        """Score valuation metrics (0-100)"""
        score = 0
        count = 0

        # P/E Ratio (lower is better for value, but not too low)
        pe = metrics.get('pe_ratio')
        if pe:
            if pe < 15:
                score += 100  # Undervalued
            elif pe < 25:
                score += 70   # Fair value
            elif pe < 40:
                score += 40   # Slightly overvalued
            else:
                score += 10   # Overvalued
            count += 1

        # P/S Ratio (lower is better)
        ps = metrics.get('ps_ratio')
        if ps:
            if ps < 1:
                score += 100
            elif ps < 2:
                score += 70
            elif ps < 5:
                score += 40
            else:
                score += 10
            count += 1

        # P/B Ratio (lower is better)
        pb = metrics.get('pb_ratio')
        if pb:
            if pb < 1:
                score += 100
            elif pb < 3:
                score += 70
            elif pb < 5:
                score += 40
            else:
                score += 10
            count += 1

        # PEG Ratio (< 1 is good)
        peg = metrics.get('peg_ratio')
        if peg:
            if peg < 1:
                score += 100
            elif peg < 2:
                score += 60
            else:
                score += 20
            count += 1

        return score / count if count > 0 else 50

    def _score_profitability(self, metrics: Dict) -> float:
        """Score profitability metrics (0-100)"""
        score = 0
        count = 0

        # Profit Margin
        profit_margin = metrics.get('profit_margin')
        if profit_margin:
            if profit_margin > 0.20:
                score += 100
            elif profit_margin > 0.10:
                score += 70
            elif profit_margin > 0.05:
                score += 40
            elif profit_margin > 0:
                score += 20
            else:
                score += 0  # Negative margins
            count += 1

        # ROE
        roe = metrics.get('roe')
        if roe:
            if roe > 0.20:
                score += 100
            elif roe > 0.15:
                score += 80
            elif roe > 0.10:
                score += 60
            elif roe > 0.05:
                score += 40
            else:
                score += 10
            count += 1

        # Operating Margin
        operating_margin = metrics.get('operating_margin')
        if operating_margin:
            if operating_margin > 0.20:
                score += 100
            elif operating_margin > 0.10:
                score += 70
            elif operating_margin > 0.05:
                score += 40
            else:
                score += 10
            count += 1

        return score / count if count > 0 else 50

    def _score_financial_health(self, metrics: Dict) -> float:
        """Score financial health (0-100)"""
        score = 0
        count = 0

        # Debt-to-Equity (lower is better)
        dte = metrics.get('debt_to_equity')
        if dte is not None:
            if dte < 0.5:
                score += 100
            elif dte < 1.0:
                score += 80
            elif dte < 2.0:
                score += 50
            else:
                score += 20
            count += 1

        # Current Ratio (> 1 is good)
        current_ratio = metrics.get('current_ratio')
        if current_ratio:
            if current_ratio > 2:
                score += 100
            elif current_ratio > 1.5:
                score += 80
            elif current_ratio > 1:
                score += 60
            else:
                score += 20
            count += 1

        # Free Cash Flow (positive is good)
        fcf = metrics.get('free_cash_flow')
        if fcf is not None:
            if fcf > 0:
                score += 100
            else:
                score += 0
            count += 1

        return score / count if count > 0 else 50

    def _score_growth(self, metrics: Dict) -> float:
        """Score growth metrics (0-100)"""
        score = 0
        count = 0

        # Revenue Growth
        revenue_growth = metrics.get('revenue_growth')
        if revenue_growth:
            if revenue_growth > 0.30:
                score += 100
            elif revenue_growth > 0.20:
                score += 80
            elif revenue_growth > 0.10:
                score += 60
            elif revenue_growth > 0:
                score += 40
            else:
                score += 10
            count += 1

        # Earnings Growth
        earnings_growth = metrics.get('earnings_growth')
        if earnings_growth:
            if earnings_growth > 0.30:
                score += 100
            elif earnings_growth > 0.20:
                score += 80
            elif earnings_growth > 0.10:
                score += 60
            elif earnings_growth > 0:
                score += 40
            else:
                score += 10
            count += 1

        return score / count if count > 0 else 50

    def _assign_value_grade(self, fundamentals: Dict) -> str:
        """Assign value investing grade (A+ to F)"""
        valuation = fundamentals['valuation_metrics']

        pe = valuation.get('pe_ratio')
        ps = valuation.get('ps_ratio')
        pb = valuation.get('pb_ratio')

        if not pe and not ps and not pb:
            return 'N/A'

        # Calculate average valuation attractiveness
        scores = []
        if pe and pe < 15:
            scores.append('A')
        elif pe and pe < 25:
            scores.append('B')
        elif pe and pe < 40:
            scores.append('C')
        elif pe:
            scores.append('D')

        if ps and ps < 2:
            scores.append('A')
        elif ps and ps < 5:
            scores.append('B')
        elif ps:
            scores.append('C')

        if pb and pb < 3:
            scores.append('A')
        elif pb:
            scores.append('B')

        if not scores:
            return 'N/A'

        # Return most common grade
        return max(set(scores), key=scores.count)

    def _assign_growth_grade(self, fundamentals: Dict) -> str:
        """Assign growth grade (A+ to F)"""
        growth = fundamentals['growth_metrics']

        revenue_growth = growth.get('revenue_growth')
        earnings_growth = growth.get('earnings_growth')

        if not revenue_growth and not earnings_growth:
            return 'N/A'

        avg_growth = []
        if revenue_growth:
            avg_growth.append(revenue_growth)
        if earnings_growth:
            avg_growth.append(earnings_growth)

        avg = sum(avg_growth) / len(avg_growth)

        if avg > 0.30:
            return 'A+'
        elif avg > 0.20:
            return 'A'
        elif avg > 0.10:
            return 'B'
        elif avg > 0.05:
            return 'C'
        else:
            return 'D'

    def _fallback_fundamentals(self) -> Dict:
        """Return default fundamentals if analysis fails"""
        return {
            'valuation_metrics': {},
            'profitability_metrics': {},
            'financial_health': {},
            'growth_metrics': {},
            'fundamental_score': 50,
            'value_grade': 'N/A',
            'growth_grade': 'N/A'
        }

    def format_fundamentals_report(self, fundamentals: Dict) -> str:
        """Format fundamentals as readable string"""
        report = []

        val = fundamentals['valuation_metrics']
        if val.get('pe_ratio'):
            report.append(f"P/E: {val['pe_ratio']:.2f}")
        if val.get('ps_ratio'):
            report.append(f"P/S: {val['ps_ratio']:.2f}")
        if val.get('pb_ratio'):
            report.append(f"P/B: {val['pb_ratio']:.2f}")

        prof = fundamentals['profitability_metrics']
        if prof.get('profit_margin'):
            report.append(f"Profit Margin: {prof['profit_margin']*100:.1f}%")
        if prof.get('roe'):
            report.append(f"ROE: {prof['roe']*100:.1f}%")

        health = fundamentals['financial_health']
        if health.get('debt_to_equity'):
            report.append(f"D/E: {health['debt_to_equity']:.2f}")

        return " | ".join(report) if report else "No fundamental data available"
