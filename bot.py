"""
Professional Telegram Bot for removing music from videos.
Keeps vocals/speech while removing background music.
"""

import os
import logging
from pathlib import Path
from telegram import Update
from telegram.ext import (
    Application,
    CommandHandler,
    MessageHandler,
    filters,
    ContextTypes
)
from audio_processor import AudioProcessor
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Configure logging
logging.basicConfig(
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    level=logging.INFO
)
logger = logging.getLogger(__name__)

# Initialize audio processor
audio_processor = AudioProcessor(temp_dir="temp", model_dir="models")


async def start_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Handle /start command."""
    welcome_message = (
        "🎵 *Professional Free Music Remover* 🎵\n\n"
        "Welcome! I can remove background music from your videos "
        "while preserving vocals and speech.\n\n"
        "📹 *How to use:*\n"
        "1. Send me a video file\n"
        "2. Wait while I process it (this may take a few minutes)\n"
        "3. Receive your video with music removed!\n\n"
        "⚠️ *Note:* Processing time depends on video length. "
        "Please be patient!\n\n"
        "Commands:\n"
        "/start - Show this message\n"
        "/help - Get help\n"
        "/about - About this bot"
    )
    await update.message.reply_text(welcome_message, parse_mode='Markdown')


async def help_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Handle /help command."""
    help_message = (
        "📖 *Help & Instructions*\n\n"
        "This bot uses advanced AI to separate vocals from music in your videos.\n\n"
        "*Supported formats:*\n"
        "• Video: MP4, AVI, MOV, MKV, etc.\n"
        "• Maximum file size: 20 MB (Telegram limit)\n\n"
        "*Processing steps:*\n"
        "1. Extract audio from your video\n"
        "2. Separate vocals using AI (Demucs)\n"
        "3. Merge vocals-only audio back to video\n\n"
        "*Tips for best results:*\n"
        "• Videos with clear speech work best\n"
        "• Background music will be removed\n"
        "• Vocals and speech will be preserved\n\n"
        "If you encounter any issues, please try again or contact support."
    )
    await update.message.reply_text(help_message, parse_mode='Markdown')


async def about_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Handle /about command."""
    about_message = (
        "ℹ️ *About This Bot*\n\n"
        "Professional Free Music Remover\n"
        "Version: 1.0.0\n\n"
        "*Technology:*\n"
        "• Demucs AI model for audio separation\n"
        "• FFmpeg for video processing\n"
        "• Python Telegram Bot API\n\n"
        "*Use cases:*\n"
        "• Remove background music from interviews\n"
        "• Extract clean vocals from music videos\n"
        "• Prepare videos for re-editing\n"
        "• Create karaoke-style content\n\n"
        "Made with ❤️ for content creators"
    )
    await update.message.reply_text(about_message, parse_mode='Markdown')


async def handle_video(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Handle video messages."""
    try:
        # Get video file info
        video = update.message.video
        if not video:
            await update.message.reply_text(
                "❌ Please send a valid video file."
            )
            return
        
        # Check file size (Telegram bot API limit is 20MB)
        file_size_mb = video.file_size / (1024 * 1024)
        if file_size_mb > 20:
            await update.message.reply_text(
                f"❌ File too large ({file_size_mb:.1f} MB). "
                "Maximum size is 20 MB due to Telegram limitations."
            )
            return
        
        # Send processing message
        processing_msg = await update.message.reply_text(
            "⏳ Processing your video...\n"
            "This may take a few minutes depending on the video length.\n"
            "Please wait..."
        )
        
        # Download video file
        logger.info(f"Downloading video: {video.file_id}")
        file = await video.get_file()
        
        # Create temp directory if not exists
        temp_dir = Path("temp")
        temp_dir.mkdir(parents=True, exist_ok=True)
        
        # Generate file paths
        input_path = temp_dir / f"input_{video.file_unique_id}.mp4"
        output_path = temp_dir / f"output_{video.file_unique_id}.mp4"
        
        # Download the video
        await file.download_to_drive(input_path)
        logger.info(f"Video downloaded to {input_path}")
        
        # Update status
        await processing_msg.edit_text(
            "⏳ Video downloaded!\n"
            "🎵 Now separating vocals from music...\n"
            "This is the longest step, please be patient."
        )
        
        # Process the video
        logger.info("Starting video processing...")
        success = audio_processor.process_video(str(input_path), str(output_path))
        
        if not success:
            await processing_msg.edit_text(
                "❌ Failed to process video. Please try again or contact support."
            )
            # Cleanup
            if input_path.exists():
                input_path.unlink()
            return
        
        # Update status
        await processing_msg.edit_text(
            "✅ Processing complete!\n"
            "📤 Uploading your video..."
        )
        
        # Send the processed video
        logger.info(f"Sending processed video: {output_path}")
        with open(output_path, 'rb') as video_file:
            await update.message.reply_video(
                video=video_file,
                caption="✅ Music removed successfully! Only vocals/speech preserved.",
                supports_streaming=True
            )
        
        # Delete processing message
        await processing_msg.delete()
        
        # Cleanup files
        logger.info("Cleaning up files...")
        if input_path.exists():
            input_path.unlink()
        if output_path.exists():
            output_path.unlink()
        
        logger.info("Video processing completed successfully!")
        
    except Exception as e:
        logger.error(f"Error handling video: {str(e)}", exc_info=True)
        await update.message.reply_text(
            f"❌ An error occurred while processing your video:\n{str(e)}\n\n"
            "Please try again or contact support."
        )


async def handle_document(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Handle document messages (videos sent as files)."""
    document = update.message.document
    
    # Check if it's a video file
    if document.mime_type and document.mime_type.startswith('video/'):
        # Treat it as a video
        # Create a fake video object for compatibility
        update.message.video = document
        await handle_video(update, context)
    else:
        await update.message.reply_text(
            "❌ Please send a video file. "
            "Supported formats: MP4, AVI, MOV, MKV, etc."
        )


async def handle_text(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Handle text messages."""
    await update.message.reply_text(
        "👋 Hi! Please send me a video file to remove music from it.\n\n"
        "Use /help for more information."
    )


async def error_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Handle errors."""
    logger.error(f"Update {update} caused error {context.error}", exc_info=context.error)
    
    if update and update.message:
        await update.message.reply_text(
            "❌ An unexpected error occurred. Please try again later."
        )


def main():
    """Start the bot."""
    # Get bot token from environment variable
    token = os.getenv('TELEGRAM_BOT_TOKEN')
    
    if not token:
        logger.error("TELEGRAM_BOT_TOKEN not found in environment variables!")
        print("❌ Error: TELEGRAM_BOT_TOKEN not set!")
        print("Please create a .env file with your bot token:")
        print("TELEGRAM_BOT_TOKEN=your_token_here")
        return
    
    # Create application
    application = Application.builder().token(token).build()
    
    # Add command handlers
    application.add_handler(CommandHandler("start", start_command))
    application.add_handler(CommandHandler("help", help_command))
    application.add_handler(CommandHandler("about", about_command))
    
    # Add message handlers
    application.add_handler(MessageHandler(filters.VIDEO, handle_video))
    application.add_handler(MessageHandler(filters.Document.ALL, handle_document))
    application.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_text))
    
    # Add error handler
    application.add_error_handler(error_handler)
    
    # Start the bot
    logger.info("🤖 Bot started! Press Ctrl+C to stop.")
    print("🤖 Bot is running...")
    print("Press Ctrl+C to stop the bot.")
    
    application.run_polling(allowed_updates=Update.ALL_TYPES)


if __name__ == '__main__':
    main()
