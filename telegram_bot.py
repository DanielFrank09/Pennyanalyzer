#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Telegram Bot for Penny Stock Analyzer
Sends automated alerts and responds to commands
"""

import sys
import os
import asyncio
import logging
from datetime import datetime

# Fix Windows console encoding
if sys.platform == 'win32':
    os.environ['PYTHONIOENCODING'] = 'utf-8'

from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import (
    Application,
    CommandHandler,
    CallbackQueryHandler,
    ContextTypes,
    MessageHandler,
    filters
)
from telegram.constants import ParseMode
import config
from main import PennyStockAnalyzer
from investment_tracker import InvestmentTracker
from auto_alerts import AutoAlerts
from realtime_scanner import RealtimeScanner
from position_sizer import PositionSizer
from currency_converter import CurrencyConverter
from investja_mode import InvestjaMode

# Configure logging
logging.basicConfig(
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    level=logging.INFO
)
logger = logging.getLogger(__name__)


class TelegramStockBot:
    """Telegram bot for stock analysis"""

    def __init__(self):
        self.analyzer = None
        self.app = None
        self.tracker = InvestmentTracker()
        self.auto_alerts = None
        self.realtime_scanner = None
        self.position_sizer = PositionSizer()
        self.currency = CurrencyConverter()
        self.investja = InvestjaMode()
        self.last_best_pick = None  # Store last /bestpick for /why command
        self.use_gpt = False  # Default to FREE mode (no GPT)
        self.gpt_model = config.GPT_MODEL  # Track current model

    async def start_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Handle /start command"""
        # Log chat ID for setup
        chat_id = update.effective_chat.id
        user = update.effective_user
        logger.info(f"=== CHAT ID INFO ===")
        logger.info(f"Chat ID: {chat_id}")
        logger.info(f"User: {user.first_name} {user.last_name or ''} (@{user.username or 'no username'})")
        logger.info(f"===================")

        welcome_message = f"""
🤖 *Penny Stock Analyzer Bot*

Welcome! I can help you find the best penny stock opportunities using AI.

*Your Chat ID:* `{chat_id}`
_(Copy this to your .env file)_

*Commands:*
/scan - Run full market scan
/quick - Quick scan (top 5 stocks)
/analyze <SYMBOL> - Analyze specific stock
/mode - Toggle GPT mode (free/paid)
/status - Show current mode & settings
/top - Show last scan results
/help - Show this message

Let's find some profitable stocks! 🚀📈
"""
        await update.message.reply_text(welcome_message, parse_mode=ParseMode.MARKDOWN)

    async def help_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Handle /help command"""
        help_text = """
*Available Commands:*

*Mode Control:*
/mode - Toggle GPT mode (FREE vs PAID)
/status - Show current mode & settings

*Automated Alerts:*
/alerts - View alert schedule
/alertnow - Get picks immediately
/smartmode - Toggle scan mode (10 vs 200 stocks)
/scanstatus - View scanner & watchlist status
/optimizewatchlist - Refresh stock list (auto-removes bad stocks)

*Analysis (with fundamentals + news):*
/bestpick - Get the #1 stock to buy now
/why - Detailed explanation of the best pick
/quick - Quick scan (top 5 stocks)
/scan - Full market scan (20 stocks)
/analyze TSLA - Analyze specific stock + news

*Investment Tracking:*
/invested SYMBOL PRICE SHARES - Track investment
/portfolio - View all investments
/checkpositions - Check if you should sell
/sold SYMBOL PRICE - Close position

*Position Sizing:*
/setportfolio AMOUNT - Set portfolio value
/setrisk PERCENT - Set risk per trade (1-5%)
/conservative - Toggle conservative mode
/portfolioinfo - View portfolio settings

*Currency:*
/setcurrency CURRENCY - Change to CAD/USD/EUR/etc
/convert AMOUNT CURRENCY - Quick conversion

*Investja Competition:*
/investja REGION - Enable competition mode
/marketstatus - Check if market is open

*Other:*
/top - Show last scan results
/settings - View settings
/help - Show this message

*How It Works:*
REAL-TIME (every 60 seconds):
• Scans market for BUY NOW signals
• Monitors your positions for SELL NOW alerts
• Analyzes news sentiment automatically
• Instant notifications when action needed

HOURLY AUTO-OPTIMIZATION:
• Removes underperforming stocks (score <40)
• Discovers new opportunities
• Adapts to market conditions

SCHEDULED (3x daily):
• 9 AM - Morning top picks
• 1 PM - Midday opportunities
• 6 PM - Evening summary

No commands needed - fully automated!

*Manual Workflow:*
1. `/bestpick` - Find best stock (with news)
2. `/invested SNDL 0.45 100` - Track it
3. Bot auto-alerts you when to sell!
4. `/sold SNDL 0.55` - Close position

*NEW Features (v2.0):*
• ✅ Fundamental analysis (P/E, debt, ROE, margins)
• ✅ Portfolio diversification tracker
• ✅ Value + Growth scoring
• ✅ News sentiment analysis
• ✅ Insider trading detection
• ✅ Dynamic stock discovery
• ✅ Auto-removes bad performers
• ✅ Earnings date warnings
• ✅ Self-optimizing watchlist
• ✅ 35+ financial metrics
• ✅ FREE mode (no GPT costs)

*Existing Features:*
• Fully automated alerts
• TimesFM AI predictions
• 15+ technical indicators
• Real-time Yahoo Finance data
• Smart sell signals

📊 Happy trading! Cost: $0/month (FREE mode) 🎉
"""
        await update.message.reply_text(help_text, parse_mode=ParseMode.MARKDOWN)

    async def mode_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Handle /mode command - toggle between FREE and GPT modes"""
        self.use_gpt = not self.use_gpt

        if self.use_gpt:
            mode_name = "GPT MODE (PAID)"
            cost_info = f"Cost: ~$0.0063 per stock (~$0.63 per 100 stocks)"
            features = """
*Features:*
✅ All fundamental analysis
✅ All technical analysis
✅ All price predictions
✅ GPT-4o AI reasoning
✅ Detailed risk narratives
✅ Nuanced explanations

*Trade-offs:*
⚡ API costs apply
⏱️ Slower (API calls)
💰 ~$0.63 per 100 stocks
"""
        else:
            mode_name = "FREE MODE"
            cost_info = "Cost: $0 (completely free!)"
            features = """
*Features:*
✅ Complete fundamental analysis (NEW!)
✅ All technical analysis
✅ All price predictions
✅ Portfolio diversification
✅ Value + Growth grades
✅ Rule-based recommendations

*Trade-offs:*
❌ Generic AI reasoning
⚡ Much faster
💰 Completely FREE
🚀 Unlimited scans
"""

        message = f"""
*MODE CHANGED: {mode_name}*

{cost_info}

{features}

Current Model: {self.gpt_model}

Use /status to see full settings.
Use /mode again to switch modes.
"""

        await update.message.reply_text(message, parse_mode=ParseMode.MARKDOWN)

    async def status_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Handle /status command - show current analysis mode and settings"""
        mode_name = "GPT MODE (PAID)" if self.use_gpt else "FREE MODE"
        mode_emoji = "💰" if self.use_gpt else "🆓"

        # Calculate estimated costs
        if self.use_gpt:
            cost_per_stock = 0.0063
            cost_10 = cost_per_stock * 10
            cost_50 = cost_per_stock * 50
            cost_100 = cost_per_stock * 100
            cost_info = f"""
*Estimated Costs (GPT Mode):*
• 10 stocks: ${cost_10:.2f}
• 50 stocks: ${cost_50:.2f}
• 100 stocks: ${cost_100:.2f}
"""
        else:
            cost_info = """
*Cost:* $0 (Completely FREE!)
"""

        # Get fundamental analysis info
        fund_features = """
*Fundamental Analysis (NEW in v2.0):*
✅ Valuation: P/E, P/S, P/B, PEG ratios
✅ Profitability: Margins, ROE, ROA
✅ Financial Health: Debt, cash flow, ratios
✅ Growth: Revenue & earnings growth
✅ 35+ financial metrics per stock
✅ Fundamental score (0-100)
✅ Value & Growth letter grades (A-F)
"""

        portfolio_features = """
*Portfolio Analysis (NEW in v2.0):*
✅ Sector diversification tracking
✅ Concentration risk detection
✅ Rebalancing recommendations
✅ S&P 500 benchmark comparison
"""

        scoring_info = """
*Composite Scoring (Enhanced):*
• GPT Analysis: 25%
• Technical Signals: 20%
• Price Predictions: 20%
• Fundamental Analysis: 20% ⬅️ NEW
• Volume/Momentum: 10%
• Risk Adjustment: 5%

*Intelligent Bonuses/Penalties:*
• Value + Growth combo: +15%
• Fund + Tech alignment: +10%
• High debt (D/E > 2): -15%
• Near 52W high: -15% to -30%
"""

        message = f"""
{mode_emoji} *CURRENT MODE: {mode_name}*

{cost_info}
*AI Model:* {self.gpt_model}
*Analysis Speed:* {"Slower (API)" if self.use_gpt else "Fast (no API)"}
*Max Stocks per Scan:* {config.MAX_STOCKS_TO_ANALYZE}

━━━━━━━━━━━━━━━━━━━━━━━

{fund_features}
━━━━━━━━━━━━━━━━━━━━━━━

{portfolio_features}
━━━━━━━━━━━━━━━━━━━━━━━

{scoring_info}
━━━━━━━━━━━━━━━━━━━━━━━

*What You Get in FREE Mode:*
Everything above works in FREE mode! The only difference is GPT reasoning quality.

Use /mode to switch modes.
"""

        await update.message.reply_text(message, parse_mode=ParseMode.MARKDOWN)

    async def scan_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Handle /scan command - full market scan"""
        mode_text = "GPT MODE" if self.use_gpt else "FREE MODE (Recommended)"
        await update.message.reply_text(
            f"🔍 Starting market scan ({mode_text})...\nUsing fundamentals + technical + predictions."
        )

        try:
            # Initialize analyzer
            if self.analyzer is None:
                self.analyzer = PennyStockAnalyzer()

            # Run scan with current mode setting
            ranked_stocks, diversification = await asyncio.to_thread(
                self.analyzer.run_full_scan,
                include_high_growth=True,
                use_gpt=self.use_gpt,  # Use current mode
                limit=20  # Analyze 20 stocks max
            )

            if not ranked_stocks:
                await update.message.reply_text("❌ No stocks could be analyzed.")
                return

            # Store results in context
            context.user_data['last_scan'] = ranked_stocks
            context.user_data['diversification'] = diversification
            context.user_data['scan_time'] = datetime.now()

            # Send results with diversification info
            await self.send_scan_results(update, ranked_stocks, top_n=10)

            # Send diversification analysis
            await self.send_diversification_summary(update, diversification)

        except Exception as e:
            logger.error(f"Scan error: {e}")
            error_msg = str(e).encode('ascii', 'ignore').decode('ascii')

            # Handle specific errors
            if '429' in error_msg or 'rate' in error_msg.lower():
                await update.message.reply_text(
                    "WARNING: OpenAI API rate limit reached!\n\n"
                    "Your API key has hit its quota. Options:\n"
                    "1. Wait a few minutes and try again\n"
                    "2. Upgrade your OpenAI plan\n"
                    "3. Use /quick for fewer API calls"
                )
            else:
                await update.message.reply_text(f"Error during scan: {error_msg}")

    async def quick_scan_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Handle /quick command - quick scan"""
        mode_text = "GPT MODE" if self.use_gpt else "FREE MODE"
        await update.message.reply_text(f"⚡ Running quick scan ({mode_text})...")

        try:
            if self.analyzer is None:
                self.analyzer = PennyStockAnalyzer()

            # Run limited scan with current mode
            ranked_stocks, diversification = await asyncio.to_thread(
                self.analyzer.run_full_scan,
                include_high_growth=True,
                use_gpt=self.use_gpt,  # Use current mode
                limit=10  # Only analyze 10 stocks
            )

            if not ranked_stocks:
                await update.message.reply_text("No stocks found.")
                return

            # Send top 5
            await self.send_scan_results(update, ranked_stocks, top_n=5)

        except Exception as e:
            logger.error(f"Quick scan error: {e}")
            error_msg = str(e).encode('ascii', 'ignore').decode('ascii')

            if '429' in error_msg or 'rate' in error_msg.lower():
                await update.message.reply_text(
                    "WARNING: OpenAI API rate limit reached! Please wait and try again."
                )
            else:
                await update.message.reply_text(f"Error: {error_msg}")

    async def analyze_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Handle /analyze command - analyze specific stock WITH NEWS"""
        if not context.args:
            await update.message.reply_text(
                "Please provide a stock symbol.\nExample: `/analyze TSLA`",
                parse_mode=ParseMode.MARKDOWN
            )
            return

        symbol = context.args[0].upper()
        await update.message.reply_text(f"🔍 Analyzing {symbol} (with news sentiment)...")

        try:
            if self.analyzer is None:
                self.analyzer = PennyStockAnalyzer()

            # Analyze stock with current mode
            result = await asyncio.to_thread(
                self.analyzer.analyze_stock,
                symbol,
                use_gpt=self.use_gpt
            )

            if not result:
                await update.message.reply_text(f"❌ Could not analyze {symbol}")
                return

            # NEW: Get news sentiment
            try:
                if self.realtime_scanner and hasattr(self.realtime_scanner, 'news_analyzer'):
                    news_analysis = await asyncio.to_thread(
                        self.realtime_scanner.news_analyzer.get_comprehensive_analysis,
                        symbol
                    )
                    result['news_analysis'] = news_analysis
            except Exception as e:
                logger.error(f"Could not get news for {symbol}: {e}")

            # Send detailed results with news
            await self.send_stock_details(update, result)

        except Exception as e:
            logger.error(f"Analysis error for {symbol}: {e}")
            error_msg = str(e).encode('ascii', 'ignore').decode('ascii')

            if '429' in error_msg or 'rate' in error_msg.lower():
                await update.message.reply_text(
                    f"WARNING: OpenAI rate limit reached!\n"
                    f"Cannot analyze {symbol} right now.\n"
                    f"Please wait a few minutes and try again."
                )
            else:
                await update.message.reply_text(f"Error analyzing {symbol}: {error_msg}")

    async def top_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Handle /top command - show last scan results"""
        last_scan = context.user_data.get('last_scan')

        if not last_scan:
            await update.message.reply_text(
                "No scan results available. Run `/scan` or `/quick` first.",
                parse_mode=ParseMode.MARKDOWN
            )
            return

        scan_time = context.user_data.get('scan_time')
        time_str = scan_time.strftime('%Y-%m-%d %H:%M:%S') if scan_time else 'Unknown'

        await update.message.reply_text(f"📊 Last scan: {time_str}")
        await self.send_scan_results(update, last_scan, top_n=10)

    async def send_scan_results(self, update: Update, ranked_stocks: list, top_n: int = 10):
        """Send formatted scan results with fundamentals and position sizing"""
        message = "🏆 *TOP STOCK RECOMMENDATIONS*\n\n"

        for i, stock in enumerate(ranked_stocks[:top_n], 1):
            info = stock.get('info', {})
            gpt = stock.get('gpt_analysis', {})
            pred = stock.get('predictions', {})
            fundamentals = stock.get('fundamentals', {})

            symbol = stock.get('symbol', 'N/A')
            price = info.get('price', 0)
            score = stock.get('composite_score', 0)
            recommendation = gpt.get('recommendation', 'N/A').upper()
            return_7d = pred.get('expected_return_7d', 0) * 100
            profit_potential = gpt.get('profit_potential', 'N/A').upper()
            risk_score = gpt.get('risk_score', 50)

            # Get fundamental data
            fund_score = fundamentals.get('fundamental_score', 0)
            value_grade = fundamentals.get('value_grade', 'N/A')
            growth_grade = fundamentals.get('growth_grade', 'N/A')
            pe_ratio = info.get('pe_ratio')
            pe_str = f" P/E:{pe_ratio:.1f}" if pe_ratio and pe_ratio > 0 else ""

            # Convert price
            price_display = self.currency.format_price(price, include_symbol=True)

            # Calculate position size for top 3
            if i <= 3:
                position_info = self.position_sizer.calculate_position_size(
                    stock_price=price,
                    signal_data={
                        'urgency': 8 if i == 1 else 7,
                        'expected_return': pred.get('expected_return_7d', 0.10),
                        'score': score,
                        'risk_score': risk_score
                    }
                )
                shares_rec = position_info['recommended_shares']
                shares_display = f" | {shares_rec} shares"
            else:
                shares_display = ""

            # Emoji for recommendation
            rec_emoji = {
                'STRONG_BUY': '🚀',
                'BUY': '✅',
                'HOLD': '⚠️',
                'SELL': '❌',
                'STRONG_SELL': '🔴'
            }.get(recommendation, '❓')

            message += f"*{i}. {symbol}* - {price_display}{pe_str}\n"
            message += f"   Score: {score:.1f}/100{shares_display}\n"
            message += f"   Fund: {fund_score:.0f} | Value:{value_grade} Growth:{growth_grade}\n"
            message += f"   {rec_emoji} {recommendation}\n"
            message += f"   7D: {return_7d:+.1f}% | Potential: {profit_potential}\n\n"

        message += f"\n_Analyzed {len(ranked_stocks)} stocks with fundamentals_"
        message += f"\n\nUse `/bestpick` for detailed investment info"

        await update.message.reply_text(message, parse_mode=ParseMode.MARKDOWN)

    async def send_diversification_summary(self, update: Update, diversification: dict):
        """Send portfolio diversification summary"""
        if not diversification or diversification.get('total_stocks', 0) == 0:
            return

        score = diversification['diversification_score']
        sector_dist = diversification['sector_distribution']
        risks = diversification['concentration_risks']
        recommendations = diversification['recommendations']

        # Grade based on score
        if score >= 80:
            grade = "EXCELLENT ✅"
        elif score >= 60:
            grade = "GOOD 👍"
        elif score >= 40:
            grade = "FAIR ⚠️"
        else:
            grade = "POOR ❌"

        message = f"""
📊 *PORTFOLIO DIVERSIFICATION*

*Score:* {score:.1f}/100 - {grade}

*Sector Distribution:*
"""

        # Show top 5 sectors
        for sector, data in list(sector_dist.items())[:5]:
            bar = "█" * int(data['percentage'] / 10)  # Visual bar
            message += f"• {sector[:20]}: {data['percentage']:.0f}% {bar}\n"

        message += f"\n*Key Risks:*\n"
        for risk in risks[:3]:  # Top 3 risks
            message += f"• {risk}\n"

        message += f"\n*Top Recommendation:*\n• {recommendations[0]}\n"
        message += f"\n_Diversification helps reduce portfolio risk_"

        await update.message.reply_text(message, parse_mode=ParseMode.MARKDOWN)

    async def send_stock_details(self, update: Update, result: dict):
        """Send detailed stock analysis with fundamentals, position sizing AND NEWS"""
        info = result.get('info', {})
        gpt = result.get('gpt_analysis', {})
        pred = result.get('predictions', {})
        signals = result.get('technical_signals', {})
        fundamentals = result.get('fundamentals', {})
        news = result.get('news_analysis', {})

        symbol = result.get('symbol', 'N/A')
        name = info.get('name', 'N/A')
        price = info.get('price', 0)
        volume = info.get('volume', 0)

        score = self.analyzer.stock_scorer.calculate_composite_score(result)
        recommendation = gpt.get('recommendation', 'N/A').upper()
        reasoning = gpt.get('reasoning', 'N/A')

        return_7d = pred.get('expected_return_7d', 0) * 100
        return_30d = pred.get('expected_return_30d', 0) * 100
        profit_potential = gpt.get('profit_potential', 'N/A').upper()
        risk_score = gpt.get('risk_score', 0)

        overall_signal = signals.get('overall_signal', 0)

        # Fundamental metrics
        fund_score = fundamentals.get('fundamental_score', 0)
        value_grade = fundamentals.get('value_grade', 'N/A')
        growth_grade = fundamentals.get('growth_grade', 'N/A')
        val_metrics = fundamentals.get('valuation_metrics', {})
        health_metrics = fundamentals.get('financial_health', {})

        # Convert price
        price_display = self.currency.format_dual_currency(price)

        # Calculate position sizing
        position_info = self.position_sizer.calculate_position_size(
            stock_price=price,
            signal_data={
                'urgency': 7,
                'expected_return': pred.get('expected_return_7d', 0.10),
                'score': score,
                'risk_score': risk_score
            }
        )

        # Format amounts
        rec_amt = self.currency.format_price(position_info['recommended_amount'])
        min_amt = self.currency.format_price(position_info['min_amount'])
        max_amt = self.currency.format_price(position_info['max_amount'])
        exp_profit = self.currency.format_price(position_info['expected_profit'])
        stop_loss = self.currency.format_price(position_info['stop_loss_amount'])

        # Recommendation emoji
        rec_emoji = {
            'STRONG_BUY': '🚀',
            'BUY': '✅',
            'HOLD': '⚠️',
            'SELL': '❌',
            'STRONG_SELL': '🔴'
        }.get(recommendation, '❓')

        # NEW: News sentiment section
        news_section = ""
        if news:
            sentiment = news.get('sentiment', {})
            sentiment_label = sentiment.get('sentiment_label', 'Neutral')
            sentiment_score = sentiment.get('sentiment_score', 0)
            news_count = sentiment.get('news_count', 0)
            bullish = sentiment.get('bullish_count', 0)
            bearish = sentiment.get('bearish_count', 0)

            sentiment_emoji = {
                'Very Bullish': '🚀',
                'Bullish': '📈',
                'Neutral': '➖',
                'Bearish': '📉',
                'Very Bearish': '🔴'
            }.get(sentiment_label, '❓')

            news_section = f"""
📰 *NEWS SENTIMENT:* {sentiment_emoji} {sentiment_label}
• Score: {sentiment_score:+.2f} ({bullish} bullish, {bearish} bearish)
• Recent articles: {news_count}
"""
            # Show recent headlines
            headlines = sentiment.get('recent_headlines', [])
            if headlines:
                news_section += f"\n*Latest Headlines:*\n"
                for headline in headlines[:3]:  # Top 3
                    news_section += f"• {headline[:70]}...\n"

            # Earnings warning
            earnings_warning = news.get('earnings_warning')
            if earnings_warning:
                days = earnings_warning.get('days_until_earnings', 0)
                news_section += f"\n⚠️ *Earnings in {days} days - expect volatility*\n"

        # Build fundamentals section
        fundamentals_section = f"""
📊 *FUNDAMENTALS:* {fund_score:.0f}/100
• Value Grade: {value_grade} | Growth Grade: {growth_grade}"""

        if val_metrics.get('pe_ratio'):
            fundamentals_section += f"\n• P/E Ratio: {val_metrics['pe_ratio']:.2f}"
        if val_metrics.get('ps_ratio'):
            fundamentals_section += f"\n• P/S Ratio: {val_metrics['ps_ratio']:.2f}"
        if health_metrics.get('debt_to_equity') is not None:
            fundamentals_section += f"\n• Debt/Equity: {health_metrics['debt_to_equity']:.2f}"

        message = f"""
📊 *{symbol} - {name}*

💰 *Current Price:* {price_display}
📊 *Volume:* {volume:,}

🎯 *Overall Score:* {score:.1f}/100
{rec_emoji} *Recommendation:* {recommendation}
{fundamentals_section}

📈 *Predictions:*
• 7-Day Return: {return_7d:+.1f}%
• 30-Day Return: {return_30d:+.1f}%
• Profit Potential: {profit_potential}

⚠️ *Risk Score:* {risk_score:.0f}/100
📊 *Technical Signal:* {overall_signal:.2f}
{news_section}
*RECOMMENDED INVESTMENT:*
💰 {position_info['recommended_shares']} shares = {rec_amt}
📊 Min: {position_info['min_shares']} shares ({min_amt})
📊 Max: {position_info['max_shares']} shares ({max_amt})

💹 Expected Profit: {exp_profit}
🛑 Stop Loss: {stop_loss} (-7%)
⚖️ Risk/Reward: {position_info['risk_reward_ratio']:.1f}:1

💡 *Reasoning:*
_{reasoning}_

_To invest: /invested {symbol} {price:.2f} {position_info['recommended_shares']}_
"""

        await update.message.reply_text(message, parse_mode=ParseMode.MARKDOWN)

    async def best_pick_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Handle /bestpick command - get the #1 stock right now WITH NEWS"""
        mode_text = "GPT MODE" if self.use_gpt else "FREE MODE"
        await update.message.reply_text(f"🔍 Finding the best stock ({mode_text})...")

        try:
            if self.analyzer is None:
                self.analyzer = PennyStockAnalyzer()

            # Quick scan to find best stock
            ranked_stocks, diversification = await asyncio.to_thread(
                self.analyzer.run_full_scan,
                include_high_growth=True,
                use_gpt=self.use_gpt,
                limit=15
            )

            if not ranked_stocks:
                await update.message.reply_text("No stocks found. Try again later.")
                return

            # Get the #1 stock
            best_stock = ranked_stocks[0]
            info = best_stock.get('info', {})
            pred = best_stock.get('predictions', {})
            gpt = best_stock.get('gpt_analysis', {})
            signals = best_stock.get('technical_signals', {})
            fundamentals = best_stock.get('fundamentals', {})

            symbol = best_stock.get('symbol', 'N/A')
            price = info.get('price', 0)
            score = best_stock.get('composite_score', 0)
            return_7d = pred.get('expected_return_7d', 0) * 100
            return_30d = pred.get('expected_return_30d', 0) * 100
            recommendation = gpt.get('recommendation', 'N/A').upper()
            reasoning = gpt.get('reasoning', 'N/A')
            risk_score = gpt.get('risk_score', 50)

            # Fundamental data
            fund_score = fundamentals.get('fundamental_score', 0)
            value_grade = fundamentals.get('value_grade', 'N/A')
            growth_grade = fundamentals.get('growth_grade', 'N/A')

            # NEW: Get news sentiment for best pick
            news_section = ""
            try:
                if self.realtime_scanner and hasattr(self.realtime_scanner, 'news_analyzer'):
                    news_analysis = await asyncio.to_thread(
                        self.realtime_scanner.news_analyzer.get_comprehensive_analysis,
                        symbol
                    )
                    sentiment = news_analysis.get('sentiment', {})
                    sentiment_label = sentiment.get('sentiment_label', 'Neutral')

                    sentiment_emoji = {
                        'Very Bullish': '🚀',
                        'Bullish': '📈',
                        'Neutral': '➖',
                        'Bearish': '📉',
                        'Very Bearish': '🔴'
                    }.get(sentiment_label, '❓')

                    news_section = f"\n*News Sentiment:* {sentiment_emoji} {sentiment_label}\n"
            except Exception as e:
                logger.debug(f"Could not get news for {symbol}: {e}")

            # Convert price to user's currency
            price_display = self.currency.format_dual_currency(price)

            # Calculate position sizing
            position_info = self.position_sizer.calculate_position_size(
                stock_price=price,
                signal_data={
                    'urgency': 8,  # Best pick = high urgency
                    'expected_return': pred.get('expected_return_7d', 0.10),
                    'score': score,
                    'risk_score': risk_score
                }
            )

            # Format amounts in user currency
            rec_amt = self.currency.format_price(position_info['recommended_amount'])
            min_amt = self.currency.format_price(position_info['min_amount'])
            max_amt = self.currency.format_price(position_info['max_amount'])
            exp_profit = self.currency.format_price(position_info['expected_profit'])
            stop_loss = self.currency.format_price(position_info['stop_loss_amount'])

            # Store for /why command
            self.last_best_pick = best_stock

            message = f"""
🏆 *BEST PICK RIGHT NOW*

*{symbol}* - {price_display}

*Overall Score:* {score:.1f}/100
*Recommendation:* {recommendation}

📊 *Fundamentals:* {fund_score:.0f}/100
• Value: {value_grade} | Growth: {growth_grade}
{news_section}
*Predicted Returns:*
• 7 Days: {return_7d:+.1f}%
• 30 Days: {return_30d:+.1f}%

*Why this stock:*
{reasoning}

*RECOMMENDED INVESTMENT:*
💰 *{position_info['recommended_shares']} shares* = {rec_amt}

📊 Min: {position_info['min_shares']} shares ({min_amt})
📊 Max: {position_info['max_shares']} shares ({max_amt})

💹 Expected Profit: {exp_profit}
🛑 Stop Loss: {stop_loss} (-7%)
⚖️ Risk/Reward: {position_info['risk_reward_ratio']:.1f}:1

*Want more details?* Use `/why` for deep analysis

*Ready to invest?*
`/invested {symbol} {price:.2f} {position_info['recommended_shares']}`
"""

            await update.message.reply_text(message, parse_mode=ParseMode.MARKDOWN)

        except Exception as e:
            logger.error(f"Best pick error: {e}")
            await update.message.reply_text(f"Error finding best pick: {str(e)}")

    async def why_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Handle /why command - explain why the last best pick was recommended"""
        if not self.last_best_pick:
            await update.message.reply_text(
                "No recent recommendation found.\n\n"
                "Use /bestpick first to get a recommendation, then /why to see detailed reasoning.",
                parse_mode=ParseMode.MARKDOWN
            )
            return

        try:
            stock = self.last_best_pick
            info = stock.get('info', {})
            pred = stock.get('predictions', {})
            gpt = stock.get('gpt_analysis', {})
            signals = stock.get('technical_signals', {})

            symbol = stock.get('symbol', 'N/A')
            name = info.get('name', 'N/A')
            price = info.get('price', 0)
            score = stock.get('composite_score', 0)

            # Get all the detailed metrics
            return_7d = pred.get('expected_return_7d', 0) * 100
            return_30d = pred.get('expected_return_30d', 0) * 100
            confidence = pred.get('confidence', 0)

            overall_signal = signals.get('overall_signal', 0)
            rsi_signal = signals.get('rsi_signal', 0)
            macd_signal = signals.get('macd_signal', 0)
            volume_signal = signals.get('volume_signal', 0)
            momentum_signal = signals.get('momentum_signal', 0)

            recommendation = gpt.get('recommendation', 'N/A').upper()
            reasoning = gpt.get('reasoning', 'N/A')
            profit_potential = gpt.get('profit_potential', 'N/A').upper()
            risk_score = gpt.get('risk_score', 50)
            opportunity_score = gpt.get('opportunity_score', 50)

            # 52-week high info
            fifty_two_week_high = info.get('fifty_two_week_high', 0)
            distance_from_high = info.get('distance_from_high', 0)

            # Get news sentiment
            news_section = ""
            try:
                if self.realtime_scanner and hasattr(self.realtime_scanner, 'news_analyzer'):
                    news_analysis = await asyncio.to_thread(
                        self.realtime_scanner.news_analyzer.get_comprehensive_analysis,
                        symbol
                    )
                    sentiment = news_analysis.get('sentiment', {})
                    sentiment_label = sentiment.get('sentiment_label', 'Neutral')
                    sentiment_score = sentiment.get('sentiment_score', 0)
                    news_count = sentiment.get('news_count', 0)
                    bullish = sentiment.get('bullish_count', 0)
                    bearish = sentiment.get('bearish_count', 0)
                    headlines = sentiment.get('recent_headlines', [])

                    sentiment_emoji = {
                        'Very Bullish': '🚀',
                        'Bullish': '📈',
                        'Neutral': '➖',
                        'Bearish': '📉',
                        'Very Bearish': '🔴'
                    }.get(sentiment_label, '❓')

                    news_section = f"""
📰 *NEWS ANALYSIS*
• Sentiment: {sentiment_emoji} {sentiment_label} ({sentiment_score:+.2f})
• Articles: {news_count} ({bullish} bullish, {bearish} bearish)
"""
                    if headlines:
                        news_section += f"\n*Recent Headlines:*\n"
                        for headline in headlines[:3]:
                            news_section += f"• {headline[:65]}...\n"
            except Exception as e:
                logger.debug(f"Could not get news for {symbol}: {e}")

            # Build detailed explanation
            message = f"""
📊 *DETAILED ANALYSIS: {symbol}*

*{name}*
Current Price: ${price:.2f}

━━━━━━━━━━━━━━━━━━━━━━
*🎯 OVERALL SCORE: {score:.1f}/100*
━━━━━━━━━━━━━━━━━━━━━━

*WHY THIS IS THE BEST PICK:*

1️⃣ *AI PREDICTION*
• 7-Day Forecast: {return_7d:+.1f}%
• 30-Day Forecast: {return_30d:+.1f}%
• Confidence: {confidence:.1%}
• Profit Potential: {profit_potential}

2️⃣ *TECHNICAL SIGNALS*
• Overall Signal: {overall_signal:.2f} ({self._signal_label(overall_signal)})
• RSI: {rsi_signal:.2f} ({self._signal_label(rsi_signal)})
• MACD: {macd_signal:.2f} ({self._signal_label(macd_signal)})
• Volume: {volume_signal:.2f} ({self._signal_label(volume_signal)})
• Momentum: {momentum_signal:.2f} ({self._signal_label(momentum_signal)})

3️⃣ *RISK ASSESSMENT*
• Risk Score: {risk_score:.0f}/100 ({self._risk_label(risk_score)})
• Opportunity Score: {opportunity_score:.0f}/100
• Recommendation: {recommendation}

4️⃣ *PRICE POSITION*
• 52-Week High: ${fifty_two_week_high:.2f}
• Distance from High: {distance_from_high:.1f}% below
• Status: {self._position_label(distance_from_high)}
{news_section}
━━━━━━━━━━━━━━━━━━━━━━
*💡 REASONING:*
{reasoning}

━━━━━━━━━━━━━━━━━━━━━━
*KEY TAKEAWAYS:*
{self._generate_takeaways(stock)}

_This stock scored highest among all analyzed stocks right now._
"""

            await update.message.reply_text(message, parse_mode=ParseMode.MARKDOWN)

        except Exception as e:
            logger.error(f"Why command error: {e}")
            await update.message.reply_text(f"Error generating explanation: {str(e)}")

    def _signal_label(self, signal: float) -> str:
        """Convert signal value to label"""
        if signal > 0.6:
            return "Strong Bullish"
        elif signal > 0.3:
            return "Bullish"
        elif signal > -0.3:
            return "Neutral"
        elif signal > -0.6:
            return "Bearish"
        else:
            return "Strong Bearish"

    def _risk_label(self, risk: float) -> str:
        """Convert risk score to label"""
        if risk < 30:
            return "Low Risk"
        elif risk < 50:
            return "Moderate Risk"
        elif risk < 70:
            return "High Risk"
        else:
            return "Very High Risk"

    def _position_label(self, distance: float) -> str:
        """Label stock position relative to 52W high"""
        if distance < 5:
            return "⚠️ Near all-time high (risky)"
        elif distance < 15:
            return "⚡ Close to highs (moderate risk)"
        elif distance < 30:
            return "✅ Good entry point"
        else:
            return "🚀 Far from highs (best value)"

    def _generate_takeaways(self, stock: dict) -> str:
        """Generate key takeaways"""
        takeaways = []

        pred = stock.get('predictions', {})
        signals = stock.get('technical_signals', {})
        info = stock.get('info', {})

        return_7d = pred.get('expected_return_7d', 0)
        overall_signal = signals.get('overall_signal', 0)
        distance_from_high = info.get('distance_from_high', 0)

        # Positive factors
        if return_7d > 0.10:
            takeaways.append("✅ Strong upward prediction (+10%+ in 7 days)")
        if overall_signal > 0.5:
            takeaways.append("✅ Technical indicators show bullish momentum")
        if distance_from_high and distance_from_high > 20:
            takeaways.append("✅ Far from 52-week high (room to grow)")

        # Risk factors
        if distance_from_high and distance_from_high < 10:
            takeaways.append("⚠️ Near 52-week high (watch for reversal)")
        if signals.get('volume_signal', 0) > 0.7:
            takeaways.append("✅ Strong volume confirms the move")

        if not takeaways:
            takeaways.append("• Balanced risk/reward profile")

        return "\n".join(takeaways)

    async def invested_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Handle /invested command - track an investment"""
        if not context.args or len(context.args) < 2:
            await update.message.reply_text(
                "Usage: `/invested SYMBOL PRICE [SHARES]`\n"
                "Example: `/invested SNDL 0.45 100`",
                parse_mode=ParseMode.MARKDOWN
            )
            return

        try:
            symbol = context.args[0].upper()
            buy_price = float(context.args[1])
            shares = float(context.args[2]) if len(context.args) > 2 else 1.0

            chat_id = update.effective_chat.id

            # INVESTJA RULE: Check price is $2 or above
            if self.investja.is_enabled() and buy_price < 2.00:
                await update.message.reply_text(
                    f"❌ *INVESTJA RULE VIOLATION*\n\n"
                    f"Cannot buy {symbol} at ${buy_price:.2f}\n\n"
                    f"⚠️ Investja competition requires stocks to be $2.00 or higher.\n\n"
                    f"Find stocks above $2 with /bestpick",
                    parse_mode=ParseMode.MARKDOWN
                )
                return

            # Add investment
            investment = self.tracker.add_investment(
                chat_id=chat_id,
                symbol=symbol,
                buy_price=buy_price,
                shares=shares
            )

            # Show investja warning if applicable
            investja_warning = ""
            if self.investja.is_enabled():
                investja_warning = "\n⚠️ *INVESTJA RULE:* You must hold for 1 hour before selling\n"

            message = f"""
*INVESTMENT TRACKED*

*Stock:* {symbol}
*Buy Price:* ${buy_price:.2f}
*Shares:* {shares}
*Total Cost:* ${buy_price * shares:.2f}
{investja_warning}
I'll monitor this stock and alert you when:
• TimesFM predicts a price drop
• Technical signals turn negative
• You hit +10% profit target
• You hit -7% stop loss

Use /portfolio to see all investments
Use /checkpositions to get sell alerts
"""

            await update.message.reply_text(message, parse_mode=ParseMode.MARKDOWN)

        except ValueError:
            await update.message.reply_text("Invalid price or shares. Use numbers only.")
        except Exception as e:
            logger.error(f"Invested error: {e}")
            await update.message.reply_text(f"Error tracking investment: {str(e)}")

    async def portfolio_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Handle /portfolio command - show all investments"""
        chat_id = update.effective_chat.id
        portfolio = self.tracker.get_portfolio_summary(chat_id)

        if portfolio['total_investments'] == 0:
            await update.message.reply_text(
                "You have no active investments.\n\n"
                "Use /bestpick to find a stock, then /invested to track it!"
            )
            return

        message = "*YOUR PORTFOLIO*\n\n"

        for inv in portfolio['active']:
            symbol = inv['symbol']
            buy_price = inv['buy_price']
            shares = inv['shares']
            buy_date = inv['buy_date'][:10]

            message += f"*{symbol}*\n"
            message += f"  Buy: ${buy_price:.2f} x {shares} shares\n"
            message += f"  Date: {buy_date}\n"
            message += f"  Cost: ${buy_price * shares:.2f}\n\n"

        message += f"_Total: {portfolio['total_investments']} active investment(s)_\n\n"
        message += "Use /checkpositions to check if you should sell"

        await update.message.reply_text(message, parse_mode=ParseMode.MARKDOWN)

    async def check_positions_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Handle /checkpositions - analyze all investments for sell signals"""
        chat_id = update.effective_chat.id
        portfolio = self.tracker.get_portfolio_summary(chat_id)

        if portfolio['total_investments'] == 0:
            await update.message.reply_text("You have no active investments to check.")
            return

        await update.message.reply_text(f"Checking {portfolio['total_investments']} position(s)...")

        if self.analyzer is None:
            self.analyzer = PennyStockAnalyzer()

        for inv in portfolio['active']:
            symbol = inv['symbol']
            buy_price = inv['buy_price']
            shares = inv['shares']

            try:
                # Analyze current state
                result = await asyncio.to_thread(
                    self.analyzer.analyze_stock,
                    symbol,
                    use_gpt=False
                )

                if not result:
                    await update.message.reply_text(f"Could not analyze {symbol}")
                    continue

                info = result.get('info', {})
                current_price = info.get('price', 0)

                # Check profit targets
                profit_check = self.tracker.check_profit_targets(buy_price, current_price)

                # Check technical sell signals
                sell_signals = self.tracker.check_sell_signals(symbol, current_price, result)

                # Calculate current P&L
                profit_loss = (current_price - buy_price) * shares
                profit_pct = ((current_price - buy_price) / buy_price) * 100

                # Convert prices
                current_price_display = self.currency.format_dual_currency(current_price)
                buy_price_display = self.currency.format_price(buy_price)
                profit_loss_display = self.currency.format_price(abs(profit_loss))
                profit_sign = "+" if profit_loss >= 0 else "-"

                # Build alert message
                if profit_check['should_sell'] or sell_signals['should_sell']:
                    urgency = "URGENT" if profit_check.get('urgency') == 'urgent' or sell_signals.get('urgency') == 'urgent' else "ALERT"

                    message = f"""
*{urgency}: {symbol}*

*Current Price:* {current_price_display}
*Your Buy Price:* {buy_price_display}
*Profit/Loss:* {profit_sign}{profit_loss_display} ({profit_pct:+.1f}%)

*SELL RECOMMENDATION:*
"""
                    if profit_check['should_sell']:
                        message += f"• {profit_check['reason']}\n"

                    for reason in sell_signals['reasons']:
                        message += f"• {reason}\n"

                    message += f"\n_Consider selling {shares} shares at {current_price_display}_"

                else:
                    # No sell signal - just update
                    message = f"""
*{symbol} Update*

Current: {current_price_display}
Your Buy: {buy_price_display}
P&L: {profit_sign}{profit_loss_display} ({profit_pct:+.1f}%)

*Status:* HOLD - No sell signals yet
"""

                await update.message.reply_text(message, parse_mode=ParseMode.MARKDOWN)

            except Exception as e:
                logger.error(f"Error checking {symbol}: {e}")
                await update.message.reply_text(f"Error analyzing {symbol}")

    async def sold_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Handle /sold command - close an investment"""
        if not context.args or len(context.args) < 2:
            await update.message.reply_text(
                "Usage: `/sold SYMBOL PRICE`\n"
                "Example: `/sold SNDL 0.55`",
                parse_mode=ParseMode.MARKDOWN
            )
            return

        try:
            symbol = context.args[0].upper()
            sell_price = float(context.args[1])
            chat_id = update.effective_chat.id

            # Close investment (with Investja 1-hour check)
            success, message_text = self.tracker.close_investment(
                chat_id,
                symbol,
                sell_price,
                investja_mode_active=self.investja.is_enabled()
            )

            if success:
                # Get the closed investment details
                investments = self.tracker.investments.get(str(chat_id), [])
                closed_inv = next((inv for inv in investments if inv['symbol'] == symbol and inv['status'] == 'closed'), None)

                if closed_inv:
                    profit_loss = closed_inv.get('profit_loss', 0)
                    profit_pct = closed_inv.get('profit_pct', 0)

                    message = f"""
*POSITION CLOSED*

*Stock:* {symbol}
*Sell Price:* ${sell_price:.2f}
*Profit/Loss:* ${profit_loss:.2f} ({profit_pct:+.1f}%)

{"Nice profit! 🎉" if profit_loss > 0 else "Better luck next time!"}

Use /bestpick to find your next opportunity!
"""
                else:
                    message = f"Position {symbol} closed at ${sell_price:.2f}"

                await update.message.reply_text(message, parse_mode=ParseMode.MARKDOWN)
            else:
                # Failed - show error message (might be 1-hour rule violation)
                await update.message.reply_text(message_text, parse_mode=ParseMode.MARKDOWN)

        except ValueError:
            await update.message.reply_text("Invalid sell price. Use numbers only.")
        except Exception as e:
            logger.error(f"Sold error: {e}")
            await update.message.reply_text(f"Error closing position: {str(e)}")

    async def alerts_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Handle /alerts command - info about automated alerts"""
        alert_status = "ENABLED" if self.auto_alerts and self.auto_alerts.is_running else "DISABLED"
        scanner_status = "ENABLED" if self.realtime_scanner and self.realtime_scanner.is_running else "DISABLED"

        # Get dynamic watchlist info
        watchlist_size = len(self.realtime_scanner.watchlist) if self.realtime_scanner else 0

        alerts_text = f"""
*AUTOMATED SYSTEM STATUS*

*Scheduled Alerts:* {alert_status}
*Real-Time Scanner:* {scanner_status}
*Dynamic Watchlist:* {watchlist_size} stocks

*REAL-TIME SCANNER (Every 60 seconds):*
• Scans dynamic watchlist continuously
• Detects IMMEDIATE buy signals
• Monitors your positions for URGENT sells
• Analyzes news sentiment automatically
• Instant alerts when action needed

*HOURLY OPTIMIZATION (Every 60 minutes):*
• Removes underperforming stocks (avg score <40)
• Discovers new volume leaders & breakouts
• Adds promising opportunities
• Self-optimizing watchlist

*SCHEDULED ALERTS:*
• 9:00 AM - Morning Report (5 picks)
• 1:00 PM - Midday Update (3 picks)
• 6:00 PM - Evening Summary (3 picks)

*What Triggers URGENT Alerts:*
BUY NOW signals:
• Strong breakout + volume spike
• Momentum surge detected
• AI predicts +12%+ move
• 🆕 Bullish news sentiment (+1 urgency)
• 🆕 Insider buying detected

SELL NOW signals:
• Profit target hit (+10%)
• Stop loss hit (-7%)
• Momentum reversal
• AI predicts drop
• 🆕 Bearish news sentiment

*NEW Features:*
✅ News sentiment integration
✅ Insider trading detection
✅ Earnings date warnings
✅ Auto-discovery of new stocks
✅ Auto-removal of bad performers

*Cost:* $0/month (all free APIs) 🎉

You don't need to do anything - alerts come automatically!
Use /scanstatus to see current watchlist stats.
"""
        await update.message.reply_text(alerts_text, parse_mode=ParseMode.MARKDOWN)

    async def alertnow_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Handle /alertnow - trigger immediate alert"""
        if not self.auto_alerts:
            await update.message.reply_text("Automated alerts not configured.")
            return

        await update.message.reply_text("Running immediate scan for best picks...")

        try:
            await self.auto_alerts.find_and_send_best_picks(num_picks=5)
        except Exception as e:
            logger.error(f"Alert now error: {e}")
            await update.message.reply_text(f"Error: {str(e)}")

    async def smartmode_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Handle /smartmode - toggle smart scanning mode"""
        if not self.realtime_scanner:
            await update.message.reply_text("Real-time scanner not configured.")
            return

        if self.realtime_scanner.smart_mode:
            # Disable smart mode
            self.realtime_scanner.disable_smart_mode()
            message = """
*SMART MODE: DISABLED*

Now scanning ALL 200+ stocks every minute.

Higher chance of finding opportunities!
More alerts but some may be lower quality.

Use /smartmode again to enable smart mode.
"""
        else:
            # Enable smart mode
            self.realtime_scanner.enable_smart_mode()
            message = """
*SMART MODE: ENABLED*

Now scanning only TOP 10 best stocks.

Benefits:
• Faster scans (10 vs 200+ stocks)
• Higher quality signals
• Less spam
• Focus on proven performers

The top 10 list updates every 30 minutes.

Use /smartmode again to scan all stocks.
"""

        await update.message.reply_text(message, parse_mode=ParseMode.MARKDOWN)

    async def scanstatus_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Handle /scanstatus - show current scanning status"""
        if not self.realtime_scanner:
            await update.message.reply_text("Real-time scanner not active.")
            return

        mode = "SMART (Top 10)" if self.realtime_scanner.smart_mode else f"FULL ({len(self.realtime_scanner.watchlist)} stocks)"
        top_10 = ', '.join(self.realtime_scanner.top_performers) if self.realtime_scanner.top_performers else "Updating..."

        # Get dynamic stock manager status
        stock_manager_report = ""
        if hasattr(self.realtime_scanner, 'stock_manager'):
            stock_manager_report = self.realtime_scanner.stock_manager.get_status_report()

        status_text = f"""
*SCANNER STATUS*

*Mode:* {mode}
*Interval:* Every 60 seconds
*Status:* {"RUNNING" if self.realtime_scanner.is_running else "STOPPED"}

*Total Watchlist:* {len(self.realtime_scanner.watchlist)} stocks

*Current Top 10 Performers:*
{top_10}

{stock_manager_report}

Use /smartmode to toggle between modes
Use /optimizewatchlist to manually optimize now
"""
        await update.message.reply_text(status_text, parse_mode=ParseMode.MARKDOWN)

    async def optimize_watchlist_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Handle /optimizewatchlist - manually trigger watchlist optimization"""
        if not self.realtime_scanner:
            await update.message.reply_text("Real-time scanner not active.")
            return

        await update.message.reply_text("🔄 Optimizing watchlist...")

        try:
            # Run optimization in background
            await asyncio.to_thread(self.realtime_scanner.stock_manager.optimize_watchlist)

            # Refresh watchlist
            self.realtime_scanner.watchlist = self.realtime_scanner.stock_manager.get_watchlist()

            # Get status report
            report = self.realtime_scanner.stock_manager.get_status_report()

            await update.message.reply_text(
                f"✅ Watchlist optimized!\n\n{report}",
                parse_mode=ParseMode.MARKDOWN
            )

        except Exception as e:
            logger.error(f"Error optimizing watchlist: {e}")
            await update.message.reply_text(f"Error during optimization: {str(e)}")

    async def setportfolio_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Handle /setportfolio - configure portfolio value"""
        if not context.args:
            await update.message.reply_text(
                "Usage: `/setportfolio AMOUNT`\n"
                "Example: `/setportfolio 5000`\n\n"
                "This sets your total portfolio value for position sizing.",
                parse_mode=ParseMode.MARKDOWN
            )
            return

        try:
            amount = float(context.args[0])
            if amount < 100:
                await update.message.reply_text("Portfolio value must be at least $100")
                return

            self.position_sizer.set_portfolio_value(amount)

            message = f"""
*PORTFOLIO UPDATED*

New Portfolio Value: ${amount:,.2f}

This affects position sizing for all alerts.
Your recommended investments will be adjusted accordingly.

Use /portfolioinfo to see full settings.
"""
            await update.message.reply_text(message, parse_mode=ParseMode.MARKDOWN)

        except ValueError:
            await update.message.reply_text("Invalid amount. Use numbers only.")

    async def setrisk_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Handle /setrisk - set risk per trade"""
        if not context.args:
            await update.message.reply_text(
                "Usage: `/setrisk PERCENT`\n"
                "Example: `/setrisk 2.5`\n\n"
                "Sets how much of your portfolio to risk per trade (1-5%).\n"
                "2% is recommended for most traders.",
                parse_mode=ParseMode.MARKDOWN
            )
            return

        try:
            risk_pct = float(context.args[0])
            self.position_sizer.set_risk_per_trade(risk_pct)

            message = f"""
*RISK UPDATED*

Risk Per Trade: {self.position_sizer.settings['risk_per_trade_pct']:.1f}%

With portfolio of ${self.position_sizer.settings['portfolio_value']:,.2f}:
• You'll risk ${self.position_sizer.settings['portfolio_value'] * self.position_sizer.settings['risk_per_trade_pct'] / 100:.2f} per trade
• Stop loss at -7% protects your capital

Use /portfolioinfo to see full settings.
"""
            await update.message.reply_text(message, parse_mode=ParseMode.MARKDOWN)

        except ValueError:
            await update.message.reply_text("Invalid percentage. Use numbers only.")

    async def conservative_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Handle /conservative - toggle conservative mode"""
        current = self.position_sizer.settings['conservative_mode']
        self.position_sizer.set_conservative_mode(not current)

        new_status = "ENABLED" if not current else "DISABLED"

        message = f"""
*CONSERVATIVE MODE: {new_status}*

{"Enabled - Position sizes reduced by 30% for extra safety" if not current else "Disabled - Normal position sizing resumed"}

Current Settings:
• Portfolio: ${self.position_sizer.settings['portfolio_value']:,.2f}
• Risk Per Trade: {self.position_sizer.settings['risk_per_trade_pct']:.1f}%
• Conservative: {new_status}

Use /portfolioinfo for full details.
"""
        await update.message.reply_text(message, parse_mode=ParseMode.MARKDOWN)

    async def portfolioinfo_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Handle /portfolioinfo - show portfolio settings"""
        summary = self.position_sizer.get_settings_summary()
        await update.message.reply_text(summary, parse_mode=ParseMode.MARKDOWN)

    async def setcurrency_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Handle /setcurrency - change currency"""
        if not context.args:
            info = self.currency.get_currency_info()
            available = ', '.join(self.currency.settings['available_currencies'])

            message = f"""
*CURRENT CURRENCY*

Currency: {info['currency']}
Exchange Rate: 1 USD = {info['rate']:.2f} {info['currency']}
Last Updated: {info['last_update']}
Status: {"Live" if info['is_live'] else "Using cached rates"}

*Available Currencies:*
{available}

*Usage:*
`/setcurrency CAD` - Canadian Dollars
`/setcurrency USD` - US Dollars
`/setcurrency EUR` - Euros
`/setcurrency GBP` - British Pounds
`/setcurrency AUD` - Australian Dollars
"""
            await update.message.reply_text(message, parse_mode=ParseMode.MARKDOWN)
            return

        new_currency = context.args[0].upper()

        if self.currency.set_default_currency(new_currency):
            rate = self.currency.get_exchange_rate('USD', new_currency)

            message = f"""
*CURRENCY UPDATED*

New Currency: {new_currency}
Exchange Rate: 1 USD = {rate:.2f} {new_currency}

All prices will now be shown in {new_currency}.
Stock prices from Yahoo Finance (USD) will be automatically converted.

Example: $100 USD = {self.currency.format_price(100)}
"""
            await update.message.reply_text(message, parse_mode=ParseMode.MARKDOWN)
        else:
            await update.message.reply_text(
                f"Invalid currency: {new_currency}\n"
                f"Available: {', '.join(self.currency.settings['available_currencies'])}"
            )

    async def convert_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Handle /convert - quick currency conversion"""
        if not context.args or len(context.args) < 2:
            await update.message.reply_text(
                "Usage: `/convert AMOUNT CURRENCY`\n"
                "Example: `/convert 1000 CAD`\n\n"
                "Converts USD to specified currency.",
                parse_mode=ParseMode.MARKDOWN
            )
            return

        try:
            amount = float(context.args[0])
            to_currency = context.args[1].upper()

            if to_currency not in self.currency.settings['available_currencies']:
                await update.message.reply_text(f"Invalid currency: {to_currency}")
                return

            converted = self.currency.convert(amount, 'USD', to_currency)
            rate = self.currency.get_exchange_rate('USD', to_currency)

            message = f"""
*CURRENCY CONVERSION*

${amount:,.2f} USD = {self.currency.format_price(amount, to_currency)}

Exchange Rate: 1 USD = {rate:.2f} {to_currency}
"""
            await update.message.reply_text(message, parse_mode=ParseMode.MARKDOWN)

        except ValueError:
            await update.message.reply_text("Invalid amount. Use numbers only.")

    async def investja_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Handle /investja - enable competition mode"""
        if not context.args:
            # Show current status
            message = self.investja.get_info_message()
            message += "\n\n*Available Regions:*"
            message += "\n`/investja ON` - Ontario (9:35 AM - 4:00 PM)"
            message += "\n`/investja BC` - British Columbia (6:35 AM - 1:00 PM)"
            message += "\n`/investja AB` - Alberta (7:35 AM - 2:00 PM)"
            message += "\n`/investja SK` - Saskatchewan (8:35 AM - 3:00 PM)"
            message += "\n`/investja NS` - Nova Scotia (10:35 AM - 5:00 PM)"
            message += "\n`/investja NL` - Newfoundland (11:05 AM - 5:30 PM)"
            message += "\n\n`/investja off` - Disable mode"

            await update.message.reply_text(message, parse_mode=ParseMode.MARKDOWN)
            return

        arg = context.args[0].upper()

        if arg == 'OFF':
            success, msg = self.investja.disable()
            await update.message.reply_text(f"*{msg}*\n\nReal-time alerts resumed 24/7", parse_mode=ParseMode.MARKDOWN)
        else:
            success, msg = self.investja.enable(arg)
            if success:
                status = self.investja.get_market_status()
                await update.message.reply_text(
                    f"*{msg}*\n\n"
                    f"Market Status: {status['message']}\n\n"
                    f"*COMPETITION MODE ACTIVE:*\n"
                    f"• Filters out 52-week highs\n"
                    f"• Targets 15%+ monthly gains\n"
                    f"• High momentum stocks only\n"
                    f"• Alerts paused outside trading hours\n\n"
                    f"Good luck winning! 🏆",
                    parse_mode=ParseMode.MARKDOWN
                )
            else:
                await update.message.reply_text(msg)

    async def marketstatus_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Handle /marketstatus - check if market is open"""
        if not self.investja.is_enabled():
            await update.message.reply_text("Investja mode not active. Use /investja to enable.")
            return

        status = self.investja.get_market_status()

        status_emoji = "✅" if status['open'] else "🔴"

        message = f"""
*MARKET STATUS*

{status_emoji} {status['message']}

Region: {self.investja.settings['region']}
Real-time alerts: {"ACTIVE" if status['open'] else "PAUSED"}
"""

        await update.message.reply_text(message, parse_mode=ParseMode.MARKDOWN)

    async def settings_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Handle /settings command"""
        alert_status = "ON" if self.auto_alerts and self.auto_alerts.is_running else "OFF"
        scanner_status = "ON" if self.realtime_scanner and self.realtime_scanner.is_running else "OFF"
        mode_text = "GPT MODE (PAID)" if self.use_gpt else "FREE MODE"

        # Get dynamic watchlist info
        watchlist_size = len(self.realtime_scanner.watchlist) if self.realtime_scanner else 0
        smart_mode = "ENABLED (Top 10)" if (self.realtime_scanner and self.realtime_scanner.smart_mode) else "DISABLED (Full scan)"

        settings_text = f"""
⚙️ *Current Settings* (v2.0 Enhanced)

*System Status:*
• Analysis Mode: {mode_text}
• AI Model: {self.gpt_model}
• Automated Alerts: {alert_status}
• Real-Time Scanner: {scanner_status}
• Dynamic Watchlist: {watchlist_size} stocks
• Smart Mode: {smart_mode}

*Alert Schedule:*
• Morning: 9:00 AM
• Midday: 1:00 PM
• Evening: 6:00 PM

*Real-Time Scanning:*
• Interval: Every 60 seconds
• Watchlist Optimization: Every 60 minutes
• News Analysis: Enabled ✅
• Insider Detection: Enabled ✅

*NEW v2.0 Features:*
• Fundamental Analysis: Enabled ✅
• 35+ Financial Metrics: Enabled ✅
• Portfolio Diversification: Enabled ✅
• Value + Growth Grading: Enabled ✅
• Enhanced Risk Management: Enabled ✅

*Analysis Parameters:*
• Max Penny Stock Price: ${config.PENNY_STOCK_MAX_PRICE}
• Min Volume: {config.MIN_VOLUME:,}
• Ideal P/E Ratio: {config.IDEAL_PE_RATIO}
• Max Debt/Equity: {config.MAX_DEBT_TO_EQUITY}
• Min ROE: {config.MIN_ROE * 100:.0f}%
• TimesFM Predictions: Enabled ✅
• Technical Indicators: 15+ enabled ✅

*Scoring Weights:*
• GPT Analysis: 25%
• Technical Signals: 20%
• Price Predictions: 20%
• Fundamental Analysis: 20% (NEW!)
• Volume/Momentum: 10%
• Risk Adjustment: 5%

*Dynamic Management:*
• Min Score Threshold: 40/100
• Auto-Remove: After 10 scans
• Max Watchlist Size: 200 stocks
• Min Watchlist Size: 50 stocks

*Commands:*
/mode - Toggle FREE/GPT mode
/status - View detailed mode info
/alerts - Full system info
/alertnow - Get picks now
/scanstatus - View watchlist stats
/optimizewatchlist - Trigger optimization
/smartmode - Toggle scan mode

*Cost:* {("~$0.63 per 100 stocks" if self.use_gpt else "$0/month (FREE!)")} 🎉

To modify core settings, edit `config.py`
To adjust dynamic thresholds, edit `dynamic_stock_manager.py`
"""
        await update.message.reply_text(settings_text, parse_mode=ParseMode.MARKDOWN)

    async def error_handler(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Handle errors"""
        logger.error(f"Update {update} caused error {context.error}")

        if update and update.message:
            await update.message.reply_text(
                "❌ An error occurred. Please try again later."
            )

    def run(self):
        """Run the bot"""
        if not config.TELEGRAM_BOT_TOKEN:
            logger.error("TELEGRAM_BOT_TOKEN not set in .env file!")
            return

        # Create application
        self.app = Application.builder().token(config.TELEGRAM_BOT_TOKEN).build()

        # Add handlers
        self.app.add_handler(CommandHandler("start", self.start_command))
        self.app.add_handler(CommandHandler("help", self.help_command))

        # Mode control commands
        self.app.add_handler(CommandHandler("mode", self.mode_command))
        self.app.add_handler(CommandHandler("status", self.status_command))

        # Analysis commands
        self.app.add_handler(CommandHandler("bestpick", self.best_pick_command))
        self.app.add_handler(CommandHandler("why", self.why_command))
        self.app.add_handler(CommandHandler("scan", self.scan_command))
        self.app.add_handler(CommandHandler("quick", self.quick_scan_command))
        self.app.add_handler(CommandHandler("analyze", self.analyze_command))
        self.app.add_handler(CommandHandler("top", self.top_command))

        # Investment tracking commands
        self.app.add_handler(CommandHandler("invested", self.invested_command))
        self.app.add_handler(CommandHandler("portfolio", self.portfolio_command))
        self.app.add_handler(CommandHandler("checkpositions", self.check_positions_command))
        self.app.add_handler(CommandHandler("sold", self.sold_command))

        # Alert commands
        self.app.add_handler(CommandHandler("alerts", self.alerts_command))
        self.app.add_handler(CommandHandler("alertnow", self.alertnow_command))
        self.app.add_handler(CommandHandler("smartmode", self.smartmode_command))
        self.app.add_handler(CommandHandler("scanstatus", self.scanstatus_command))
        self.app.add_handler(CommandHandler("optimizewatchlist", self.optimize_watchlist_command))

        # Portfolio/position sizing commands
        self.app.add_handler(CommandHandler("setportfolio", self.setportfolio_command))
        self.app.add_handler(CommandHandler("setrisk", self.setrisk_command))
        self.app.add_handler(CommandHandler("conservative", self.conservative_command))
        self.app.add_handler(CommandHandler("portfolioinfo", self.portfolioinfo_command))

        # Currency commands
        self.app.add_handler(CommandHandler("setcurrency", self.setcurrency_command))
        self.app.add_handler(CommandHandler("convert", self.convert_command))

        # Investja competition commands
        self.app.add_handler(CommandHandler("investja", self.investja_command))
        self.app.add_handler(CommandHandler("marketstatus", self.marketstatus_command))

        # Other
        self.app.add_handler(CommandHandler("settings", self.settings_command))

        # Error handler
        self.app.add_error_handler(self.error_handler)

        # Initialize automated alerts
        if config.TELEGRAM_CHAT_IDS and config.TELEGRAM_CHAT_IDS[0]:
            self.auto_alerts = AutoAlerts(
                bot=self.app.bot,
                chat_ids=config.TELEGRAM_CHAT_IDS
            )
            self.realtime_scanner = RealtimeScanner(
                bot=self.app.bot,
                chat_ids=config.TELEGRAM_CHAT_IDS,
                position_sizer=self.position_sizer,
                currency_converter=self.currency,
                investja_mode=self.investja
            )
            logger.info("Automated alerts initialized")
            logger.info("Real-time scanner initialized")
            print("[OK] Automated alerts: ENABLED")
            print("[OK] Real-time scanner: ENABLED (60 sec intervals)")
        else:
            print("[!] Automated alerts: DISABLED (no chat IDs configured)")

        # Start bot
        logger.info("Starting Telegram bot...")
        print("Telegram Stock Bot is running!")
        print("Press Ctrl+C to stop")

        # Start bot with alerts and scanner in post_init
        async def post_init(application):
            if self.auto_alerts:
                # Start alerts scheduler in background
                asyncio.create_task(self.auto_alerts.schedule_loop(tracker=self.tracker))
            if self.realtime_scanner:
                # Start real-time scanner in background
                asyncio.create_task(self.realtime_scanner.realtime_loop(tracker=self.tracker))

        self.app.post_init = post_init
        self.app.run_polling(allowed_updates=Update.ALL_TYPES)


def main():
    """Main entry point"""
    bot = TelegramStockBot()
    bot.run()


if __name__ == "__main__":
    main()
