"""
Service de gestion des médias avec Supabase
"""
import os
import uuid
from datetime import datetime, timedelta
from django.conf import settings
from django.core.files.uploadedfile import UploadedFile
from supabase import create_client, Client
from typing import Optional, Dict, Any, List
import mimetypes
from PIL import Image
import io


class SupabaseMediaService:
    """
    Service pour gérer les médias avec Supabase Storage
    """
    
    def __init__(self):
        """Initialise le client Supabase"""
        self.supabase_url = settings.SUPABASE_URL
        self.supabase_key = settings.SUPABASE_ANON_KEY
        self.bucket_name = "escort-photos"
        self.client: Client = create_client(self.supabase_url, self.supabase_key)
        
        # Limites de fichiers
        self.max_file_size = 10 * 1024 * 1024  # 10MB
        self.max_video_size = 100 * 1024 * 1024  # 100MB
        self.allowed_image_types = ['image/jpg', 'image/jpeg', 'image/png', 'image/webp']
        self.allowed_video_types = ['video/mp4', 'video/webm', 'video/quicktime']
        
        # Dimensions minimales pour les images
        self.min_image_width = 400
        self.min_image_height = 400
    
    def generate_file_path(self, profile_id: int, media_type: str, file_extension: str) -> str:
        """
        Génère un chemin unique pour le fichier
        
        Args:
            profile_id: ID du profil escort
            media_type: Type de média (profile, gallery, video, verification)
            file_extension: Extension du fichier
            
        Returns:
            Chemin unique pour le fichier
        """
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        unique_id = str(uuid.uuid4())[:8]
        return f"profiles/{profile_id}/{media_type}/{timestamp}_{unique_id}.{file_extension}"
    
    def validate_file(self, file: UploadedFile, media_type: str) -> Dict[str, Any]:
        """
        Valide un fichier avant upload
        
        Args:
            file: Fichier à valider
            media_type: Type de média
            
        Returns:
            Dict avec les résultats de validation
        """
        errors = []
        warnings = []
        
        # Vérifier la taille du fichier
        max_size = self.max_video_size if media_type == 'video' else self.max_file_size
        if file.size > max_size:
            size_mb = max_size / (1024 * 1024)
            errors.append(f"File size exceeds {size_mb}MB limit")
        
        # Vérifier le type MIME
        mime_type = file.content_type
        if media_type == 'video':
            if mime_type not in self.allowed_video_types:
                errors.append(f"Video type {mime_type} not allowed")
        else:
            if mime_type not in self.allowed_image_types:
                errors.append(f"Image type {mime_type} not allowed")
        
        # Vérifier les dimensions pour les images
        if mime_type.startswith('image/'):
            try:
                image = Image.open(file)
                width, height = image.size
                
                if width < self.min_image_width or height < self.min_image_height:
                    warnings.append(f"Image dimensions {width}x{height} are below minimum {self.min_image_width}x{self.min_image_height}")
                
                # Vérifier le ratio d'aspect pour les photos de profil
                if media_type == 'profile':
                    aspect_ratio = width / height
                    if aspect_ratio < 0.8 or aspect_ratio > 1.25:
                        warnings.append("Profile photo should be roughly square (1:1 ratio)")
                
            except Exception as e:
                errors.append(f"Invalid image file: {str(e)}")
        
        return {
            'valid': len(errors) == 0,
            'errors': errors,
            'warnings': warnings,
            'mime_type': mime_type,
            'file_size': file.size
        }
    
    def get_file_extension(self, filename: str) -> str:
        """Extrait l'extension du fichier"""
        return filename.split('.')[-1].lower() if '.' in filename else ''
    
    def upload_file(self, file: UploadedFile, profile_id: int, media_type: str, 
                   title: str = '', description: str = '', is_primary: bool = False,
                   is_private: bool = False) -> Dict[str, Any]:
        """
        Upload un fichier vers Supabase Storage
        
        Args:
            file: Fichier à uploader
            profile_id: ID du profil escort
            media_type: Type de média (profile, gallery, video, verification)
            title: Titre du média
            description: Description du média
            is_primary: Si c'est la photo principale
            is_private: Si le média est privé
            
        Returns:
            Dict avec les informations du fichier uploadé
        """
        try:
            # Valider le fichier
            validation = self.validate_file(file, media_type)
            if not validation['valid']:
                return {
                    'success': False,
                    'errors': validation['errors']
                }
            
            # Générer le chemin du fichier
            file_extension = self.get_file_extension(file.name)
            file_path = self.generate_file_path(profile_id, media_type, file_extension)
            
            # Préparer les métadonnées
            metadata = {
                'profile_id': str(profile_id),
                'media_type': media_type,
                'title': title,
                'description': description,
                'is_primary': str(is_primary),
                'is_private': str(is_private),
                'uploaded_at': datetime.now().isoformat()
            }
            
            # Upload vers Supabase
            file.file.seek(0)  # Reset file pointer
            response = self.client.storage.from_(self.bucket_name).upload(
                path=file_path,
                file=file.file,
                file_options={
                    'content-type': validation['mime_type'],
                    'metadata': metadata
                }
            )
            
            if response:
                # Générer l'URL publique
                public_url = self.client.storage.from_(self.bucket_name).get_public_url(file_path)
                
                # Obtenir les dimensions pour les images
                width, height = None, None
                if validation['mime_type'].startswith('image/'):
                    try:
                        file.file.seek(0)
                        image = Image.open(file.file)
                        width, height = image.size
                    except:
                        pass
                
                return {
                    'success': True,
                    'data': {
                        'supabase_path': file_path,
                        'supabase_url': public_url,
                        'file_name': file.name,
                        'file_size': file.size,
                        'mime_type': validation['mime_type'],
                        'width': width,
                        'height': height,
                        'title': title,
                        'description': description,
                        'is_primary': is_primary,
                        'is_private': is_private
                    },
                    'warnings': validation['warnings']
                }
            else:
                return {
                    'success': False,
                    'errors': ['Upload failed - no response from Supabase']
                }
                
        except Exception as e:
            return {
                'success': False,
                'errors': [f'Upload error: {str(e)}']
            }
    
    def delete_file(self, file_path: str) -> bool:
        """
        Supprime un fichier de Supabase Storage
        
        Args:
            file_path: Chemin du fichier à supprimer
            
        Returns:
            True si supprimé avec succès
        """
        try:
            response = self.client.storage.from_(self.bucket_name).remove([file_path])
            return True
        except Exception as e:
            print(f"❌ Erreur suppression fichier {file_path}: {e}")
            return False
    
    def get_signed_url(self, file_path: str, expires_in: int = 3600) -> Optional[str]:
        """
        Génère une URL signée pour accéder à un fichier privé
        
        Args:
            file_path: Chemin du fichier
            expires_in: Durée de validité en secondes
            
        Returns:
            URL signée ou None
        """
        try:
            response = self.client.storage.from_(self.bucket_name).create_signed_url(
                file_path, expires_in
            )
            return response.get('signedURL')
        except Exception as e:
            print(f"❌ Erreur génération URL signée: {e}")
            return None
    
    def list_files(self, profile_id: int, media_type: str = None) -> List[Dict[str, Any]]:
        """
        Liste les fichiers d'un profil
        
        Args:
            profile_id: ID du profil
            media_type: Type de média à filtrer
            
        Returns:
            Liste des fichiers
        """
        try:
            folder_path = f"profiles/{profile_id}/"
            if media_type:
                folder_path += f"{media_type}/"
            
            response = self.client.storage.from_(self.bucket_name).list(folder_path)
            return response or []
        except Exception as e:
            print(f"❌ Erreur listage fichiers: {e}")
            return []
    
    def create_thumbnail(self, file_path: str, width: int = 300, height: int = 300) -> Optional[str]:
        """
        Crée une miniature d'une image
        
        Args:
            file_path: Chemin du fichier original
            width: Largeur de la miniature
            height: Hauteur de la miniature
            
        Returns:
            URL de la miniature ou None
        """
        try:
            # Télécharger l'image originale
            response = self.client.storage.from_(self.bucket_name).download(file_path)
            
            # Créer la miniature
            image = Image.open(io.BytesIO(response))
            image.thumbnail((width, height), Image.Resampling.LANCZOS)
            
            # Sauvegarder la miniature
            thumbnail_path = file_path.replace('.', f'_thumb_{width}x{height}.')
            buffer = io.BytesIO()
            image.save(buffer, format='JPEG', quality=85)
            buffer.seek(0)
            
            # Upload la miniature
            self.client.storage.from_(self.bucket_name).upload(
                path=thumbnail_path,
                file=buffer,
                file_options={'content-type': 'image/jpeg'}
            )
            
            # Retourner l'URL publique
            return self.client.storage.from_(self.bucket_name).get_public_url(thumbnail_path)
            
        except Exception as e:
            print(f"❌ Erreur création miniature: {e}")
            return None


# Instance globale du service
media_service = SupabaseMediaService()