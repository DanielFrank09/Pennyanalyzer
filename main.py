#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Penny Stock Analyzer
Automatically scans stocks with GPT-4 and TimesFM to predict fastest profit opportunities
"""

import sys
import os
from datetime import datetime
from typing import List, Dict

# Fix Windows console encoding
if sys.platform == 'win32':
    os.environ['PYTHONIOENCODING'] = 'utf-8'

import config
from data_fetcher import DataFetcher
from technical_analyzer import TechnicalAnalyzer
from timesfm_predictor import TimesFMPredictor
from gpt_analyzer import GPTAnalyzer
from stock_scorer import StockScorer
from fundamental_analyzer import FundamentalAnalyzer
from portfolio_analyzer import PortfolioAnalyzer

class PennyStockAnalyzer:
    """Main analyzer class"""

    def __init__(self):
        print("Initializing Penny Stock Analyzer with Enhanced Fundamental Analysis...")
        self.data_fetcher = DataFetcher()
        self.technical_analyzer = TechnicalAnalyzer()
        self.timesfm_predictor = TimesFMPredictor()
        self.gpt_analyzer = GPTAnalyzer()
        self.stock_scorer = StockScorer()
        self.fundamental_analyzer = FundamentalAnalyzer()
        self.portfolio_analyzer = PortfolioAnalyzer()
        print("Initialization complete!\n")

    def analyze_stock(self, symbol: str, use_gpt: bool = True) -> Dict:
        """Analyze a single stock"""
        print(f"Analyzing {symbol}...")

        # Fetch data
        df = self.data_fetcher.fetch_stock_data(symbol)
        if df is None or df.empty:
            print(f"  X No data available for {symbol}")
            return None

        info = self.data_fetcher.get_stock_info(symbol)
        if info is None:
            print(f"  X Could not fetch info for {symbol}")
            return None

        # Add technical indicators
        df = self.technical_analyzer.add_indicators(df)

        # Generate technical signals
        technical_signals = self.technical_analyzer.generate_signals(df)

        # Predict future prices
        predictions, confidence = self.timesfm_predictor.predict_price(df)
        prediction_data = self.timesfm_predictor.calculate_expected_return(df, predictions)
        prediction_data['confidence'] = confidence

        # Fundamental analysis
        fundamentals = self.fundamental_analyzer.analyze_fundamentals(symbol, info)

        # GPT analysis (optional) with fundamentals
        if use_gpt:
            gpt_analysis = self.gpt_analyzer.analyze_stock(
                symbol, info, technical_signals, prediction_data, fundamentals
            )
        else:
            # Use fallback analysis without GPT
            gpt_analysis = self.gpt_analyzer._fallback_analysis(
                technical_signals, prediction_data
            )

        print(f"  OK {symbol} analyzed")

        return {
            'symbol': symbol,
            'info': info,
            'df': df,
            'technical_signals': technical_signals,
            'predictions': prediction_data,
            'fundamentals': fundamentals,
            'gpt_analysis': gpt_analysis
        }

    def run_full_scan(self, include_high_growth: bool = True, use_gpt: bool = True, limit: int = None) -> List[Dict]:
        """Run full market scan"""
        print("=" * 60)
        print("PENNY STOCK ANALYZER - FULL SCAN")
        print("=" * 60)
        print(f"Started at: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
        if not use_gpt:
            print("FAST MODE: Using technical analysis only (no GPT)\n")

        # Get stock lists
        print("Fetching stock lists...")
        penny_stocks = self.data_fetcher.get_penny_stocks_list()
        print(f"  • Found {len(penny_stocks)} penny stocks to analyze")

        high_growth = []
        if include_high_growth:
            high_growth = self.data_fetcher.get_high_momentum_stocks()
            print(f"  • Found {len(high_growth)} high-growth stocks to analyze")

        max_stocks = limit if limit else config.MAX_STOCKS_TO_ANALYZE
        all_symbols = list(set(penny_stocks + high_growth))[:max_stocks]
        print(f"  • Total: {len(all_symbols)} stocks to analyze\n")

        # Analyze each stock
        analyzed_stocks = []

        for i, symbol in enumerate(all_symbols, 1):
            print(f"[{i}/{len(all_symbols)}] ", end="")

            try:
                result = self.analyze_stock(symbol, use_gpt=use_gpt)
                if result:
                    analyzed_stocks.append(result)
            except Exception as e:
                print(f"  X Error analyzing {symbol}: {e}")

        print(f"\nOK Analysis complete: {len(analyzed_stocks)} stocks successfully analyzed\n")

        # Rank stocks
        print("Ranking stocks by profit potential...")
        ranked_stocks = self.stock_scorer.rank_stocks(analyzed_stocks)
        print("OK Ranking complete\n")

        # Portfolio diversification analysis
        print("Analyzing portfolio diversification...")
        diversification_analysis = self.portfolio_analyzer.analyze_diversification(ranked_stocks)
        print("OK Diversification analysis complete\n")

        return ranked_stocks, diversification_analysis

    def display_results(self, ranked_stocks: List[Dict], diversification_analysis: Dict, top_n: int = None):
        """Display comprehensive analysis results with fundamentals"""
        if top_n is None:
            top_n = config.TOP_RECOMMENDATIONS

        print("=" * 80)
        print(f"TOP {top_n} STOCKS FOR FASTEST PROFIT (ENHANCED ANALYSIS)")
        print("=" * 80)

        df = self.stock_scorer.generate_report(ranked_stocks, top_n)
        print(df.to_string(index=False))

        print("\n" + "=" * 80)
        print("DETAILED RECOMMENDATIONS WITH FUNDAMENTALS")
        print("=" * 80)

        for i, stock in enumerate(ranked_stocks[:top_n], 1):
            info = stock['info']
            gpt = stock['gpt_analysis']
            pred = stock['predictions']
            fundamentals = stock['fundamentals']

            print(f"\n{i}. {stock['symbol']} - {info['name']}")
            print(f"   Overall Score: {stock['composite_score']:.1f}/100")
            print(f"   Price: ${info['price']:.2f} | Sector: {info['sector']}")

            # Fundamental metrics
            print(f"\n   FUNDAMENTALS (Score: {fundamentals['fundamental_score']:.0f}/100):")
            val = fundamentals['valuation_metrics']
            if val.get('pe_ratio'):
                print(f"     • P/E Ratio: {val['pe_ratio']:.2f}")
            if val.get('ps_ratio'):
                print(f"     • P/S Ratio: {val['ps_ratio']:.2f}")

            health = fundamentals['financial_health']
            if health.get('debt_to_equity') is not None:
                print(f"     • Debt/Equity: {health['debt_to_equity']:.2f}")

            print(f"     • Value Grade: {fundamentals['value_grade']} | Growth Grade: {fundamentals['growth_grade']}")

            # Technical & Predictions
            print(f"\n   TECHNICAL & PREDICTIONS:")
            print(f"     • Expected 7-Day Return: {pred['expected_return_7d']*100:.1f}%")
            print(f"     • Expected 30-Day Return: {pred['expected_return_30d']*100:.1f}%")
            print(f"     • Distance from 52W High: {info.get('distance_from_high', 0):.1f}%")

            # Risk & Recommendation
            print(f"\n   RECOMMENDATION: {gpt['recommendation'].upper()}")
            print(f"     • Profit Potential: {gpt['profit_potential'].upper()}")
            print(f"     • Risk Score: {gpt['risk_score']:.0f}/100")
            print(f"     • Reasoning: {gpt['reasoning']}")

        print("\n" + "=" * 80)

        # Portfolio diversification report
        print(self.portfolio_analyzer.generate_diversification_report(diversification_analysis))
        print("=" * 80)

        # Export results
        self.stock_scorer.export_results(df)
        print(f"\nOK Results exported to stock_analysis_results.csv")
        print(f"OK Analysis complete at {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")

def main():
    """Main entry point"""

    # Check if API key is set
    if not config.OPENAI_API_KEY:
        print("ERROR: OPENAI_API_KEY not set!")
        print("Please create a .env file with your OpenAI API key.")
        print("See .env.example for reference.")
        sys.exit(1)

    # Initialize analyzer
    analyzer = PennyStockAnalyzer()

    # Run full scan
    ranked_stocks, diversification_analysis = analyzer.run_full_scan(include_high_growth=True)

    # Display results
    if ranked_stocks:
        analyzer.display_results(ranked_stocks, diversification_analysis, top_n=config.TOP_RECOMMENDATIONS)
    else:
        print("No stocks could be analyzed. Please check your data sources.")

if __name__ == "__main__":
    main()
