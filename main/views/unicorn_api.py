"""
🦄 Unicorn API Views - Startup Billionaire Level
API endpoints pour les formulaires Vue.js
"""
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_http_methods
from django.contrib.auth.decorators import login_required
from django.utils.decorators import method_decorator
from django.views import View
import json

from ..models import UnicornEscortProfile, UnicornContactInfo, UnicornServices, UnicornPricing, UnicornAvailability, UnicornLanguages, UnicornCreator
from main.models.unicorn import UnicornMedia

class UnicornAPIView(View):
    """
    🦄 API View pour les profils Unicorn
    Endpoints REST pour Vue.js
    """
    
    @method_decorator(login_required)
    @method_decorator(csrf_exempt)
    def dispatch(self, *args, **kwargs):
        return super().dispatch(*args, **kwargs)
    
    def get(self, request):
        """Récupérer le profil de l'utilisateur"""
        try:
            print(f"🔍 Loading profile for user: {request.user.username}")
            unicorn_profile = request.user.unicorn_profile
            print(f"✅ Profile found: {unicorn_profile.id}")
            
            # Récupérer les données des modules liés
            contact_info = getattr(unicorn_profile, 'contact_info', None)
            services = getattr(unicorn_profile, 'services', None)
            pricing = getattr(unicorn_profile, 'pricing', None)
            availability = getattr(unicorn_profile, 'availability', None)
            languages = getattr(unicorn_profile, 'languages', None)
            creator_platforms = getattr(unicorn_profile, 'creator_platforms', None)
            location = getattr(unicorn_profile, 'location', None)
            
            # Debug: Log verification status
            print(f"🔍 Profile verification status: verified_id={unicorn_profile.verified_id}, creator_certified={unicorn_profile.creator_certified}")
            
            data = {
                'success': True,
                'profile': {
                    'id': unicorn_profile.id,
                    'escort_name': unicorn_profile.escort_name,
                    'gender': unicorn_profile.gender,
                    'age': unicorn_profile.age,
                    'ethnicity': unicorn_profile.ethnicity,
                    'nationality': unicorn_profile.nationality,
                    'hair_color': unicorn_profile.hair_color,
                    'hair_length': unicorn_profile.hair_length,
                    'eye_color': unicorn_profile.eye_color,
                    'height': unicorn_profile.height,
                    'weight': unicorn_profile.weight,
                    'bust_type': unicorn_profile.bust_type,
                    'verified_id': unicorn_profile.verified_id,
                    'creator_certified': unicorn_profile.creator_certified,
                    'pubic_hair': unicorn_profile.pubic_hair,
                    'has_tattoos': unicorn_profile.has_tattoos,
                    'has_piercings': unicorn_profile.has_piercings,
                    'country': unicorn_profile.country,
                    'city': unicorn_profile.city,
                    'about_me': unicorn_profile.about_me,
                    'is_complete': unicorn_profile.is_complete,
                    'is_active': unicorn_profile.is_active,
                },
                'contact_info': {
                    'country_code': contact_info.country_code if contact_info else '+972',
                    'phone': contact_info.phone if contact_info else '',
                    'whatsapp': contact_info.whatsapp if contact_info else False,
                    'viber': contact_info.viber if contact_info else False,
                    'telegram': contact_info.telegram if contact_info else False,
                    'line': contact_info.line if contact_info else False,
                    'wechat': contact_info.wechat if contact_info else False,
                    'snapchat': contact_info.snapchat if contact_info else False,
                    'telegram_id': contact_info.telegram_id if contact_info else '',
                    'line_id': contact_info.line_id if contact_info else '',
                    'wechat_id': contact_info.wechat_id if contact_info else '',
                    'snapchat_id': contact_info.snapchat_id if contact_info else '',
                    'website': contact_info.website if contact_info else '',
                } if contact_info else {},
                'services': {
                    # 🎯 ORIENTATION & TARGET CLIENTS
                    'orientation': services.orientation if services else '',
                    'service_for_men': services.service_for_men if services else True,
                    'service_for_women': services.service_for_women if services else False,
                    'service_for_couples': services.service_for_couples if services else False,
                    'service_for_trans': services.service_for_trans if services else False,
                    'service_for_gays': services.service_for_gays if services else False,
                    'service_for_groups': services.service_for_groups if services else False,
                    
                    # 💋 ORAL SERVICES
                    'service_oral_with_condom': services.service_oral_with_condom if services else False,
                    'service_oral_without_condom': services.service_oral_without_condom if services else False,
                    'service_deep_throat': services.service_deep_throat if services else False,
                    'service_cum_in_mouth': services.service_cum_in_mouth if services else False,
                    'service_cum_on_face': services.service_cum_on_face if services else False,
                    'service_cum_on_body': services.service_cum_on_body if services else False,
                    'service_swallow': services.service_swallow if services else False,
                    'service_french_kissing': services.service_french_kissing if services else False,
                    'service_69_position': services.service_69_position if services else False,
                    # 🍑 ANAL SERVICES
                    'service_anal_with_condom': services.service_anal_with_condom if services else False,
                    'service_anal_without_condom': services.service_anal_without_condom if services else False,
                    'service_anal_rimming': services.service_anal_rimming if services else False,
                    'service_finger_ass': services.service_finger_ass if services else False,
                    'service_toys_ass': services.service_toys_ass if services else False,
                    # 🎭 ROLE PLAY & EXPERIENCES
                    'service_girlfriend_experience': services.service_girlfriend_experience if services else False,
                    'service_pornstar_experience': services.service_pornstar_experience if services else False,
                    'service_roleplay': services.service_roleplay if services else False,
                    # 🔞 SPECIALTY SERVICES
                    'service_domination': services.service_domination if services else False,
                    'service_submission': services.service_submission if services else False,
                    'service_bondage': services.service_bondage if services else False,
                    'service_spanking': services.service_spanking if services else False,
                    'service_rough_sex': services.service_rough_sex if services else False,
                    'service_gentle_lovemaking': services.service_gentle_lovemaking if services else False,
                    # 👥 GROUP SERVICES
                    'service_couples': services.service_couples if services else False,
                    'service_threesome_ffm': services.service_threesome_ffm if services else False,
                    'service_threesome_mfm': services.service_threesome_mfm if services else False,
                    'service_group_sex': services.service_group_sex if services else False,
                    # 🎨 FETISH & SPECIAL INTERESTS
                    'service_foot_fetish': services.service_foot_fetish if services else False,
                    'service_lingerie_fetish': services.service_lingerie_fetish if services else False,
                    'service_high_heels': services.service_high_heels if services else False,
                    'service_stockings': services.service_stockings if services else False,
                    'service_leather': services.service_leather if services else False,
                    'service_latex': services.service_latex if services else False,
                    'service_uniform_fetish': services.service_uniform_fetish if services else False,
                    # 💦 WATER SPORTS
                    'service_golden_shower_give': services.service_golden_shower_give if services else False,
                    'service_golden_shower_receive': services.service_golden_shower_receive if services else False,
                    'service_squirting': services.service_squirting if services else False,
                    # 🎪 SHOW & PERFORMANCE
                    'service_striptease': services.service_striptease if services else False,
                    'service_lapdance': services.service_lapdance if services else False,
                    'service_erotic_massage': services.service_erotic_massage if services else False,
                    'service_sensual_massage': services.service_sensual_massage if services else False,
                    'service_dancing': services.service_dancing if services else False,
                    'service_singing': services.service_singing if services else False,
                    # 🔧 TOYS & ACCESSORIES
                    'service_sex_toys': services.service_sex_toys if services else False,
                } if services else {},
                'pricing': {
                    'currency': pricing.currency if pricing else 'Roses',
                    'service_type_incall': bool(pricing.service_type_incall) if pricing else True,
                    'service_type_outcall': bool(pricing.service_type_outcall) if pricing else True,
                    'incall_30min': pricing.incall_30min or '' if pricing else '',
                    'incall_1hour': pricing.incall_1hour or '' if pricing else '',
                    'incall_2hours': pricing.incall_2hours or '' if pricing else '',
                    'incall_3hours': pricing.incall_3hours or '' if pricing else '',
                    'incall_6hours': pricing.incall_6hours or '' if pricing else '',
                    'incall_12hours': pricing.incall_12hours or '' if pricing else '',
                    'incall_24hours': pricing.incall_24hours or '' if pricing else '',
                    'outcall_30min': pricing.outcall_30min or '' if pricing else '',
                    'outcall_1hour': pricing.outcall_1hour or '' if pricing else '',
                    'outcall_2hours': pricing.outcall_2hours or '' if pricing else '',
                    'outcall_3hours': pricing.outcall_3hours or '' if pricing else '',
                    'outcall_6hours': pricing.outcall_6hours or '' if pricing else '',
                    'outcall_12hours': pricing.outcall_12hours or '' if pricing else '',
                    'outcall_24hours': pricing.outcall_24hours or '' if pricing else '',
                } if pricing else {},
                'availability': {
                    'language_1': availability.language_1 if availability else '',
                    'language_1_level': availability.language_1_level if availability else '',
                    'language_2': availability.language_2 if availability else '',
                    'language_2_level': availability.language_2_level if availability else '',
                } if availability else {},
                'languages': {
                    'language_1': languages.language_1 if languages else '',
                    'language_1_level': languages.language_1_level if languages else '',
                    'language_2': languages.language_2 if languages else '',
                    'language_2_level': languages.language_2_level if languages else '',
                } if languages else {},
                'creator_platforms': {
                    'onlyfans': creator_platforms.onlyfans_url if creator_platforms else '',
                    'mym': creator_platforms.mym_url if creator_platforms else '',
                    'pornhub': creator_platforms.pornhub_url if creator_platforms else '',
                },
                'location': {
                    'country': location.country.id if location and location.country else None,
                    'city': location.city.id if location and location.city else None,
                    'district_1': location.district_1.code if location and location.district_1 else '',
                    'district_2': location.district_2.code if location and location.district_2 else '',
                },
            }
            
            # Charger les médias
            print(f"📸 Loading media for profile: {unicorn_profile.id}")
            media_files = UnicornMedia.objects.filter(
                profile=unicorn_profile,
                is_active=True
            ).order_by('display_order', '-created_at')
            
            print(f"📸 Found {media_files.count()} media files")
            
            # Organiser par type
            media_data = {
                'gallery_photos': [],
                'videos': [],
                'verification_photo': None
            }
            
            for media in media_files:
                media_dict = {
                    'id': media.id,
                    'media_type': media.media_type,
                    'photo_type': media.photo_type,
                    'video_type': media.video_type,
                    'supabase_url': media.supabase_url,
                    'file_name': media.file_name,
                    'file_size': media.file_size,
                    'get_formatted_size': media.get_formatted_size(),
                    'title': media.title,
                    'description': media.description,
                    'is_verified': media.is_verified,
                    'display_order': media.display_order,
                    'created_at': media.created_at.isoformat(),
                    'width': media.width,
                    'height': media.height,
                    'duration': media.duration,
                    'get_formatted_duration': media.get_formatted_duration() if media.duration else None,
                }
                
                # Organiser par type
                if media.media_type == 'photo':
                    if media.photo_type == 'gallery':
                        media_data['gallery_photos'].append(media_dict)
                    elif media.photo_type == 'verification':
                        media_data['verification_photo'] = media_dict
                elif media.media_type == 'video':
                    media_data['videos'].append(media_dict)
            
            data['media'] = media_data
            print(f"📸 Media loaded: {len(media_data['gallery_photos'])} photos, {len(media_data['videos'])} videos")
            
            return JsonResponse(data)
            
        except UnicornEscortProfile.DoesNotExist:
            print(f"⚠️ No profile found for user: {request.user.username}")
            return JsonResponse({
                'success': True,
                'profile': None,
                'message': 'No profile found'
            })
        except Exception as e:
            return JsonResponse({
                'success': False,
                'error': str(e)
            }, status=500)
    
    def post(self, request):
        """Sauvegarder ou créer le profil"""
        try:
            data = json.loads(request.body)
            
            # Récupérer ou créer le profil principal
            unicorn_profile, created = UnicornEscortProfile.objects.get_or_create(
                user=request.user,
                defaults={
                    'escort_name': data.get('escort_name', ''),
                    'gender': data.get('gender', 'female'),
                    'age': data.get('age', 18),
                    'ethnicity': data.get('ethnicity', ''),
                    'nationality': data.get('nationality', ''),
                    'eye_color': data.get('eye_color', ''),
                    'bust_type': data.get('bust_type', ''),
                    'pubic_hair': data.get('pubic_hair', ''),
                    'has_tattoos': data.get('has_tattoos', False),
                    'has_piercings': data.get('has_piercings', False),
                    'country': data.get('country', 'Israel'),
                    'city': data.get('city', 'Tel Aviv'),
                    'about_me': data.get('about_me', ''),
                }
            )
            
            if not created:
                # Mettre à jour le profil existant
                unicorn_profile.escort_name = data.get('escort_name', unicorn_profile.escort_name)
                unicorn_profile.gender = data.get('gender', unicorn_profile.gender)
                unicorn_profile.age = data.get('age', unicorn_profile.age)
                unicorn_profile.ethnicity = data.get('ethnicity', unicorn_profile.ethnicity)
                unicorn_profile.nationality = data.get('nationality', unicorn_profile.nationality)
                unicorn_profile.eye_color = data.get('eye_color', unicorn_profile.eye_color)
                unicorn_profile.bust_type = data.get('bust_type', unicorn_profile.bust_type)
                unicorn_profile.pubic_hair = data.get('pubic_hair', unicorn_profile.pubic_hair)
                unicorn_profile.has_tattoos = data.get('has_tattoos', unicorn_profile.has_tattoos)
                unicorn_profile.has_piercings = data.get('has_piercings', unicorn_profile.has_piercings)
                unicorn_profile.country = data.get('country', unicorn_profile.country)
                unicorn_profile.city = data.get('city', unicorn_profile.city)
                unicorn_profile.about_me = data.get('about_me', unicorn_profile.about_me)
                unicorn_profile.save()
            
            # Sauvegarder les informations de contact
            contact_info, created = UnicornContactInfo.objects.get_or_create(
                profile=unicorn_profile,
                defaults={
                    'country_code': data.get('country_code', '+972'),
                    'phone': data.get('phone', ''),
                    'whatsapp': data.get('whatsapp', False),
                    'viber': data.get('viber', False),
                    'telegram': data.get('telegram', False),
                    'line': data.get('line', False),
                    'wechat': data.get('wechat', False),
                    'snapchat': data.get('snapchat', False),
                    'telegram_id': data.get('telegram_id', ''),
                    'line_id': data.get('line_id', ''),
                    'wechat_id': data.get('wechat_id', ''),
                    'snapchat_id': data.get('snapchat_id', ''),
                    'website': data.get('website', ''),
                }
            )
            
            if not created:
                contact_info.country_code = data.get('country_code', contact_info.country_code)
                contact_info.phone = data.get('phone', contact_info.phone)
                contact_info.whatsapp = data.get('whatsapp', contact_info.whatsapp)
                contact_info.viber = data.get('viber', contact_info.viber)
                contact_info.telegram = data.get('telegram', contact_info.telegram)
                contact_info.line = data.get('line', contact_info.line)
                contact_info.wechat = data.get('wechat', contact_info.wechat)
                contact_info.snapchat = data.get('snapchat', contact_info.snapchat)
                contact_info.telegram_id = data.get('telegram_id', contact_info.telegram_id)
                contact_info.line_id = data.get('line_id', contact_info.line_id)
                contact_info.wechat_id = data.get('wechat_id', contact_info.wechat_id)
                contact_info.snapchat_id = data.get('snapchat_id', contact_info.snapchat_id)
                contact_info.website = data.get('website', contact_info.website)
                contact_info.save()
            
            # Sauvegarder les champs de base directement dans le profil principal
            unicorn_profile.hair_color = data.get('hair_color', unicorn_profile.hair_color)
            unicorn_profile.hair_length = data.get('hair_length', unicorn_profile.hair_length)
            unicorn_profile.height = data.get('height', unicorn_profile.height)
            unicorn_profile.weight = data.get('weight', unicorn_profile.weight)
            unicorn_profile.save()
            
            # Sauvegarder les services
            services, created = UnicornServices.objects.get_or_create(
                profile=unicorn_profile,
                defaults={
                    'service_owo': data.get('service_owo', False),
                    'service_olevel': data.get('service_olevel', False),
                    'service_cim': data.get('service_cim', False),
                    'service_cof': data.get('service_cof', False),
                    'service_cob': data.get('service_cob', False),
                    'service_swallow': data.get('service_swallow', False),
                    'service_dfk': data.get('service_dfk', False),
                    'service_alevel': data.get('service_alevel', False),
                    'service_anal_rimming': data.get('service_anal_rimming', False),
                    'service_69': data.get('service_69', False),
                    'service_striptease': data.get('service_striptease', False),
                    'service_erotic_massage': data.get('service_erotic_massage', False),
                    'service_golden_shower': data.get('service_golden_shower', False),
                    'service_couples': data.get('service_couples', False),
                    'service_gfe': data.get('service_gfe', False),
                    'service_threesome': data.get('service_threesome', False),
                    'service_foot_fetish': data.get('service_foot_fetish', False),
                    'service_sex_toys': data.get('service_sex_toys', False),
                    'service_extraball': data.get('service_extraball', False),
                    'service_domination': data.get('service_domination', False),
                    'service_lt': data.get('service_lt', False),
                }
            )
            
            if not created:
                services.service_owo = data.get('service_owo', services.service_owo)
                services.service_olevel = data.get('service_olevel', services.service_olevel)
                services.service_cim = data.get('service_cim', services.service_cim)
                services.service_cof = data.get('service_cof', services.service_cof)
                services.service_cob = data.get('service_cob', services.service_cob)
                services.service_swallow = data.get('service_swallow', services.service_swallow)
                services.service_dfk = data.get('service_dfk', services.service_dfk)
                services.service_alevel = data.get('service_alevel', services.service_alevel)
                services.service_anal_rimming = data.get('service_anal_rimming', services.service_anal_rimming)
                services.service_69 = data.get('service_69', services.service_69)
                services.service_striptease = data.get('service_striptease', services.service_striptease)
                services.service_erotic_massage = data.get('service_erotic_massage', services.service_erotic_massage)
                services.service_golden_shower = data.get('service_golden_shower', services.service_golden_shower)
                services.service_couples = data.get('service_couples', services.service_couples)
                services.service_gfe = data.get('service_gfe', services.service_gfe)
                services.service_threesome = data.get('service_threesome', services.service_threesome)
                services.service_foot_fetish = data.get('service_foot_fetish', services.service_foot_fetish)
                services.service_sex_toys = data.get('service_sex_toys', services.service_sex_toys)
                services.service_extraball = data.get('service_extraball', services.service_extraball)
                services.service_domination = data.get('service_domination', services.service_domination)
                services.service_lt = data.get('service_lt', services.service_lt)
                services.save()
            
            # Sauvegarder la tarification
            pricing, created = UnicornPricing.objects.get_or_create(
                profile=unicorn_profile,
                defaults={
                    'currency': data.get('currency', 'Roses'),
                    'incall_30min': data.get('incall_30min') or None,
                    'incall_1hour': data.get('incall_1hour') or None,
                    'incall_2hours': data.get('incall_2hours') or None,
                    'incall_3hours': data.get('incall_3hours') or None,
                    'incall_6hours': data.get('incall_6hours') or None,
                    'incall_12hours': data.get('incall_12hours') or None,
                    'incall_24hours': data.get('incall_24hours') or None,
                    'outcall_30min': data.get('outcall_30min') or None,
                    'outcall_1hour': data.get('outcall_1hour') or None,
                    'outcall_2hours': data.get('outcall_2hours') or None,
                    'outcall_3hours': data.get('outcall_3hours') or None,
                    'outcall_6hours': data.get('outcall_6hours') or None,
                    'outcall_12hours': data.get('outcall_12hours') or None,
                    'outcall_24hours': data.get('outcall_24hours') or None,
                }
            )
            
            if not created:
                pricing.currency = data.get('currency', pricing.currency)
                pricing.incall_30min = data.get('incall_30min') or pricing.incall_30min
                pricing.incall_1hour = data.get('incall_1hour') or pricing.incall_1hour
                pricing.incall_2hours = data.get('incall_2hours') or pricing.incall_2hours
                pricing.incall_3hours = data.get('incall_3hours') or pricing.incall_3hours
                pricing.incall_6hours = data.get('incall_6hours') or pricing.incall_6hours
                pricing.incall_12hours = data.get('incall_12hours') or pricing.incall_12hours
                pricing.incall_24hours = data.get('incall_24hours') or pricing.incall_24hours
                pricing.outcall_30min = data.get('outcall_30min') or pricing.outcall_30min
                pricing.outcall_1hour = data.get('outcall_1hour') or pricing.outcall_1hour
                pricing.outcall_2hours = data.get('outcall_2hours') or pricing.outcall_2hours
                pricing.outcall_3hours = data.get('outcall_3hours') or pricing.outcall_3hours
                pricing.outcall_6hours = data.get('outcall_6hours') or pricing.outcall_6hours
                pricing.outcall_12hours = data.get('outcall_12hours') or pricing.outcall_12hours
                pricing.outcall_24hours = data.get('outcall_24hours') or pricing.outcall_24hours
                pricing.save()
            
            # Sauvegarder les disponibilités
            availability, created = UnicornAvailability.objects.get_or_create(
                profile=unicorn_profile,
                defaults={
                    'incall': data.get('incall', False),
                    'outcall': data.get('outcall', False),
                    'language_1': data.get('language_1', ''),
                    'language_1_level': data.get('language_1_level', ''),
                    'language_2': data.get('language_2', ''),
                    'language_2_level': data.get('language_2_level', ''),
                }
            )
            
            if not created:
                availability.language_1 = data.get('language_1', availability.language_1)
                availability.language_1_level = data.get('language_1_level', availability.language_1_level)
                availability.language_2 = data.get('language_2', availability.language_2)
                availability.language_2_level = data.get('language_2_level', availability.language_2_level)
                availability.save()
            
            # Mettre à jour le statut de complétion
            unicorn_profile.is_complete = True
            unicorn_profile.save()
            
            return JsonResponse({
                'success': True,
                'message': '🦄 Profile saved successfully!',
                'profile_id': unicorn_profile.id
            })
            
        except Exception as e:
            return JsonResponse({
                'success': False,
                'error': str(e)
            }, status=500)
    
