#!/usr/bin/env python3
"""
Automated scheduler for sending stock alerts via Telegram
"""

import asyncio
import schedule
import time
from datetime import datetime
from telegram import Bot
from telegram.constants import ParseMode
import config
from main import PennyStockAnalyzer

class TelegramScheduler:
    """Automated stock alerts via Telegram"""

    def __init__(self):
        self.bot = Bot(token=config.TELEGRAM_BOT_TOKEN)
        self.analyzer = PennyStockAnalyzer()
        self.chat_ids = [cid.strip() for cid in config.TELEGRAM_CHAT_IDS if cid.strip()]

    async def send_message(self, message: str):
        """Send message to all configured chat IDs"""
        for chat_id in self.chat_ids:
            try:
                await self.bot.send_message(
                    chat_id=chat_id,
                    text=message,
                    parse_mode=ParseMode.MARKDOWN
                )
            except Exception as e:
                print(f"Error sending to {chat_id}: {e}")

    async def run_scheduled_scan(self):
        """Run automated scan and send results"""
        print(f"[{datetime.now()}] Running scheduled scan...")

        try:
            # Send start notification
            await self.send_message("🔍 Starting automated market scan...")

            # Run analysis
            ranked_stocks = await asyncio.to_thread(
                self.analyzer.run_full_scan,
                include_high_growth=True
            )

            if not ranked_stocks:
                await self.send_message("❌ No stocks could be analyzed in this scan.")
                return

            # Format top results
            message = self.format_scan_results(ranked_stocks, top_n=5)

            # Send results
            await self.send_message(message)

            print(f"[{datetime.now()}] Scan complete! Sent to {len(self.chat_ids)} chats.")

        except Exception as e:
            error_msg = f"❌ Error during automated scan: {str(e)}"
            await self.send_message(error_msg)
            print(f"[{datetime.now()}] Error: {e}")

    def format_scan_results(self, ranked_stocks: list, top_n: int = 5) -> str:
        """Format scan results for Telegram"""
        message = f"📊 *Automated Stock Alert*\n"
        message += f"_{datetime.now().strftime('%Y-%m-%d %H:%M')}_\n\n"
        message += "🏆 *TOP OPPORTUNITIES:*\n\n"

        for i, stock in enumerate(ranked_stocks[:top_n], 1):
            info = stock.get('info', {})
            gpt = stock.get('gpt_analysis', {})
            pred = stock.get('predictions', {})

            symbol = stock.get('symbol', 'N/A')
            price = info.get('price', 0)
            score = stock.get('composite_score', 0)
            recommendation = gpt.get('recommendation', 'N/A').upper()
            return_7d = pred.get('expected_return_7d', 0) * 100
            profit_potential = gpt.get('profit_potential', 'N/A')

            rec_emoji = {
                'STRONG_BUY': '🚀',
                'BUY': '✅',
                'HOLD': '⚠️',
                'SELL': '❌',
            }.get(recommendation, '❓')

            message += f"*{i}. {symbol}* ${price:.2f}\n"
            message += f"   {rec_emoji} {recommendation} | Score: {score:.0f}\n"
            message += f"   Expected 7D: {return_7d:+.1f}%\n\n"

        message += f"\n_Analyzed {len(ranked_stocks)} total stocks_"

        return message

    def schedule_scans(self):
        """Set up scheduled scans"""
        # Schedule daily scans
        schedule.every().day.at("09:00").do(lambda: asyncio.run(self.run_scheduled_scan()))
        schedule.every().day.at("15:30").do(lambda: asyncio.run(self.run_scheduled_scan()))

        # Optional: Add more schedules
        # schedule.every().hour.do(lambda: asyncio.run(self.run_scheduled_scan()))

        print("📅 Scheduler configured:")
        print("   • Daily scan at 09:00")
        print("   • Daily scan at 15:30")
        print(f"   • Sending to {len(self.chat_ids)} chat(s)")

    def run(self):
        """Run the scheduler"""
        if not config.TELEGRAM_BOT_TOKEN:
            print("ERROR: TELEGRAM_BOT_TOKEN not set!")
            return

        if not self.chat_ids:
            print("ERROR: TELEGRAM_CHAT_IDS not set!")
            return

        print("🤖 Telegram Stock Alert Scheduler Starting...")
        self.schedule_scans()

        # Run initial scan
        asyncio.run(self.run_scheduled_scan())

        # Keep running
        print("\n✓ Scheduler is running. Press Ctrl+C to stop.\n")
        while True:
            schedule.run_pending()
            time.sleep(60)


def main():
    """Main entry point"""
    scheduler = TelegramScheduler()
    scheduler.run()


if __name__ == "__main__":
    main()
