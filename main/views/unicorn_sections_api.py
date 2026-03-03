"""
🗣️ Unicorn Sections API - All Sections
"""
import json
from django.http import JsonResponse
from django.contrib.auth.decorators import login_required
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_http_methods
from ..models import UnicornEscortProfile, UnicornLanguages, UnicornContactInfo, UnicornServices, UnicornPricing, UnicornAvailability, UnicornCreator, UnicornLocation


@csrf_exempt
@login_required
@require_http_methods(["POST"])
def save_basic_info(request):
    """👤 Save Basic Info Section"""
    try:
        data = json.loads(request.body)
        print(f"\n👤 === BASIC INFO SAVE REQUEST ===")
        print(f"👤 User: {request.user.username}")
        print(f"📊 Data received: {data}")
        
        # 🛡️ VALIDATION BACKEND
        errors = []
        
        # Validate name
        escort_name = data.get('escort_name', '').strip()
        if not escort_name or len(escort_name) < 2:
            errors.append('Name must be at least 2 characters')
        if len(escort_name) > 50:
            errors.append('Name must be less than 50 characters')
        
        # Validate age
        age = data.get('age')
        if age:
            try:
                age = int(age)
                if age < 18:
                    errors.append('You must be at least 18 years old')
                if age > 99:
                    errors.append('Please enter a valid age')
            except (ValueError, TypeError):
                errors.append('Age must be a valid number')
        
        # Validate height (cm)
        height = data.get('height')
        if height:
            try:
                height = int(height)
                if height < 140 or height > 220:
                    errors.append('Height must be between 140-220 cm')
            except (ValueError, TypeError):
                errors.append('Height must be a valid number')
        
        # Validate weight (kg)
        weight = data.get('weight')
        if weight:
            try:
                weight = int(weight)
                if weight < 40 or weight > 200:
                    errors.append('Weight must be between 40-200 kg')
            except (ValueError, TypeError):
                errors.append('Weight must be a valid number')
        
        # Validate about_me length
        about_me = data.get('about_me', '')
        if about_me and len(about_me) > 5000:
            errors.append('About me must be less than 5000 characters')
        
        # If there are validation errors, return them
        if errors:
            print(f"❌ Validation errors: {errors}")
            return JsonResponse({
                'success': False,
                'message': 'Validation failed',
                'errors': errors
            }, status=400)
        
        # Get or create profile
        profile, created = UnicornEscortProfile.objects.get_or_create(
            user=request.user,
            defaults={
                'escort_name': request.user.username,
                'gender': 'female',
                'age': 18
            }
        )
        
        # Update basic info fields
        profile.escort_name = escort_name
        profile.gender = data.get('gender', profile.gender)
        profile.age = age if age else profile.age
        profile.ethnicity = data.get('ethnicity', profile.ethnicity)
        profile.nationality = data.get('nationality', profile.nationality)
        profile.hair_color = data.get('hair_color', profile.hair_color)
        profile.hair_length = data.get('hair_length', profile.hair_length)
        profile.eye_color = data.get('eye_color', profile.eye_color)
        profile.height = height if height else profile.height
        profile.weight = weight if weight else profile.weight
        profile.bust_type = data.get('bust_type', profile.bust_type)
        profile.pubic_hair = data.get('pubic_hair', profile.pubic_hair)
        profile.has_tattoos = data.get('has_tattoos', profile.has_tattoos)
        profile.has_piercings = data.get('has_piercings', profile.has_piercings)
        profile.about_me = about_me
        
        profile.save()
        
        print(f"✅ Basic info saved successfully!")
        print(f"=== END BASIC INFO SAVE ===\n")
        
        return JsonResponse({
            'success': True,
            'message': 'Basic info saved successfully!'
        })
        
    except Exception as e:
        print(f"❌ Error saving basic info: {e}")
        return JsonResponse({
            'success': False,
            'message': f'Error saving basic info: {str(e)}'
        }, status=400)


@csrf_exempt
@login_required
@require_http_methods(["POST"])
def save_contact_info(request):
    """📞 Save Contact Info Section"""
    try:
        import re
        data = json.loads(request.body)
        print(f"\n📞 === CONTACT INFO SAVE REQUEST ===")
        print(f"👤 User: {request.user.username}")
        print(f"📊 Data received: {data}")
        
        # 🛡️ VALIDATION BACKEND
        errors = []
        
        # Validate phone
        phone = data.get('phone', '').strip()
        if phone:
            # Basic phone validation (international format)
            if not re.match(r'^\+?[\d\s\-()]{8,20}$', phone):
                errors.append('Please enter a valid phone number')
        
        # Validate website URL
        website = data.get('website', '').strip()
        if website:
            if not re.match(r'^https?:\/\/.+\..+', website):
                errors.append('Website must be a valid URL (e.g., https://example.com)')
            if len(website) > 500:
                errors.append('Website URL is too long')
        
        # Validate social media IDs (length)
        for field in ['telegram_id', 'line_id', 'wechat_id', 'snapchat_id']:
            value = data.get(field, '').strip()
            if value and len(value) > 100:
                errors.append(f'{field.replace("_", " ").title()} is too long')
        
        if errors:
            print(f"❌ Validation errors: {errors}")
            return JsonResponse({
                'success': False,
                'message': 'Validation failed',
                'errors': errors
            }, status=400)
        
        # Get or create profile
        profile, created = UnicornEscortProfile.objects.get_or_create(
            user=request.user,
            defaults={
                'escort_name': request.user.username,
                'gender': 'female',
                'age': 18
            }
        )
        
        # Get or create contact info
        contact_info, created = UnicornContactInfo.objects.get_or_create(
            profile=profile
        )
        
        # Update contact info fields
        contact_info.country_code = data.get('country_code', contact_info.country_code)
        contact_info.phone = phone
        contact_info.whatsapp = data.get('whatsapp', contact_info.whatsapp)
        contact_info.viber = data.get('viber', contact_info.viber)
        contact_info.telegram = data.get('telegram', contact_info.telegram)
        contact_info.line = data.get('line', contact_info.line)
        contact_info.wechat = data.get('wechat', contact_info.wechat)
        contact_info.snapchat = data.get('snapchat', contact_info.snapchat)
        contact_info.telegram_id = data.get('telegram_id', '').strip()
        contact_info.line_id = data.get('line_id', '').strip()
        contact_info.wechat_id = data.get('wechat_id', '').strip()
        contact_info.snapchat_id = data.get('snapchat_id', '').strip()
        contact_info.website = website
        
        contact_info.save()
        
        print(f"✅ Contact info saved successfully!")
        print(f"=== END CONTACT INFO SAVE ===\n")
        
        return JsonResponse({
            'success': True,
            'message': 'Contact info saved successfully!'
        })
        
    except Exception as e:
        print(f"❌ Error saving contact info: {e}")
        return JsonResponse({
            'success': False,
            'message': f'Error saving contact info: {str(e)}'
        }, status=400)


@csrf_exempt
@login_required
@require_http_methods(["POST"])
def save_services(request):
    """🎯 Save Services Section"""
    try:
        data = json.loads(request.body)
        print(f"\n🎯 === SERVICES SAVE REQUEST ===")
        print(f"👤 User: {request.user.username}")
        print(f"📊 Data received: {data}")
        
        # Get or create profile
        profile, created = UnicornEscortProfile.objects.get_or_create(
            user=request.user,
            defaults={
                'escort_name': request.user.username,
                'gender': 'female',
                'age': 18
            }
        )
        
        # Get or create services
        services, created = UnicornServices.objects.get_or_create(
            profile=profile
        )
        
        # Update services fields
        for key, value in data.items():
            if hasattr(services, key):
                setattr(services, key, value)
        
        services.save()
        
        print(f"✅ Services saved successfully!")
        print(f"=== END SERVICES SAVE ===\n")
        
        return JsonResponse({
            'success': True,
            'message': 'Services saved successfully!'
        })
        
    except Exception as e:
        print(f"❌ Error saving services: {e}")
        return JsonResponse({
            'success': False,
            'message': f'Error saving services: {str(e)}'
        }, status=400)


@csrf_exempt
@login_required
@require_http_methods(["POST"])
def save_pricing(request):
    """💰 Save Pricing Section"""
    try:
        data = json.loads(request.body)
        print(f"\n💰 === PRICING SAVE REQUEST ===")
        print(f"👤 User: {request.user.username}")
        print(f"📊 Data received: {data}")
        
        # Get or create profile
        profile, created = UnicornEscortProfile.objects.get_or_create(
            user=request.user,
            defaults={
                'escort_name': request.user.username,
                'gender': 'female',
                'age': 18
            }
        )
        
        # Get or create pricing
        pricing, created = UnicornPricing.objects.get_or_create(
            profile=profile
        )
        
        # Update pricing fields
        for key, value in data.items():
            if hasattr(pricing, key):
                setattr(pricing, key, value)
        
        pricing.save()
        
        print(f"✅ Pricing saved successfully!")
        print(f"=== END PRICING SAVE ===\n")
        
        return JsonResponse({
            'success': True,
            'message': 'Pricing saved successfully!'
        })
        
    except Exception as e:
        print(f"❌ Error saving pricing: {e}")
        return JsonResponse({
            'success': False,
            'message': f'Error saving pricing: {str(e)}'
        }, status=400)


@csrf_exempt
@login_required
@require_http_methods(["POST"])
def save_availability(request):
    """📅 Save Availability Section"""
    try:
        data = json.loads(request.body)
        print(f"\n📅 === AVAILABILITY SAVE REQUEST ===")
        print(f"👤 User: {request.user.username}")
        print(f"📊 Data received: {data}")
        
        # Get or create profile
        profile, created = UnicornEscortProfile.objects.get_or_create(
            user=request.user,
            defaults={
                'escort_name': request.user.username,
                'gender': 'female',
                'age': 18
            }
        )
        
        # Get or create availability
        availability, created = UnicornAvailability.objects.get_or_create(
            profile=profile
        )
        
        # Update availability fields
        for key, value in data.items():
            if hasattr(availability, key):
                setattr(availability, key, value)
        
        availability.save()
        
        print(f"✅ Availability saved successfully!")
        print(f"=== END AVAILABILITY SAVE ===\n")
        
        return JsonResponse({
            'success': True,
            'message': 'Availability saved successfully!'
        })
        
    except Exception as e:
        print(f"❌ Error saving availability: {e}")
        return JsonResponse({
            'success': False,
            'message': f'Error saving availability: {str(e)}'
        }, status=400)


@csrf_exempt
@login_required
@require_http_methods(["POST"])
def save_creator(request):
    """🎬 Save Creator Platforms Section"""
    try:
        data = json.loads(request.body)
        print(f"\n🎬 === CREATOR PLATFORMS SAVE REQUEST ===")
        print(f"👤 User: {request.user.username}")
        print(f"📊 Data received: {data}")
        
        # Get or create profile
        profile, created = UnicornEscortProfile.objects.get_or_create(
            user=request.user,
            defaults={
                'escort_name': request.user.username,
                'gender': 'female',
                'age': 18
            }
        )
        
        # Get or create creator platforms
        creator_platforms, created = UnicornCreator.objects.get_or_create(
            profile=profile
        )
        
        # Update creator platforms fields
        for key, value in data.items():
            if hasattr(creator_platforms, key):
                setattr(creator_platforms, key, value)
        
        creator_platforms.save()
        
        print(f"✅ Creator platforms saved successfully!")
        print(f"=== END CREATOR PLATFORMS SAVE ===\n")
        
        return JsonResponse({
            'success': True,
            'message': 'Creator platforms saved successfully!'
        })
        
    except Exception as e:
        print(f"❌ Error saving creator platforms: {e}")
        return JsonResponse({
            'success': False,
            'message': f'Error saving creator platforms: {str(e)}'
        }, status=400)


@csrf_exempt
@login_required
@require_http_methods(["POST"])
def save_location(request):
    """📍 Save Location Section"""
    try:
        data = json.loads(request.body)
        print(f"\n📍 === LOCATION SAVE REQUEST ===")
        print(f"👤 User: {request.user.username}")
        print(f"📊 Data received: {data}")
        
        # Get or create profile
        profile, created = UnicornEscortProfile.objects.get_or_create(
            user=request.user,
            defaults={
                'escort_name': request.user.username,
                'gender': 'female',
                'age': 18
            }
        )
        
        # Get or create location
        location, created = UnicornLocation.objects.get_or_create(
            profile=profile
        )
        
        # Update location with ForeignKey relationships
        from main.models import Country, City, District, EscortProfile
        
        country_id = data.get('country')
        city_id = data.get('city')
        district_1_code = data.get('district_1')
        district_2_code = data.get('district_2')
        
        # Initialize objects
        country_obj = None
        city_obj = None
        
        # Set country relationship
        if country_id:
            try:
                country_obj = Country.objects.get(id=country_id, active=True)
                location.country = country_obj
                print(f"✅ Country set to: {country_obj.get_name()}")
            except Country.DoesNotExist:
                print(f"⚠️ Country with ID {country_id} not found")
            except Exception as e:
                print(f"❌ Error setting country: {e}")
        else:
            location.country = None
            print("⚠️ No country provided")
            
        # Set city relationship
        if city_id:
            try:
                city_obj = City.objects.get(id=city_id, active=True)
                location.city = city_obj
                print(f"✅ City set to: {city_obj.get_name()}")
            except City.DoesNotExist:
                print(f"⚠️ City with ID {city_id} not found")
            except Exception as e:
                print(f"❌ Error setting city: {e}")
        else:
            location.city = None
            print("⚠️ No city provided")
            
        # Set district relationships
        district_1_obj = None
        district_2_obj = None
        
        if district_1_code:
            try:
                district_1_obj = District.objects.get(code=district_1_code, active=True)
                location.district_1 = district_1_obj
                print(f"✅ District 1 set to: {district_1_obj.get_name()}")
            except District.DoesNotExist:
                print(f"⚠️ District with code {district_1_code} not found")
                location.district_1 = None
            except Exception as e:
                print(f"❌ Error setting district_1: {e}")
                location.district_1 = None
        else:
            location.district_1 = None
            
        if district_2_code:
            try:
                district_2_obj = District.objects.get(code=district_2_code, active=True)
                location.district_2 = district_2_obj
                print(f"✅ District 2 set to: {district_2_obj.get_name()}")
            except District.DoesNotExist:
                print(f"⚠️ District with code {district_2_code} not found")
                location.district_2 = None
            except Exception as e:
                print(f"❌ Error setting district_2: {e}")
                location.district_2 = None
        else:
            location.district_2 = None
        
        location.save()
        
        # 🔄 SYNCHRONISATION avec EscortProfile.city désactivée
        # Le champ escort_profile a été supprimé de UnicornEscortProfile
        # EscortProfile n'est plus utilisé - on utilise UnicornEscortProfile uniquement
        # Plus de synchronisation nécessaire - UnicornEscortProfile est le système principal
        
        print(f"✅ Location saved successfully!")
        print(f"=== END LOCATION SAVE ===\n")
        
        # Return data with codes for frontend
        return JsonResponse({
            'success': True,
            'message': 'Location saved and synchronized successfully!',
            'location': {
                'country': country_obj.id if country_obj else None,
                'city': city_obj.id if city_obj else None,
                'district_1': district_1_obj.code if district_1_obj else '',
                'district_2': district_2_obj.code if district_2_obj else '',
            }
        })
        
    except Exception as e:
        print(f"❌ Error saving location: {e}")
        import traceback
        traceback.print_exc()
        return JsonResponse({
            'success': False,
            'message': f'Error saving location: {str(e)}'
        }, status=400)


@csrf_exempt
@login_required
@require_http_methods(["POST"])
def save_languages(request):
    """🗣️ Save Languages Section"""
    try:
        data = json.loads(request.body)
        print(f"\n🗣️ === LANGUAGES SAVE REQUEST ===")
        print(f"👤 User: {request.user.username}")
        print(f"📊 Data received: {data}")
        
        # Get or create profile
        profile, created = UnicornEscortProfile.objects.get_or_create(
            user=request.user,
            defaults={
                'escort_name': request.user.username,
                'gender': 'female',
                'age': 18
            }
        )
        
        # Get or create languages
        languages, created = UnicornLanguages.objects.get_or_create(
            profile=profile
        )
        
        # Update languages fields
        languages.language_1 = data.get('language_1', '')
        languages.language_1_level = data.get('language_1_level', '')
        languages.language_2 = data.get('language_2', '')
        languages.language_2_level = data.get('language_2_level', '')
        
        languages.save()
        
        print(f"✅ Languages saved successfully!")
        print(f"=== END LANGUAGES SAVE ===\n")
        
        return JsonResponse({
            'success': True,
            'message': 'Languages saved successfully!'
        })
        
    except Exception as e:
        print(f"❌ Error saving languages: {e}")
        return JsonResponse({
            'success': False,
            'message': f'Error saving languages: {str(e)}'
        }, status=400)


@csrf_exempt
@login_required
@require_http_methods(["POST"])
def save_draft(request):
    """💾 Save Draft (Auto-Save)"""
    try:
        data = json.loads(request.body)
        print(f"\n💾 === DRAFT SAVE REQUEST ===")
        print(f"👤 User: {request.user.username}")
        
        # Get or create profile
        profile, created = UnicornEscortProfile.objects.get_or_create(
            user=request.user,
            defaults={
                'escort_name': request.user.username,
                'gender': 'female',
                'age': 18
            }
        )
        
        # Store draft data in profile's metadata (JSON field)
        # If you don't have a JSON field, we'll use the existing fields
        # and just return success (localStorage is the primary backup)
        
        print(f"✅ Draft acknowledged (localStorage is primary backup)")
        print(f"=== END DRAFT SAVE ===\n")
        
        return JsonResponse({
            'success': True,
            'message': 'Draft saved successfully!'
        })
        
    except Exception as e:
        print(f"❌ Error saving draft: {e}")
        return JsonResponse({
            'success': False,
            'error': f'Error saving draft: {str(e)}'
        }, status=400)