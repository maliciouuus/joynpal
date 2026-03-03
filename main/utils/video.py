"""
Video processing utilities for escort videos.
Handles video optimization, thumbnail generation, and streaming.
"""

import os
import subprocess
from typing import Dict, Optional, Tuple, List
from pathlib import Path
import ffmpeg
from django.conf import settings

class VideoProcessor:
    """
    Handles video processing and optimization.
    """
    
    # Video quality presets
    QUALITY_PRESETS = {
        'preview': {
            'width': 854,
            'height': 480,
            'bitrate': '800k',
            'audio_bitrate': '96k',
            'fps': 24,
        },
        'standard': {
            'width': 1280,
            'height': 720,
            'bitrate': '2000k',
            'audio_bitrate': '128k',
            'fps': 30,
        },
        'premium': {
            'width': 1920,
            'height': 1080,
            'bitrate': '4000k',
            'audio_bitrate': '192k',
            'fps': 30,
        }
    }
    
    @staticmethod
    def process_video(input_path: str, output_path: str, preset: str = 'standard', **kwargs) -> Dict[str, any]:
        """
        Process video with ffmpeg using quality presets.
        
        Args:
            input_path: Path to input video
            output_path: Path to output video
            preset: Quality preset name
            **kwargs: Additional ffmpeg parameters
            
        Returns:
            Dictionary with processing results and metadata
        """
        preset_config = VideoProcessor.QUALITY_PRESETS.get(preset, {}).copy()
        preset_config.update(kwargs)
        
        try:
            # Get video metadata
            probe = ffmpeg.probe(input_path)
            video_info = next(s for s in probe['streams'] if s['codec_type'] == 'video')
            
            # Calculate output dimensions maintaining aspect ratio
            width = preset_config['width']
            height = preset_config['height']
            
            if 'width' in video_info and 'height' in video_info:
                input_width = int(video_info['width'])
                input_height = int(video_info['height'])
                aspect = input_width / input_height
                
                if input_width > input_height:
                    height = int(width / aspect)
                else:
                    width = int(height * aspect)
            
            # Build ffmpeg command
            stream = ffmpeg.input(input_path)
            
            # Video processing
            stream = ffmpeg.filter(stream, 'scale', width, height)
            
            # Apply video codec settings
            stream = ffmpeg.output(
                stream,
                output_path,
                vcodec='libx264',
                acodec='aac',
                video_bitrate=preset_config['bitrate'],
                audio_bitrate=preset_config['audio_bitrate'],
                r=preset_config['fps'],
                preset='medium',
                movflags='faststart',
                **kwargs
            )
            
            # Run ffmpeg
            ffmpeg.run(stream, overwrite_output=True)
            
            # Get output metadata
            output_probe = ffmpeg.probe(output_path)
            
            return {
                'status': 'success',
                'input_metadata': probe,
                'output_metadata': output_probe,
                'preset_used': preset,
                'settings': preset_config
            }
            
        except ffmpeg.Error as e:
            return {
                'status': 'error',
                'error': str(e),
                'stderr': e.stderr.decode() if e.stderr else None
            }

    @staticmethod
    def generate_thumbnail(video_path: str, output_path: str, time: float = 1.0) -> Dict[str, any]:
        """
        Generate thumbnail from video.
        
        Args:
            video_path: Path to video file
            output_path: Path for thumbnail output
            time: Time in seconds to capture thumbnail
            
        Returns:
            Dictionary with thumbnail generation results
        """
        try:
            probe = ffmpeg.probe(video_path)
            duration = float(probe['format']['duration'])
            
            # If video is shorter than specified time, use middle frame
            if duration < time:
                time = duration / 2
                
            stream = ffmpeg.input(video_path, ss=time)
            stream = ffmpeg.filter(stream, 'scale', 480, -1)  # Maintain aspect ratio
            stream = ffmpeg.output(stream, output_path, vframes=1)
            ffmpeg.run(stream, overwrite_output=True)
            
            return {
                'status': 'success',
                'thumbnail_path': output_path,
                'frame_time': time
            }
            
        except ffmpeg.Error as e:
            return {
                'status': 'error',
                'error': str(e),
                'stderr': e.stderr.decode() if e.stderr else None
            }

    @staticmethod
    def prepare_for_streaming(video_path: str, output_dir: str) -> Dict[str, any]:
        """
        Prepare video for HLS and DASH streaming.
        
        Args:
            video_path: Path to input video
            output_dir: Directory for streaming files
            
        Returns:
            Dictionary with streaming preparation results
        """
        try:
            os.makedirs(output_dir, exist_ok=True)
            
            # Generate HLS playlist and segments
            hls_path = os.path.join(output_dir, 'playlist.m3u8')
            stream = ffmpeg.input(video_path)
            stream = ffmpeg.output(
                stream,
                hls_path,
                format='hls',
                hls_time=6,
                hls_playlist_type='vod',
                hls_segment_filename=os.path.join(output_dir, 'segment_%03d.ts')
            )
            ffmpeg.run(stream, overwrite_output=True)
            
            # Generate DASH manifest and segments
            dash_path = os.path.join(output_dir, 'manifest.mpd')
            stream = ffmpeg.input(video_path)
            stream = ffmpeg.output(
                stream,
                dash_path,
                format='dash',
                min_seg_duration=2000,  # 2 seconds
                use_template=1,
                use_timeline=1
            )
            ffmpeg.run(stream, overwrite_output=True)
            
            return {
                'status': 'success',
                'hls_playlist': hls_path,
                'dash_manifest': dash_path,
                'output_dir': output_dir
            }
            
        except ffmpeg.Error as e:
            return {
                'status': 'error',
                'error': str(e),
                'stderr': e.stderr.decode() if e.stderr else None
            }

    @staticmethod
    def validate_video(video_path: str) -> Dict[str, any]:
        """
        Validate video file and check for potential issues.
        
        Args:
            video_path: Path to video file
            
        Returns:
            Dictionary with validation results
        """
        try:
            probe = ffmpeg.probe(video_path)
            video_stream = next(s for s in probe['streams'] if s['codec_type'] == 'video')
            audio_stream = next((s for s in probe['streams'] if s['codec_type'] == 'audio'), None)
            
            # Basic validation
            validation = {
                'format': probe['format']['format_name'],
                'duration': float(probe['format']['duration']),
                'size': int(probe['format']['size']),
                'bitrate': int(probe['format']['bit_rate']),
                'has_video': True,
                'has_audio': audio_stream is not None,
                'video_codec': video_stream['codec_name'],
                'width': int(video_stream['width']),
                'height': int(video_stream['height']),
                'fps': eval(video_stream['r_frame_rate']),  # Convert fraction to float
                'issues': []
            }
            
            # Check for common issues
            if validation['duration'] > 600:  # > 10 minutes
                validation['issues'].append('Video too long')
                
            if validation['size'] > 500 * 1024 * 1024:  # > 500MB
                validation['issues'].append('File size too large')
                
            if validation['width'] < 480 or validation['height'] < 360:
                validation['issues'].append('Resolution too low')
                
            if validation['fps'] < 24:
                validation['issues'].append('Frame rate too low')
                
            if not validation['has_audio']:
                validation['issues'].append('No audio stream')
                
            validation['is_valid'] = len(validation['issues']) == 0
            
            return validation
            
        except ffmpeg.Error as e:
            return {
                'status': 'error',
                'error': str(e),
                'stderr': e.stderr.decode() if e.stderr else None
            }
