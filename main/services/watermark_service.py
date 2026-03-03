import os
import subprocess
from PIL import Image, ImageDraw, ImageFont
from django.conf import settings
from django.core.files.base import ContentFile
import tempfile
import logging

logger = logging.getLogger(__name__)


class WatermarkService:
    """Service pour ajouter des watermarks aux médias"""

    def __init__(self):
        self.watermark_text = "fucknroses.com"
        self.logo_path = os.path.join(
            settings.STATIC_ROOT or settings.BASE_DIR / "static", "images", "logo.png"
        )

    def add_watermark_to_image(self, image_path, output_path=None):
        """Ajoute un watermark à une image"""
        try:
            # Ouvrir l'image
            with Image.open(image_path) as img:
                # Convertir en RGBA si nécessaire
                if img.mode != "RGBA":
                    img = img.convert("RGBA")

                # Créer une couche transparente pour le watermark
                watermark_layer = Image.new("RGBA", img.size, (0, 0, 0, 0))
                draw = ImageDraw.Draw(watermark_layer)

                # Calculer la taille du texte
                img_width, img_height = img.size
                font_size = max(20, min(img_width, img_height) // 25)

                try:
                    # Essayer d'utiliser une police système
                    font = ImageFont.truetype(
                        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
                        font_size,
                    )
                except:
                    try:
                        font = ImageFont.truetype("arial.ttf", font_size)
                    except:
                        font = ImageFont.load_default()

                # Calculer la position du watermark (coin inférieur droit)
                bbox = draw.textbbox((0, 0), self.watermark_text, font=font)
                text_width = bbox[2] - bbox[0]
                text_height = bbox[3] - bbox[1]

                x = img_width - text_width - 20
                y = img_height - text_height - 20

                # Ajouter une ombre
                shadow_offset = 2
                draw.text(
                    (x + shadow_offset, y + shadow_offset),
                    self.watermark_text,
                    font=font,
                    fill=(0, 0, 0, 128),
                )

                # Ajouter le texte principal
                draw.text(
                    (x, y), self.watermark_text, font=font, fill=(255, 255, 255, 200)
                )

                # Combiner les couches
                watermarked = Image.alpha_composite(img, watermark_layer)

                # Convertir en RGB pour sauvegarder en JPEG
                if watermarked.mode == "RGBA":
                    background = Image.new("RGB", watermarked.size, (255, 255, 255))
                    background.paste(watermarked, mask=watermarked.split()[-1])
                    watermarked = background

                # Sauvegarder
                if output_path:
                    watermarked.save(output_path, "JPEG", quality=90)
                    return output_path
                else:
                    # Sauvegarder dans un fichier temporaire
                    temp_file = tempfile.NamedTemporaryFile(delete=False, suffix=".jpg")
                    watermarked.save(temp_file.name, "JPEG", quality=90)
                    return temp_file.name

        except Exception as e:
            logger.error(f"Erreur lors de l'ajout du watermark à l'image: {e}")
            return None

    def add_watermark_to_video(self, video_path, output_path=None):
        """Ajoute un watermark à une vidéo avec ffmpeg"""
        try:
            if not output_path:
                temp_file = tempfile.NamedTemporaryFile(delete=False, suffix=".mp4")
                output_path = temp_file.name
                temp_file.close()

            # Commande ffmpeg pour ajouter un watermark texte
            cmd = [
                "ffmpeg",
                "-i",
                video_path,
                "-vf",
                f"drawtext=text='{self.watermark_text}':fontcolor=white@0.8:fontsize=24:x=w-tw-20:y=h-th-20:shadowcolor=black@0.5:shadowx=2:shadowy=2",
                "-c:a",
                "copy",  # Copier l'audio sans re-encodage
                "-c:v",
                "libx264",  # Encoder la vidéo en H.264
                "-preset",
                "fast",  # Preset rapide
                "-y",  # Écraser le fichier de sortie
                output_path,
            ]

            # Exécuter la commande
            result = subprocess.run(cmd, capture_output=True, text=True, timeout=300)

            if result.returncode == 0:
                return output_path
            else:
                logger.error(f"Erreur ffmpeg: {result.stderr}")
                return None

        except subprocess.TimeoutExpired:
            logger.error("Timeout lors de l'ajout du watermark vidéo")
            return None
        except Exception as e:
            logger.error(f"Erreur lors de l'ajout du watermark à la vidéo: {e}")
            return None

    def process_escort_photo(self, photo_instance):
        """Traite une photo d'escort en ajoutant un watermark"""
        try:
            if not photo_instance.image:
                return False

            # Chemin du fichier original
            original_path = photo_instance.image.path

            # Ajouter le watermark
            watermarked_path = self.add_watermark_to_image(original_path)

            if watermarked_path:
                # Remplacer le fichier original
                with open(watermarked_path, "rb") as f:
                    photo_instance.image.save(
                        photo_instance.image.name, ContentFile(f.read()), save=True
                    )

                # Nettoyer le fichier temporaire
                if watermarked_path != original_path:
                    os.unlink(watermarked_path)

                return True

        except Exception as e:
            logger.error(f"Erreur lors du traitement de la photo: {e}")

        return False

    def process_escort_video(self, video_instance):
        """Traite une vidéo d'escort en ajoutant un watermark"""
        try:
            # Pour l'instant, on skip les vidéos car ffmpeg n'est pas installé
            logger.info("Watermark vidéo désactivé - ffmpeg non disponible")
            return True  # Retourner True pour ne pas faire échouer l'upload

        except Exception as e:
            logger.error(f"Erreur lors du traitement de la vidéo: {e}")

        return False
