import os
from django.conf import settings
from supabase import create_client, Client
import uuid
import mimetypes
from PIL import Image
from io import BytesIO

class SupabaseStorage:
    """Gestionnaire de stockage Supabase pour les médias"""
    
    def __init__(self):
        self.supabase: Client = create_client(
            settings.SUPABASE_URL,
            settings.SUPABASE_KEY
        )
        self.bucket_name = "escort-media"

    def _ensure_bucket_exists(self):
        """S'assure que le bucket existe, le crée si nécessaire"""
        try:
            buckets = self.supabase.storage.list_buckets()
            if not any(b['name'] == self.bucket_name for b in buckets):
                self.supabase.storage.create_bucket(
                    self.bucket_name,
                    {'public': True}  # Bucket public pour les médias
                )
        except Exception as e:
            print(f"Erreur lors de la vérification/création du bucket: {str(e)}")

    def _optimize_image(self, image_data: bytes, max_size: int = 1920) -> bytes:
        """Optimise une image pour le web"""
        try:
            img = Image.open(BytesIO(image_data))
            
            # Redimensionner si nécessaire
            if img.width > max_size or img.height > max_size:
                ratio = min(max_size/img.width, max_size/img.height)
                new_size = (int(img.width * ratio), int(img.height * ratio))
                img = img.resize(new_size, Image.Resampling.LANCZOS)
            
            # Convertir en JPEG avec compression
            output = BytesIO()
            if img.mode in ('RGBA', 'LA'):
                background = Image.new('RGB', img.size, (255, 255, 255))
                background.paste(img, mask=img.split()[-1])
                img = background
            
            img.save(output, format='JPEG', quality=85, optimize=True)
            return output.getvalue()
            
        except Exception as e:
            print(f"Erreur lors de l'optimisation de l'image: {str(e)}")
            return image_data

    def upload_media(self, file_data: bytes, file_name: str, content_type: str = None) -> str:
        """Upload un fichier média et retourne son URL"""
        try:
            self._ensure_bucket_exists()
            
            # Générer un nom de fichier unique
            ext = os.path.splitext(file_name)[1].lower()
            unique_name = f"{uuid.uuid4()}{ext}"
            
            # Optimiser si c'est une image
            if content_type and content_type.startswith('image/'):
                file_data = self._optimize_image(file_data)
            
            # Upload vers Supabase
            self.supabase.storage.from_(self.bucket_name).upload(
                unique_name,
                file_data,
                {'content-type': content_type or mimetypes.guess_type(file_name)[0]}
            )
            
            # Générer l'URL publique
            url = self.supabase.storage.from_(self.bucket_name).get_public_url(unique_name)
            return url
            
        except Exception as e:
            print(f"Erreur lors de l'upload du média: {str(e)}")
            raise

    def delete_media(self, file_url: str):
        """Supprime un fichier média à partir de son URL"""
        try:
            # Extraire le nom du fichier de l'URL
            file_name = file_url.split('/')[-1]
            self.supabase.storage.from_(self.bucket_name).remove([file_name])
        except Exception as e:
            print(f"Erreur lors de la suppression du média: {str(e)}")
            raise
