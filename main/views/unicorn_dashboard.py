"""
🦄 Unicorn Dashboard - Startup Billionaire Level
Dashboard principal pour la gestion des profils Unicorn
"""
from django.shortcuts import render
from django.contrib.auth.decorators import login_required
from django.utils.decorators import method_decorator
from django.views import View

@method_decorator(login_required, name='dispatch')
class UnicornDashboardView(View):
    """
    🎯 Dashboard principal Unicorn
    Affiche le menu de sélection des sections
    """
    
    def get(self, request):
        """Afficher le dashboard principal"""
        
        # Définir les sections disponibles
        sections = [
            {
                'id': 'basic',
                'title': 'Basic Information',
                'icon': '👤',
                'description': 'Your personal information and main details. Verified premium escorts directory with HD photos.',
                'url': '/private-area/unicorn/basic/',
                'completed': False
            },
            {
                'id': 'contact',
                'title': 'Contact Information',
                'icon': '📞',
                'description': 'How clients can reach you. Verified premium escorts directory with HD photos.',
                'url': '/private-area/unicorn/contact/',
                'completed': False
            },
            {
                'id': 'appearance',
                'title': 'Physical Appearance',
                'icon': '💄',
                'description': 'Your physical characteristics. Verified premium escorts directory with HD photos.',
                'url': '/private-area/unicorn/appearance/',
                'completed': False
            },
            {
                'id': 'services',
                'title': 'Services Offered',
                'icon': '🎯',
                'description': 'What services do you provide?. Verified premium escorts directory with HD photos.',
                'url': '/private-area/unicorn/services/',
                'completed': False
            },
            {
                'id': 'creator',
                'title': 'Creator Platforms',
                'icon': '🎬',
                'description': 'Your creator profiles and platforms. Verified premium escorts directory with HD photos.',
                'url': '/private-area/unicorn/creator/',
                'completed': False
            },
            {
                'id': 'pricing',
                'title': 'Pricing & Rates',
                'icon': '💰',
                'description': 'Set your rates for different durations. Verified premium escorts directory with HD photos.',
                'url': '/private-area/unicorn/pricing/',
                'completed': False
            },
            {
                'id': 'availability',
                'title': 'Availability & Languages',
                'icon': '📍',
                'description': 'When and how clients can contact you. Verified premium escorts directory with HD photos.',
                'url': '/private-area/unicorn/availability/',
                'completed': False
            }
        ]
        
        context = {
            'sections': sections,
            'page_title': '🦄 Profile Builder Dashboard',
            'page_subtitle': 'Complete your perfect escort profile step by step'
        }
        
        return render(request, 'unicorn/dashboard/unicorn_dashboard.html', context)
