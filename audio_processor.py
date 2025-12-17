"""
Audio processor module for removing music from videos while preserving vocals.
Uses Demucs for source separation.
"""

import os
import subprocess
import logging
from pathlib import Path

logger = logging.getLogger(__name__)


class AudioProcessor:
    """Handles audio separation to remove music and keep vocals."""
    
    def __init__(self, temp_dir="temp", model_dir="models"):
        """
        Initialize the audio processor.
        
        Args:
            temp_dir: Directory for temporary files
            model_dir: Directory for model files
        """
        self.temp_dir = Path(temp_dir)
        self.model_dir = Path(model_dir)
        self.temp_dir.mkdir(parents=True, exist_ok=True)
        self.model_dir.mkdir(parents=True, exist_ok=True)
        
    def extract_audio_from_video(self, video_path, audio_path):
        """
        Extract audio from video file.
        
        Args:
            video_path: Path to input video file
            audio_path: Path to output audio file
            
        Returns:
            bool: True if successful, False otherwise
        """
        try:
            cmd = [
                'ffmpeg', '-i', str(video_path),
                '-vn',  # No video
                '-acodec', 'pcm_s16le',  # PCM 16-bit
                '-ar', '44100',  # Sample rate
                '-ac', '2',  # Stereo
                '-y',  # Overwrite output
                str(audio_path)
            ]
            
            result = subprocess.run(
                cmd,
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                check=True
            )
            logger.info(f"Audio extracted successfully to {audio_path}")
            return True
            
        except subprocess.CalledProcessError as e:
            logger.error(f"Failed to extract audio: {e.stderr.decode()}")
            return False
    
    def separate_vocals(self, audio_path, output_dir):
        """
        Separate vocals from music using Demucs.
        
        Args:
            audio_path: Path to input audio file
            output_dir: Directory for output files
            
        Returns:
            str: Path to vocals-only audio file, or None if failed
        """
        try:
            # Use Demucs for separation
            cmd = [
                'python3.11', '-m', 'demucs.separate',
                '-n', 'htdemucs',  # Use htdemucs model (high quality)
                '--two-stems', 'vocals',  # Only separate vocals
                '-o', str(output_dir),
                str(audio_path)
            ]
            
            result = subprocess.run(
                cmd,
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                check=True
            )
            
            # Find the vocals file
            audio_name = Path(audio_path).stem
            vocals_path = Path(output_dir) / 'htdemucs' / audio_name / 'vocals.wav'
            
            if vocals_path.exists():
                logger.info(f"Vocals separated successfully: {vocals_path}")
                return str(vocals_path)
            else:
                logger.error(f"Vocals file not found at {vocals_path}")
                return None
                
        except subprocess.CalledProcessError as e:
            logger.error(f"Failed to separate vocals: {e.stderr.decode()}")
            return None
        except Exception as e:
            logger.error(f"Error during vocal separation: {str(e)}")
            return None
    
    def merge_audio_with_video(self, video_path, audio_path, output_path):
        """
        Merge processed audio back with video.
        
        Args:
            video_path: Path to original video file
            audio_path: Path to processed audio file (vocals only)
            output_path: Path to output video file
            
        Returns:
            bool: True if successful, False otherwise
        """
        try:
            cmd = [
                'ffmpeg',
                '-i', str(video_path),  # Input video
                '-i', str(audio_path),  # Input audio (vocals only)
                '-c:v', 'copy',  # Copy video codec (no re-encoding)
                '-map', '0:v:0',  # Map video from first input
                '-map', '1:a:0',  # Map audio from second input
                '-shortest',  # Finish when shortest stream ends
                '-y',  # Overwrite output
                str(output_path)
            ]
            
            result = subprocess.run(
                cmd,
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                check=True
            )
            logger.info(f"Video created successfully: {output_path}")
            return True
            
        except subprocess.CalledProcessError as e:
            logger.error(f"Failed to merge audio with video: {e.stderr.decode()}")
            return False
    
    def process_video(self, input_video_path, output_video_path):
        """
        Complete pipeline: extract audio, separate vocals, merge back to video.
        
        Args:
            input_video_path: Path to input video file
            output_video_path: Path to output video file
            
        Returns:
            bool: True if successful, False otherwise
        """
        try:
            # Generate temporary file paths
            video_id = Path(input_video_path).stem
            audio_path = self.temp_dir / f"{video_id}_audio.wav"
            separated_dir = self.temp_dir / "separated"
            separated_dir.mkdir(parents=True, exist_ok=True)
            
            # Step 1: Extract audio from video
            logger.info("Step 1: Extracting audio from video...")
            if not self.extract_audio_from_video(input_video_path, audio_path):
                return False
            
            # Step 2: Separate vocals from music
            logger.info("Step 2: Separating vocals from music...")
            vocals_path = self.separate_vocals(audio_path, separated_dir)
            if not vocals_path:
                return False
            
            # Step 3: Merge vocals-only audio back with video
            logger.info("Step 3: Merging vocals with video...")
            if not self.merge_audio_with_video(input_video_path, vocals_path, output_video_path):
                return False
            
            # Cleanup temporary files
            logger.info("Cleaning up temporary files...")
            if audio_path.exists():
                audio_path.unlink()
            
            logger.info("Video processing completed successfully!")
            return True
            
        except Exception as e:
            logger.error(f"Error processing video: {str(e)}")
            return False
    
    def cleanup_temp_files(self):
        """Remove all temporary files."""
        try:
            import shutil
            if self.temp_dir.exists():
                shutil.rmtree(self.temp_dir)
                self.temp_dir.mkdir(parents=True, exist_ok=True)
            logger.info("Temporary files cleaned up")
        except Exception as e:
            logger.error(f"Error cleaning up temp files: {str(e)}")
