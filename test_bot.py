#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Quick test script to verify Telegram bot token and get chat ID
"""
import os
import sys
import asyncio
from dotenv import load_dotenv

# Fix Windows console encoding
if sys.platform == 'win32':
    import io
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

load_dotenv()

async def test_bot():
    """Test if bot token works and get updates"""
    token = os.getenv('TELEGRAM_BOT_TOKEN')

    if not token or token == 'your_telegram_bot_token_here':
        print("❌ ERROR: TELEGRAM_BOT_TOKEN not set in .env file!")
        print("Please add your real bot token to .env file")
        return

    print(f"✓ Bot token found: {token[:10]}...")

    try:
        from telegram import Bot
        bot = Bot(token=token)

        # Test bot connection
        print("\nTesting bot connection...")
        me = await bot.get_me()
        print(f"✓ Bot connected successfully!")
        print(f"  Bot name: @{me.username}")
        print(f"  Bot ID: {me.id}")
        print(f"  First name: {me.first_name}")

        # Get recent updates to find chat ID
        print("\n🔍 Checking for recent messages...")
        updates = await bot.get_updates()

        if updates:
            print(f"\n✓ Found {len(updates)} recent update(s)")
            for update in updates:
                if update.message:
                    chat_id = update.message.chat.id
                    user = update.message.from_user
                    text = update.message.text
                    print(f"\n📨 Message from: {user.first_name} (@{user.username or 'no username'})")
                    print(f"   CHAT ID: {chat_id}")
                    print(f"   Message: {text}")
        else:
            print("\n⚠️ No recent messages found.")
            print("\n📝 TO GET YOUR CHAT ID:")
            print("   1. Open Telegram and find your bot")
            print("   2. Send any message to the bot (like /start)")
            print("   3. Run this script again")
            print("\n   OR use @userinfobot on Telegram to get your chat ID")

    except Exception as e:
        print(f"\n❌ ERROR: {str(e)}")
        print("\nPossible issues:")
        print("  - Invalid bot token")
        print("  - No internet connection")
        print("  - Bot was deleted by BotFather")

if __name__ == "__main__":
    asyncio.run(test_bot())
