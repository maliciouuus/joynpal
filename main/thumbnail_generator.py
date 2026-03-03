import os
import tempfile
import logging
from PIL import Image
from django.core.files.base import ContentFile

logger = logging.getLogger(__name__)


class ThumbnailGenerator:
    """Service pour générer des thumbnails de vidéos"""

    def __init__(self):
        self.thumbnail_size = (320, 240)

    def generate_video_thumbnail(self, video_instance):
        """Génère une thumbnail pour une vidéo"""
        try:
            # Essayer d'abord avec opencv si disponible
            try:
                pass

                return self._generate_with_opencv(video_instance)
            except ImportError:
                logger.info(
                    "OpenCV non disponible, utilisation de la méthode alternative"
                )
                return self._generate_simple_thumbnail(video_instance)

        except Exception as e:
            logger.error(f"Erreur lors de la génération de thumbnail: {e}")
            return False

    def _generate_with_opencv(self, video_instance):
        """Génère une thumbnail avec OpenCV"""
        try:
            import cv2

            video_path = video_instance.video.path

            # Ouvrir la vidéo
            cap = cv2.VideoCapture(video_path)

            if not cap.isOpened():
                logger.error("Impossible d'ouvrir la vidéo")
                return False

            # Aller à 10% de la vidéo pour éviter les écrans noirs
            total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
            target_frame = max(1, total_frames // 10)
            cap.set(cv2.CAP_PROP_POS_FRAMES, target_frame)

            # Lire la frame
            ret, frame = cap.read()
            cap.release()

            if not ret:
                logger.error("Impossible de lire la frame")
                return False

            # Convertir BGR vers RGB
            frame_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)

            # Créer une image PIL
            img = Image.fromarray(frame_rgb)

            # Redimensionner en gardant les proportions
            img.thumbnail(self.thumbnail_size, Image.Resampling.LANCZOS)

            # Créer une image avec fond noir pour centrer
            thumbnail = Image.new("RGB", self.thumbnail_size, (0, 0, 0))

            # Centrer l'image
            x = (self.thumbnail_size[0] - img.width) // 2
            y = (self.thumbnail_size[1] - img.height) // 2
            thumbnail.paste(img, (x, y))

            # Sauvegarder
            temp_file = tempfile.NamedTemporaryFile(delete=False, suffix=".jpg")
            thumbnail.save(temp_file.name, "JPEG", quality=85)
            temp_file.close()

            # Sauvegarder comme thumbnail de la vidéo
            with open(temp_file.name, "rb") as f:
                video_instance.thumbnail.save(
                    f"thumb_{video_instance.id}_{video_instance.video.name.split('/')[-1]}.jpg",
                    ContentFile(f.read()),
                    save=True,
                )

            # Nettoyer
            os.unlink(temp_file.name)

            logger.info(
                f"Thumbnail générée avec OpenCV pour {video_instance.video.name}"
            )
            return True

        except Exception as e:
            logger.error(f"Erreur OpenCV: {e}")
            return False

    def _generate_simple_thumbnail(self, video_instance):
        """Génère une thumbnail simple avec le nom de l'escort"""
        try:
            from PIL import Image, ImageDraw, ImageFont

            # Créer une image de thumbnail
            width, height = self.thumbnail_size
            img = Image.new("RGB", (width, height), color=(26, 0, 54))
            draw = ImageDraw.Draw(img)

            # Gradient de fond
            for y in range(height):
                alpha = int(100 * (y / height))
                color = (26 + alpha // 4, 0, 54 + alpha // 2)
                draw.line([(0, y), (width, y)], fill=color)

            # Icône play au centre
            center_x, center_y = width // 2, height // 2
            play_size = 50

            # Cercle de fond pour le play
            circle_radius = play_size // 2 + 10
            draw.ellipse(
                [
                    center_x - circle_radius,
                    center_y - circle_radius,
                    center_x + circle_radius,
                    center_y + circle_radius,
                ],
                fill=(254, 148, 211, 180),
            )

            # Triangle de play
            points = [
                (center_x - play_size // 3, center_y - play_size // 2),
                (center_x - play_size // 3, center_y + play_size // 2),
                (center_x + play_size // 2, center_y),
            ]
            draw.polygon(points, fill=(255, 255, 255))

            # Nom de l'escort en bas
            try:
                font = ImageFont.truetype(
                    "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 14
                )
            except:
                try:
                    font = ImageFont.truetype("arial.ttf", 14)
                except:
                    font = ImageFont.load_default()

            escort_name = video_instance.escort.escort_name or "Video Preview"
            text_bbox = draw.textbbox((0, 0), escort_name, font=font)
            text_width = text_bbox[2] - text_bbox[0]
            text_x = (width - text_width) // 2
            text_y = height - 25

            # Ombre du texte
            draw.text((text_x + 1, text_y + 1), escort_name, font=font, fill=(0, 0, 0))
            # Texte principal
            draw.text((text_x, text_y), escort_name, font=font, fill=(255, 255, 255))

            # Watermark "fucknroses.com" en petit
            watermark_font_size = 10
            try:
                watermark_font = ImageFont.truetype(
                    "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
                    watermark_font_size,
                )
            except:
                watermark_font = ImageFont.load_default()

            watermark_text = "fucknroses.com"
            watermark_bbox = draw.textbbox((0, 0), watermark_text, font=watermark_font)
            watermark_width = watermark_bbox[2] - watermark_bbox[0]
            watermark_x = width - watermark_width - 5
            watermark_y = 5

            draw.text(
                (watermark_x, watermark_y),
                watermark_text,
                font=watermark_font,
                fill=(255, 255, 255, 150),
            )

            # Sauvegarder
            temp_file = tempfile.NamedTemporaryFile(delete=False, suffix=".jpg")
            img.save(temp_file.name, "JPEG", quality=85)
            temp_file.close()

            # Sauvegarder comme thumbnail de la vidéo
            with open(temp_file.name, "rb") as f:
                video_instance.thumbnail.save(
                    f"thumb_{video_instance.id}_{video_instance.video.name.split('/')[-1]}.jpg",
                    ContentFile(f.read()),
                    save=True,
                )

            # Nettoyer
            os.unlink(temp_file.name)

            logger.info(f"Thumbnail simple générée pour {video_instance.video.name}")
            return True

        except Exception as e:
            logger.error(f"Erreur génération thumbnail simple: {e}")
            return False
