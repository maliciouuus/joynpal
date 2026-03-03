"""
Media utilities for handling images and videos with Supabase.
Includes smart transformations, optimization, and security features.
"""

import os
import mimetypes
from typing import Dict, Optional, Tuple, List
from urllib.parse import urlencode
from django.conf import settings
from PIL import Image
from io import BytesIO

class MediaTransformer:
    """
    Handles media transformations and optimizations.
    """
    
    # Preset image sizes for different contexts
    IMAGE_PRESETS = {
        'thumbnail': {'width': 150, 'height': 150, 'quality': 80},
        'grid': {'width': 300, 'height': 300, 'quality': 85},
        'preview': {'width': 600, 'height': 600, 'quality': 90},
        'gallery': {'width': 1200, 'height': 1200, 'quality': 95},
        'full': {'width': None, 'height': None, 'quality': 100},
    }
    
    # Video presets for different contexts
    VIDEO_PRESETS = {
        'preview': {
            'max_duration': 30,  # seconds
            'resolution': '480p',
            'bitrate': '800k',
        },
        'standard': {
            'max_duration': 300,  # 5 minutes
            'resolution': '720p',
            'bitrate': '2000k',
        },
        'premium': {
            'max_duration': 600,  # 10 minutes
            'resolution': '1080p',
            'bitrate': '4000k',
        }
    }

    @staticmethod
    def get_image_url(bucket: str, path: str, preset: str = 'full', **kwargs) -> str:
        """
        Generate a Supabase URL with transformation parameters.
        
        Args:
            bucket: Supabase storage bucket name
            path: File path within the bucket
            preset: Predefined image size preset
            **kwargs: Additional transformation parameters
        
        Returns:
            Transformed image URL
        """
        base_url = f"{settings.SUPABASE_URL}/storage/v1/object/public/{bucket}/{path}"
        
        # Get preset parameters
        params = MediaTransformer.IMAGE_PRESETS.get(preset, {}).copy()
        
        # Override with custom parameters
        params.update(kwargs)
        
        # Remove None values
        params = {k: v for k, v in params.items() if v is not None}
        
        if params:
            return f"{base_url}?{urlencode(params)}"
        return base_url

    @staticmethod
    def get_video_url(bucket: str, path: str, preset: str = 'standard', **kwargs) -> Dict[str, str]:
        """
        Generate video URLs for different qualities and formats.
        
        Args:
            bucket: Supabase storage bucket name
            path: File path within the bucket
            preset: Video quality preset
            **kwargs: Additional video parameters
        
        Returns:
            Dictionary with different video URLs
        """
        base_url = f"{settings.SUPABASE_URL}/storage/v1/object/public/{bucket}/{path}"
        preset_config = MediaTransformer.VIDEO_PRESETS.get(preset, {}).copy()
        preset_config.update(kwargs)
        
        return {
            'url': base_url,
            'preview': f"{base_url}?preview=true",
            'thumbnail': f"{base_url}?thumb=true",
            'hls': f"{base_url}?format=hls",  # HLS streaming
            'dash': f"{base_url}?format=dash",  # DASH streaming
            'config': preset_config
        }

    @staticmethod
    def optimize_image(image_file, quality: int = 85, format: str = 'JPEG') -> BytesIO:
        """
        Optimize image for web delivery.
        
        Args:
            image_file: PIL Image or file-like object
            quality: JPEG quality (1-100)
            format: Output format (JPEG, PNG, WEBP)
        
        Returns:
            Optimized image as BytesIO
        """
        if isinstance(image_file, (str, bytes)):
            image = Image.open(BytesIO(image_file))
        else:
            image = Image.open(image_file)
            
        # Convert RGBA to RGB if needed
        if image.mode == 'RGBA':
            background = Image.new('RGB', image.size, (255, 255, 255))
            background.paste(image, mask=image.split()[3])
            image = background
            
        # Optimize
        output = BytesIO()
        image.save(output, format=format, quality=quality, optimize=True)
        output.seek(0)
        
        return output

class MediaSecurity:
    """
    Handles media security and access control.
    """
    
    @staticmethod
    def generate_signed_url(bucket: str, path: str, expires_in: int = 3600) -> str:
        """
        Generate a signed URL for private media access.
        
        Args:
            bucket: Storage bucket name
            path: File path
            expires_in: URL expiration time in seconds
        
        Returns:
            Signed URL with expiration
        """
        from supabase import create_client
        
        supabase = create_client(
            settings.SUPABASE_URL,
            settings.SUPABASE_ANON_KEY
        )
        
        return supabase.storage.from_(bucket).create_signed_url(
            path,
            expires_in=expires_in
        )

    @staticmethod
    def validate_media_access(user, media_type: str, media_id: str) -> bool:
        """
        Validate user's access to media.
        
        Args:
            user: Django User object
            media_type: Type of media (photo, video, verification)
            media_id: Media identifier
            
        Returns:
            Boolean indicating access permission
        """
        # Implement access validation logic here
        # For example, check if user owns the media or has necessary permissions
        return True  # Placeholder

class MediaMetadata:
    """
    Handles media metadata extraction and management.
    """
    
    @staticmethod
    def extract_image_metadata(image_file) -> Dict[str, any]:
        """
        Extract metadata from image file.
        
        Args:
            image_file: Image file object
            
        Returns:
            Dictionary of metadata
        """
        image = Image.open(image_file)
        
        metadata = {
            'format': image.format,
            'mode': image.mode,
            'size': image.size,
            'width': image.width,
            'height': image.height,
        }
        
        # Extract EXIF if available
        if hasattr(image, '_getexif') and image._getexif():
            metadata['exif'] = image._getexif()
            
        return metadata

    @staticmethod
    def extract_video_metadata(video_file) -> Dict[str, any]:
        """
        Extract metadata from video file.
        
        Args:
            video_file: Video file object
            
        Returns:
            Dictionary of metadata (empty for now)
            
        Note: Video metadata extraction pas implémentée pour l'instant.
        
        FUTUR: Pour implémenter extraction complète:
        1. Utiliser ffmpeg-python ou moviepy
        2. Extraire: durée, résolution, codec, bitrate, fps
        3. Détecter format (MP4, WebM, etc.)
        4. Valider qualité vidéo
        
        Pour l'instant, la validation basique suffit (taille, extension).
        """
        # ⏸️ FUTURE FEATURE: Video metadata extraction not critical
        # Basic validation (size, extension) is handled elsewhere
        # Advanced metadata would require ffmpeg-python (heavy dependency)
        return {}
