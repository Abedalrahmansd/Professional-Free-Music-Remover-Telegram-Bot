# 🚀 Deployment Guide

This guide covers different deployment options for your Music Remover Bot.

## Table of Contents

1. [Local Development](#local-development)
2. [VPS Deployment](#vps-deployment)
3. [Docker Deployment](#docker-deployment)
4. [Systemd Service](#systemd-service)
5. [Performance Optimization](#performance-optimization)

---

## Local Development

### For Testing and Development

**Pros:**
- Free
- Easy to debug
- Full control

**Cons:**
- Must keep computer running
- Not accessible 24/7

**Setup:**

```bash
# Navigate to project
cd telegram-music-remover-bot

# Run bot
python3.11 bot.py
```

**Stop:** Press `Ctrl+C`

---

## VPS Deployment

### Recommended for Production Use

**Providers:**
- DigitalOcean ($6/month)
- Linode ($5/month)
- Vultr ($6/month)
- AWS Lightsail ($5/month)
- Google Cloud (free tier available)

**Minimum Requirements:**
- 2 CPU cores
- 4GB RAM
- 20GB SSD
- Ubuntu 22.04 LTS

### Step-by-Step VPS Setup

#### 1. Create VPS Instance

Choose Ubuntu 22.04 LTS as the operating system.

#### 2. Connect via SSH

```bash
ssh root@your_vps_ip
```

#### 3. Create Non-Root User (Optional but Recommended)

```bash
adduser botuser
usermod -aG sudo botuser
su - botuser
```

#### 4. Install Dependencies

```bash
# Update system
sudo apt-get update
sudo apt-get upgrade -y

# Install required packages
sudo apt-get install -y ffmpeg build-essential python3-dev python3.11-dev git screen

# Verify installations
ffmpeg -version
python3.11 --version
```

#### 5. Upload Bot Files

**Option A: Using Git**

```bash
cd ~
git clone your_repository_url telegram-music-remover-bot
cd telegram-music-remover-bot
```

**Option B: Using SCP (from your local machine)**

```bash
scp -r telegram-music-remover-bot/ user@your_vps_ip:~/
```

#### 6. Install Python Dependencies

```bash
cd ~/telegram-music-remover-bot
sudo pip3 install -r requirements.txt
sudo pip3 install demucs
sudo pip3 install 'numpy<2'
```

#### 7. Configure Bot

```bash
# Create .env file
cp .env.example .env
nano .env
```

Add your token and save.

#### 8. Run Bot with Screen

```bash
# Start screen session
screen -S musicbot

# Run bot
python3.11 bot.py

# Detach from screen: Press Ctrl+A, then D
# Reattach later: screen -r musicbot
```

#### 9. Check Bot Status

```bash
# List screen sessions
screen -ls

# Reattach to bot
screen -r musicbot

# View logs
tail -f bot.log  # if you add logging to file
```

---

## Docker Deployment

### For Containerized Deployment

#### 1. Create Dockerfile

Create `Dockerfile` in project root:

```dockerfile
FROM python:3.11-slim

# Install system dependencies
RUN apt-get update && \
    apt-get install -y ffmpeg build-essential && \
    rm -rf /var/lib/apt/lists/*

# Set working directory
WORKDIR /app

# Copy requirements
COPY requirements.txt .

# Install Python dependencies
RUN pip install --no-cache-dir -r requirements.txt && \
    pip install --no-cache-dir demucs 'numpy<2'

# Copy application files
COPY . .

# Create directories
RUN mkdir -p temp models

# Run bot
CMD ["python3.11", "bot.py"]
```

#### 2. Create docker-compose.yml

```yaml
version: '3.8'

services:
  musicbot:
    build: .
    container_name: telegram-music-remover-bot
    restart: unless-stopped
    env_file:
      - .env
    volumes:
      - ./temp:/app/temp
      - ./models:/app/models
    mem_limit: 4g
    cpus: 2
```

#### 3. Build and Run

```bash
# Build image
docker-compose build

# Run container
docker-compose up -d

# View logs
docker-compose logs -f

# Stop container
docker-compose down
```

#### 4. Update Bot

```bash
# Pull changes
git pull

# Rebuild and restart
docker-compose down
docker-compose build
docker-compose up -d
```

---

## Systemd Service

### For Automatic Startup on VPS

#### 1. Create Service File

```bash
sudo nano /etc/systemd/system/musicbot.service
```

Add this content:

```ini
[Unit]
Description=Telegram Music Remover Bot
After=network.target

[Service]
Type=simple
User=ubuntu
WorkingDirectory=/home/ubuntu/telegram-music-remover-bot
ExecStart=/usr/bin/python3.11 /home/ubuntu/telegram-music-remover-bot/bot.py
Restart=always
RestartSec=10
StandardOutput=append:/home/ubuntu/telegram-music-remover-bot/bot.log
StandardError=append:/home/ubuntu/telegram-music-remover-bot/error.log

[Install]
WantedBy=multi-user.target
```

#### 2. Enable and Start Service

```bash
# Reload systemd
sudo systemctl daemon-reload

# Enable service (start on boot)
sudo systemctl enable musicbot

# Start service
sudo systemctl start musicbot

# Check status
sudo systemctl status musicbot
```

#### 3. Manage Service

```bash
# Stop bot
sudo systemctl stop musicbot

# Restart bot
sudo systemctl restart musicbot

# View logs
sudo journalctl -u musicbot -f

# View last 100 lines
sudo journalctl -u musicbot -n 100
```

---

## Performance Optimization

### 1. Use GPU Acceleration (if available)

```bash
# Install CUDA-enabled PyTorch
sudo pip3 install torch torchvision torchaudio --index-url https://download.pytorch.org/whl/cu118

# Verify GPU is detected
python3.11 -c "import torch; print('CUDA available:', torch.cuda.is_available())"
```

### 2. Optimize Demucs Settings

Edit `audio_processor.py`:

```python
# Use faster model (lower quality but faster)
cmd = [
    'python3.11', '-m', 'demucs.separate',
    '-n', 'mdx_extra',  # Faster than htdemucs
    '--two-stems', 'vocals',
    '-o', str(output_dir),
    str(audio_path)
]
```

### 3. Add Caching for Models

Models are automatically cached after first download in `models/` directory.

### 4. Implement Queue System

For handling multiple users, consider adding a queue:

```python
import asyncio
from asyncio import Queue

# In bot.py
processing_queue = Queue()

async def process_queue():
    while True:
        task = await processing_queue.get()
        # Process task
        processing_queue.task_done()

# Add to main()
asyncio.create_task(process_queue())
```

### 5. Monitor Resources

```bash
# Install monitoring tools
sudo apt-get install -y htop iotop

# Monitor in real-time
htop

# Check disk usage
df -h

# Check memory
free -h
```

---

## Monitoring and Logging

### 1. Add File Logging

Edit `bot.py` to add file logging:

```python
logging.basicConfig(
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    level=logging.INFO,
    handlers=[
        logging.FileHandler('bot.log'),
        logging.StreamHandler()
    ]
)
```

### 2. Log Rotation

Install logrotate:

```bash
sudo nano /etc/logrotate.d/musicbot
```

Add:

```
/home/ubuntu/telegram-music-remover-bot/*.log {
    daily
    rotate 7
    compress
    delaycompress
    missingok
    notifempty
}
```

### 3. Monitor Bot Health

Create a simple health check script:

```bash
#!/bin/bash
# health_check.sh

if ! pgrep -f "bot.py" > /dev/null; then
    echo "Bot is not running! Restarting..."
    cd /home/ubuntu/telegram-music-remover-bot
    python3.11 bot.py &
fi
```

Add to crontab:

```bash
crontab -e
# Add this line:
*/5 * * * * /home/ubuntu/health_check.sh
```

---

## Security Best Practices

### 1. Firewall Setup

```bash
# Install UFW
sudo apt-get install -y ufw

# Allow SSH
sudo ufw allow 22

# Enable firewall
sudo ufw enable

# Check status
sudo ufw status
```

### 2. Secure Bot Token

```bash
# Set proper permissions
chmod 600 .env

# Never commit .env to Git
echo ".env" >> .gitignore
```

### 3. Regular Updates

```bash
# Update system regularly
sudo apt-get update
sudo apt-get upgrade -y

# Update Python packages
sudo pip3 install --upgrade pip
sudo pip3 install --upgrade -r requirements.txt
```

### 4. Limit File Sizes

Already implemented in `bot.py` (20 MB limit).

---

## Backup and Recovery

### 1. Backup Configuration

```bash
# Backup .env file
cp .env .env.backup

# Backup to remote server
scp .env user@backup_server:/backups/
```

### 2. Backup Models

```bash
# Models are in models/ directory
tar -czf models_backup.tar.gz models/

# Upload to cloud storage
# (use rclone, aws cli, or similar)
```

### 3. Recovery

```bash
# Restore from backup
tar -xzf models_backup.tar.gz
cp .env.backup .env

# Restart bot
sudo systemctl restart musicbot
```

---

## Troubleshooting Deployment

### Bot Crashes on Startup

```bash
# Check logs
sudo journalctl -u musicbot -n 50

# Check if token is set
cat .env

# Test manually
python3.11 bot.py
```

### Out of Memory

```bash
# Check memory usage
free -h

# Add swap space
sudo fallocate -l 2G /swapfile
sudo chmod 600 /swapfile
sudo mkswap /swapfile
sudo swapon /swapfile
```

### Disk Space Issues

```bash
# Check disk usage
df -h

# Clean temporary files
rm -rf temp/*

# Clean old models
rm -rf models/*
```

---

## Scaling for High Traffic

### Option 1: Vertical Scaling

Upgrade VPS to more powerful instance:
- 4 CPU cores
- 8GB RAM
- 40GB SSD

### Option 2: Horizontal Scaling

Run multiple bot instances:

1. Create multiple bots with @BotFather
2. Deploy each on separate VPS
3. Use load balancer or round-robin DNS

### Option 3: Queue System

Implement Redis-based queue:

```bash
# Install Redis
sudo apt-get install -y redis-server

# Use Celery for task queue
sudo pip3 install celery redis
```

---

## Cost Estimation

### Monthly Costs

**Basic VPS (DigitalOcean)**
- 2 CPU, 4GB RAM: $24/month
- 2 CPU, 2GB RAM: $12/month

**Storage**
- Models: ~500MB
- Temporary files: 1-2GB (auto-cleaned)

**Bandwidth**
- Depends on usage
- Most VPS include 1-2TB/month

### Free Tier Options

**Google Cloud**
- Free tier: 1 f1-micro instance
- Limited to 30GB/month egress

**Oracle Cloud**
- Always Free: 2 VMs with 1GB RAM each
- Requires credit card

---

## Next Steps

1. Choose deployment method
2. Follow setup instructions
3. Test thoroughly
4. Monitor performance
5. Scale as needed

For questions or issues, refer to the main [README.md](README.md).

---

**Happy deploying! 🚀**
