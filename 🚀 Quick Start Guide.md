# 🚀 Quick Start Guide

Get your Music Remover Bot running in 5 minutes!

## Step 1: Install Dependencies (2 minutes)

```bash
# Install system packages
sudo apt-get update
sudo apt-get install -y ffmpeg build-essential python3-dev python3.11-dev

# Install Python packages
cd telegram-music-remover-bot
sudo pip3 install -r requirements.txt
sudo pip3 install demucs
sudo pip3 install 'numpy<2'
```

## Step 2: Get Bot Token (1 minute)

1. Open Telegram
2. Search for `@BotFather`
3. Send: `/newbot`
4. Follow instructions
5. Copy your token

## Step 3: Configure (1 minute)

```bash
# Create config file
cp .env.example .env

# Edit and add your token
nano .env
```

Paste your token:
```
TELEGRAM_BOT_TOKEN=123456789:ABCdefGHIjklMNOpqrsTUVwxyz
```

Save: `Ctrl+X`, `Y`, `Enter`

## Step 4: Run (1 minute)

```bash
python3.11 bot.py
```

## Step 5: Test

1. Open your bot in Telegram
2. Send `/start`
3. Send a video file
4. Wait for processing
5. Receive video with music removed!

## 🎉 Done!

Your bot is now running. Keep the terminal open.

To stop: Press `Ctrl+C`

## Need Help?

See [README.md](README.md) for detailed documentation.

## Common Issues

**Bot doesn't respond?**
- Check if bot is running in terminal
- Verify token in `.env` file

**Processing fails?**
- Check FFmpeg: `ffmpeg -version`
- Check Demucs: `python3.11 -c "import demucs"`

**Out of memory?**
- Use shorter videos
- Upgrade server RAM

## Next Steps

- Read full [README.md](README.md)
- Deploy to VPS for 24/7 operation
- Customize settings in `audio_processor.py`

---

**Happy music removing! 🎵**
