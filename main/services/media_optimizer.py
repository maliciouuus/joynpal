from PIL import Image
import io
import os
from django.core.files.uploadedfile import InMemoryUploadedFile
from django.conf import settings
import ffmpeg

class MediaOptimizer:
    """Service pour l'optimisation des médias (images et vidéos)"""
    
    # Configurations pour les images
    IMAGE_SIZES = {
        'thumbnail': (300, 300),
        'medium': (800, 800),
        'large': (1200, 1200)
    }
    
    IMAGE_QUALITY = 85  # Qualité JPEG/WebP
    MAX_FILE_SIZE = 10 * 1024 * 1024  # 10MB
    
    # Configurations pour les vidéos
    VIDEO_MAX_DURATION = 300  # 5 minutes
    VIDEO_BITRATE = '2M'  # 2 Mbps
    VIDEO_CODEC = 'libx264'
    AUDIO_CODEC = 'aac'
    AUDIO_BITRATE = '128k'
    
    @classmethod
    def optimize_image(cls, image_file, size_name='medium'):
        """Optimise une image en la redimensionnant et la compressant"""
        try:
            # Ouvrir l'image avec PIL
            img = Image.open(image_file)
            
            # Convertir en RGB si nécessaire
            if img.mode in ('RGBA', 'P'):
                img = img.convert('RGB')
            
            # Redimensionner
            target_size = cls.IMAGE_SIZES.get(size_name, cls.IMAGE_SIZES['medium'])
            img.thumbnail(target_size, Image.Resampling.LANCZOS)
            
            # Sauvegarder en mémoire
            output = io.BytesIO()
            
            # Déterminer le format de sortie
            if img.format == 'PNG':
                img.save(output, format='PNG', optimize=True)
            else:
                img.save(output, format='JPEG', quality=cls.IMAGE_QUALITY, optimize=True)
            
            # Créer un nouveau fichier uploadé
            output.seek(0)
            return InMemoryUploadedFile(
                output,
                'ImageField',
                f"{os.path.splitext(image_file.name)[0]}_{size_name}.jpg",
                'image/jpeg',
                output.tell(),
                None
            )
            
        except Exception as e:
            print(f"Error optimizing image: {e}")
            return image_file
    
    @classmethod
    def create_thumbnail(cls, image_file):
        """Crée une miniature pour l'image"""
        return cls.optimize_image(image_file, 'thumbnail')
    
    @classmethod
    def optimize_video(cls, video_file):
        """Optimise une vidéo en la compressant et en ajoutant un filigrane"""
        try:
            # Créer un nom de fichier temporaire
            temp_output = os.path.join(settings.MEDIA_ROOT, 'temp', f"optimized_{video_file.name}")
            os.makedirs(os.path.dirname(temp_output), exist_ok=True)
            
            # Lire la vidéo avec ffmpeg
            stream = ffmpeg.input(video_file.temporary_file_path())
            
            # Ajouter le filigrane
            watermark = ffmpeg.input(settings.WATERMARK_PATH)
            stream = ffmpeg.overlay(stream, watermark, x='W-w-10', y='H-h-10')
            
            # Configurer la sortie
            stream = ffmpeg.output(
                stream,
                temp_output,
                vcodec=cls.VIDEO_CODEC,
                acodec=cls.AUDIO_CODEC,
                video_bitrate=cls.VIDEO_BITRATE,
                audio_bitrate=cls.AUDIO_BITRATE,
                t=cls.VIDEO_MAX_DURATION,
                f='mp4'
            )
            
            # Exécuter ffmpeg
            ffmpeg.run(stream, overwrite_output=True)
            
            # Retourner le fichier optimisé
            with open(temp_output, 'rb') as f:
                optimized = InMemoryUploadedFile(
                    f,
                    'FileField',
                    f"optimized_{video_file.name}",
                    'video/mp4',
                    os.path.getsize(temp_output),
                    None
                )
            
            # Nettoyer
            os.remove(temp_output)
            
            return optimized
            
        except Exception as e:
            print(f"Error optimizing video: {e}")
            return video_file
    
    @classmethod
    def generate_video_thumbnail(cls, video_file):
        """Génère une miniature à partir d'une vidéo"""
        try:
            # Créer un nom de fichier temporaire
            temp_output = os.path.join(settings.MEDIA_ROOT, 'temp', f"thumb_{video_file.name}.jpg")
            os.makedirs(os.path.dirname(temp_output), exist_ok=True)
            
            # Extraire une frame à 1 seconde
            stream = ffmpeg.input(video_file.temporary_file_path(), ss=1)
            stream = ffmpeg.output(stream, temp_output, vframes=1)
            ffmpeg.run(stream, overwrite_output=True)
            
            # Optimiser la miniature
            with open(temp_output, 'rb') as f:
                thumbnail = cls.create_thumbnail(f)
            
            # Nettoyer
            os.remove(temp_output)
            
            return thumbnail
            
        except Exception as e:
            print(f"Error generating video thumbnail: {e}")
            return None 