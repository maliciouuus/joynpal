"""
Service de stockage Supabase pour les agences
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
from botocore.config import Config


class AgencyStorageService:
    """
    Service pour gérer les uploads d'agences vers Supabase Storage
    """
    
    def __init__(self):
        """Initialise le client S3 Supabase pour les agences"""
        self.bucket_name = "agency-photos"  # Bucket dédié aux agences
        self.region = "eu-west-3"
        self.endpoint = f"https://qpwikztgukbqkmnxxijk.storage.supabase.co/storage/v1/s3"
        
        try:
            self.s3_client = boto3.client(
                's3',
                endpoint_url=self.endpoint,
                region_name=self.region,
                aws_access_key_id=settings.SUPABASE_S3_ACCESS_KEY,
                aws_secret_access_key=settings.SUPABASE_S3_SECRET_KEY,
                config=Config(s3={'addressing_style': 'path'})
            )
            print(f"✅ Agency Storage connecté: {self.bucket_name}")
        except Exception as e:
            print(f"❌ Erreur connexion Agency Storage: {e}")
            self.s3_client = None
    
    def generate_file_path(self, agency_id: int, file_name: str) -> str:
        """
        Génère un chemin unique pour le fichier d'agence
        
        Args:
            agency_id: ID de l'agence
            file_name: Nom original du fichier
            
        Returns:
            Chemin unique pour le fichier
        """
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        unique_id = str(uuid.uuid4())[:8]
        file_extension = os.path.splitext(file_name)[1]
        
        return f"agencies/{agency_id}/photos/{timestamp}_{unique_id}{file_extension}"
    
    def upload_agency_photo(self, file, agency_id: int, file_name: str) -> Dict[str, Any]:
        """
        Upload une photo d'agence vers Supabase Storage
        
        Args:
            file: Fichier Django UploadedFile
            agency_id: ID de l'agence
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
            file_path = self.generate_file_path(agency_id, file_name)
            
            # Lire le contenu du fichier
            file_content = file.read()
            
            # Optimiser l'image si nécessaire
            optimized_content = self._optimize_image(file_content)
            
            # Upload vers Supabase S3 Storage
            self.s3_client.put_object(
                Bucket=self.bucket_name,
                Key=file_path,
                Body=optimized_content,
                ContentType=file.content_type,
                CacheControl='3600'
            )
            
            # Générer l'URL publique
            public_url = f"https://qpwikztgukbqkmnxxijk.supabase.co/storage/v1/object/public/{self.bucket_name}/{file_path}"
            
            # Obtenir les métadonnées du fichier
            file_info = {
                'file_name': file_name,
                'file_size': len(optimized_content),
                'mime_type': file.content_type,
                'supabase_path': file_path,
                'supabase_url': public_url,
            }
            
            # Obtenir les dimensions de l'image
            if file.content_type.startswith('image/'):
                try:
                    image = Image.open(io.BytesIO(optimized_content))
                    file_info['width'] = image.width
                    file_info['height'] = image.height
                except Exception as e:
                    print(f"⚠️ Erreur lecture dimensions image: {e}")
            
            return {
                'success': True,
                'url': public_url,
                'path': file_path,
                'file_info': file_info
            }
            
        except ClientError as e:
            error_code = e.response['Error']['Code']
            if error_code == 'NoSuchBucket':
                print(f"❌ Bucket {self.bucket_name} n'existe pas. Il faut le créer.")
                return {
                    'success': False,
                    'error': f'Bucket {self.bucket_name} does not exist. Please create it in Supabase.',
                    'error_code': error_code
                }
            else:
                return {
                    'success': False,
                    'error': f'AWS Error: {str(e)}',
                    'error_code': error_code
                }
        except Exception as e:
            return {
                'success': False,
                'error': f'Upload error: {str(e)}'
            }
    
    def _optimize_image(self, image_data: bytes, max_size: int = 1200) -> bytes:
        """
        Optimise une image pour le web
        
        Args:
            image_data: Données de l'image
            max_size: Taille maximale (largeur ou hauteur)
            
        Returns:
            Données de l'image optimisées
        """
        try:
            image = Image.open(io.BytesIO(image_data))
            
            # Convertir en RGB si nécessaire
            if image.mode in ('RGBA', 'P'):
                image = image.convert('RGB')
            
            # Redimensionner si trop grand
            if image.width > max_size or image.height > max_size:
                image.thumbnail((max_size, max_size), Image.Resampling.LANCZOS)
            
            # Optimiser la qualité
            output = io.BytesIO()
            image.save(output, format='JPEG', quality=85, optimize=True)
            return output.getvalue()
            
        except Exception as e:
            print(f"⚠️ Erreur optimisation image: {e}")
            return image_data  # Retourner l'original si erreur
    
    def delete_agency_photo(self, file_path: str) -> Dict[str, Any]:
        """
        Supprime une photo d'agence
        
        Args:
            file_path: Chemin du fichier dans Supabase
            
        Returns:
            Dict avec le résultat de la suppression
        """
        if not self.s3_client:
            return {
                'success': False,
                'error': 'S3 client not initialized'
            }
        
        try:
            self.s3_client.delete_object(
                Bucket=self.bucket_name,
                Key=file_path
            )
            
            return {
                'success': True,
                'message': 'Photo deleted successfully'
            }
            
        except ClientError as e:
            return {
                'success': False,
                'error': f'Delete error: {str(e)}'
            }
        except Exception as e:
            return {
                'success': False,
                'error': f'Delete error: {str(e)}'
            }
    
    def check_bucket_exists(self) -> bool:
        """
        Vérifie si le bucket agency-photos existe
        
        Returns:
            True si le bucket existe, False sinon
        """
        if not self.s3_client:
            return False
        
        try:
            self.s3_client.head_bucket(Bucket=self.bucket_name)
            return True
        except ClientError as e:
            error_code = e.response['Error']['Code']
            if error_code == '404':
                return False
            else:
                print(f"❌ Erreur vérification bucket: {e}")
                return False
        except Exception as e:
            print(f"❌ Erreur vérification bucket: {e}")
            return False
