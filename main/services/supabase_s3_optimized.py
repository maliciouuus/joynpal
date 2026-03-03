"""
🚀 SUPABASE S3 SERVICE OPTIMISÉ
Équivalent Python du code JavaScript de la documentation Supabase
Utilise boto3 avec forcePathStyle et les credentials exactes
"""

import os
import uuid
import mimetypes
from io import BytesIO
from typing import Dict, Any
from django.conf import settings
from PIL import Image, ImageDraw, ImageFont
import boto3
from botocore.config import Config
from botocore.exceptions import ClientError
import logging

logger = logging.getLogger(__name__)


class SupabaseS3OptimizedService:
    """
    🎯 Service S3 optimisé pour Supabase Storage
    Basé exactement sur la documentation officielle Supabase
    """
    
    def __init__(self):
        # Configuration depuis les settings Django
        self.supabase_url = getattr(settings, 'SUPABASE_URL', '')
        self.supabase_anon_key = getattr(settings, 'SUPABASE_ANON_KEY', '')
        self.s3_access_key = getattr(settings, 'SUPABASE_S3_ACCESS_KEY', '')
        self.s3_secret_key = getattr(settings, 'SUPABASE_S3_SECRET_KEY', '')
        
        if not self.supabase_url or not self.supabase_anon_key:
            raise ValueError("❌ SUPABASE_URL et SUPABASE_ANON_KEY requis")
        
        # Extraire project_ref depuis l'URL
        self.project_ref = self.supabase_url.replace('https://', '').replace('.supabase.co', '')
        
        # Endpoint optimisé selon la doc Supabase
        self.s3_endpoint = f"https://{self.project_ref}.storage.supabase.co/storage/v1/s3"
        
        # Région du projet (détectée depuis la DB)
        self.region = 'eu-west-3'  # Paris pour ce projet
        
        # Buckets configuration
        self.photo_bucket = 'escort-photos'
        self.video_bucket = 'escort-videos'
        self.verification_bucket = 'escort-verification'
        self.agency_photo_bucket = 'agency-photos'  # Nouveau bucket pour les agences
        
        # URL de base pour les fichiers publics
        self.base_url = f"https://{self.project_ref}.storage.supabase.co/storage/v1/object/public"
        
        # Initialiser le client S3
        self._init_s3_client()
        
        logger.info(f"✅ SupabaseS3OptimizedService initialisé")
        logger.info(f"🔗 Endpoint: {self.s3_endpoint}")
        logger.info(f"🌍 Région: {self.region}")
    
    def _init_s3_client(self):
        """
        🔧 Initialiser le client S3 selon la documentation Supabase
        Équivalent Python du code JavaScript fourni
        """
        try:
            # Configuration boto3 équivalente au JavaScript S3Client
            config = Config(
                # forcePathStyle: true
                s3={'addressing_style': 'path'},
                # Optimisations pour les gros fichiers
                max_pool_connections=50,
                retries={'max_attempts': 3}
            )
            
            # Déterminer les credentials à utiliser
            if self.s3_access_key and self.s3_secret_key:
                # Utiliser les clés S3 générées (méthode recommandée pour serveur)
                logger.info("🔑 Utilisation des clés S3 générées")
                access_key = self.s3_access_key
                secret_key = self.s3_secret_key
                session_token = None
            else:
                # Fallback: Session Token method
                logger.info("🎫 Utilisation du session token (anon key)")
                access_key = self.project_ref
                secret_key = self.supabase_anon_key
                session_token = None  # Pour un vrai JWT, il faudrait le token utilisateur
            
            # Créer le client S3 (équivalent du S3Client JavaScript)
            self.s3_client = boto3.client(
                's3',
                endpoint_url=self.s3_endpoint,
                aws_access_key_id=access_key,
                aws_secret_access_key=secret_key,
                aws_session_token=session_token,
                region_name=self.region,
                config=config
            )
            
            logger.info(f"🚀 Client S3 initialisé avec succès")
            
        except Exception as e:
            logger.error(f"❌ Erreur initialisation S3: {e}")
            raise
    
    def test_connection(self) -> Dict[str, Any]:
        """
        🧪 Tester la connexion S3
        """
        try:
            # Tenter de lister les buckets
            response = self.s3_client.list_buckets()
            
            buckets = [bucket['Name'] for bucket in response.get('Buckets', [])]
            
            return {
                'success': True,
                'buckets': buckets,
                'message': f'Connexion réussie, {len(buckets)} buckets trouvés'
            }
            
        except ClientError as e:
            error_code = e.response['Error']['Code']
            return {
                'success': False,
                'error': error_code,
                'message': f'Erreur S3: {error_code}'
            }
        except Exception as e:
            return {
                'success': False,
                'error': str(e),
                'message': f'Erreur connexion: {str(e)}'
            }
    
    def create_bucket_if_not_exists(self, bucket_name: str) -> bool:
        """
        🪣 Créer un bucket s'il n'existe pas
        """
        try:
            # Vérifier si le bucket existe
            self.s3_client.head_bucket(Bucket=bucket_name)
            logger.info(f"ℹ️ Bucket existe déjà: {bucket_name}")
            return True
            
        except ClientError as e:
            error_code = e.response['Error']['Code']
            
            if error_code == '404':
                # Bucket n'existe pas, essayer de le créer
                try:
                    self.s3_client.create_bucket(Bucket=bucket_name)
                    logger.info(f"✅ Bucket créé: {bucket_name}")
                    return True
                except ClientError as create_error:
                    logger.error(f"❌ Erreur création bucket {bucket_name}: {create_error}")
                    return False
            else:
                logger.error(f"❌ Erreur vérification bucket {bucket_name}: {error_code}")
                return False
        except Exception as e:
            logger.error(f"❌ Erreur bucket {bucket_name}: {str(e)}")
            return False
    
    def upload_photo(self, photo_file, escort_profile, add_watermark: bool = True) -> Dict[str, Any]:
        """
        📸 Upload optimisé d'une photo avec watermark
        """
        try:
            # Créer le bucket si nécessaire
            if not self.create_bucket_if_not_exists(self.photo_bucket):
                return {
                    'success': False,
                    'message': f'Impossible de créer/accéder au bucket {self.photo_bucket}'
                }
            
            # Traitement de l'image
            if add_watermark:
                processed_data = self._add_watermark(photo_file)
            else:
                if hasattr(photo_file, 'read'):
                    photo_file.seek(0)
                    processed_data = photo_file.read()
                else:
                    processed_data = photo_file
            
            # Générer le chemin unique
            file_extension = os.path.splitext(photo_file.name)[1].lower() or '.jpg'
            unique_key = f"escorts/{escort_profile.id}/photos/{uuid.uuid4().hex}{file_extension}"
            
            # Déterminer le content-type
            content_type = mimetypes.guess_type(photo_file.name)[0] or 'image/jpeg'
            
            # Upload avec optimisations
            self.s3_client.put_object(
                Bucket=self.photo_bucket,
                Key=unique_key,
                Body=processed_data,
                ContentType=content_type,
                CacheControl='max-age=31536000',  # 1 an de cache
                Metadata={
                    'escort_id': str(escort_profile.id),
                    'uploaded_by': 'fucknroses_system',
                    'watermarked': 'true' if add_watermark else 'false'
                }
            )
            
            # URL publique
            public_url = f"{self.base_url}/{self.photo_bucket}/{unique_key}"
            
            logger.info(f"✅ Photo uploadée: {unique_key}")
            
            return {
                'success': True,
                'file_path': unique_key,
                'file_url': public_url,
                'bucket': self.photo_bucket,
                'message': 'Photo uploadée avec succès'
            }
            
        except ClientError as e:
            error_code = e.response['Error']['Code']
            logger.error(f"❌ Erreur S3 upload photo: {error_code}")
            return {
                'success': False,
                'error': error_code,
                'message': f'Erreur S3: {error_code}'
            }
        except Exception as e:
            logger.error(f"❌ Erreur upload photo: {str(e)}")
            return {
                'success': False,
                'error': str(e),
                'message': f'Erreur: {str(e)}'
            }
    
    def upload_video(self, video_file, escort_profile) -> Dict[str, Any]:
        """
        🎬 Upload optimisé d'une vidéo
        """
        try:
            # Créer le bucket si nécessaire
            if not self.create_bucket_if_not_exists(self.video_bucket):
                return {
                    'success': False,
                    'message': f'Impossible de créer/accéder au bucket {self.video_bucket}'
                }
            
            # Lire le fichier vidéo
            if hasattr(video_file, 'read'):
                video_file.seek(0)
                video_data = video_file.read()
            else:
                video_data = video_file
            
            # Générer le chemin unique
            file_extension = os.path.splitext(video_file.name)[1].lower() or '.mp4'
            unique_key = f"escorts/{escort_profile.id}/videos/{uuid.uuid4().hex}{file_extension}"
            
            # Déterminer le content-type
            content_type = mimetypes.guess_type(video_file.name)[0] or 'video/mp4'
            
            # Upload avec optimisations pour gros fichiers
            self.s3_client.put_object(
                Bucket=self.video_bucket,
                Key=unique_key,
                Body=video_data,
                ContentType=content_type,
                CacheControl='max-age=31536000',  # 1 an de cache
                Metadata={
                    'escort_id': str(escort_profile.id),
                    'uploaded_by': 'fucknroses_system'
                }
            )
            
            # URL publique
            public_url = f"{self.base_url}/{self.video_bucket}/{unique_key}"
            
            logger.info(f"✅ Vidéo uploadée: {unique_key}")
            
            return {
                'success': True,
                'file_path': unique_key,
                'file_url': public_url,
                'bucket': self.video_bucket,
                'message': 'Vidéo uploadée avec succès'
            }
            
        except ClientError as e:
            error_code = e.response['Error']['Code']
            logger.error(f"❌ Erreur S3 upload vidéo: {error_code}")
            return {
                'success': False,
                'error': error_code,
                'message': f'Erreur S3: {error_code}'
            }
        except Exception as e:
            logger.error(f"❌ Erreur upload vidéo: {str(e)}")
            return {
                'success': False,
                'error': str(e),
                'message': f'Erreur: {str(e)}'
            }
    
    def _add_watermark(self, image_file) -> bytes:
        """
        🎨 Ajouter watermark logo PNG au centre + texte "fucknroses.com"
        """
        try:
            # Lire l'image
            if hasattr(image_file, 'read'):
                image_file.seek(0)
                image_content = image_file.read()
            else:
                image_content = image_file
            
            # Traiter avec Pillow
            image = Image.open(BytesIO(image_content))
            
            if image.mode in ('RGBA', 'LA', 'P'):
                image = image.convert('RGB')
            
            # 🖼️ AJOUTER LE LOGO PNG AU CENTRE
            logo_path = "/app/static/images/logo.png"
            try:
                if os.path.exists(logo_path):
                    # Charger le logo
                    logo = Image.open(logo_path)
                    
                    # Calculer la taille du logo (15% de la largeur de l'image)
                    logo_width = int(image.width * 0.15)
                    logo_height = int(logo.height * logo_width / logo.width)
                    
                    # Redimensionner le logo
                    logo = logo.resize((logo_width, logo_height), Image.Resampling.LANCZOS)
                    
                    # Ajouter transparence (70% opaque)
                    if logo.mode != 'RGBA':
                        logo = logo.convert('RGBA')
                    
                    # Créer un masque de transparence
                    alpha = logo.split()[-1]  # Canal alpha
                    alpha = alpha.point(lambda p: int(p * 0.7))  # 70% opaque
                    logo.putalpha(alpha)
                    
                    # Position au centre
                    x = (image.width - logo_width) // 2
                    y = (image.height - logo_height) // 2
                    
                    # Convertir l'image principale en RGBA pour supporter la transparence
                    if image.mode != 'RGBA':
                        image = image.convert('RGBA')
                    
                    # Coller le logo avec transparence
                    image.paste(logo, (x, y), logo)
                    
                    logger.info(f"✅ Logo watermark ajouté au centre: {logo_width}x{logo_height}")
                else:
                    logger.warning(f"⚠️ Logo non trouvé: {logo_path}")
            except Exception as e:
                logger.warning(f"⚠️ Erreur logo watermark: {e}")
            
            # 📝 AJOUTER LE TEXTE EN BAS À DROITE (comme avant)
            draw = ImageDraw.Draw(image)
            watermark_text = "fucknroses.com"
            
            # Taille de police adaptative
            font_size = max(20, min(image.width, image.height) // 30)
            
            try:
                # Essayer différentes polices
                font_paths = [
                    "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
                    "/System/Library/Fonts/Arial.ttf",
                    "C:/Windows/Fonts/arial.ttf",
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
            
            # Position du watermark texte
            bbox = draw.textbbox((0, 0), watermark_text, font=font)
            text_width = bbox[2] - bbox[0]
            text_height = bbox[3] - bbox[1]
            
            margin = max(10, min(image.width, image.height) // 50)
            x = image.width - text_width - margin
            y = image.height - text_height - margin
            
            # Dessiner ombre + texte
            draw.text((x + 2, y + 2), watermark_text, font=font, fill=(0, 0, 0, 128))
            draw.text((x, y), watermark_text, font=font, fill=(255, 255, 255, 200))
            
            # Convertir en RGB pour la sauvegarde JPEG
            if image.mode == 'RGBA':
                # Créer un fond blanc pour la conversion
                rgb_image = Image.new('RGB', image.size, (255, 255, 255))
                rgb_image.paste(image, mask=image.split()[-1])  # Utiliser le canal alpha comme masque
                image = rgb_image
            
            # Sauvegarder
            output = BytesIO()
            image.save(output, format='JPEG', quality=90, optimize=True)
            
            return output.getvalue()
            
        except Exception as e:
            logger.warning(f"⚠️ Erreur watermark: {e}")
            # Retourner l'image originale en cas d'erreur
            if hasattr(image_file, 'read'):
                image_file.seek(0)
                return image_file.read()
            return image_file

    def delete_file_from_url(self, file_url: str) -> Dict[str, Any]:
        """
        🗑️ Supprimer un fichier depuis son URL Supabase
        """
        try:
            if not file_url or 'supabase.co' not in file_url:
                return {
                    'success': False,
                    'message': 'URL Supabase invalide'
                }
            
            # Parser l'URL Supabase
            # Format: https://project.storage.supabase.co/storage/v1/object/public/bucket/path
            url_parts = file_url.split('/storage/v1/object/public/')
            if len(url_parts) < 2:
                return {
                    'success': False,
                    'message': 'Format URL Supabase invalide'
                }
            
            # Extraire bucket et chemin
            bucket_and_path = url_parts[1]
            path_parts = bucket_and_path.split('/', 1)
            if len(path_parts) < 2:
                return {
                    'success': False,
                    'message': 'Chemin fichier invalide dans URL'
                }
            
            bucket_name = path_parts[0]  # "escort-photos"
            file_path = path_parts[1]    # "escorts/123/photos/abc.jpg"
            
            # Supprimer du bucket S3
            self.s3_client.delete_object(
                Bucket=bucket_name,
                Key=file_path
            )
            
            logger.info(f"✅ Fichier supprimé de Supabase: {bucket_name}/{file_path}")
            
            return {
                'success': True,
                'bucket': bucket_name,
                'file_path': file_path,
                'message': f'Fichier supprimé: {file_path}'
            }
            
        except ClientError as e:
            error_code = e.response['Error']['Code']
            if error_code == 'NoSuchKey':
                # Fichier déjà supprimé, considérer comme succès
                logger.info(f"ℹ️ Fichier déjà supprimé: {file_url}")
                return {
                    'success': True,
                    'message': 'Fichier déjà supprimé'
                }
            else:
                logger.error(f"❌ Erreur S3 suppression: {error_code}")
                return {
                    'success': False,
                    'error': error_code,
                    'message': f'Erreur S3: {error_code}'
                }
        except Exception as e:
            logger.error(f"❌ Erreur suppression fichier: {str(e)}")
            return {
                'success': False,
                'error': str(e),
                'message': f'Erreur: {str(e)}'
            }
    
    def upload_agency_photo(self, photo_file, agency_profile, add_watermark: bool = True) -> Dict[str, Any]:
        """
        🏢 Upload optimisé d'une photo d'agence avec watermark
        """
        try:
            # Créer le bucket si nécessaire
            if not self.create_bucket_if_not_exists(self.agency_photo_bucket):
                return {
                    'success': False,
                    'message': f'Impossible de créer/accéder au bucket {self.agency_photo_bucket}'
                }
            
            # Traitement de l'image
            if add_watermark:
                processed_data = self._add_watermark(photo_file)
            else:
                if hasattr(photo_file, 'read'):
                    photo_file.seek(0)
                    processed_data = photo_file.read()
                else:
                    processed_data = photo_file
            
            # Générer le chemin unique
            file_extension = os.path.splitext(photo_file.name)[1].lower() or '.jpg'
            unique_key = f"agencies/{agency_profile.id}/photos/{uuid.uuid4().hex}{file_extension}"
            
            # Déterminer le content-type
            content_type = mimetypes.guess_type(photo_file.name)[0] or 'image/jpeg'
            
            # Upload avec optimisations
            self.s3_client.put_object(
                Bucket=self.agency_photo_bucket,
                Key=unique_key,
                Body=processed_data,
                ContentType=content_type,
                CacheControl='max-age=31536000',  # 1 an de cache
                Metadata={
                    'agency_id': str(agency_profile.id),
                    'uploaded_by': 'fucknroses_system',
                    'watermarked': 'true' if add_watermark else 'false'
                }
            )
            
            # URL publique
            public_url = f"{self.base_url}/{self.agency_photo_bucket}/{unique_key}"
            
            logger.info(f"✅ Photo d'agence uploadée: {unique_key}")
            
            return {
                'success': True,
                'file_path': unique_key,
                'file_url': public_url,
                'bucket': self.agency_photo_bucket,
                'message': 'Photo d\'agence uploadée avec succès'
            }
            
        except ClientError as e:
            error_code = e.response['Error']['Code']
            logger.error(f"❌ Erreur S3 upload photo agence: {error_code}")
            return {
                'success': False,
                'error': error_code,
                'message': f'Erreur S3: {error_code}'
            }
        except Exception as e:
            logger.error(f"❌ Erreur upload photo agence: {str(e)}")
            return {
                'success': False,
                'error': str(e),
                'message': f'Erreur: {str(e)}'
            }


# Instance globale
_supabase_s3_optimized = None

def get_supabase_s3_optimized():
    """Lazy loading du service optimisé"""
    global _supabase_s3_optimized
    if _supabase_s3_optimized is None:
        _supabase_s3_optimized = SupabaseS3OptimizedService()
    return _supabase_s3_optimized 