#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Simple bot to get your chat ID - responds to ANY message
"""
import sys
import os
if sys.platform == 'win32':
    import io
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

from telegram import Update
from telegram.ext import Application, MessageHandler, filters, ContextTypes
from dotenv import load_dotenv

load_dotenv()

async def handle_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Respond to any message with the chat ID"""
    chat_id = update.effective_chat.id
    user = update.effective_user

    print(f"\n{'='*50}")
    print(f"MESSAGE RECEIVED!")
    print(f"{'='*50}")
    print(f"Chat ID: {chat_id}")
    print(f"User: {user.first_name} {user.last_name or ''}")
    print(f"Username: @{user.username or 'none'}")
    print(f"{'='*50}\n")

    response = f"""
✅ Bot is working!

Your Chat ID: {chat_id}

Copy this number to your .env file:
TELEGRAM_CHAT_IDS={chat_id}

That's it! Now you can use the full bot.
"""
    await update.message.reply_text(response)

def main():
    token = os.getenv('TELEGRAM_BOT_TOKEN')

    if not token:
        print("ERROR: No TELEGRAM_BOT_TOKEN in .env file!")
        return

    print("="*50)
    print("CHAT ID FINDER BOT STARTED")
    print("="*50)
    print(f"Bot token: {token[:15]}...")
    print("\nWaiting for messages...")
    print("Open Telegram and send ANY message to @pennyknow_bot")
    print("Press Ctrl+C to stop\n")

    app = Application.builder().token(token).build()
    app.add_handler(MessageHandler(filters.ALL, handle_message))

    app.run_polling(allowed_updates=Update.ALL_TYPES)

if __name__ == "__main__":
    main()
