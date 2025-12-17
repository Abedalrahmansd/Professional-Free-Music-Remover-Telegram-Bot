# Research Findings: Audio Separation Technology for Telegram Bot

## Key Technology: audio-separator (python-audio-separator)

### Overview
- **Repository**: https://github.com/nomadkaraoke/python-audio-separator
- **Purpose**: Easy-to-use audio stem separation (vocals/instrumental) from CLI or Python package
- **Models**: Uses pre-trained models from Ultimate Vocal Remover (UVR) by @Anjok07
- **Stars**: 955+ GitHub stars, actively maintained

### Supported Models & Architectures
- **MDX-Net**: ONNX-based models for vocal/instrumental separation
- **VR Arch**: Vocal Remover architecture models
- **Demucs**: Facebook Research's music source separation
- **MDXC**: Enhanced MDX models
- **BS-Roformer**: State-of-the-art transformer-based separation

### Key Features
1. Supports all common audio formats (WAV, MP3, FLAC, M4A, etc.)
2. Both CLI and Python API available
3. Pre-trained models automatically downloaded
4. GPU (CUDA) and CPU support
5. Docker images available for easy deployment
6. Can separate into multiple stems: Vocals, Instrumental, Drums, Bass, Piano, Guitar

### Installation Requirements
- Python >= 3.10
- FFmpeg (for audio format support)
- PyTorch (for model inference)
- ONNX Runtime (for optimized inference)
- Libraries: librosa, numpy, pydub, tqdm

### Installation Options
```bash
# CPU only
pip install "audio-separator[cpu]"

# GPU with CUDA
pip install "audio-separator[gpu]"

# Docker
docker run -it -v `pwd`:/workdir beveradb/audio-separator input.wav
docker run -it --gpus all -v `pwd`:/workdir beveradb/audio-separator:gpu input.wav
```

### Python API Usage Example
```python
from audio_separator.separator import Separator

separator = Separator()
separator.load_model()
output_files = separator.separate('audio.wav')
```

### Recommended Models for Music Removal
- **model_bs_roformer_ep_317_sdr_12.9755.ckpt**: High-quality vocal/instrumental separation
- **UVR_MDXNET_KARA_2.onnx**: Fast ONNX-based separation
- Models can be listed with: `audio-separator --list_models`

## Telegram Bot Development

### Python Telegram Bot Library
- **python-telegram-bot**: Most popular library for Telegram bots
- Installation: `pip install python-telegram-bot`
- Supports async/await patterns
- Built-in handlers for messages, commands, files

### Bot Workflow for Video Processing
1. User sends video file to bot
2. Bot downloads video file
3. Extract audio from video using FFmpeg
4. Process audio with audio-separator to remove music/instrumental
5. Merge processed audio (vocals only) back with video
6. Send processed video back to user

### Required Components
- **FFmpeg**: For video/audio extraction and merging
- **audio-separator**: For music removal
- **python-telegram-bot**: For Telegram bot API
- **Storage**: Temporary file storage for processing

## Technical Approach

### For "Music Removal" (Keep Vocals)
Use audio-separator with vocal separation models:
- Extract vocals stem (voice/speech)
- Discard instrumental stem (music/background)
- Merge vocals-only audio back to video

### Video Processing Pipeline
```
Video Input → Extract Audio → Separate Stems → Keep Vocals → Merge with Video → Output
```

### FFmpeg Commands
```bash
# Extract audio from video
ffmpeg -i input.mp4 -vn -acodec pcm_s16le audio.wav

# Merge audio back to video
ffmpeg -i input.mp4 -i vocals.wav -c:v copy -map 0:v:0 -map 1:a:0 output.mp4
```

## Next Steps
1. Set up Python project structure
2. Install dependencies (python-telegram-bot, audio-separator, ffmpeg)
3. Implement audio separation functionality
4. Create Telegram bot with video processing pipeline
5. Test with sample videos
6. Prepare deployment instructions


## Telegram Bot Video Handling Details

### Video Object Properties
- **file_id**: Identifier to download or reuse the file
- **file_unique_id**: Unique identifier across bots
- **width, height**: Video dimensions
- **duration**: Video length in seconds
- **file_name**: Original filename (optional)
- **mime_type**: File MIME type (optional)
- **file_size**: Size in bytes (optional)

### Key Methods
- **get_file()**: Download file from Telegram servers
  - Returns File object with download path
  - Convenience wrapper over Bot.get_file()

### Telegram Bot API Usage
```python
from telegram import Update
from telegram.ext import Application, MessageHandler, filters

async def handle_video(update: Update, context):
    video = update.message.video
    file = await video.get_file()
    await file.download_to_drive('input_video.mp4')
```

### File Size Limits
- Telegram Bot API: 20 MB for downloads via getFile
- Larger files require local bot API server
- For production: Consider file size validation

### Sending Video Back
```python
await update.message.reply_video(
    video=open('output_video.mp4', 'rb'),
    caption='Music removed successfully!'
)
```
