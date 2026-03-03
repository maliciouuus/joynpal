"""
🚀 SUPABASE S3 SERVICE SIMPLIFIÉ
Service optimisé utilisant l'API S3 de Supabase avec boto3
"""

import os
import uuid
import mimetypes
from io import BytesIO
from typing import Dict, Any
from django.conf import settings
from PIL import Image, ImageDraw, ImageFont
import logging

logger = logging.getLogger(__name__)


def upload_photo_to_supabase_s3(
    photo_file, escort_profile, add_watermark: bool = True
) -> Dict[str, Any]:
    """
    📸 Upload d'une photo vers Supabase Storage via S3 API
    """
    try:
        import boto3

        # Configuration Supabase
        supabase_url = getattr(settings, "SUPABASE_URL", "")
        supabase_key = getattr(settings, "SUPABASE_ANON_KEY", "")

        if not supabase_url or not supabase_key:
            return {
                "success": False,
                "error": "Configuration Supabase manquante",
                "message": "SUPABASE_URL et SUPABASE_ANON_KEY doivent être configurés",
            }

        # Extraire le project_ref depuis l'URL
        project_ref = supabase_url.replace("https://", "").replace(".supabase.co", "")

        # Configuration S3 pour Supabase
        s3_endpoint = f"https://{project_ref}.storage.supabase.co/storage/v1/s3"

        # Utiliser les vraies clés S3 générées dans Supabase
        s3_access_key = getattr(settings, "SUPABASE_S3_ACCESS_KEY", "")
        s3_secret_key = getattr(settings, "SUPABASE_S3_SECRET_KEY", "")

        if not s3_access_key or not s3_secret_key:
            # Fallback vers la méthode session token si pas de clés S3
            s3_access_key = project_ref
            s3_secret_key = supabase_key

        # Initialiser le client S3 avec les credentials Supabase
        # Utiliser eu-west-3 car le projet est hébergé à Paris
        s3_client = boto3.client(
            "s3",
            endpoint_url=s3_endpoint,
            aws_access_key_id=s3_access_key,
            aws_secret_access_key=s3_secret_key,
            region_name="eu-west-3",  # Région Paris pour ce projet
            config=boto3.session.Config(s3={"addressing_style": "path"}),
        )

        # Traitement de l'image avec watermark si demandé
        if add_watermark:
            processed_image_data = add_watermark_to_image_s3(photo_file)
        else:
            # Lire le fichier original
            if hasattr(photo_file, "read"):
                photo_file.seek(0)
                processed_image_data = photo_file.read()
            else:
                processed_image_data = photo_file

        # Générer un nom de fichier unique
        file_extension = os.path.splitext(photo_file.name)[1].lower()
        if not file_extension:
            file_extension = ".jpg"

        unique_filename = (
            f"escorts/{escort_profile.id}/photos/{uuid.uuid4().hex}{file_extension}"
        )

        # Déterminer le content-type
        content_type = mimetypes.guess_type(photo_file.name)[0] or "image/jpeg"

        # Upload vers Supabase via S3
        bucket_name = "escort-photos"
        s3_client.put_object(
            Bucket=bucket_name,
            Key=unique_filename,
            Body=processed_image_data,
            ContentType=content_type,
            CacheControl="max-age=3600",
        )

        # Construire l'URL publique
        public_url = f"https://{project_ref}.storage.supabase.co/storage/v1/object/public/{bucket_name}/{unique_filename}"

        logger.info(f"✅ Photo uploadée vers Supabase S3: {unique_filename}")

        return {
            "success": True,
            "file_path": unique_filename,
            "file_url": public_url,
            "bucket": bucket_name,
            "message": "Photo uploadée avec succès vers Supabase Storage (S3 API)",
        }

    except Exception as e:
        logger.error(f"❌ Erreur upload photo Supabase S3: {str(e)}")
        return {
            "success": False,
            "error": str(e),
            "message": f"Erreur upload photo S3: {str(e)}",
        }


def upload_video_to_supabase_s3(video_file, escort_profile) -> Dict[str, Any]:
    """
    🎬 Upload d'une vidéo vers Supabase Storage via S3 API
    """
    try:
        import boto3

        # Configuration Supabase
        supabase_url = getattr(settings, "SUPABASE_URL", "")
        supabase_key = getattr(settings, "SUPABASE_ANON_KEY", "")

        if not supabase_url or not supabase_key:
            return {
                "success": False,
                "error": "Configuration Supabase manquante",
                "message": "SUPABASE_URL et SUPABASE_ANON_KEY doivent être configurés",
            }

        # Extraire le project_ref depuis l'URL
        project_ref = supabase_url.replace("https://", "").replace(".supabase.co", "")

        # Configuration S3 pour Supabase
        s3_endpoint = f"https://{project_ref}.storage.supabase.co/storage/v1/s3"

        # Initialiser le client S3 avec les credentials Supabase
        s3_client = boto3.client(
            "s3",
            endpoint_url=s3_endpoint,
            aws_access_key_id=project_ref,
            aws_secret_access_key=supabase_key,
            region_name="eu-west-3",
            config=boto3.session.Config(s3={"addressing_style": "path"}),
        )

        # Lire le fichier vidéo
        if hasattr(video_file, "read"):
            video_file.seek(0)
            video_data = video_file.read()
        else:
            video_data = video_file

        # Générer un nom de fichier unique
        file_extension = os.path.splitext(video_file.name)[1].lower()
        if not file_extension:
            file_extension = ".mp4"

        unique_filename = (
            f"escorts/{escort_profile.id}/videos/{uuid.uuid4().hex}{file_extension}"
        )

        # Déterminer le content-type
        content_type = mimetypes.guess_type(video_file.name)[0] or "video/mp4"

        # Upload vers Supabase via S3
        bucket_name = "escort-videos"
        s3_client.put_object(
            Bucket=bucket_name,
            Key=unique_filename,
            Body=video_data,
            ContentType=content_type,
            CacheControl="max-age=3600",
        )

        # Construire l'URL publique
        public_url = f"https://{project_ref}.storage.supabase.co/storage/v1/object/public/{bucket_name}/{unique_filename}"

        logger.info(f"✅ Vidéo uploadée vers Supabase S3: {unique_filename}")

        return {
            "success": True,
            "file_path": unique_filename,
            "file_url": public_url,
            "bucket": bucket_name,
            "message": "Vidéo uploadée avec succès vers Supabase Storage (S3 API)",
        }

    except Exception as e:
        logger.error(f"❌ Erreur upload vidéo Supabase S3: {str(e)}")
        return {
            "success": False,
            "error": str(e),
            "message": f"Erreur upload vidéo S3: {str(e)}",
        }


def add_watermark_to_image_s3(image_file) -> bytes:
    """
    🎨 Ajouter un watermark "fucknroses.com" à une image pour S3
    """
    try:
        # Lire le fichier image
        if hasattr(image_file, "read"):
            image_file.seek(0)
            image_content = image_file.read()
        else:
            image_content = image_file

        # Ouvrir l'image avec Pillow
        image = Image.open(BytesIO(image_content))

        # Convertir en RGB si nécessaire
        if image.mode in ("RGBA", "LA", "P"):
            image = image.convert("RGB")

        # Créer un objet de dessin
        draw = ImageDraw.Draw(image)

        # Texte du watermark
        watermark_text = "fucknroses.com"

        # Calculer la taille de police basée sur la taille de l'image
        font_size = max(20, min(image.width, image.height) // 30)

        # Essayer d'utiliser une police système
        try:
            font_paths = [
                "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",  # Linux
                "/System/Library/Fonts/Arial.ttf",  # macOS
                "C:/Windows/Fonts/arial.ttf",  # Windows
            ]

            font = None
            for font_path in font_paths:
                if os.path.exists(font_path):
                    font = ImageFont.truetype(font_path, font_size)
                    break

            if font is None:
                font = ImageFont.load_default()

        except Exception:
            font = ImageFont.load_default()

        # Obtenir la taille du texte
        bbox = draw.textbbox((0, 0), watermark_text, font=font)
        text_width = bbox[2] - bbox[0]
        text_height = bbox[3] - bbox[1]

        # Position du watermark (coin inférieur droit avec marge)
        margin = max(10, min(image.width, image.height) // 50)
        x = image.width - text_width - margin
        y = image.height - text_height - margin

        # Dessiner l'ombre du watermark
        shadow_offset = 2
        draw.text(
            (x + shadow_offset, y + shadow_offset),
            watermark_text,
            font=font,
            fill=(0, 0, 0, 128),
        )

        # Dessiner le watermark principal
        draw.text((x, y), watermark_text, font=font, fill=(255, 255, 255, 200))

        # Sauvegarder dans un BytesIO
        output = BytesIO()
        image.save(output, format="JPEG", quality=90, optimize=True)

        return output.getvalue()

    except Exception as e:
        logger.warning(f"⚠️ Erreur watermark, utilisation image originale: {e}")
        # En cas d'erreur, retourner l'image originale
        if hasattr(image_file, "read"):
            image_file.seek(0)
            return image_file.read()
        return image_file
