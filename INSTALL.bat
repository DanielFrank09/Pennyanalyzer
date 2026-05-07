@echo off
echo ========================================
echo  INSTALLING PENNY STOCK ANALYZER
echo ========================================
echo.
echo Installing required Python packages...
echo.

pip install --upgrade pip
pip install python-telegram-bot
pip install openai
pip install requests
pip install pandas
pip install numpy
pip install yfinance
pip install beautifulsoup4
pip install ta
pip install scikit-learn
pip install python-dotenv
pip install matplotlib
pip install schedule

echo.
echo ========================================
echo  INSTALLATION COMPLETE!
echo ========================================
echo.
echo Next steps:
echo 1. Edit .env file with your API keys
echo 2. Run: start_bot.bat
echo.
pause
