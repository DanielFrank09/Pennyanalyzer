#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Automated Stock Alerts - Send periodic updates without user commands
"""
import asyncio
import logging
from datetime import datetime, time
from telegram import Bot
from telegram.constants import ParseMode
import config
from main import PennyStockAnalyzer

logger = logging.getLogger(__name__)


class AutoAlerts:
    """Automated stock alerts system"""

    def __init__(self, bot: Bot, chat_ids: list):
        self.bot = bot
        self.chat_ids = chat_ids
        self.analyzer = PennyStockAnalyzer()
        self.is_running = False

    async def send_to_all(self, message: str):
        """Send message to all configured chat IDs"""
        for chat_id in self.chat_ids:
            try:
                await self.bot.send_message(
                    chat_id=chat_id,
                    text=message,
                    parse_mode=ParseMode.MARKDOWN
                )
            except Exception as e:
                logger.error(f"Error sending to {chat_id}: {e}")

    async def find_and_send_best_picks(self, num_picks: int = 3):
        """Find best stocks and send alert"""
        try:
            logger.info("Running automated scan for best picks...")

            # Run market scan
            ranked_stocks = await asyncio.to_thread(
                self.analyzer.run_full_scan,
                include_high_growth=True,
                use_gpt=False,
                limit=20
            )

            if not ranked_stocks:
                logger.warning("No stocks found in automated scan")
                return

            # Get top picks
            top_picks = ranked_stocks[:num_picks]

            # Build message
            message = f"*AUTOMATED ALERT*\n"
            message += f"_{datetime.now().strftime('%Y-%m-%d %I:%M %p')}_\n\n"
            message += f"*TOP {num_picks} STOCK PICKS RIGHT NOW:*\n\n"

            for i, stock in enumerate(top_picks, 1):
                info = stock.get('info', {})
                pred = stock.get('predictions', {})
                gpt = stock.get('gpt_analysis', {})

                symbol = stock.get('symbol', 'N/A')
                price = info.get('price', 0)
                score = stock.get('composite_score', 0)
                return_7d = pred.get('expected_return_7d', 0) * 100
                return_30d = pred.get('expected_return_30d', 0) * 100
                recommendation = gpt.get('recommendation', 'N/A').upper()
                profit_potential = gpt.get('profit_potential', 'N/A').upper()

                # Determine if penny stock
                stock_type = "PENNY" if price <= 5.0 else "GROWTH"

                message += f"*{i}. {symbol}* ({stock_type}) - ${price:.2f}\n"
                message += f"   Score: {score:.1f}/100\n"
                message += f"   {recommendation} | Potential: {profit_potential}\n"
                message += f"   7D: {return_7d:+.1f}% | 30D: {return_30d:+.1f}%\n\n"

            message += f"\n_To invest: /invested SYMBOL PRICE SHARES_"

            # Send to all users
            await self.send_to_all(message)
            logger.info(f"Sent automated alert with {num_picks} picks")

        except Exception as e:
            logger.error(f"Error in automated scan: {e}")

    async def send_position_updates(self, tracker):
        """Check all user positions and send alerts if needed"""
        try:
            logger.info("Checking positions for sell signals...")

            for chat_id in self.chat_ids:
                portfolio = tracker.get_portfolio_summary(chat_id)

                if portfolio['total_investments'] == 0:
                    continue

                for inv in portfolio['active']:
                    symbol = inv['symbol']
                    buy_price = inv['buy_price']
                    shares = inv['shares']

                    # Analyze current state
                    result = await asyncio.to_thread(
                        self.analyzer.analyze_stock,
                        symbol,
                        use_gpt=False
                    )

                    if not result:
                        continue

                    info = result.get('info', {})
                    current_price = info.get('price', 0)

                    # Check for sell signals
                    profit_check = tracker.check_profit_targets(buy_price, current_price)
                    sell_signals = tracker.check_sell_signals(symbol, current_price, result)

                    if profit_check['should_sell'] or sell_signals['should_sell']:
                        profit_loss = (current_price - buy_price) * shares
                        profit_pct = ((current_price - buy_price) / buy_price) * 100

                        urgency = "URGENT" if profit_check.get('urgency') == 'urgent' or sell_signals.get('urgency') == 'urgent' else "ALERT"

                        message = f"""
*{urgency}: {symbol} POSITION UPDATE*

Current: ${current_price:.2f}
Your Buy: ${buy_price:.2f}
P&L: ${profit_loss:.2f} ({profit_pct:+.1f}%)

*SELL SIGNALS:*
"""
                        if profit_check['should_sell']:
                            message += f"• {profit_check['reason']}\n"

                        for reason in sell_signals['reasons']:
                            message += f"• {reason}\n"

                        message += f"\n_Consider selling: /sold {symbol} {current_price:.2f}_"

                        await self.bot.send_message(
                            chat_id=chat_id,
                            text=message,
                            parse_mode=ParseMode.MARKDOWN
                        )

                        logger.info(f"Sent sell alert for {symbol} to {chat_id}")

        except Exception as e:
            logger.error(f"Error checking positions: {e}")

    async def morning_report(self):
        """Send morning market report"""
        message = f"""
*GOOD MORNING!*

Running market analysis...
Stand by for today's top picks!
"""
        await self.send_to_all(message)
        await asyncio.sleep(2)
        await self.find_and_send_best_picks(num_picks=5)

    async def midday_update(self):
        """Send midday market update"""
        message = f"""
*MIDDAY UPDATE*

Checking for new opportunities...
"""
        await self.send_to_all(message)
        await asyncio.sleep(2)
        await self.find_and_send_best_picks(num_picks=3)

    async def evening_summary(self):
        """Send evening market summary"""
        message = f"""
*EVENING SUMMARY*

Here are the top movers right now...
"""
        await self.send_to_all(message)
        await asyncio.sleep(2)
        await self.find_and_send_best_picks(num_picks=3)

    async def schedule_loop(self, tracker=None):
        """Main scheduling loop"""
        self.is_running = True
        logger.info("Automated alerts scheduler started")

        # Define schedule times (24-hour format)
        morning_time = time(9, 0)   # 9:00 AM
        midday_time = time(13, 0)   # 1:00 PM
        evening_time = time(18, 0)  # 6:00 PM

        # Track what's been sent today
        sent_today = {
            'morning': False,
            'midday': False,
            'evening': False
        }

        while self.is_running:
            try:
                now = datetime.now()
                current_time = now.time()

                # Reset daily flags at midnight
                if current_time.hour == 0 and current_time.minute < 5:
                    sent_today = {'morning': False, 'midday': False, 'evening': False}
                    logger.info("Daily flags reset")

                # Morning report (9 AM)
                if (current_time.hour == morning_time.hour and
                    current_time.minute >= morning_time.minute and
                    not sent_today['morning']):
                    await self.morning_report()
                    sent_today['morning'] = True

                # Midday update (1 PM)
                elif (current_time.hour == midday_time.hour and
                      current_time.minute >= midday_time.minute and
                      not sent_today['midday']):
                    await self.midday_update()
                    sent_today['midday'] = True

                # Evening summary (6 PM)
                elif (current_time.hour == evening_time.hour and
                      current_time.minute >= evening_time.minute and
                      not sent_today['evening']):
                    await self.evening_summary()
                    sent_today['evening'] = True

                # Check positions every 2 hours
                if tracker and current_time.minute == 0 and current_time.hour % 2 == 0:
                    await self.send_position_updates(tracker)

                # Sleep for 1 minute before checking again
                await asyncio.sleep(60)

            except Exception as e:
                logger.error(f"Error in schedule loop: {e}")
                await asyncio.sleep(60)

    def stop(self):
        """Stop the scheduler"""
        self.is_running = False
        logger.info("Automated alerts scheduler stopped")
