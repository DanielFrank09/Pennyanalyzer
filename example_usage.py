#!/usr/bin/env python3
"""
Example usage of the Penny Stock Analyzer
"""

from main import PennyStockAnalyzer
import config

def example_single_stock_analysis():
    """Example: Analyze a single stock"""
    print("Example 1: Analyzing a single stock")
    print("-" * 40)

    analyzer = PennyStockAnalyzer()

    # Analyze a specific stock
    result = analyzer.analyze_stock('TSLA')

    if result:
        print(f"\nStock: {result['symbol']}")
        print(f"Price: ${result['info']['price']:.2f}")
        print(f"Technical Signal: {result['technical_signals']['overall_signal']:.2f}")
        print(f"7-Day Prediction: {result['predictions']['expected_return_7d']*100:.1f}%")
        print(f"GPT Recommendation: {result['gpt_analysis']['recommendation']}")
        print(f"Reasoning: {result['gpt_analysis']['reasoning']}")

def example_custom_stock_list():
    """Example: Analyze a custom list of stocks"""
    print("\n\nExample 2: Analyzing custom stock list")
    print("-" * 40)

    analyzer = PennyStockAnalyzer()

    # Define your custom list
    custom_stocks = ['AAPL', 'NVDA', 'AMD', 'TSLA', 'SNDL']

    analyzed = []
    for symbol in custom_stocks:
        result = analyzer.analyze_stock(symbol)
        if result:
            analyzed.append(result)

    # Rank them
    ranked = analyzer.stock_scorer.rank_stocks(analyzed)

    # Display top 3
    analyzer.display_results(ranked, top_n=3)

def example_penny_stocks_only():
    """Example: Focus only on penny stocks"""
    print("\n\nExample 3: Penny stocks only")
    print("-" * 40)

    analyzer = PennyStockAnalyzer()

    # Run scan without high-growth stocks
    ranked_stocks = analyzer.run_full_scan(include_high_growth=False)

    # Display top 5 penny stocks
    analyzer.display_results(ranked_stocks, top_n=5)

def example_filtered_by_sector():
    """Example: Filter results by sector"""
    print("\n\nExample 4: Filter by sector")
    print("-" * 40)

    analyzer = PennyStockAnalyzer()

    # Run full scan
    ranked_stocks = analyzer.run_full_scan()

    # Filter by sector (e.g., Technology)
    tech_stocks = [
        stock for stock in ranked_stocks
        if stock['info'].get('sector') == 'Technology'
    ]

    print(f"Found {len(tech_stocks)} technology stocks")

    if tech_stocks:
        analyzer.display_results(tech_stocks, top_n=5)

def example_high_risk_high_reward():
    """Example: Find high-risk, high-reward opportunities"""
    print("\n\nExample 5: High-risk, high-reward stocks")
    print("-" * 40)

    analyzer = PennyStockAnalyzer()

    ranked_stocks = analyzer.run_full_scan()

    # Filter for high opportunity and high risk
    high_risk_reward = [
        stock for stock in ranked_stocks
        if stock['gpt_analysis'].get('opportunity_score', 0) > 70
        and stock['gpt_analysis'].get('risk_score', 0) > 60
    ]

    print(f"Found {len(high_risk_reward)} high-risk, high-reward stocks")

    if high_risk_reward:
        analyzer.display_results(high_risk_reward, top_n=5)

if __name__ == "__main__":
    print("Penny Stock Analyzer - Example Usage")
    print("=" * 60)
    print()

    # Uncomment the examples you want to run:

    # example_single_stock_analysis()
    # example_custom_stock_list()
    # example_penny_stocks_only()
    # example_filtered_by_sector()
    # example_high_risk_high_reward()

    # Or run the main analyzer
    from main import main
    main()
