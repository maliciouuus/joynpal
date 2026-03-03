"""
📧 Notification Service - Multilingual Email Notifications
Service d'envoi d'emails multilingues pour la modération
"""
from django.template.loader import render_to_string
from django.conf import settings
from django.utils import translation
import json
import os
import logging

logger = logging.getLogger(__name__)

from main.services.email_service import send_mail_async


class NotificationService:
    """
    📧 Service de notifications multilingues
    Utilise le système de traduction JSON existant
    """
    
    # Langues supportées
    SUPPORTED_LANGUAGES = ['en', 'fr', 'ru', 'he', 'ar', 'es', 'de', 'it', 'pt']
    
    # Fallback si langue pas trouvée
    DEFAULT_LANGUAGE = 'en'
    
    @classmethod
    def get_user_language(cls, profile):
        """
        🌍 Retourne toujours English (en)
        Simplification : on envoie tous les emails en anglais
        """
        return cls.DEFAULT_LANGUAGE  # Toujours 'en'
    
    @classmethod
    def load_email_template(cls, template_name, language):
        """
        📄 Charge un template d'email JSON
        
        Args:
            template_name: Nom du template (ex: 'profile_approved')
            language: Code langue (ex: 'fr')
        
        Returns:
            dict avec les clés du template
        """
        template_path = os.path.join(
            settings.BASE_DIR,
            'translations',
            'emails',
            'moderation',
            template_name,
            f'{language}.json'
        )
        
        # Si le fichier n'existe pas, fallback sur EN
        if not os.path.exists(template_path):
            logger.warning(f"⚠️ Template not found: {template_path}, falling back to EN")
            template_path = os.path.join(
                settings.BASE_DIR,
                'translations',
                'emails',
                'moderation',
                template_name,
                f'{cls.DEFAULT_LANGUAGE}.json'
            )
        
        try:
            with open(template_path, 'r', encoding='utf-8') as f:
                return json.load(f)
        except FileNotFoundError:
            logger.error(f"❌ Template not found: {template_path}")
            return cls._get_fallback_template(template_name)
        except json.JSONDecodeError as e:
            logger.error(f"❌ Invalid JSON in template {template_path}: {str(e)}")
            return cls._get_fallback_template(template_name)
    
    @classmethod
    def _get_fallback_template(cls, template_name):
        """
        🆘 Template de fallback si le JSON n'existe pas
        """
        fallback_templates = {
            'profile_pending_review': {
                'subject': '🔍 Profile Under Review',
                'greeting': 'Hello {{name}},',
                'body': 'Your profile changes are currently under review. You will receive a notification once your profile is approved.',
                'cta': 'View My Profile',
                'footer': 'The FuckNRoses Team'
            },
            'profile_approved': {
                'subject': '🎉 Profile Approved!',
                'greeting': 'Hello {{name}},',
                'body': 'Great news! Your profile has been approved and is now visible to all clients.',
                'cta': 'View My Profile',
                'footer': 'The FuckNRoses Team'
            },
            'profile_rejected': {
                'subject': '⚠️ Profile Changes Rejected',
                'greeting': 'Hello {{name}},',
                'body': 'Unfortunately, we could not approve the following changes: {{reason}}',
                'cta': 'Edit My Profile',
                'footer': 'The FuckNRoses Team'
            },
            'profile_auto_approved': {
                'subject': '✅ Profile Updated Successfully',
                'greeting': 'Hello {{name}},',
                'body': 'Your profile has been updated successfully and is now live!',
                'cta': 'View My Profile',
                'footer': 'The FuckNRoses Team'
            }
        }
        return fallback_templates.get(template_name, {
            'subject': 'FuckNRoses Notification',
            'body': 'You have a new notification.',
            'footer': 'The FuckNRoses Team'
        })
    
    @classmethod
    def send_email(cls, to_email, subject, body, profile_url=None):
        """
        📤 Envoie un email
        """
        try:
            # Construire le corps de l'email HTML
            html_body = f"""
            <html>
            <body style="font-family: Arial, sans-serif; max-width: 600px; margin: 0 auto; padding: 20px;">
                <div style="background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); padding: 30px; border-radius: 10px 10px 0 0; text-align: center;">
                    <h1 style="color: white; margin: 0; font-size: 28px;">💋 FuckNRoses</h1>
                </div>
                <div style="background: white; padding: 40px; border: 1px solid #e0e0e0; border-top: none; border-radius: 0 0 10px 10px;">
                    {body}
                    {f'<div style="text-align: center; margin-top: 30px;"><a href="{profile_url}" style="background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); color: white; padding: 12px 30px; text-decoration: none; border-radius: 5px; display: inline-block;">View Profile</a></div>' if profile_url else ''}
                </div>
                <div style="text-align: center; padding: 20px; color: #666; font-size: 12px;">
                    <p>© 2024 FuckNRoses - World's Best Escort Directory</p>
                </div>
            </body>
            </html>
            """
            
            send_mail_async(
                subject=subject,
                message=body,  # Plain text fallback
                from_email=settings.DEFAULT_FROM_EMAIL,
                recipient_list=[to_email],
                html_message=html_body,
                fail_silently=False,
            )
            logger.info(f"✅ Email sent to {to_email}: {subject}")
        except Exception as e:
            logger.error(f"❌ Failed to send email to {to_email}: {str(e)}")
    
    @classmethod
    def send_change_pending_review(cls, change_request):
        """
        📧 Envoie un email "Changements en attente de review"
        """
        profile = change_request.profile
        language = cls.get_user_language(profile)
        
        # Charger le template
        template = cls.load_email_template('profile_pending_review', language)
        
        # Construire le sujet et le corps
        name = profile.escort_name
        subject = template.get('subject', '🔍 Profile Under Review')
        greeting = template.get('greeting', 'Hello {{name}},').replace('{{name}}', name)
        body_text = template.get('body', 'Your profile changes are currently under review.')
        
        # Détails des changements
        change_details = cls._format_change_details(change_request, language)
        
        body = f"""
        <p style="font-size: 16px; color: #333;">{greeting}</p>
        <p style="font-size: 14px; color: #555; line-height: 1.6;">{body_text}</p>
        <div style="background: #f8f9fa; padding: 20px; border-radius: 5px; margin: 20px 0;">
            <h3 style="margin-top: 0; color: #667eea;">📝 Changes Pending Review:</h3>
            {change_details}
        </div>
        <p style="font-size: 14px; color: #555;">⏱️ Estimated review time: 2-4 hours</p>
        <p style="font-size: 14px; color: #777; margin-top: 30px;">{template.get('footer', 'The FuckNRoses Team')}</p>
        """
        
        # Email du user
        user_email = profile.user.email if hasattr(profile, 'user') and profile.user else None
        if user_email:
            profile_url = f"{settings.SITE_URL}/profile/{profile.slug}/"
            cls.send_email(user_email, subject, body, profile_url)
    
    @classmethod
    def send_change_approved(cls, change_request):
        """
        📧 Envoie un email "Changements approuvés"
        """
        profile = change_request.profile
        language = cls.get_user_language(profile)
        
        template = cls.load_email_template('profile_approved', language)
        
        name = profile.escort_name
        subject = template.get('subject', '🎉 Profile Approved!')
        greeting = template.get('greeting', 'Hello {{name}},').replace('{{name}}', name)
        body_text = template.get('body', 'Your profile has been approved!')
        
        change_details = cls._format_change_details(change_request, language)
        
        body = f"""
        <p style="font-size: 16px; color: #333;">{greeting}</p>
        <p style="font-size: 14px; color: #555; line-height: 1.6;">🎉 {body_text}</p>
        <div style="background: #f0fdf4; padding: 20px; border-radius: 5px; margin: 20px 0; border-left: 4px solid #22c55e;">
            <h3 style="margin-top: 0; color: #16a34a;">✅ Approved Changes:</h3>
            {change_details}
        </div>
        <p style="font-size: 14px; color: #777; margin-top: 30px;">{template.get('footer', 'The FuckNRoses Team')}</p>
        """
        
        user_email = profile.user_profile.user.email if hasattr(profile, 'user_profile') else None
        if user_email:
            profile_url = f"{settings.SITE_URL}/profile/{profile.slug}/"
            cls.send_email(user_email, subject, body, profile_url)
    
    @classmethod
    def send_change_rejected(cls, change_request):
        """
        📧 Envoie un email "Changements rejetés"
        """
        profile = change_request.profile
        language = cls.get_user_language(profile)
        
        template = cls.load_email_template('profile_rejected', language)
        
        name = profile.escort_name
        subject = template.get('subject', '⚠️ Profile Changes Rejected')
        greeting = template.get('greeting', 'Hello {{name}},').replace('{{name}}', name)
        body_text = template.get('body', 'Unfortunately, we could not approve your changes.')
        body_text = body_text.replace('{{reason}}', change_request.rejection_reason)
        
        change_details = cls._format_change_details(change_request, language)
        
        body = f"""
        <p style="font-size: 16px; color: #333;">{greeting}</p>
        <p style="font-size: 14px; color: #555; line-height: 1.6;">{body_text}</p>
        <div style="background: #fef2f2; padding: 20px; border-radius: 5px; margin: 20px 0; border-left: 4px solid #ef4444;">
            <h3 style="margin-top: 0; color: #dc2626;">❌ Rejected Changes:</h3>
            {change_details}
            <p style="margin-top: 15px; color: #dc2626;"><strong>Reason:</strong> {change_request.rejection_reason}</p>
        </div>
        <p style="font-size: 14px; color: #555;">Please make the necessary corrections and resubmit your changes.</p>
        <p style="font-size: 14px; color: #777; margin-top: 30px;">{template.get('footer', 'The FuckNRoses Team')}</p>
        """
        
        user_email = profile.user_profile.user.email if hasattr(profile, 'user_profile') else None
        if user_email:
            profile_url = f"{settings.SITE_URL}/profile/{profile.slug}/edit/"
            cls.send_email(user_email, subject, body, profile_url)
    
    @classmethod
    def send_change_auto_approved(cls, change_request):
        """
        📧 Envoie un email "Changements auto-approuvés"
        """
        profile = change_request.profile
        language = cls.get_user_language(profile)
        
        template = cls.load_email_template('profile_auto_approved', language)
        
        name = profile.escort_name
        subject = template.get('subject', '✅ Profile Updated Successfully')
        greeting = template.get('greeting', 'Hello {{name}},').replace('{{name}}', name)
        body_text = template.get('body', 'Your profile has been updated successfully!')
        
        change_details = cls._format_change_details(change_request, language)
        
        body = f"""
        <p style="font-size: 16px; color: #333;">{greeting}</p>
        <p style="font-size: 14px; color: #555; line-height: 1.6;">✅ {body_text}</p>
        <div style="background: #f0f9ff; padding: 20px; border-radius: 5px; margin: 20px 0; border-left: 4px solid #3b82f6;">
            <h3 style="margin-top: 0; color: #2563eb;">📝 Updated:</h3>
            {change_details}
        </div>
        <p style="font-size: 14px; color: #777; margin-top: 30px;">{template.get('footer', 'The FuckNRoses Team')}</p>
        """
        
        user_email = profile.user_profile.user.email if hasattr(profile, 'user_profile') else None
        if user_email:
            profile_url = f"{settings.SITE_URL}/profile/{profile.slug}/"
            cls.send_email(user_email, subject, body, profile_url)
    
    @classmethod
    def _format_change_details(cls, change_request, language):
        """
        📋 Formate les détails d'un changement en HTML
        """
        change_type_labels = {
            'en': {
                'PHOTO_ADD': '📸 Photo Added',
                'PHOTO_DELETE': '📸 Photo Deleted',
                'PHOTO_REPLACE': '📸 Photo Replaced',
                'VERIFICATION_PHOTO': '✅ Verification Photo',
                'INFO_UPDATE': '📝 Profile Info Updated',
                'LOCATION_CHANGE': '📍 Location Changed',
                'SERVICE_UPDATE': '💼 Services Updated',
                'PRICING_UPDATE': '💰 Pricing Updated',
                'AVAILABILITY_UPDATE': '📅 Availability Updated',
                'CONTACT_UPDATE': '📞 Contact Info Updated',
                'ABOUT_ME_UPDATE': '✍️ About Me Updated',
            },
            'fr': {
                'PHOTO_ADD': '📸 Photo Ajoutée',
                'PHOTO_DELETE': '📸 Photo Supprimée',
                'PHOTO_REPLACE': '📸 Photo Remplacée',
                'VERIFICATION_PHOTO': '✅ Photo de Vérification',
                'INFO_UPDATE': '📝 Infos du Profil Mises à Jour',
                'LOCATION_CHANGE': '📍 Localisation Changée',
                'SERVICE_UPDATE': '💼 Services Mis à Jour',
                'PRICING_UPDATE': '💰 Tarifs Mis à Jour',
                'AVAILABILITY_UPDATE': '📅 Disponibilité Mise à Jour',
                'CONTACT_UPDATE': '📞 Infos de Contact Mises à Jour',
                'ABOUT_ME_UPDATE': '✍️ À Propos Mis à Jour',
            },
            'ru': {
                'PHOTO_ADD': '📸 Фото добавлено',
                'PHOTO_DELETE': '📸 Фото удалено',
                'PHOTO_REPLACE': '📸 Фото заменено',
                'VERIFICATION_PHOTO': '✅ Фото верификации',
                'INFO_UPDATE': '📝 Информация обновлена',
                'LOCATION_CHANGE': '📍 Местоположение изменено',
                'SERVICE_UPDATE': '💼 Услуги обновлены',
                'PRICING_UPDATE': '💰 Цены обновлены',
                'AVAILABILITY_UPDATE': '📅 Доступность обновлена',
                'CONTACT_UPDATE': '📞 Контакты обновлены',
                'ABOUT_ME_UPDATE': '✍️ О себе обновлено',
            }
        }
        
        labels = change_type_labels.get(language, change_type_labels['en'])
        label = labels.get(change_request.change_type, change_request.get_change_type_display())
        
        return f"<p style='margin: 5px 0; color: #333;'>• {label}</p>"

