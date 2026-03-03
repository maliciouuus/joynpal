"""
Unicorn Media Model
Gestion des images et vidéos avec Supabase
"""
from django.db import models
from django.contrib.auth.models import User
from django.utils.translation import gettext_lazy as _
from django.utils import timezone
import uuid


class UnicornMedia(models.Model):
    """
    Modèle pour gérer les médias (images/vidéos) des profils escort
    """
    
    # Types de médias
    MEDIA_TYPES = [
        ('photo', 'Photo'),
        ('video', 'Video'),
    ]
    
    # Types de photos
    PHOTO_TYPES = [
        ('profile', 'Profile Photo'),
        ('gallery', 'Gallery Photo'),
        ('verification', 'Verification Photo'),
    ]
    
    # Types de vidéos
    VIDEO_TYPES = [
        ('intro', 'Introduction Video'),
        ('gallery', 'Gallery Video'),
    ]
    
    # Relation avec le profil
    profile = models.ForeignKey(
        'UnicornEscortProfile',
        on_delete=models.CASCADE,
        related_name='media_files'
    )
    
    # Type de média
    media_type = models.CharField(
        max_length=10,
        choices=MEDIA_TYPES,
        help_text="Type de média (photo/video)"
    )
    
    # Type spécifique
    photo_type = models.CharField(
        max_length=20,
        choices=PHOTO_TYPES,
        blank=True,
        null=True,
        help_text="Type de photo"
    )
    
    video_type = models.CharField(
        max_length=20,
        choices=VIDEO_TYPES,
        blank=True,
        null=True,
        help_text="Type de vidéo"
    )
    
    # Fichier Supabase
    supabase_path = models.CharField(
        max_length=500,
        help_text="Chemin du fichier dans Supabase Storage"
    )
    
    supabase_url = models.URLField(
        max_length=500,
        help_text="URL publique du fichier Supabase"
    )
    
    # Métadonnées du fichier
    file_name = models.CharField(
        max_length=255,
        help_text="Nom original du fichier"
    )
    
    file_size = models.IntegerField(
        blank=True,
        null=True,
        help_text="Taille du fichier en bytes"
    )
    
    mime_type = models.CharField(
        max_length=100,
        help_text="Type MIME du fichier"
    )
    
    # Dimensions (pour les images)
    width = models.IntegerField(
        blank=True,
        null=True,
        help_text="Largeur en pixels"
    )
    
    height = models.IntegerField(
        blank=True,
        null=True,
        help_text="Hauteur en pixels"
    )
    
    # Durée (pour les vidéos)
    duration = models.IntegerField(
        blank=True,
        null=True,
        help_text="Durée en secondes"
    )
    
    # Propriétés
    is_primary = models.BooleanField(
        default=False,
        help_text="Photo principale du profil"
    )
    
    is_private = models.BooleanField(
        default=False,
        help_text="Média privé (visible uniquement pour les clients VIP)"
    )
    
    is_verified = models.BooleanField(
        default=False,
        help_text="Média vérifié par l'administration"
    )
    
    is_active = models.BooleanField(
        default=True,
        help_text="Média actif et visible"
    )
    
    # Ordre d'affichage
    display_order = models.IntegerField(
        default=0,
        help_text="Ordre d'affichage dans la galerie"
    )
    
    # Métadonnées
    title = models.CharField(
        max_length=200,
        blank=True,
        help_text="Titre du média"
    )
    
    description = models.TextField(
        blank=True,
        help_text="Description du média"
    )
    
    tags = models.JSONField(
        default=list,
        blank=True,
        help_text="Tags associés au média"
    )
    
    # Timestamps
    created_at = models.DateTimeField(
        default=timezone.now,
        help_text="Date de création"
    )
    
    updated_at = models.DateTimeField(
        auto_now=True,
        help_text="Date de dernière modification"
    )
    
    # Upload info
    uploaded_by = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        help_text="Utilisateur qui a uploadé le média"
    )
    
    class Meta:
        db_table = 'main_unicornmedia'
        verbose_name = 'Unicorn Media'
        verbose_name_plural = 'Unicorn Media'
        ordering = ['display_order', '-created_at']
        indexes = [
            models.Index(fields=['profile', 'media_type']),
            models.Index(fields=['profile', 'is_primary']),
            models.Index(fields=['profile', 'is_active']),
            models.Index(fields=['media_type', 'photo_type']),
            models.Index(fields=['media_type', 'video_type']),
        ]
    
    def __str__(self):
        return f"{self.profile.escort_name} - {self.get_media_type_display()}"
    
    def get_thumbnail_url(self):
        """Génère l'URL de la miniature"""
        if self.media_type == 'photo':
            # Pour les images, on peut utiliser les transformations Supabase
            return f"{self.supabase_url}?width=300&height=300&resize=cover"
        return self.supabase_url
    
    def get_preview_url(self):
        """Génère l'URL de prévisualisation"""
        if self.media_type == 'photo':
            return f"{self.supabase_url}?width=800&height=600&resize=cover"
        return self.supabase_url
    
    def get_full_url(self):
        """Retourne l'URL complète"""
        return self.supabase_url
    
    def is_image(self):
        """Vérifie si c'est une image"""
        return self.media_type == 'photo'
    
    def is_video(self):
        """Vérifie si c'est une vidéo"""
        return self.media_type == 'video'
    
    def get_file_extension(self):
        """Retourne l'extension du fichier"""
        return self.file_name.split('.')[-1].lower() if '.' in self.file_name else ''
    
    def get_formatted_size(self):
        """Retourne la taille formatée"""
        if not self.file_size:
            return "Unknown size"
        
        size = float(self.file_size)
        for unit in ['B', 'KB', 'MB', 'GB']:
            if size < 1024.0:
                return f"{size:.1f} {unit}"
            size /= 1024.0
        return f"{size:.1f} TB"
    
    def get_formatted_duration(self):
        """Retourne la durée formatée (pour les vidéos)"""
        if not self.duration:
            return "Unknown duration"
        
        try:
            duration = int(self.duration)
            minutes = duration // 60
            seconds = duration % 60
            return f"{minutes}:{seconds:02d}"
        except (ValueError, TypeError):
            return "Invalid duration"
    
    def delete_from_storage(self):
        """Supprime le fichier du storage Supabase"""
        try:
            from main.supabase_s3_service import SupabaseStorageService
            storage = SupabaseStorageService()
            storage.delete_file(self.supabase_path)
            return True
        except Exception as e:
            print(f"❌ Erreur suppression fichier: {e}")
            return False
    
    def save(self, *args, **kwargs):
        # Si c'est la photo principale, désactiver les autres photos principales
        if self.is_primary and self.media_type == 'photo':
            UnicornMedia.objects.filter(
                profile=self.profile,
                media_type='photo',
                is_primary=True
            ).exclude(id=self.id).update(is_primary=False)
        
        super().save(*args, **kwargs)
    
    def delete(self, *args, **kwargs):
        # Supprimer le fichier du storage avant de supprimer l'objet
        self.delete_from_storage()
        super().delete(*args, **kwargs)


class MediaUploadSession(models.Model):
    """
    Session d'upload pour gérer les uploads en cours
    """
    
    profile = models.ForeignKey(
        'UnicornEscortProfile',
        on_delete=models.CASCADE,
        related_name='upload_sessions'
    )
    
    session_id = models.UUIDField(
        default=uuid.uuid4,
        unique=True,
        help_text="ID unique de la session"
    )
    
    file_name = models.CharField(
        max_length=255,
        help_text="Nom du fichier en cours d'upload"
    )
    
    file_size = models.IntegerField(
        help_text="Taille du fichier"
    )
    
    mime_type = models.CharField(
        max_length=100,
        help_text="Type MIME"
    )
    
    media_type = models.CharField(
        max_length=10,
        choices=UnicornMedia.MEDIA_TYPES,
        help_text="Type de média"
    )
    
    photo_type = models.CharField(
        max_length=20,
        choices=UnicornMedia.PHOTO_TYPES,
        blank=True,
        null=True
    )
    
    video_type = models.CharField(
        max_length=20,
        choices=UnicornMedia.VIDEO_TYPES,
        blank=True,
        null=True
    )
    
    is_primary = models.BooleanField(
        default=False
    )
    
    is_private = models.BooleanField(
        default=False
    )
    
    # Statut de l'upload
    STATUS_CHOICES = [
        ('pending', 'En attente'),
        ('uploading', 'Upload en cours'),
        ('processing', 'Traitement'),
        ('completed', 'Terminé'),
        ('failed', 'Échec'),
    ]
    
    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default='pending'
    )
    
    progress = models.IntegerField(
        default=0,
        help_text="Progression de l'upload (0-100)"
    )
    
    error_message = models.TextField(
        blank=True,
        help_text="Message d'erreur en cas d'échec"
    )
    
    supabase_path = models.CharField(
        max_length=500,
        blank=True,
        help_text="Chemin dans Supabase une fois uploadé"
    )
    
    created_at = models.DateTimeField(
        default=timezone.now
    )
    
    expires_at = models.DateTimeField(
        help_text="Date d'expiration de la session"
    )
    
    class Meta:
        db_table = 'main_mediauploadsession'
        verbose_name = 'Media Upload Session'
        verbose_name_plural = 'Media Upload Sessions'
        ordering = ['-created_at']
    
    def __str__(self):
        return f"Upload {self.file_name} - {self.status}"
    
    def is_expired(self):
        """Vérifie si la session a expiré"""
        return timezone.now() > self.expires_at
    
    def clean_expired_sessions():
        """Nettoie les sessions expirées"""
        MediaUploadSession.objects.filter(
            expires_at__lt=timezone.now()
        ).delete()
