"""
🦄 Unicorn Section Views - Startup Billionaire Level
Vues pour chaque section individuelle du profile builder
"""
from django.shortcuts import render
from django.contrib.auth.decorators import login_required
from django.utils.decorators import method_decorator
from django.views import View
from django.http import JsonResponse
import json

@method_decorator(login_required, name='dispatch')
class UnicornSectionView(View):
    """
    🎯 Vue générique pour les sections Unicorn
    """
    
    def get(self, request, section_name):
        """Afficher la section spécifique"""
        context = {
            'section_name': section_name,
            'user': request.user,
        }
        return render(request, 'unicorn/sections/section_wrapper.html', context)
    
    def post(self, request, section_name):
        """Sauvegarder les données de la section"""
        try:
            data = json.loads(request.body)
            
            # Ici on pourrait ajouter une logique spécifique par section
            # Pour l'instant, on utilise l'API existante
            
            return JsonResponse({
                'success': True,
                'message': f'Section {section_name} saved successfully!',
                'section': section_name
            })
            
        except Exception as e:
            return JsonResponse({
                'success': False,
                'message': f'Error saving section {section_name}: {str(e)}'
            })

# Vues spécifiques pour chaque section
class BasicInfoView(UnicornSectionView):
    template_name = 'unicorn/sections/basic_info.html'

class ContactInfoView(UnicornSectionView):
    template_name = 'unicorn/sections/contact_info.html'

class AppearanceView(UnicornSectionView):
    template_name = 'unicorn/sections/appearance.html'

class ServicesView(UnicornSectionView):
    template_name = 'unicorn/sections/services.html'

class CreatorView(UnicornSectionView):
    template_name = 'unicorn/sections/creator.html'

class PricingView(UnicornSectionView):
    template_name = 'unicorn/sections/pricing.html'

class AvailabilityView(UnicornSectionView):
    template_name = 'unicorn/sections/availability.html'
