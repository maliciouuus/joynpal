"""
🚀 SERVICES MÉDIAS PROFESSIONNELS
Services avancés pour la gestion des médias (photos et vidéos)
"""

import os
import json
import logging
from PIL import Image, ImageDraw, ImageFont
from PIL.ExifTags import TAGS
import cv2
from django.core.files.base import ContentFile
from django.utils import timezone
import subprocess
import tempfile
from io import BytesIO
# Removed: import requests  # Moved to lazy import inside functions
from typing import Dict, List, Tuple, Optional

logger = logging.getLogger(__name__)


class MediaProcessor:
    """Processeur principal pour les médias"""

    def __init__(self):
        self.supported_image_formats = ["JPEG", "PNG", "WebP", "TIFF"]
        self.supported_video_formats = ["mp4", "mov", "avi", "mkv", "webm"]
        self.thumbnail_sizes = {
            "small": (150, 150),
            "medium": (300, 300),
            "large": (600, 600),
        }

    def process_image(self, image_file, escort_profile) -> Dict:
        """Traitement complet d'une image"""
        try:
            # Ouvrir l'image
            image = Image.open(image_file)

            # Extraire les métadonnées
            metadata = self.extract_image_metadata(image)

            # Optimiser l'image
            optimized_image = self.optimize_image(image)

            # Générer les thumbnails
            thumbnails = self.generate_thumbnails(optimized_image)

            # Créer version WebP
            webp_version = self.create_webp_version(optimized_image)

            # Ajouter watermark si nécessaire
            if escort_profile.plan_type in ["premium", "vip"]:
                watermarked_image = self.add_watermark(optimized_image, escort_profile)
            else:
                watermarked_image = optimized_image

            # Calculer le hash pour détecter les doublons
            image_hash = self.calculate_image_hash(optimized_image)

            return {
                "processed_image": watermarked_image,
                "metadata": metadata,
                "thumbnails": thumbnails,
                "webp_version": webp_version,
                "hash": image_hash,
                "file_size": len(image_file.read()),
            }

        except Exception as e:
            logger.error(f"Erreur lors du traitement de l'image: {e}")
            raise

    def process_video(self, video_file, escort_profile) -> Dict:
        """Traitement complet d'une vidéo"""
        try:
            # Sauvegarder temporairement le fichier
            with tempfile.NamedTemporaryFile(delete=False, suffix=".mp4") as temp_file:
                for chunk in video_file.chunks():
                    temp_file.write(chunk)
                temp_path = temp_file.name

            # Extraire les métadonnées
            metadata = self.extract_video_metadata(temp_path)

            # Générer le thumbnail
            thumbnail = self.generate_video_thumbnail(temp_path)

            # Générer le sprite (preview)
            sprite = self.generate_video_sprite(temp_path)

            # Créer versions optimisées
            versions = self.create_video_versions(temp_path)

            # Générer GIF preview
            preview_gif = self.create_video_preview_gif(temp_path)

            # Extraire les chapitres automatiquement
            chapters = self.extract_video_chapters(temp_path)

            # Nettoyer le fichier temporaire
            os.unlink(temp_path)

            return {
                "metadata": metadata,
                "thumbnail": thumbnail,
                "sprite": sprite,
                "versions": versions,
                "preview_gif": preview_gif,
                "chapters": chapters,
                "file_size": video_file.size,
            }

        except Exception as e:
            logger.error(f"Erreur lors du traitement de la vidéo: {e}")
            raise

    def extract_image_metadata(self, image: Image.Image) -> Dict:
        """Extraction des métadonnées EXIF"""
        metadata = {
            "width": image.width,
            "height": image.height,
            "format": image.format,
            "mode": image.mode,
        }

        # Extraire les données EXIF
        if hasattr(image, "_getexif"):
            exif_data = image._getexif()
            if exif_data:
                for tag_id, value in exif_data.items():
                    tag = TAGS.get(tag_id, tag_id)

                    if tag == "Make":
                        metadata["camera_make"] = str(value)
                    elif tag == "Model":
                        metadata["camera_model"] = str(value)
                    elif tag == "ISOSpeedRatings":
                        metadata["iso"] = value
                    elif tag == "FNumber":
                        metadata["aperture"] = f"f/{value}"
                    elif tag == "ExposureTime":
                        metadata["shutter_speed"] = f"1/{int(1/value)}"
                    elif tag == "FocalLength":
                        metadata["focal_length"] = f"{value}mm"
                    elif tag == "GPSInfo":
                        gps_data = self.extract_gps_data(value)
                        metadata.update(gps_data)

        return metadata

    def extract_video_metadata(self, video_path: str) -> Dict:
        """Extraction des métadonnées vidéo avec FFprobe"""
        try:
            cmd = [
                "ffprobe",
                "-v",
                "quiet",
                "-print_format",
                "json",
                "-show_format",
                "-show_streams",
                video_path,
            ]

            result = subprocess.run(cmd, capture_output=True, text=True)
            if result.returncode != 0:
                raise Exception(f"FFprobe error: {result.stderr}")

            data = json.loads(result.stdout)

            # Extraire les informations vidéo
            video_stream = next(
                (s for s in data["streams"] if s["codec_type"] == "video"), None
            )
            audio_stream = next(
                (s for s in data["streams"] if s["codec_type"] == "audio"), None
            )

            metadata = {
                "duration": float(data["format"].get("duration", 0)),
                "file_size": int(data["format"].get("size", 0)),
                "format": data["format"].get("format_name", ""),
            }

            if video_stream:
                metadata.update(
                    {
                        "width": int(video_stream.get("width", 0)),
                        "height": int(video_stream.get("height", 0)),
                        "fps": eval(video_stream.get("r_frame_rate", "0/1")),
                        "codec": video_stream.get("codec_name", ""),
                        "bitrate": int(video_stream.get("bit_rate", 0))
                        // 1000,  # Convert to kbps
                    }
                )

            if audio_stream:
                metadata.update(
                    {
                        "has_audio": True,
                        "audio_codec": audio_stream.get("codec_name", ""),
                        "audio_bitrate": int(audio_stream.get("bit_rate", 0)) // 1000,
                    }
                )
            else:
                metadata["has_audio"] = False

            return metadata

        except Exception as e:
            logger.error(f"Erreur extraction métadonnées vidéo: {e}")
            return {}

    def optimize_image(self, image: Image.Image) -> Image.Image:
        """Optimisation de l'image"""
        # Convertir en RGB si nécessaire
        if image.mode in ("RGBA", "LA", "P"):
            background = Image.new("RGB", image.size, (255, 255, 255))
            if image.mode == "P":
                image = image.convert("RGBA")
            background.paste(
                image, mask=image.split()[-1] if image.mode == "RGBA" else None
            )
            image = background

        # Redimensionner si trop grande
        max_size = (2048, 2048)
        if image.size[0] > max_size[0] or image.size[1] > max_size[1]:
            image.thumbnail(max_size, Image.Resampling.LANCZOS)

        return image

    def generate_thumbnails(self, image: Image.Image) -> Dict:
        """Génération des thumbnails"""
        thumbnails = {}

        for size_name, size in self.thumbnail_sizes.items():
            # Créer une copie de l'image
            thumb = image.copy()

            # Redimensionner en gardant les proportions
            thumb.thumbnail(size, Image.Resampling.LANCZOS)

            # Créer un carré avec padding si nécessaire
            square_thumb = Image.new("RGB", size, (255, 255, 255))
            offset = ((size[0] - thumb.width) // 2, (size[1] - thumb.height) // 2)
            square_thumb.paste(thumb, offset)

            # Sauvegarder en mémoire
            buffer = BytesIO()
            square_thumb.save(buffer, format="JPEG", quality=85, optimize=True)
            thumbnails[size_name] = ContentFile(buffer.getvalue())

        return thumbnails

    def create_webp_version(self, image: Image.Image) -> ContentFile:
        """Création d'une version WebP"""
        buffer = BytesIO()
        image.save(buffer, format="WebP", quality=85, optimize=True)
        return ContentFile(buffer.getvalue())

    def add_watermark(self, image: Image.Image, escort_profile) -> Image.Image:
        """Ajout d'un watermark"""
        watermarked = image.copy()

        # Créer un overlay transparent
        overlay = Image.new("RGBA", watermarked.size, (0, 0, 0, 0))
        draw = ImageDraw.Draw(overlay)

        # Texte du watermark
        watermark_text = f"© {escort_profile.escort_name or escort_profile.user_profile.user.username}"

        # Calculer la taille de police
        font_size = max(20, min(watermarked.width, watermarked.height) // 30)
        try:
            font = ImageFont.truetype("arial.ttf", font_size)
        except:
            font = ImageFont.load_default()

        # Position du watermark (coin inférieur droit)
        text_bbox = draw.textbbox((0, 0), watermark_text, font=font)
        text_width = text_bbox[2] - text_bbox[0]
        text_height = text_bbox[3] - text_bbox[1]

        x = watermarked.width - text_width - 20
        y = watermarked.height - text_height - 20

        # Dessiner le watermark avec ombre
        shadow_offset = 2
        draw.text(
            (x + shadow_offset, y + shadow_offset),
            watermark_text,
            font=font,
            fill=(0, 0, 0, 128),
        )  # Ombre
        draw.text(
            (x, y), watermark_text, font=font, fill=(255, 255, 255, 180)
        )  # Texte principal

        # Appliquer l'overlay
        watermarked = Image.alpha_composite(watermarked.convert("RGBA"), overlay)
        return watermarked.convert("RGB")

    def generate_video_thumbnail(self, video_path: str) -> ContentFile:
        """Génération du thumbnail vidéo"""
        try:
            # Capturer une frame au milieu de la vidéo
            cap = cv2.VideoCapture(video_path)
            frame_count = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
            middle_frame = frame_count // 2

            cap.set(cv2.CAP_PROP_POS_FRAMES, middle_frame)
            ret, frame = cap.read()
            cap.release()

            if ret:
                # Convertir BGR vers RGB
                frame_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
                image = Image.fromarray(frame_rgb)

                # Redimensionner
                image.thumbnail((600, 400), Image.Resampling.LANCZOS)

                # Sauvegarder
                buffer = BytesIO()
                image.save(buffer, format="JPEG", quality=85)
                return ContentFile(buffer.getvalue())

        except Exception as e:
            logger.error(f"Erreur génération thumbnail vidéo: {e}")

        return None

    def generate_video_sprite(
        self, video_path: str, sprite_count: int = 20
    ) -> Tuple[ContentFile, int]:
        """Génération d'un sprite de preview vidéo"""
        try:
            cap = cv2.VideoCapture(video_path)
            frame_count = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))

            # Calculer les frames à capturer
            frames_to_capture = min(sprite_count, frame_count)
            frame_interval = frame_count // frames_to_capture

            frames = []
            for i in range(frames_to_capture):
                frame_pos = i * frame_interval
                cap.set(cv2.CAP_PROP_POS_FRAMES, frame_pos)
                ret, frame = cap.read()

                if ret:
                    # Redimensionner la frame
                    frame_resized = cv2.resize(frame, (160, 90))
                    frame_rgb = cv2.cvtColor(frame_resized, cv2.COLOR_BGR2RGB)
                    frames.append(Image.fromarray(frame_rgb))

            cap.release()

            if frames:
                # Créer le sprite (grille de thumbnails)
                cols = 5
                rows = (len(frames) + cols - 1) // cols

                sprite_width = 160 * cols
                sprite_height = 90 * rows

                sprite = Image.new("RGB", (sprite_width, sprite_height), (0, 0, 0))

                for i, frame in enumerate(frames):
                    x = (i % cols) * 160
                    y = (i // cols) * 90
                    sprite.paste(frame, (x, y))

                # Sauvegarder le sprite
                buffer = BytesIO()
                sprite.save(buffer, format="JPEG", quality=80)
                return ContentFile(buffer.getvalue()), len(frames)

        except Exception as e:
            logger.error(f"Erreur génération sprite vidéo: {e}")

        return None, 0

    def create_video_preview_gif(
        self, video_path: str, duration: int = 3
    ) -> ContentFile:
        """Création d'un GIF de preview"""
        try:
            # Extraire les frames pour le GIF
            cap = cv2.VideoCapture(video_path)
            fps = cap.get(cv2.CAP_PROP_FPS)
            frame_count = int(fps * duration)

            frames = []
            for i in range(frame_count):
                ret, frame = cap.read()
                if not ret:
                    break

                # Redimensionner et convertir
                frame_resized = cv2.resize(frame, (320, 240))
                frame_rgb = cv2.cvtColor(frame_resized, cv2.COLOR_BGR2RGB)
                frames.append(Image.fromarray(frame_rgb))

            cap.release()

            if frames:
                # Créer le GIF
                buffer = BytesIO()
                frames[0].save(
                    buffer,
                    format="GIF",
                    save_all=True,
                    append_images=frames[1:],
                    duration=100,  # 100ms par frame
                    loop=0,
                    optimize=True,
                )
                return ContentFile(buffer.getvalue())

        except Exception as e:
            logger.error(f"Erreur création GIF preview: {e}")

        return None

    def extract_video_chapters(self, video_path: str) -> List[Dict]:
        """Extraction automatique des chapitres vidéo"""
        # Pour l'instant, retourne des chapitres basiques
        # Peut être étendu avec de l'IA pour détecter les changements de scène
        try:
            metadata = self.extract_video_metadata(video_path)
            duration = metadata.get("duration", 0)

            if duration > 60:  # Plus d'une minute
                chapters = []
                chapter_duration = duration / 4  # 4 chapitres

                for i in range(4):
                    start_time = i * chapter_duration
                    chapters.append(
                        {
                            "title": f"Chapter {i + 1}",
                            "start_time": start_time,
                            "thumbnail_time": start_time + (chapter_duration / 2),
                        }
                    )

                return chapters

        except Exception as e:
            logger.error(f"Erreur extraction chapitres: {e}")

        return []

    def calculate_image_hash(self, image: Image.Image) -> str:
        """Calcul du hash perceptuel pour détecter les doublons"""
        # Redimensionner à 8x8 pour le hash
        small_image = image.resize((8, 8), Image.Resampling.LANCZOS).convert("L")

        # Calculer la moyenne des pixels
        pixels = list(small_image.getdata())
        avg = sum(pixels) / len(pixels)

        # Créer le hash binaire
        hash_bits = []
        for pixel in pixels:
            hash_bits.append("1" if pixel > avg else "0")

        # Convertir en hexadécimal
        hash_string = "".join(hash_bits)
        hash_int = int(hash_string, 2)
        return format(hash_int, "016x")

    def extract_gps_data(self, gps_info: Dict) -> Dict:
        """Extraction des données GPS"""
        gps_data = {}

        try:
            if "GPSLatitude" in gps_info and "GPSLongitude" in gps_info:
                # Convertir les coordonnées DMS en décimal
                lat = self.dms_to_decimal(gps_info["GPSLatitude"])
                lon = self.dms_to_decimal(gps_info["GPSLongitude"])

                # Appliquer les références (N/S, E/W)
                if gps_info.get("GPSLatitudeRef") == "S":
                    lat = -lat
                if gps_info.get("GPSLongitudeRef") == "W":
                    lon = -lon

                gps_data["latitude"] = lat
                gps_data["longitude"] = lon

                # Obtenir le nom du lieu via reverse geocoding
                location_name = self.reverse_geocode(lat, lon)
                if location_name:
                    gps_data["location_name"] = location_name

        except Exception as e:
            logger.error(f"Erreur extraction GPS: {e}")

        return gps_data

    def dms_to_decimal(self, dms_coords) -> float:
        """Conversion DMS vers décimal"""
        degrees, minutes, seconds = dms_coords
        return float(degrees) + float(minutes) / 60 + float(seconds) / 3600

    def reverse_geocode(self, lat: float, lon: float) -> Optional[str]:
        """Reverse geocoding pour obtenir le nom du lieu"""
        try:
            import requests  # Lazy import
            
            # Utiliser un service de géocodage (exemple avec OpenStreetMap)
            url = f"https://nominatim.openstreetmap.org/reverse"
            params = {"lat": lat, "lon": lon, "format": "json", "addressdetails": 1}

            response = requests.get(url, params=params, timeout=5)
            if response.status_code == 200:
                data = response.json()
                address = data.get("address", {})

                # Construire le nom du lieu
                parts = []
                if "city" in address:
                    parts.append(address["city"])
                elif "town" in address:
                    parts.append(address["town"])
                elif "village" in address:
                    parts.append(address["village"])

                if "country" in address:
                    parts.append(address["country"])

                return ", ".join(parts) if parts else None

        except Exception as e:
            logger.error(f"Erreur reverse geocoding: {e}")

        return None


class MediaAnalyticsService:
    """Service pour les analytics des médias"""

    @staticmethod
    def track_view(media_object, user=None, request=None):
        """Enregistrer une vue"""
        from .models import MediaAnalytics
        from django.contrib.contenttypes.models import ContentType

        try:
            content_type = ContentType.objects.get_for_model(media_object)

            analytics, created = MediaAnalytics.objects.get_or_create(
                content_type=content_type,
                object_id=media_object.id,
                date=timezone.now().date(),
                defaults={"views": 0, "unique_views": 0},
            )

            analytics.views += 1

            # Tracker les vues uniques (basé sur session ou user)
            if request:
                session_key = f"viewed_{content_type.id}_{media_object.id}"
                if not request.session.get(session_key):
                    analytics.unique_views += 1
                    request.session[session_key] = True

            analytics.save()

            # Mettre à jour le compteur sur l'objet média
            media_object.views += 1
            media_object.save(update_fields=["views"])

        except Exception as e:
            logger.error(f"Erreur tracking vue: {e}")

    @staticmethod
    def get_media_stats(media_object, days=30):
        """Obtenir les statistiques d'un média"""
        from .models import MediaAnalytics
        from django.contrib.contenttypes.models import ContentType
        from django.utils import timezone
        from datetime import timedelta

        content_type = ContentType.objects.get_for_model(media_object)
        start_date = timezone.now().date() - timedelta(days=days)

        analytics = MediaAnalytics.objects.filter(
            content_type=content_type, object_id=media_object.id, date__gte=start_date
        ).order_by("date")

        return {
            "total_views": sum(a.views for a in analytics),
            "total_unique_views": sum(a.unique_views for a in analytics),
            "daily_stats": [
                {"date": a.date, "views": a.views, "unique_views": a.unique_views}
                for a in analytics
            ],
        }


# Instance globale du processeur
media_processor = MediaProcessor()
