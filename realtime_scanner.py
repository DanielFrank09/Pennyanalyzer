#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Real-Time Trading Scanner - Scans every minute for immediate buy/sell signals
"""
import asyncio
import logging
from datetime import datetime
from typing import Dict, List, Optional
from telegram import Bot
from telegram.constants import ParseMode
import config
from main import PennyStockAnalyzer
from dynamic_stock_manager import DynamicStockManager
from news_analyzer import NewsAnalyzer

logger = logging.getLogger(__name__)


class RealtimeScanner:
    """Real-time market scanner for immediate trading opportunities"""

    def __init__(self, bot: Bot, chat_ids: list, position_sizer=None, currency_converter=None, investja_mode=None):
        self.bot = bot
        self.chat_ids = chat_ids
        self.analyzer = PennyStockAnalyzer()
        self.position_sizer = position_sizer
        self.currency = currency_converter
        self.investja = investja_mode
        self.is_running = False
        self.last_alerts = {}  # Track what we've alerted on to avoid spam

        # NEW: Dynamic stock management
        self.stock_manager = DynamicStockManager()
        self.news_analyzer = NewsAnalyzer()

        # Initialize watchlist with dynamic manager
        if not self.stock_manager.get_watchlist():
            # First run - populate with initial stocks
            logger.info("🔄 First run - building initial watchlist...")
            initial_stocks = self._build_comprehensive_watchlist()
            self.stock_manager.add_stocks(initial_stocks)

        self.watchlist = self.stock_manager.get_watchlist()
        self.smart_mode = False  # When True, only scan top 10 performers
        self.top_performers = []  # Dynamic top 10 list

    def _build_comprehensive_watchlist(self) -> List[str]:
        """Build list of 500+ stocks to scan"""
        stocks = []

        # Penny stocks (under $5) - EXPANDED
        penny_stocks = [
            'SNDL', 'GEVO', 'BNGO', 'OCGN', 'SENS', 'PLUG', 'FCEL', 'SOLO',
            'WKHS', 'RIDE', 'NKLA', 'FSR', 'GOEV', 'AYRO', 'ELMS', 'MULN',
            'APPH', 'ATXI', 'GBNH', 'CYCN', 'CLNN', 'TELL', 'AGRX', 'ATOS',
            'CLOV', 'BBIG', 'PROG', 'CEI', 'ATER', 'BBAI', 'SPRT', 'GFAI',
            'LILM', 'BLNK', 'CHPT', 'ENVX', 'QS', 'LCID', 'RIVN', 'ARVL',
            'ZOM', 'HITI', 'SGMD', 'MINE', 'TSNP', 'ALPP', 'ABML', 'HCMC',
            'OZSC', 'AITX', 'TLSS', 'PASO', 'VEON', 'VERU', 'AVXL', 'AXSM'
        ]

        # Growth stocks (momentum plays) - EXPANDED
        growth_stocks = [
            'TSLA', 'NVDA', 'AMD', 'PLTR', 'COIN', 'SOFI', 'HOOD', 'RBLX',
            'NIO', 'BABA', 'PDD', 'JD', 'DKNG', 'UPST', 'AFRM', 'SQ',
            'SNOW', 'CRWD', 'ZS', 'DDOG', 'NET', 'SHOP', 'ROKU', 'PINS',
            'UBER', 'LYFT', 'ABNB', 'DASH', 'MELI', 'SE', 'GRAB', 'NU',
            'PATH', 'BILL', 'GTLB', 'MDB', 'ESTC', 'DKNG', 'PENN', 'ARKK',
            'ARKG', 'ARKF', 'ARKW', 'ARKQ', 'PRNT', 'IZRL', 'BETZ', 'FINX'
        ]

        # Tech mega caps (for stability signals) - EXPANDED
        tech_stocks = [
            'AAPL', 'MSFT', 'GOOGL', 'AMZN', 'META', 'NFLX', 'INTC', 'CSCO',
            'ORCL', 'CRM', 'ADBE', 'PYPL', 'V', 'MA', 'DIS', 'CMCSA',
            'IBM', 'HPE', 'HPQ', 'DELL', 'QCOM', 'TXN', 'AVGO', 'AMAT',
            'LRCX', 'KLAC', 'MRVL', 'MU', 'WDC', 'STX', 'SWKS', 'MCHP'
        ]

        # Biotech/pharma (volatile movers) - EXPANDED
        biotech_stocks = [
            'MRNA', 'BNTX', 'NVAX', 'SAVA', 'SEEL', 'BLUE', 'BMRN', 'VRTX',
            'IONS', 'ARWR', 'CRSP', 'EDIT', 'NTLA', 'BEAM', 'FATE', 'VERV',
            'SRPT', 'ALNY', 'REGN', 'BIIB', 'GILD', 'AMGN', 'ABBV', 'LLY',
            'PFE', 'JNJ', 'MRK', 'AZN', 'NVO', 'SNY', 'GSK', 'BMY'
        ]

        # Meme stocks (high retail interest) - EXPANDED
        meme_stocks = [
            'GME', 'AMC', 'BB', 'NOK', 'EXPR', 'KOSS', 'NAKD', 'SNDL',
            'SPCE', 'WISH', 'CLOV', 'WKHS', 'SKLZ', 'SOFI', 'BBBY', 'BYND',
            'TLRY', 'APHA', 'CGC', 'CRON', 'ACB', 'HEXO', 'OGI', 'SNDL'
        ]

        # Energy/commodity plays - EXPANDED
        energy_stocks = [
            'FCEL', 'PLUG', 'BE', 'RUN', 'ENPH', 'SEDG', 'NOVA', 'CSIQ',
            'JKS', 'DQ', 'MAXN', 'SOL', 'VWDRY', 'PCRFY', 'XOM', 'CVX',
            'COP', 'SLB', 'HAL', 'OXY', 'MPC', 'PSX', 'VLO', 'HES',
            'DVN', 'EOG', 'PXD', 'FANG', 'MRO', 'APA', 'OVV', 'MTDR'
        ]

        # SPACs and recent IPOs - EXPANDED
        spac_ipo_stocks = [
            'DWAC', 'CFVI', 'PHUN', 'BENE', 'IRNT', 'OPAD', 'TMC', 'GROM',
            'LIDR', 'AVPT', 'BODY', 'CLBT', 'TALK', 'VLTA', 'PAYO', 'HIPO',
            'DNA', 'OPEN', 'BROS', 'RIVN', 'LCID', 'GGPI', 'PSFE', 'BARK'
        ]

        # Finance/Fintech - NEW CATEGORY
        finance_stocks = [
            'JPM', 'BAC', 'WFC', 'C', 'GS', 'MS', 'BLK', 'SCHW',
            'AXP', 'COF', 'USB', 'PNC', 'TFC', 'BK', 'STT', 'NTRS',
            'SQ', 'PYPL', 'COIN', 'HOOD', 'SOFI', 'AFRM', 'UPST', 'LC'
        ]

        # Consumer/Retail - NEW CATEGORY
        consumer_stocks = [
            'AMZN', 'WMT', 'TGT', 'COST', 'HD', 'LOW', 'NKE', 'SBUX',
            'MCD', 'CMG', 'YUM', 'DPZ', 'QSR', 'WING', 'EAT', 'DNUT',
            'ETSY', 'EBAY', 'CHWY', 'W', 'BKNG', 'EXPE', 'ABNB', 'UBER'
        ]

        # Industrial/Manufacturing - NEW CATEGORY
        industrial_stocks = [
            'BA', 'CAT', 'DE', 'HON', 'MMM', 'GE', 'LMT', 'RTX',
            'UPS', 'FDX', 'DAL', 'UAL', 'AAL', 'LUV', 'JBLU', 'SAVE',
            'F', 'GM', 'TSLA', 'RIVN', 'LCID', 'NIO', 'XPEV', 'LI'
        ]

        # Add all categories
        stocks.extend(penny_stocks)
        stocks.extend(growth_stocks)
        stocks.extend(tech_stocks)
        stocks.extend(biotech_stocks)
        stocks.extend(meme_stocks)
        stocks.extend(energy_stocks)
        stocks.extend(finance_stocks)
        stocks.extend(consumer_stocks)
        stocks.extend(industrial_stocks)
        stocks.extend(spac_ipo_stocks)

        # Remove duplicates
        stocks = list(set(stocks))

        logger.info(f"Built watchlist with {len(stocks)} stocks")
        return stocks

    async def send_urgent_alert(self, message: str):
        """Send urgent alert to all users (respects investja trading hours)"""
        # Check if we should send alerts (investja mode might pause them)
        if self.investja and not self.investja.should_send_alert():
            logger.info("Alert suppressed - outside investja trading hours")
            return

        for chat_id in self.chat_ids:
            try:
                await self.bot.send_message(
                    chat_id=chat_id,
                    text=message,
                    parse_mode=ParseMode.MARKDOWN
                )
            except Exception as e:
                logger.error(f"Error sending urgent alert to {chat_id}: {e}")

    def detect_immediate_buy_signal(self, symbol: str, analysis: Dict) -> Optional[Dict]:
        """Detect if stock should be bought RIGHT NOW - STRICT CRITERIA + NEWS"""
        signals = analysis.get('technical_signals', {})
        predictions = analysis.get('predictions', {})
        info = analysis.get('info', {})

        # Get key indicators
        overall_signal = signals.get('overall_signal', 0)
        rsi_signal = signals.get('rsi_signal', 0)
        macd_signal = signals.get('macd_signal', 0)
        volume_signal = signals.get('volume_signal', 0)
        momentum_signal = signals.get('momentum_signal', 0)

        expected_return_7d = predictions.get('expected_return_7d', 0)
        expected_return_30d = predictions.get('expected_return_30d', 0)
        price = info.get('price', 0)
        volume = info.get('volume', 0)

        # NEW: Get news sentiment
        try:
            news_analysis = self.news_analyzer.get_comprehensive_analysis(symbol)
            sentiment_score = news_analysis['sentiment']['sentiment_score']
            sentiment_label = news_analysis['sentiment']['sentiment_label']
            news_boost = news_analysis.get('recommendation_boost', 0)
        except Exception as e:
            logger.debug(f"Could not get news for {symbol}: {e}")
            sentiment_score = 0
            sentiment_label = 'Neutral'
            news_boost = 0

        buy_urgency = 0
        reasons = []

        # STRICTER IMMEDIATE BUY signals (to avoid false positives):

        # 1. STRONG BREAKOUT - All conditions must be met + positive news
        if (overall_signal > 0.7 and momentum_signal > 0.8 and
            volume_signal > 0.7 and expected_return_7d > 0.10 and
            expected_return_30d > 0.15):
            buy_urgency = 10
            reasons.append(f"STRONG BREAKOUT: All signals bullish")
            reasons.append(f"Momentum: {momentum_signal:.2f} | Volume surge detected")
            reasons.append(f"AI predicts +{expected_return_7d*100:.1f}% (7D), +{expected_return_30d*100:.1f}% (30D)")

        # 2. VOLUME EXPLOSION - Must have strong prediction too
        elif (volume_signal > 0.9 and overall_signal > 0.6 and
              expected_return_7d > 0.08):
            buy_urgency = 9
            reasons.append(f"VOLUME EXPLOSION: Massive buying pressure")
            reasons.append(f"Technical score: {overall_signal:.2f}")
            reasons.append(f"AI confirms upward momentum")

        # 3. AI SUPER PREDICTION - Only if prediction is VERY strong
        elif (expected_return_7d > 0.15 and expected_return_30d > 0.25 and
              overall_signal > 0.4 and momentum_signal > 0.5):
            buy_urgency = 8
            reasons.append(f"AI SUPER SIGNAL: +{expected_return_7d*100:.1f}% (7D), +{expected_return_30d*100:.1f}% (30D)")
            reasons.append(f"Technical momentum confirming")

        # 4. PERFECT BOUNCE - Oversold + strong reversal
        elif (rsi_signal > 0.7 and macd_signal > 0.7 and
              momentum_signal > 0.6 and expected_return_7d > 0.08):
            buy_urgency = 7
            reasons.append(f"PERFECT BOUNCE: Oversold reversal confirmed")
            reasons.append(f"MACD crossover + RSI recovery")

        # NEW: News sentiment boost/penalty
        if sentiment_score > 0.3:
            buy_urgency += 1
            reasons.append(f"📰 {sentiment_label} news sentiment")
        elif sentiment_score < -0.3:
            buy_urgency -= 2
            reasons.append(f"⚠️ {sentiment_label} news - caution advised")

        # Only alert if urgency is 7+ (very strict)
        if buy_urgency >= 7:
            return {
                'signal': 'BUY_NOW',
                'urgency': buy_urgency,
                'price': price,
                'reasons': reasons,
                'expected_return': expected_return_7d,
                'expected_return_30d': expected_return_30d,
                'score': analysis.get('composite_score', 0),
                'volume': volume
            }

        return None

    def detect_immediate_sell_signal(self, symbol: str, analysis: Dict,
                                     buy_price: float) -> Optional[Dict]:
        """Detect if position should be sold RIGHT NOW"""
        signals = analysis.get('technical_signals', {})
        predictions = analysis.get('predictions', {})
        info = analysis.get('info', {})

        current_price = info.get('price', 0)
        profit_pct = ((current_price - buy_price) / buy_price) * 100

        overall_signal = signals.get('overall_signal', 0)
        rsi_signal = signals.get('rsi_signal', 0)
        momentum_signal = signals.get('momentum_signal', 0)
        expected_return_7d = predictions.get('expected_return_7d', 0)

        sell_urgency = 0
        reasons = []

        # IMMEDIATE SELL signals:

        # 1. Hit profit target (10%+)
        if profit_pct >= 10:
            sell_urgency = 10
            reasons.append(f"PROFIT TARGET: +{profit_pct:.1f}% gain achieved!")
            reasons.append(f"Lock in ${(current_price - buy_price):.2f} per share")

        # 2. Stop loss hit (7%+ loss)
        elif profit_pct <= -7:
            sell_urgency = 10
            reasons.append(f"STOP LOSS: -{abs(profit_pct):.1f}% loss")
            reasons.append(f"Cut losses before it drops further")

        # 3. Momentum reversal (was positive, now negative)
        elif overall_signal < -0.5 and momentum_signal < -0.6:
            sell_urgency = 9
            reasons.append(f"MOMENTUM REVERSAL: Strong selling pressure")
            reasons.append(f"Technical signals turned bearish")

        # 4. Bearish prediction + negative technicals
        elif expected_return_7d < -0.05 and overall_signal < -0.3:
            sell_urgency = 8
            reasons.append(f"BEARISH ALERT: TimesFM predicts {expected_return_7d*100:.1f}% drop")
            reasons.append(f"Technicals confirm downtrend")

        # 5. Small profit but turning bearish (take profit before it reverses)
        elif profit_pct > 3 and overall_signal < -0.3:
            sell_urgency = 7
            reasons.append(f"TAKE PROFIT: Up {profit_pct:.1f}% but signals turning negative")

        if sell_urgency >= 7:
            return {
                'signal': 'SELL_NOW',
                'urgency': sell_urgency,
                'price': current_price,
                'profit_pct': profit_pct,
                'reasons': reasons
            }

        return None

    def enable_smart_mode(self):
        """Enable smart mode - only scan top 10 performers"""
        self.smart_mode = True
        logger.info("Smart mode ENABLED - scanning top 10 only")

    def disable_smart_mode(self):
        """Disable smart mode - scan all stocks"""
        self.smart_mode = False
        logger.info("Smart mode DISABLED - scanning all stocks")

    async def update_top_performers(self):
        """Analyze all stocks and identify top 10 performers"""
        try:
            logger.info("Updating top 10 performers list...")
            scored_stocks = []

            # Quick score of all stocks
            for symbol in self.watchlist[:50]:  # Sample 50 for speed
                try:
                    result = await asyncio.to_thread(
                        self.analyzer.analyze_stock,
                        symbol,
                        use_gpt=False
                    )

                    if result:
                        score = result.get('composite_score', 0)
                        scored_stocks.append((symbol, score))

                except Exception:
                    continue

            # Sort by score and take top 10
            scored_stocks.sort(key=lambda x: x[1], reverse=True)
            self.top_performers = [s[0] for s in scored_stocks[:10]]

            logger.info(f"Top 10 performers: {', '.join(self.top_performers)}")

        except Exception as e:
            logger.error(f"Error updating top performers: {e}")

    async def scan_for_buy_opportunities(self):
        """Scan watchlist for immediate buy signals"""
        try:
            # Determine which stocks to scan
            if self.smart_mode and self.top_performers:
                stocks_to_scan = self.top_performers
                logger.info(f"Smart mode: Scanning top {len(stocks_to_scan)} stocks")
            else:
                stocks_to_scan = self.watchlist
                logger.info(f"Full mode: Scanning all {len(stocks_to_scan)} stocks")

            for symbol in stocks_to_scan:
                try:
                    # Quick analysis
                    result = await asyncio.to_thread(
                        self.analyzer.analyze_stock,
                        symbol,
                        use_gpt=False
                    )

                    if not result:
                        continue

                    # Check for buy signal
                    buy_signal = self.detect_immediate_buy_signal(symbol, result)

                    # Track performance for dynamic management
                    score = result.get('composite_score', 0)
                    self.stock_manager.update_performance(symbol, score)

                    if buy_signal:
                        # Additional filtering for investja competition mode
                        if self.investja and self.investja.is_enabled():
                            competition_check = self.investja.is_stock_suitable_for_competition(result)

                            if not competition_check['suitable']:
                                logger.info(f"Skipping {symbol} - not suitable for competition: {competition_check['reasons_unsuitable']}")
                                continue

                            # Enhance buy signal with competition info
                            buy_signal['competition_score'] = competition_check['competition_score']
                            buy_signal['competition_reasons'] = competition_check['reasons_suitable']
                        # Avoid duplicate alerts within 10 minutes
                        last_alert_time = self.last_alerts.get(f"buy_{symbol}", 0)
                        if datetime.now().timestamp() - last_alert_time < 600:
                            continue

                        self.last_alerts[f"buy_{symbol}"] = datetime.now().timestamp()

                        # Calculate position size
                        position_info = None
                        if self.position_sizer:
                            gpt = result.get('gpt_analysis', {})
                            position_info = self.position_sizer.calculate_position_size(
                                stock_price=buy_signal['price'],
                                signal_data={
                                    'urgency': buy_signal['urgency'],
                                    'expected_return': buy_signal['expected_return'],
                                    'score': buy_signal['score'],
                                    'risk_score': gpt.get('risk_score', 50)
                                }
                            )

                        # Convert price to user's currency
                        price_display = self.currency.format_dual_currency(buy_signal['price']) if self.currency else f"${buy_signal['price']:.2f}"

                        # Send urgent buy alert
                        urgency_emoji = "🚨" if buy_signal['urgency'] >= 9 else "⚡"

                        message = f"""
{urgency_emoji} *URGENT BUY SIGNAL* {urgency_emoji}

*{symbol}* - {price_display}

*ACTION: BUY NOW*
*Urgency: {buy_signal['urgency']}/10*

*Why Buy Now:*
"""
                        for reason in buy_signal['reasons']:
                            message += f"• {reason}\n"

                        message += f"\n*Analysis:*"
                        message += f"\n• Score: {buy_signal['score']:.1f}/100"
                        message += f"\n• Expected 7D Return: +{buy_signal['expected_return']*100:.1f}%"

                        # Add competition-specific info if in investja mode
                        if self.investja and self.investja.is_enabled() and 'competition_score' in buy_signal:
                            message += f"\n\n*INVESTJA COMPETITION:*"
                            message += f"\n🏆 Competition Score: {buy_signal['competition_score']}/100"
                            for reason in buy_signal.get('competition_reasons', []):
                                message += f"\n• {reason}"

                        # Add position sizing recommendation
                        if position_info:
                            # Convert all amounts to user currency
                            if self.currency:
                                rec_amt = self.currency.format_price(position_info['recommended_amount'])
                                min_amt = self.currency.format_price(position_info['min_amount'])
                                max_amt = self.currency.format_price(position_info['max_amount'])
                                exp_profit = self.currency.format_price(position_info['expected_profit'])
                                stop_loss = self.currency.format_price(position_info['stop_loss_amount'])
                            else:
                                rec_amt = f"${position_info['recommended_amount']:,.2f}"
                                min_amt = f"${position_info['min_amount']:,.2f}"
                                max_amt = f"${position_info['max_amount']:,.2f}"
                                exp_profit = f"${position_info['expected_profit']:,.2f}"
                                stop_loss = f"${position_info['stop_loss_amount']:,.2f}"

                            message += f"\n\n*RECOMMENDED INVESTMENT:*"
                            message += f"\n💰 *{position_info['recommended_shares']} shares* = {rec_amt}"
                            message += f"\n"
                            message += f"\n📊 Min: {position_info['min_shares']} shares ({min_amt})"
                            message += f"\n📊 Max: {position_info['max_shares']} shares ({max_amt})"
                            message += f"\n"
                            message += f"\n💹 Expected Profit: {exp_profit}"
                            message += f"\n🛑 Stop Loss: {stop_loss} (-7%)"
                            message += f"\n⚖️ Risk/Reward: {position_info['risk_reward_ratio']:.1f}:1"
                            message += f"\n📈 Portfolio %: {position_info['position_pct_of_portfolio']:.1f}%"

                        message += f"\n\n_Track: /invested {symbol} {buy_signal['price']:.2f} [SHARES]_"

                        await self.send_urgent_alert(message)
                        logger.info(f"Sent BUY alert for {symbol}")

                except Exception as e:
                    logger.error(f"Error scanning {symbol}: {e}")
                    continue

        except Exception as e:
            logger.error(f"Error in buy scan: {e}")

    async def scan_positions_for_sell(self, tracker):
        """Scan user positions for immediate sell signals"""
        try:
            for chat_id in self.chat_ids:
                portfolio = tracker.get_portfolio_summary(str(chat_id))

                if portfolio['total_investments'] == 0:
                    continue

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
                            continue

                        # Check for sell signal
                        sell_signal = self.detect_immediate_sell_signal(
                            symbol, result, buy_price
                        )

                        if sell_signal:
                            # Avoid duplicate alerts within 5 minutes
                            alert_key = f"sell_{chat_id}_{symbol}"
                            last_alert_time = self.last_alerts.get(alert_key, 0)
                            if datetime.now().timestamp() - last_alert_time < 300:
                                continue

                            self.last_alerts[alert_key] = datetime.now().timestamp()

                            # Send urgent sell alert
                            urgency_emoji = "🚨" if sell_signal['urgency'] >= 9 else "⚠️"
                            profit_loss = (sell_signal['price'] - buy_price) * shares

                            message = f"""
{urgency_emoji} *URGENT SELL SIGNAL* {urgency_emoji}

*{symbol}* - ${sell_signal['price']:.2f}

*ACTION: SELL NOW*
*Urgency: {sell_signal['urgency']}/10*

*Your Position:*
Buy: ${buy_price:.2f}
Current: ${sell_signal['price']:.2f}
P&L: ${profit_loss:.2f} ({sell_signal['profit_pct']:+.1f}%)

*Why Sell Now:*
"""
                            for reason in sell_signal['reasons']:
                                message += f"• {reason}\n"

                            message += f"\n_Close position: /sold {symbol} {sell_signal['price']:.2f}_"

                            await self.bot.send_message(
                                chat_id=chat_id,
                                text=message,
                                parse_mode=ParseMode.MARKDOWN
                            )

                            logger.info(f"Sent SELL alert for {symbol} to {chat_id}")

                    except Exception as e:
                        logger.error(f"Error checking {symbol}: {e}")
                        continue

        except Exception as e:
            logger.error(f"Error in sell scan: {e}")

    async def realtime_loop(self, tracker):
        """Main real-time scanning loop - runs every minute"""
        self.is_running = True
        logger.info(f"Real-time scanner started - Monitoring {len(self.watchlist)} stocks")

        scan_count = 0

        while self.is_running:
            try:
                scan_count += 1
                current_time = datetime.now().strftime('%H:%M:%S')
                logger.info(f"[Scan #{scan_count}] Starting real-time market scan at {current_time}")

                # NEW: Optimize watchlist every hour (60 scans)
                if scan_count % 60 == 0:
                    logger.info("⏰ Hourly watchlist optimization...")
                    await asyncio.to_thread(self.stock_manager.optimize_watchlist)
                    # Refresh watchlist
                    self.watchlist = self.stock_manager.get_watchlist()
                    logger.info(f"  Watchlist now has {len(self.watchlist)} stocks")

                # Update top performers every 30 minutes if in smart mode
                if self.smart_mode and scan_count % 30 == 1:
                    await self.update_top_performers()

                # Scan for new buy opportunities
                await self.scan_for_buy_opportunities()

                # Check positions for sell signals
                await self.scan_positions_for_sell(tracker)

                logger.info(f"[Scan #{scan_count}] Completed")

                # Wait 60 seconds before next scan
                await asyncio.sleep(60)

            except Exception as e:
                logger.error(f"Error in realtime loop: {e}")
                await asyncio.sleep(60)

    def stop(self):
        """Stop the scanner"""
        self.is_running = False
        logger.info("Real-time scanner stopped")
