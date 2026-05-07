@echo off
echo ========================================
echo  PENNY STOCK ANALYZER - AUTO ALERTS
echo ========================================
echo.
echo Starting automated alert scheduler...
echo.
echo Automatic scans will run at:
echo   - 9:00 AM (market open)
echo   - 3:30 PM (before market close)
echo.
echo Results will be sent to your Telegram
echo.
echo Press Ctrl+C to stop
echo.
python telegram_scheduler.py
pause
