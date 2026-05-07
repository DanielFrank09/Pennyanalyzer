# Mac Mini Setup Guide

## Quick 5-Minute Setup

### Step 1: Install Homebrew (if not installed)
```bash
/bin/bash -c "$(curl -fsSL https://raw.githubusercontent.com/Homebrew/install/HEAD/install.sh)"
```

### Step 2: Install Python 3.11+
```bash
brew install python@3.11
```

### Step 3: Clone Your Repo
```bash
cd ~/Documents
git clone https://github.com/DanielFrank09/Pennyanalyzer.git
cd Pennyanalyzer
```

### Step 4: Create Virtual Environment
```bash
python3 -m venv venv
source venv/bin/activate
```

### Step 5: Install Dependencies
```bash
pip install --upgrade pip
pip install -r requirements.txt
```

### Step 6: Create .env File
```bash
nano .env
```

Paste:
```
OPENAI_API_KEY=your_key_here
TELEGRAM_BOT_TOKEN=your_token_here
TELEGRAM_CHAT_IDS=your_chat_id_here
```

Press `Ctrl+X`, then `Y`, then `Enter`

### Step 7: Test Run
```bash
python telegram_bot.py
```

Should see: "Telegram Stock Bot is running!"

---

## Step 8: Set Up Auto-Start (Keep Running 24/7)

### Option A: LaunchAgent (Recommended)

Create a launch agent that starts bot on login:

```bash
nano ~/Library/LaunchAgents/com.pennyanalyzer.bot.plist
```

Paste this (update YOUR_USERNAME):
```xml
<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE plist PUBLIC "-//Apple//DTD PLIST 1.0//EN" "http://www.apple.com/DTDs/PropertyList-1.0.dtd">
<plist version="1.0">
<dict>
    <key>Label</key>
    <string>com.pennyanalyzer.bot</string>
    
    <key>ProgramArguments</key>
    <array>
        <string>/Users/YOUR_USERNAME/Documents/Pennyanalyzer/venv/bin/python</string>
        <string>/Users/YOUR_USERNAME/Documents/Pennyanalyzer/telegram_bot.py</string>
    </array>
    
    <key>WorkingDirectory</key>
    <string>/Users/YOUR_USERNAME/Documents/Pennyanalyzer</string>
    
    <key>RunAtLoad</key>
    <true/>
    
    <key>KeepAlive</key>
    <true/>
    
    <key>StandardOutPath</key>
    <string>/Users/YOUR_USERNAME/Documents/Pennyanalyzer/bot.log</string>
    
    <key>StandardErrorPath</key>
    <string>/Users/YOUR_USERNAME/Documents/Pennyanalyzer/bot_error.log</string>
</dict>
</plist>
```

Load it:
```bash
launchctl load ~/Library/LaunchAgents/com.pennyanalyzer.bot.plist
```

**Now your bot starts automatically when Mac mini boots!**

---

### Option B: Simple Script (Alternative)

Create startup script:
```bash
nano ~/start_bot.sh
```

Paste:
```bash
#!/bin/bash
cd ~/Documents/Pennyanalyzer
source venv/bin/activate
python telegram_bot.py
```

Make executable:
```bash
chmod +x ~/start_bot.sh
```

Add to login items:
1. System Preferences → Users & Groups
2. Login Items
3. Click "+" and add `start_bot.sh`

---

## Mac Mini Optimization

### Prevent Sleep:
```bash
sudo pmset -a sleep 0
sudo pmset -a displaysleep 10
```

This keeps Mac mini awake 24/7 but allows display to sleep.

### Enable Auto-Login (Optional):
System Preferences → Users & Groups → Automatic login

### Enable Remote Access (Manage from anywhere):
System Preferences → Sharing:
- ✅ Remote Login (SSH)
- ✅ Screen Sharing (VNC)

Now you can manage it from your laptop:
```bash
ssh YOUR_USERNAME@YOUR_MAC_MINI_IP
```

---

## Monitoring & Management

### Check if bot is running:
```bash
ps aux | grep telegram_bot
```

### View live logs:
```bash
tail -f ~/Documents/Pennyanalyzer/bot.log
```

### Restart bot:
```bash
launchctl unload ~/Library/LaunchAgents/com.pennyanalyzer.bot.plist
launchctl load ~/Library/LaunchAgents/com.pennyanalyzer.bot.plist
```

### Stop bot:
```bash
launchctl unload ~/Library/LaunchAgents/com.pennyanalyzer.bot.plist
```

### Update code:
```bash
cd ~/Documents/Pennyanalyzer
git pull
launchctl unload ~/Library/LaunchAgents/com.pennyanalyzer.bot.plist
launchctl load ~/Library/LaunchAgents/com.pennyanalyzer.bot.plist
```

---

## Troubleshooting

### Bot not starting?
Check logs:
```bash
cat ~/Documents/Pennyanalyzer/bot_error.log
```

### Can't install TimesFM?
```bash
# TimesFM might need specific setup on Mac
pip install timesfm --no-deps
# Or install dependencies individually
```

### Module not found errors?
```bash
cd ~/Documents/Pennyanalyzer
source venv/bin/activate
pip install -r requirements.txt --force-reinstall
```

### Port already in use?
```bash
# Find and kill existing process
ps aux | grep telegram_bot
kill -9 [PID]
```

---

## Performance Tips

### Check RAM usage:
```bash
top -pid $(pgrep -f telegram_bot)
```

Your bot should use ~500MB-2GB with 16GB available.

### Check CPU:
Should be <5% CPU most of the time.

### Storage:
Bot + dependencies: ~500MB
Logs can grow - rotate monthly:
```bash
# Add to crontab
0 0 1 * * mv ~/Documents/Pennyanalyzer/bot.log ~/Documents/Pennyanalyzer/bot_$(date +\%Y\%m).log
```

---

## Power Usage

Mac mini M2 (16GB):
- Idle: ~6-8W
- Running bot: ~10-15W
- Monthly cost: ~$1-2 electricity

Much cheaper than cloud hosting!

---

## Security

### Firewall:
System Preferences → Security & Privacy → Firewall → Turn On

### Auto-updates:
System Preferences → Software Update → Automatic updates: ON

### Backups:
Enable Time Machine to backup your bot code/data.

---

## Remote Management from Windows Laptop

### SSH from Windows:
```bash
# Windows PowerShell or Terminal
ssh YOUR_USERNAME@192.168.1.XXX

# Once connected:
cd ~/Documents/Pennyanalyzer
tail -f bot.log
```

### View GUI from Windows:
1. Download VNC Viewer
2. Connect to Mac mini IP
3. Full remote desktop access

---

## Advantages Over Cloud

✅ **No monthly fees** - One-time purchase
✅ **16GB RAM** - Can run multiple bots
✅ **Fast** - Local processing
✅ **Full control** - Modify anytime
✅ **No rate limits** - Your own machine
✅ **Private** - Data stays local
✅ **Instant updates** - No deployment wait

---

## Summary

**Setup time:** 5 minutes
**Monthly cost:** $1-2 electricity
**Reliability:** 99.9%+ (Mac minis are solid)
**Performance:** Excellent (16GB is plenty)

When your Mac mini arrives, just follow this guide and you're done!

**Need help when you get it?** Just ask!
