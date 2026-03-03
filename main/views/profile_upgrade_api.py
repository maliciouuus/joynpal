"""
API pour l'upgrade des profils Unicorn
"""
import json
import logging
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.contrib.auth.decorators import login_required
from django.views.decorators.http import require_http_methods

from ..models import UnicornEscortProfile, SubscriptionPlan
from ..services.subscription_service import ProfileSubscriptionService

logger = logging.getLogger(__name__)


@csrf_exempt
@login_required
@require_http_methods(["POST"])
def upgrade_profile(request):
    """
    API endpoint pour upgrader un profil vers un nouveau plan
    
    POST Data:
        - profile_id: ID du profil à upgrader
        - plan_id: ID du plan choisi
        - billing_cycle: 'monthly' ou 'yearly'
    
    Returns:
        JSON: {
            'success': bool,
            'message': str,
            'subscription': dict or None
        }
    """
    try:
        # Parser les données
        data = json.loads(request.body)
        profile_id = data.get('profile_id')
        plan_id = data.get('plan_id')
        billing_cycle = data.get('billing_cycle', 'monthly')
        
        # Valider les données
        if not profile_id or not plan_id:
            return JsonResponse({
                'success': False,
                'message': 'Missing required fields: profile_id and plan_id'
            }, status=400)
        
        if billing_cycle not in ['monthly', 'yearly']:
            return JsonResponse({
                'success': False,
                'message': 'Invalid billing_cycle. Must be monthly or yearly.'
            }, status=400)
        
        # Récupérer le profil
        try:
            profile = UnicornEscortProfile.objects.get(id=profile_id)
            
            # ✅ Vérifier les permissions (support agency + escort)
            user_can_upgrade = False
            
            # 🐛 DEBUG
            print("=" * 80)
            print("🔍 UPGRADE DEBUG:")
            print(f"   User: {request.user.username} (ID: {request.user.id})")
            
            # ✅ CORRECTION: related_name est 'user_profile' pas 'userprofile' !
            has_user_profile = hasattr(request.user, 'user_profile')
            print(f"   Has user_profile: {has_user_profile}")
            
            if has_user_profile:
                print(f"   Account type: {request.user.user_profile.account_type}")
                has_agency = hasattr(request.user.user_profile, 'agencyprofile')
                print(f"   Has agencyprofile: {has_agency}")
                if has_agency:
                    print(f"   Agency: {request.user.user_profile.agencyprofile}")
                    
            print(f"   Profile ID: {profile.id}")
            print(f"   Profile.agency: {profile.agency}")
            
            # Si c'est une agence
            if has_user_profile and request.user.user_profile.account_type == 'agency':
                print(f"   ✅ User is AGENCY")
                # Vérifier que le profil appartient à cette agence
                if hasattr(request.user.user_profile, 'agencyprofile'):
                    user_agency = request.user.user_profile.agencyprofile
                    print(f"   User Agency: {user_agency.agency_name} (ID: {user_agency.id})")
                    print(f"   Profile agency: {profile.agency}")
                    
                    if profile.agency and profile.agency == user_agency:
                        user_can_upgrade = True
                        print(f"   ✅✅✅ PERMISSION GRANTED (agency)")
                    else:
                        print(f"   ❌ Agency mismatch!")
                else:
                    print(f"   ❌ No agencyprofile")
            # Sinon, si c'est un escort
            elif profile.user == request.user:
                user_can_upgrade = True
                print(f"   ✅✅✅ PERMISSION GRANTED (escort owner)")
            
            print(f"   🎯 Final: user_can_upgrade = {user_can_upgrade}")
            print("=" * 80)
            
            if not user_can_upgrade:
                return JsonResponse({
                    'success': False,
                    'message': 'You do not have permission to upgrade this profile'
                }, status=403)
                
        except UnicornEscortProfile.DoesNotExist:
            return JsonResponse({
                'success': False,
                'message': 'Profile not found'
            }, status=404)
        
        # Récupérer le plan
        try:
            plan = SubscriptionPlan.objects.get(id=plan_id)
            print(f"📦 Plan found: {plan.plan_type} - ${plan.monthly_price}/mo")
        except SubscriptionPlan.DoesNotExist:
            print(f"❌ Plan {plan_id} not found!")
            return JsonResponse({
                'success': False,
                'message': 'Plan not found'
            }, status=404)
        
        # Utiliser le service pour upgrader
        print(f"💰 Calling subscription_service.upgrade_profile()...")
        print(f"   Profile: {profile.escort_name}")
        print(f"   Plan: {plan.plan_type}")
        print(f"   Billing: {billing_cycle}")
        
        subscription_service = ProfileSubscriptionService()
        result = subscription_service.upgrade_profile(profile, plan, billing_cycle)
        
        print(f"📊 Result: {result}")
        
        if result['success']:
            subscription_data = None
            if result['subscription']:
                subscription_data = result['subscription'].get_display_data()
            
            return JsonResponse({
                'success': True,
                'message': result['message'],
                'subscription': subscription_data
            })
        else:
            return JsonResponse({
                'success': False,
                'message': result['message']
            }, status=400)
            
    except json.JSONDecodeError:
        return JsonResponse({
            'success': False,
            'message': 'Invalid JSON data'
        }, status=400)
    except Exception as e:
        logger.error(f"Error in upgrade_profile API: {str(e)}")
        return JsonResponse({
            'success': False,
            'message': f'Server error: {str(e)}'
        }, status=500)


@login_required
@require_http_methods(["GET"])
def get_subscription_info(request, profile_id):
    """
    API endpoint pour récupérer les informations d'abonnement d'un profil
    
    Returns:
        JSON: subscription info
    """
    try:
        profile = UnicornEscortProfile.objects.get(id=profile_id)
        
        # ✅ Vérifier les permissions (support agency + escort)
        user_can_view = False
        
        # Si c'est une agence
        if hasattr(request.user, 'account_type') and request.user.account_type == 'agency':
            if hasattr(request.user, 'agency_profile') and profile.agency == request.user.agency_profile:
                user_can_view = True
        # Sinon, si c'est un escort
        elif profile.user == request.user:
            user_can_view = True
        
        if not user_can_view:
            return JsonResponse({
                'success': False,
                'message': 'You do not have permission to view this profile'
            }, status=403)
        
        subscription_service = ProfileSubscriptionService()
        subscription_info = subscription_service.get_subscription_info(profile)
        
        return JsonResponse({
            'success': True,
            'subscription': subscription_info
        })
        
    except UnicornEscortProfile.DoesNotExist:
        return JsonResponse({
            'success': False,
            'message': 'Profile not found'
        }, status=404)
    except Exception as e:
        logger.error(f"Error in get_subscription_info API: {str(e)}")
        return JsonResponse({
            'success': False,
            'message': f'Server error: {str(e)}'
        }, status=500)

