import cv2
import numpy as np
from django.conf import settings
from django.core.files.base import ContentFile
import requests
import json
import os
from datetime import datetime, timedelta
from PIL import Image
import io
import hashlib

class VerificationService:
    """Service pour la vérification des profils et des médias"""
    
    # Configuration pour la détection de visage
    FACE_CASCADE = cv2.CascadeClassifier(cv2.data.haarcascades + 'haarcascade_frontalface_default.xml')
    
    # Configuration pour la détection NSFW
    NSFW_THRESHOLD = 0.8
    
    # Configuration pour la vérification des profils creator
    # Utilisation de getattr pour rendre les clés API optionnelles
    @classmethod
    def get_creator_platforms(cls):
        """Retourne la configuration des plateformes creator avec les clés API optionnelles"""
        return {
            'onlyfans': {
                'url_pattern': r'^https?://(?:www\.)?onlyfans\.com/[a-zA-Z0-9\-_]+$',
                'api_url': 'https://api.onlyfans.com/v1/users/',
                'headers': {'Authorization': getattr(settings, 'ONLYFANS_API_KEY', '')}
            },
            'mym': {
                'url_pattern': r'^https?://(?:www\.)?mym\.fans/[a-zA-Z0-9\-_]+$',
                'api_url': 'https://api.mym.fans/v1/creators/',
                'headers': {'Authorization': getattr(settings, 'MYM_API_KEY', '')}
            },
            'pornhub': {
                'url_pattern': r'^https?://(?:www\.)?pornhub\.com/model/[a-zA-Z0-9\-_]+$',
                'api_url': 'https://api.pornhub.com/model/',
                'headers': {'Authorization': getattr(settings, 'PORNHUB_API_KEY', '')}
            }
        }
    
    @classmethod
    def verify_identity_photo(cls, photo_file):
        """Vérifie une photo d'identité"""
        try:
            # Convertir l'image en format OpenCV
            img_array = np.frombuffer(photo_file.read(), np.uint8)
            img = cv2.imdecode(img_array, cv2.IMREAD_COLOR)
            
            # Détecter les visages
            gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
            faces = cls.FACE_CASCADE.detectMultiScale(gray, 1.3, 5)
            
            # Vérifier qu'il y a exactement un visage
            if len(faces) != 1:
                return False, "La photo doit contenir exactement un visage"
            
            # Vérifier la taille du visage (doit occuper au moins 20% de l'image)
            face_area = faces[0][2] * faces[0][3]  # w * h
            img_area = img.shape[0] * img.shape[1]  # H * W
            if face_area / img_area < 0.2:
                return False, "Le visage doit être plus visible dans la photo"
            
            return True, "Photo d'identité valide"
            
        except Exception as e:
            return False, f"Erreur lors de la vérification : {str(e)}"
    
    @classmethod
    def verify_profile_photo(cls, photo_file):
        """Vérifie une photo de profil"""
        try:
            # Vérifier la présence de visage
            img_array = np.frombuffer(photo_file.read(), np.uint8)
            img = cv2.imdecode(img_array, cv2.IMREAD_COLOR)
            
            # Détecter les visages
            gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
            faces = cls.FACE_CASCADE.detectMultiScale(gray, 1.3, 5)
            
            # Au moins un visage doit être visible
            if len(faces) == 0:
                return False, "La photo doit montrer au moins un visage"
            
            # Vérifier le contenu NSFW
            if cls.is_nsfw(img):
                return False, "La photo de profil ne doit pas contenir de contenu explicite"
            
            return True, "Photo de profil valide"
            
        except Exception as e:
            return False, f"Erreur lors de la vérification : {str(e)}"
    
    @classmethod
    def verify_gallery_photo(cls, photo_file):
        """Vérifie une photo de galerie"""
        try:
            # Vérifier la qualité de l'image
            img = Image.open(photo_file)
            
            # Vérifier les dimensions minimales
            if img.width < 800 or img.height < 800:
                return False, "La photo doit faire au moins 800x800 pixels"
            
            # Vérifier le ratio
            ratio = img.width / img.height
            if ratio < 0.5 or ratio > 2:
                return False, "Le ratio de la photo doit être entre 1:2 et 2:1"
            
            # Vérifier la taille du fichier
            if photo_file.size > 10 * 1024 * 1024:  # 10MB
                return False, "La photo ne doit pas dépasser 10MB"
            
            return True, "Photo de galerie valide"
            
        except Exception as e:
            return False, f"Erreur lors de la vérification : {str(e)}"
    
    @classmethod
    def verify_creator_profile(cls, platform, profile_url):
        """Vérifie un profil creator (OnlyFans, MYM, Pornhub)"""
        try:
            platforms = cls.get_creator_platforms()
            platform_config = platforms.get(platform.lower())
            if not platform_config:
                return False, f"Plateforme {platform} non supportée"
            
            # Vérifier le format de l'URL
            import re
            if not re.match(platform_config['url_pattern'], profile_url):
                return False, "Format d'URL invalide"
            
            # Extraire l'username
            username = profile_url.split('/')[-1]
            
            # Vérifier si la clé API est configurée
            api_key = platform_config['headers'].get('Authorization', '')
            if not api_key:
                # Si pas de clé API, on valide juste le format de l'URL
                return True, "Format d'URL valide (vérification API non disponible)"
            
            # Vérifier le profil via l'API
            response = requests.get(
                f"{platform_config['api_url']}{username}",
                headers=platform_config['headers']
            )
            
            if response.status_code != 200:
                return False, "Profil non trouvé ou inaccessible"
            
            data = response.json()
            
            # Vérifier que le profil est actif et vérifié
            if not data.get('is_active') or not data.get('is_verified'):
                return False, "Le profil doit être actif et vérifié"
            
            return True, "Profil creator valide"
            
        except Exception as e:
            return False, f"Erreur lors de la vérification : {str(e)}"
    
    @classmethod
    def is_nsfw(cls, img):
        """Détecte si une image contient du contenu NSFW"""
        try:
            # Utiliser un modèle de détection NSFW (à implémenter selon vos besoins)
            # Ici, on utilise une implémentation simplifiée
            return False
            
        except Exception as e:
            print(f"Error detecting NSFW: {e}")
            return True  # Par sécurité
    
    @classmethod
    def generate_verification_code(cls):
        """Génère un code de vérification unique"""
        return hashlib.sha256(
            f"{datetime.now().timestamp()}{os.urandom(32)}".encode()
        ).hexdigest()[:8].upper()
    
    @classmethod
    def verify_video(cls, video_file):
        """Vérifie une vidéo"""
        try:
            # Créer un fichier temporaire
            temp_path = os.path.join(settings.MEDIA_ROOT, 'temp', video_file.name)
            os.makedirs(os.path.dirname(temp_path), exist_ok=True)
            
            with open(temp_path, 'wb+') as f:
                for chunk in video_file.chunks():
                    f.write(chunk)
            
            # Vérifier la durée
            cap = cv2.VideoCapture(temp_path)
            duration = int(cap.get(cv2.CAP_PROP_FRAME_COUNT) / cap.get(cv2.CAP_PROP_FPS))
            
            if duration > 300:  # 5 minutes
                return False, "La vidéo ne doit pas dépasser 5 minutes"
            
            # Vérifier la résolution
            width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
            height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
            
            if width < 720 or height < 720:
                return False, "La vidéo doit être en HD (minimum 720p)"
            
            # Nettoyer
            cap.release()
            os.remove(temp_path)
            
            return True, "Vidéo valide"
            
        except Exception as e:
            return False, f"Erreur lors de la vérification : {str(e)}" 