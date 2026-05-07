#!/bin/bash
# Penny Stock Analyzer - Mac Auto-Start Script

# Navigate to bot directory
cd ~/Documents/Pennyanalyzer

# Activate virtual environment
source venv/bin/activate

# Run bot
python telegram_bot.py
