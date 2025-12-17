# 🎵 Professional Free Music Remover - Telegram Bot

A professional Telegram bot that removes background music from videos while preserving vocals and speech using advanced AI technology.

## ✨ Features

- **AI-Powered Separation**: Uses Demucs (state-of-the-art AI model) for high-quality audio separation
- **Easy to Use**: Simply send a video to the bot and receive the processed version
- **Preserves Vocals**: Keeps speech and vocals while removing background music
- **Multiple Formats**: Supports MP4, AVI, MOV, MKV, and other common video formats
- **Fast Processing**: Efficient processing pipeline with FFmpeg and Demucs
- **User-Friendly**: Clear status updates and error messages

## 🎯 Use Cases

- Remove background music from interviews
- Extract clean vocals from music videos
- Prepare videos for re-editing with different music
- Create karaoke-style content
- Clean up podcast videos
- Isolate speech for transcription

## 🛠️ Technology Stack

- **Python 3.11**: Core programming language
- **python-telegram-bot**: Telegram Bot API wrapper
- **Demucs**: Facebook Research's music source separation AI
- **FFmpeg**: Video and audio processing
- **PyTorch**: Deep learning framework for Demucs
- **Librosa**: Audio analysis library

## 📋 Prerequisites

- Python 3.11 or higher
- FFmpeg installed on your system
- Telegram Bot Token (from @BotFather)
- At least 4GB RAM (8GB recommended for faster processing)
- Ubuntu/Linux system (tested on Ubuntu 22.04)

## 🚀 Installation

### 1. Clone or Download the Project

```bash
cd /path/to/your/directory
# The project should be in: telegram-music-remover-bot/
```

### 2. Install System Dependencies

```bash
# Update package list
sudo apt-get update

# Install FFmpeg
sudo apt-get install -y ffmpeg

# Install build tools (required for some Python packages)
sudo apt-get install -y build-essential python3-dev python3.11-dev
```

### 3. Install Python Dependencies

```bash
cd telegram-music-remover-bot

# Install required Python packages
sudo pip3 install -r requirements.txt

# Install Demucs
sudo pip3 install demucs

# Fix NumPy compatibility
sudo pip3 install 'numpy<2'
```

### 4. Get Your Telegram Bot Token

1. Open Telegram and search for **@BotFather**
2. Send `/newbot` command
3. Follow the instructions to create your bot
4. Copy the bot token (looks like: `123456789:ABCdefGHIjklMNOpqrsTUVwxyz`)

### 5. Configure the Bot

```bash
# Copy the example environment file
cp .env.example .env

# Edit the .env file and add your bot token
nano .env
```

Add your token to the `.env` file:
```
TELEGRAM_BOT_TOKEN=your_actual_bot_token_here
```

Save and exit (Ctrl+X, then Y, then Enter).

## ▶️ Running the Bot

### Start the Bot

```bash
cd telegram-music-remover-bot
python3.11 bot.py
```

You should see:
```
🤖 Bot is running...
Press Ctrl+C to stop the bot.
```

### Stop the Bot

Press `Ctrl+C` in the terminal.

## 📱 Using the Bot

### Commands

- `/start` - Show welcome message and instructions
- `/help` - Get detailed help and tips
- `/about` - Learn about the bot and technology

### Processing a Video

1. Open your bot in Telegram
2. Send a video file (MP4, AVI, MOV, etc.)
3. Wait for processing (typically 1-5 minutes depending on video length)
4. Receive your processed video with music removed!

### File Size Limits

- **Maximum file size**: 20 MB (Telegram Bot API limitation)
- For larger files, consider:
  - Compressing the video first
  - Setting up a local Bot API server (advanced)
  - Using the bot with shorter video clips

## 🏗️ Project Structure

```
telegram-music-remover-bot/
├── bot.py                 # Main bot application
├── audio_processor.py     # Audio separation logic
├── requirements.txt       # Python dependencies
├── .env.example          # Environment variables template
├── .env                  # Your configuration (create this)
├── .gitignore           # Git ignore rules
├── README.md            # This file
├── temp/                # Temporary files (auto-created)
└── models/              # Demucs models (auto-downloaded)
```

## 🔧 How It Works

### Processing Pipeline

1. **Video Download**: Bot downloads the video from Telegram
2. **Audio Extraction**: FFmpeg extracts audio from the video
3. **AI Separation**: Demucs separates vocals from music
4. **Audio Merging**: FFmpeg merges vocals-only audio back to video
5. **Upload**: Bot sends the processed video back to user
6. **Cleanup**: Temporary files are deleted

### Demucs Model

The bot uses the **htdemucs** model (Hybrid Transformer Demucs):
- State-of-the-art quality for music separation
- Trained on thousands of songs
- Separates vocals, drums, bass, and other instruments
- We use the "vocals" stem to keep speech/singing

## ⚙️ Configuration Options

### Environment Variables

Edit `.env` file to configure:

```bash
# Required
TELEGRAM_BOT_TOKEN=your_token_here

# Optional (future enhancements)
# MAX_FILE_SIZE_MB=20
# TEMP_DIR=temp
# MODEL_DIR=models
```

### Audio Processor Settings

Edit `audio_processor.py` to customize:

```python
# Change model (in separate_vocals method)
'-n', 'htdemucs',  # Options: htdemucs, htdemucs_ft, mdx_extra

# Change output format
'-o', str(output_dir),  # Output directory
```

## 🐛 Troubleshooting

### Bot doesn't start

**Error**: `TELEGRAM_BOT_TOKEN not found`
- **Solution**: Make sure `.env` file exists and contains your token

**Error**: `ModuleNotFoundError: No module named 'telegram'`
- **Solution**: Install dependencies: `sudo pip3 install -r requirements.txt`

### Processing fails

**Error**: `Failed to extract audio`
- **Solution**: Make sure FFmpeg is installed: `ffmpeg -version`

**Error**: `Failed to separate vocals`
- **Solution**: Check if Demucs is installed: `python3.11 -c "import demucs"`
- **Solution**: Ensure enough disk space (at least 2GB free)

### Video quality issues

- The bot preserves original video quality (no re-encoding)
- Only audio is processed and replaced
- If quality seems lower, check the input video quality

### Slow processing

- Processing time depends on video length and system resources
- Typical processing time: 2-5 minutes for a 1-minute video
- Consider using a more powerful server for faster processing

## 🚀 Deployment Options

### Option 1: Local Machine

Run the bot on your computer:
```bash
python3.11 bot.py
```

**Pros**: Easy to set up, free
**Cons**: Must keep computer running, no public access

### Option 2: VPS/Cloud Server

Deploy on a cloud server (DigitalOcean, AWS, Google Cloud, etc.):

1. Rent a VPS with Ubuntu 22.04
2. Follow installation steps
3. Run bot with `screen` or `tmux` for persistence:
   ```bash
   screen -S musicbot
   python3.11 bot.py
   # Press Ctrl+A then D to detach
   ```

**Pros**: 24/7 availability, better performance
**Cons**: Monthly cost ($5-20/month)

### Option 3: Docker (Advanced)

Create a `Dockerfile`:
```dockerfile
FROM python:3.11-slim
RUN apt-get update && apt-get install -y ffmpeg build-essential
WORKDIR /app
COPY requirements.txt .
RUN pip install -r requirements.txt && pip install demucs 'numpy<2'
COPY . .
CMD ["python3.11", "bot.py"]
```

Build and run:
```bash
docker build -t music-remover-bot .
docker run -d --env-file .env music-remover-bot
```

## 📊 Performance Tips

### Optimize Processing Speed

1. **Use GPU** (if available):
   - Demucs supports CUDA for faster processing
   - Install GPU version: `pip install torch torchvision torchaudio --index-url https://download.pytorch.org/whl/cu118`

2. **Adjust Model**:
   - Use faster models for quicker processing (lower quality)
   - Edit `audio_processor.py` and change model to `mdx_extra`

3. **Increase Resources**:
   - More RAM = faster processing
   - SSD storage = faster file I/O

### Reduce Disk Usage

The bot automatically cleans up temporary files, but you can manually clean:

```bash
# Remove all temporary files
rm -rf temp/*

# Remove downloaded models (will re-download when needed)
rm -rf models/*
```

## 🔒 Security Considerations

- **Keep your bot token secret**: Never commit `.env` to Git
- **Rate limiting**: Consider adding rate limits to prevent abuse
- **File validation**: Bot validates file types and sizes
- **Temporary files**: Automatically cleaned up after processing
- **Error handling**: Comprehensive error handling prevents crashes

## 🤝 Contributing

Contributions are welcome! Here are some ideas:

- Add support for audio-only files (MP3, WAV)
- Implement queue system for multiple concurrent users
- Add progress bars for long processing tasks
- Support for larger files via chunking
- Web interface for bot management
- Statistics and usage tracking

## 📄 License

This project is provided as-is for educational and personal use.

### Third-Party Licenses

- **Demucs**: MIT License (Facebook Research)
- **python-telegram-bot**: LGPLv3
- **FFmpeg**: LGPL/GPL depending on configuration

## 🙏 Acknowledgments

- **Demucs** by Facebook Research for the amazing AI model
- **python-telegram-bot** team for the excellent library
- **FFmpeg** project for video processing capabilities

## 📞 Support

If you encounter issues:

1. Check the **Troubleshooting** section above
2. Review error messages carefully
3. Ensure all dependencies are installed correctly
4. Check system resources (disk space, RAM)

## 🎓 Learn More

### About Demucs

- [Demucs GitHub](https://github.com/facebookresearch/demucs)
- [Research Paper](https://arxiv.org/abs/2111.03600)

### About Telegram Bots

- [Telegram Bot API](https://core.telegram.org/bots/api)
- [python-telegram-bot Documentation](https://docs.python-telegram-bot.org/)

### About Audio Separation

- [Source Separation Overview](https://source-separation.github.io/tutorial/)
- [Music Information Retrieval](https://musicinformationretrieval.com/)

---

**Made with ❤️ for content creators and audio enthusiasts**

**Version**: 1.0.0  
**Last Updated**: December 2025
