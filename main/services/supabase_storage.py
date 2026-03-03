"""
Service Supabase Storage pour les médias via API S3
"""
import os
import uuid
from datetime import datetime
from django.conf import settings
from typing import Optional, Dict, Any
import mimetypes
from PIL import Image
import io
import boto3
from botocore.exceptions import ClientError


class SupabaseStorageService:
    """
    Service pour gérer les uploads vers Supabase Storage
    """
    
    def __init__(self):
        """Initialise le client S3 Supabase"""
        self.bucket_name = "escort-photos"
        self.region = "eu-west-3"
        self.endpoint = f"https://qpwikztgukbqkmnxxijk.storage.supabase.co/storage/v1/s3"
        
        try:
            from botocore.config import Config
            
            self.s3_client = boto3.client(
                's3',
                endpoint_url=self.endpoint,
                region_name=self.region,
                aws_access_key_id=settings.SUPABASE_S3_ACCESS_KEY,
                aws_secret_access_key=settings.SUPABASE_S3_SECRET_KEY,
                config=Config(s3={'addressing_style': 'path'})
            )
            print(f"✅ Supabase S3 Storage connecté: {self.bucket_name}")
        except Exception as e:
            print(f"❌ Erreur connexion Supabase S3: {e}")
            self.s3_client = None
    
    def generate_file_path(self, profile_id: int, media_type: str, file_name: str) -> str:
        """
        Génère un chemin unique pour le fichier
        
        Args:
            profile_id: ID du profil escort
            media_type: Type de média (profile, gallery, video, verification)
            file_name: Nom original du fichier
            
        Returns:
            Chemin unique pour le fichier
        """
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        unique_id = str(uuid.uuid4())[:8]
        file_extension = os.path.splitext(file_name)[1]
        
        return f"profiles/{profile_id}/{media_type}/{timestamp}_{unique_id}{file_extension}"
    
    def add_watermark(self, image: Image.Image) -> Image.Image:
        """
        Ajoute un watermark professionnel au CENTRE de l'image
        Utilise le logo PNG en semi-transparent ou une belle police
        
        Args:
            image: Image PIL
            
        Returns:
            Image avec watermark centré
        """
        try:
            from PIL import ImageDraw, ImageFont
            from django.conf import settings
            
            # Créer une copie de l'image pour ne pas modifier l'original
            watermarked = image.copy()
            
            # Convertir en RGBA si nécessaire pour la transparence
            if watermarked.mode != 'RGBA':
                watermarked = watermarked.convert('RGBA')
            
            # Dimensions de l'image
            img_width, img_height = watermarked.size
            
            # 🎨 OPTION 1: Essayer d'utiliser le LOGO PNG
            # Chercher le logo dans plusieurs emplacements possibles
            logo_paths = [
                os.path.join(settings.BASE_DIR, 'static', 'images', 'logo.png'),
                os.path.join(settings.BASE_DIR, 'staticfiles', 'images', 'logo.png'),
                '/home/sacha/Public/test/fucknroses16/static/images/logo.png',  # Chemin absolu
            ]
            
            logo_path = None
            for path in logo_paths:
                if os.path.exists(path):
                    logo_path = path
                    print(f"✅ Logo trouvé: {path}")
                    break
            
            logo_used = False
            
            if logo_path and os.path.exists(logo_path):
                try:
                    # Charger le logo
                    logo = Image.open(logo_path)
                    
                    # Redimensionner le logo (20% de la largeur de l'image, max 300px)
                    logo_width = min(int(img_width * 0.20), 300)
                    aspect_ratio = logo.height / logo.width
                    logo_height = int(logo_width * aspect_ratio)
                    logo = logo.resize((logo_width, logo_height), Image.LANCZOS)
                    
                    # Convertir en RGBA si nécessaire
                    if logo.mode != 'RGBA':
                        logo = logo.convert('RGBA')
                    
                    # Logo à 100% d'opacité - AUCUNE transparence
                    logo_with_opacity = logo.copy()  # Pas de modification de transparence
                    
                    # Calculer la position CENTRÉE
                    x_position = (img_width - logo_width) // 2
                    y_position = (img_height - logo_height) // 2
                    
                    # Coller le logo au centre
                    watermarked.paste(logo_with_opacity, (x_position, y_position), logo_with_opacity)
                    logo_used = True
                    print(f"✅ Watermark logo PNG ajouté (centré, 100% opacité - AUCUNE transparence)")
                    
                except Exception as logo_error:
                    print(f"⚠️ Erreur chargement logo: {logo_error}")
                    logo_used = False
            
            # 🔤 OPTION 2: Si pas de logo, utiliser du TEXTE avec une BELLE POLICE
            if not logo_used:
                overlay = Image.new('RGBA', watermarked.size, (0, 0, 0, 0))
                draw = ImageDraw.Draw(overlay)
                
                # Texte du watermark
                watermark_text = "FucknRoses.com"
                
                # Taille de police proportionnelle (5% de la hauteur, min 30px)
                font_size = max(int(img_height * 0.05), 30)
                
                # 🎨 Chercher une BELLE POLICE
                font = None
                beautiful_fonts = [
                    # Polices élégantes Linux
                    "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
                    "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf",
                    "/usr/share/fonts/truetype/ubuntu/Ubuntu-Bold.ttf",
                    # Polices élégantes macOS
                    "/System/Library/Fonts/Helvetica.ttc",
                    "/System/Library/Fonts/SFNSDisplay.ttf",
                    "/Library/Fonts/Arial Bold.ttf",
                    # Polices élégantes Windows
                    "C:/Windows/Fonts/arial.ttf",
                    "C:/Windows/Fonts/calibri.ttf",
                ]
                
                for font_path in beautiful_fonts:
                    try:
                        font = ImageFont.truetype(font_path, font_size)
                        break
                    except:
                        continue
                
                # Fallback si aucune police trouvée
                if font is None:
                    font = ImageFont.load_default()
                
                # Calculer les dimensions du texte
                bbox = draw.textbbox((0, 0), watermark_text, font=font)
                text_width = bbox[2] - bbox[0]
                text_height = bbox[3] - bbox[1]
                
                # Position CENTRÉE
                x = (img_width - text_width) // 2
                y = (img_height - text_height) // 2
                
                # Dessiner ombre portée (plus épaisse pour meilleure lisibilité)
                shadow_offset = max(3, int(font_size * 0.08))
                
                # Ombre noire épaisse
                for offset_x in [-shadow_offset, 0, shadow_offset]:
                    for offset_y in [-shadow_offset, 0, shadow_offset]:
                        if offset_x != 0 or offset_y != 0:
                            draw.text(
                                (x + offset_x, y + offset_y),
                                watermark_text,
                                font=font,
                                fill=(0, 0, 0, 120)  # Noir à 47% d'opacité
                            )
                
                # Texte principal (blanc semi-transparent)
                draw.text(
                    (x, y),
                    watermark_text,
                    font=font,
                    fill=(255, 255, 255, 180)  # Blanc à 70% d'opacité
                )
                
                # Fusionner le watermark avec l'image
                watermarked = Image.alpha_composite(watermarked, overlay)
                print(f"✅ Watermark texte ajouté (centré, belle police)")
            
            # Reconvertir en RGB pour JPEG
            if image.mode != 'RGBA':
                watermarked = watermarked.convert('RGB')
            
            return watermarked
            
        except Exception as e:
            print(f"⚠️ Erreur ajout watermark: {e}")
            import traceback
            traceback.print_exc()
            # En cas d'erreur, retourner l'image originale
            return image
    
    def add_video_watermark(self, video_file, output_path: str) -> bool:
        """
        Ajoute un watermark sur une vidéo avec ffmpeg
        
        Args:
            video_file: Fichier vidéo
            output_path: Chemin de sortie pour la vidéo watermarkée
            
        Returns:
            True si succès, False sinon
        """
        try:
            import subprocess
            import tempfile
            
            # Sauvegarder la vidéo temporairement
            with tempfile.NamedTemporaryFile(delete=False, suffix='.mp4') as temp_input:
                for chunk in video_file.chunks():
                    temp_input.write(chunk)
                temp_input_path = temp_input.name
            
            # Chercher le logo
            logo_paths = [
                os.path.join(settings.BASE_DIR, 'static', 'images', 'logo.png'),
                os.path.join(settings.BASE_DIR, 'staticfiles', 'images', 'logo.png'),
                '/app/static/images/logo.png',  # Docker path
            ]
            
            logo_path = None
            for path in logo_paths:
                if os.path.exists(path):
                    logo_path = path
                    break
            
            if logo_path:
                # Watermark avec logo PNG (centré, 100% opacité, même taille que photos)
                # Scale le logo à 40% de la largeur de la vidéo pour meilleure visibilité
                ffmpeg_cmd = [
                    'ffmpeg',
                    '-i', temp_input_path,
                    '-i', logo_path,
                    '-filter_complex',
                    '[1:v]scale=iw*0.4:-1[logo];[0:v][logo]overlay=(main_w-overlay_w)/2:(main_h-overlay_h)/2',
                    '-codec:a', 'copy',
                    '-c:v', 'libx264',  # Re-encode video pour appliquer watermark
                    '-preset', 'fast',   # Preset rapide
                    '-crf', '23',        # Qualité (23 = bonne qualité)
                    '-y',
                    output_path
                ]
            else:
                # Watermark texte si pas de logo
                ffmpeg_cmd = [
                    'ffmpeg',
                    '-i', temp_input_path,
                    '-vf',
                    "drawtext=text='FuckNRoses.com':fontsize=60:fontcolor=white@0.7:x=(w-text_w)/2:y=(h-text_h)/2:shadowcolor=black@0.5:shadowx=2:shadowy=2",
                    '-codec:a', 'copy',
                    '-y',
                    output_path
                ]
            
            # Exécuter ffmpeg
            result = subprocess.run(ffmpeg_cmd, capture_output=True, text=True, timeout=300)
            
            # Nettoyer le fichier temporaire
            os.unlink(temp_input_path)
            
            if result.returncode == 0:
                print(f"✅ Watermark vidéo ajouté: {output_path}")
                return True
            else:
                print(f"❌ Erreur ffmpeg: {result.stderr}")
                return False
                
        except Exception as e:
            print(f"❌ Erreur watermark vidéo: {e}")
            import traceback
            traceback.print_exc()
            return False
    
    def upload_file(self, file, profile_id: int, media_type: str, file_name: str) -> Dict[str, Any]:
        """
        Upload un fichier vers Supabase Storage via S3
        🔐 WATERMARK automatique sur toutes les photos ET vidéos
        
        Args:
            file: Fichier Django UploadedFile
            profile_id: ID du profil escort
            media_type: Type de média
            file_name: Nom du fichier
            
        Returns:
            Dict avec les résultats de l'upload
        """
        if not self.s3_client:
            return {
                'success': False,
                'error': 'S3 client not initialized'
            }
        
        try:
            # Générer le chemin du fichier
            file_path = self.generate_file_path(profile_id, media_type, file_name)
            
            # Lire le contenu du fichier
            file_content = file.read()
            
            # 🔐 Si c'est une image, ajouter le WATERMARK
            if file.content_type.startswith('image/'):
                try:
                    # Ouvrir l'image
                    image = Image.open(io.BytesIO(file_content))
                    original_width = image.width
                    original_height = image.height
                    
                    # Ajouter le watermark
                    watermarked_image = self.add_watermark(image)
                    
                    # Sauvegarder l'image avec watermark
                    output = io.BytesIO()
                    
                    # Optimiser la qualité selon le type d'image
                    if file.content_type == 'image/png':
                        watermarked_image.save(output, format='PNG', optimize=True)
                    else:
                        # JPEG par défaut avec excellente qualité
                        watermarked_image.save(output, format='JPEG', quality=95, optimize=True)
                    
                    file_content = output.getvalue()
                    print(f"✅ Image watermarkée: {file_name}")
                    
                except Exception as e:
                    print(f"⚠️ Erreur traitement image: {e}")
                    # En cas d'erreur, utiliser le fichier original
                    pass
            
            # 🎬 Si c'est une vidéo, ajouter le WATERMARK avec ffmpeg
            elif file.content_type.startswith('video/'):
                try:
                    import tempfile
                    
                    # Sauvegarder la vidéo watermarkée temporairement
                    with tempfile.NamedTemporaryFile(delete=False, suffix='.mp4') as temp_output:
                        temp_output_path = temp_output.name
                    
                    # Réinitialiser le pointeur du fichier
                    file.seek(0)
                    
                    # Ajouter le watermark
                    if self.add_video_watermark(file, temp_output_path):
                        # Lire la vidéo watermarkée
                        with open(temp_output_path, 'rb') as f:
                            file_content = f.read()
                        print(f"✅ Vidéo watermarkée: {file_name}")
                    else:
                        print(f"⚠️ Watermark vidéo échoué, upload vidéo originale")
                        # En cas d'erreur, utiliser le fichier original
                        file.seek(0)
                        file_content = file.read()
                    
                    # Nettoyer le fichier temporaire
                    try:
                        os.unlink(temp_output_path)
                    except:
                        pass
                        
                except Exception as e:
                    print(f"⚠️ Erreur traitement vidéo: {e}")
                    import traceback
                    traceback.print_exc()
                    # En cas d'erreur, utiliser le fichier original
                    file.seek(0)
                    file_content = file.read()
            
            # Upload vers Supabase S3 Storage
            self.s3_client.put_object(
                Bucket=self.bucket_name,
                Key=file_path,
                Body=file_content,
                ContentType=file.content_type,
                CacheControl='3600'
            )
            
            # Générer l'URL publique
            public_url = f"https://qpwikztgukbqkmnxxijk.supabase.co/storage/v1/object/public/{self.bucket_name}/{file_path}"
            
            # Obtenir les métadonnées du fichier
            file_info = {
                'file_name': file_name,
                'file_size': len(file_content),
                'mime_type': file.content_type,
                'supabase_path': file_path,
                'supabase_url': public_url,
            }
            
            # Si c'est une image, ajouter les dimensions
            if file.content_type.startswith('image/'):
                try:
                    if 'original_width' in locals():
                        file_info['width'] = original_width
                        file_info['height'] = original_height
                    else:
                        image = Image.open(io.BytesIO(file_content))
                        file_info['width'] = image.width
                        file_info['height'] = image.height
                except Exception as e:
                    print(f"⚠️ Erreur lecture dimensions image: {e}")
            
            return {
                'success': True,
                'data': file_info
            }
            
        except ClientError as e:
            print(f"❌ Erreur upload S3: {e}")
            return {
                'success': False,
                'error': str(e)
            }
        except Exception as e:
            print(f"❌ Erreur upload: {e}")
            return {
                'success': False,
                'error': str(e)
            }
    
    def delete_file(self, file_path: str) -> bool:
        """
        Supprime un fichier de Supabase Storage via S3
        
        Args:
            file_path: Chemin du fichier dans Supabase
            
        Returns:
            True si supprimé avec succès
        """
        if not self.s3_client:
            return False
        
        try:
            self.s3_client.delete_object(Bucket=self.bucket_name, Key=file_path)
            print(f"✅ Fichier supprimé: {file_path}")
            return True
        except Exception as e:
            print(f"❌ Erreur suppression fichier: {e}")
            return False
    
    def get_public_url(self, file_path: str) -> str:
        """
        Génère l'URL publique d'un fichier
        
        Args:
            file_path: Chemin du fichier dans Supabase
            
        Returns:
            URL publique du fichier
        """
        return f"https://qpwikztgukbqkmnxxijk.supabase.co/storage/v1/object/public/{self.bucket_name}/{file_path}"


# Instance globale du service
supabase_storage = SupabaseStorageService()
