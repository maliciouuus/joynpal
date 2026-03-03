from django.http import JsonResponse
from django.views.decorators.http import require_POST
from django.contrib.auth.decorators import login_required
import json
from datetime import datetime
from django.utils import timezone

"""
✅ MIGRÉ vers UnicornAvailability
Les fonctionnalités d'availability sont maintenant gérées via UnicornAvailability
"""
from main.models import UnicornEscortProfile
from main.models.unicorn.availability import UnicornAvailability

@login_required
@require_POST
def save_availability(request):
    """Save escort availability settings - MIGRÉ vers UnicornAvailability"""
    try:
        # Get the Unicorn escort profile
        try:
            unicorn_profile = UnicornEscortProfile.objects.get(user=request.user)
        except UnicornEscortProfile.DoesNotExist:
            return JsonResponse({
                'success': False,
                'message': 'Profile not found. Please create your profile first.'
            }, status=404)
        
        # Get or create UnicornAvailability
        availability, created = UnicornAvailability.objects.get_or_create(profile=unicorn_profile)
        
        # Note: incall/outcall fields have been removed from UnicornAvailability
        # Only language settings are managed here now
        
        availability.save()
        
        return JsonResponse({
            'success': True,
            'message': 'Availability settings saved successfully',
            'data': {}
        })
        
    except Exception as e:
        return JsonResponse({
            'success': False,
            'message': str(e)
        }, status=400)

@login_required
def get_availability(request):
    """Get escort availability settings - MIGRÉ vers UnicornAvailability"""
    try:
        try:
            unicorn_profile = UnicornEscortProfile.objects.get(user=request.user)
            availability, _ = UnicornAvailability.objects.get_or_create(profile=unicorn_profile)
        except UnicornEscortProfile.DoesNotExist:
            return JsonResponse({
                'success': False,
                'message': 'Profile not found. Please create your profile first.'
            }, status=404)
        
        return JsonResponse({
            'success': True,
            'data': {
                'is_available': unicorn_profile.is_active,
                # Note: incall/outcall fields have been removed from UnicornAvailability
                # Note: working_hours, vacation_until, etc. are not in UnicornAvailability model
                # These would need to be added to the model if needed
            }
        })
        
    except Exception as e:
        return JsonResponse({
            'success': False,
            'message': str(e)
        }, status=400)

@login_required
def check_availability(request, escort_id):
    """Check if an escort is available for a specific time slot - MIGRÉ vers UnicornEscortProfile"""
    try:
        # Try UnicornEscortProfile first
        try:
            unicorn_profile = UnicornEscortProfile.objects.get(id=escort_id)
            
            # Get requested date and duration
            start_time = request.GET.get('start_time')
            duration_hours = float(request.GET.get('duration_hours', 1))
            
            if not start_time:
                return JsonResponse({
                    'success': False,
                    'message': 'Start time is required'
                }, status=400)
            
            # Convert start time to datetime
            start_datetime = datetime.fromisoformat(start_time)
            
            # Basic availability check: profile must be active
            # Note: For more advanced availability (working hours, vacation, etc.),
            # these fields would need to be added to UnicornAvailability model
            is_available = unicorn_profile.is_active
            
            return JsonResponse({
                'success': True,
                'is_available': is_available,
                'message': 'Profile is active' if is_available else 'Profile is not active'
            })
        except UnicornEscortProfile.DoesNotExist:
            return JsonResponse({
                'success': False,
                'message': 'Profile not found'
            }, status=404)
        
    except Exception as e:
        return JsonResponse({
            'success': False,
            'message': str(e)
        }, status=400)
