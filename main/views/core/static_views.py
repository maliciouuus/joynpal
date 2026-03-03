from django.shortcuts import render
from main.templatetags.modular_json_translation import ModularTranslationSystem

__all__ = [
    'faq',
    'privacy_policy',
    'terms_of_service',
    'human_trafficking_report',
    'dispute_abuse',
    'cookie_policy',
    'banner',
]

def faq(request):
    """FAQ Page - Frequently Asked Questions"""
    
    # Get current language
    language = getattr(request, "LANGUAGE_CODE", "en")
    if language.startswith("en"):
        language = "en"
    elif language.startswith("fr"):
        language = "fr"
    elif language.startswith("es"):
        language = "es"
    elif language.startswith("de"):
        language = "de"
    elif language.startswith("it"):
        language = "it"
    elif language.startswith("ru"):
        language = "ru"
    elif language.startswith("he"):
        language = "he"
    elif language.startswith("ar"):
        language = "ar"
    elif language.startswith("pt"):
        language = "pt"
    else:
        language = "en"
    
    # Initialize translation system
    translation_system = ModularTranslationSystem()
    
    # FAQ data organized by categories with translations
    faq_data = {
        "general": {
            "title": translation_system.get_translation("general_questions", "components/faq", language),
            "icon": "fas fa-info-circle",
            "questions": [
                {
                    "question": translation_system.get_translation("what_is_fucknroses", "components/faq", language),
                    "answer": translation_system.get_translation("what_is_fucknroses_answer", "components/faq", language),
                },
                {
                    "question": translation_system.get_translation("how_platform_works", "components/faq", language),
                    "answer": translation_system.get_translation("how_platform_works_answer", "components/faq", language),
                },
                {
                    "question": translation_system.get_translation("which_countries_available", "components/faq", language),
                    "answer": translation_system.get_translation("which_countries_available_answer", "components/faq", language),
                },
            ],
        },
        "escorts": {
            "title": translation_system.get_translation("for_escorts", "components/faq", language),
            "icon": "fas fa-heart",
            "questions": [
                {
                    "question": translation_system.get_translation("how_create_escort_profile", "components/faq", language),
                    "answer": translation_system.get_translation("how_create_escort_profile_answer", "components/faq", language),
                },
                {
                    "question": translation_system.get_translation("how_receive_payments", "components/faq", language),
                    "answer": translation_system.get_translation("how_receive_payments_answer", "components/faq", language),
                },
                {
                    "question": translation_system.get_translation("is_information_secure", "components/faq", language),
                    "answer": translation_system.get_translation("is_information_secure_answer", "components/faq", language),
                },
            ],
        },
        "agencies": {
            "title": translation_system.get_translation("for_agencies", "components/faq", language),
            "icon": "fas fa-building",
            "questions": [
                {
                    "question": translation_system.get_translation("how_manage_multiple_escorts", "components/faq", language),
                    "answer": translation_system.get_translation("how_manage_multiple_escorts_answer", "components/faq", language),
                },
                {
                    "question": translation_system.get_translation("rates_for_agencies", "components/faq", language),
                    "answer": translation_system.get_translation("rates_for_agencies_answer", "components/faq", language),
                },
            ],
        },
        "members": {
            "title": translation_system.get_translation("for_members", "components/faq", language),
            "icon": "fas fa-users",
            "questions": [
                {
                    "question": translation_system.get_translation("how_contact_escort", "components/faq", language),
                    "answer": translation_system.get_translation("how_contact_escort_answer", "components/faq", language),
                },
                {
                    "question": translation_system.get_translation("is_registration_free", "components/faq", language),
                    "answer": translation_system.get_translation("is_registration_free_answer", "components/faq", language),
                },
                {
                    "question": translation_system.get_translation("how_leave_review", "components/faq", language),
                    "answer": translation_system.get_translation("how_leave_review_answer", "components/faq", language),
                },
                {
                    "question": translation_system.get_translation("is_data_confidential", "components/faq", language),
                    "answer": translation_system.get_translation("is_data_confidential_answer", "components/faq", language),
                },
            ],
        },
        "technical": {
            "title": translation_system.get_translation("technical_support", "components/faq", language),
            "icon": "fas fa-cogs",
            "questions": [
                {
                    "question": translation_system.get_translation("forgot_password", "components/faq", language),
                    "answer": translation_system.get_translation("forgot_password_answer", "components/faq", language),
                },
                {
                    "question": translation_system.get_translation("how_change_language", "components/faq", language),
                    "answer": translation_system.get_translation("how_change_language_answer", "components/faq", language),
                },
                {
                    "question": translation_system.get_translation("is_site_mobile_compatible", "components/faq", language),
                    "answer": translation_system.get_translation("is_site_mobile_compatible_answer", "components/faq", language),
                },
            ],
        },
    }

    context = {
        "faq_data": faq_data,
        # 🎯 SEO: Meta descriptions explicites pour Google
        'meta_title': 'FAQ - Frequently Asked Questions About Escort Services | FuckNRoses',
        'meta_description': 'FAQ about FuckNRoses escort directory. Learn how to find verified escorts, book services, leave reviews, and use our platform safely.',
        'meta_keywords': 'escort FAQ, escort questions, escort directory FAQ, escort services FAQ, verified escorts FAQ',
    }
    return render(request, "faq.html", context)

def privacy_policy(request):
    """Vue pour la politique de confidentialité"""
    context = {
        # 🎯 SEO: Meta descriptions explicites pour Google
        'meta_title': 'Privacy Policy - Escort Directory Privacy & Data Protection | FuckNRoses',
        'meta_description': 'Privacy policy for FuckNRoses escort directory. Learn how we protect your personal information, escort profiles, and client data securely.',
        'meta_keywords': 'escort privacy policy, escort directory privacy, data protection, escort confidentiality',
    }
    return render(request, 'privacy-policy.html', context)

def terms_of_service(request):
    """Vue pour les conditions d'utilisation"""
    context = {
        # 🎯 SEO: Meta descriptions explicites pour Google
        'meta_title': 'Terms of Service - Escort Directory Terms & Conditions | FuckNRoses',
        'meta_description': 'Terms of service for FuckNRoses escort directory. Read our terms for using our verified escort platform and booking services.',
        'meta_keywords': 'escort terms of service, escort directory terms, escort platform terms, escort service conditions',
    }
    return render(request, 'terms-of-service.html', context)

def human_trafficking_report(request):
    """Vue pour le rapport sur le trafic humain"""
    context = {
        # 🎯 SEO: Meta descriptions explicites pour Google
        'meta_title': 'Report Human Trafficking - Help Stop Trafficking | FuckNRoses',
        'meta_description': 'Report suspected human trafficking on FuckNRoses. We take all reports seriously and work with authorities to stop trafficking.',
        'meta_keywords': 'human trafficking report, stop trafficking, report trafficking, anti-trafficking',
    }
    return render(request, 'human-trafficking-report.html', context)

def dispute_abuse(request):
    """Vue pour la page de signalement d'abus"""
    context = {
        # 🎯 SEO: Meta descriptions explicites pour Google
        'meta_title': 'Dispute & Abuse Report - Report Issues | FuckNRoses',
        'meta_description': 'Report disputes or abuse on FuckNRoses. Learn how to report issues, violations, or concerns. We take all reports seriously and respond quickly.',
        'meta_keywords': 'escort dispute, abuse report, escort violations, report issues, escort complaints',
    }
    return render(request, 'dispute-abuse.html', context)

def cookie_policy(request):
    """Vue pour la politique des cookies"""
    return render(request, 'cookie-policy.html')

def banner(request):
    """Banner management page - Public"""
    context = {
        # 🎯 SEO: Meta descriptions explicites pour Google
        'meta_title': 'Banner Advertising - Promote Your Escort Services | FuckNRoses',
        'meta_description': 'Advertise your escort services with banner advertising on FuckNRoses. Reach thousands of clients looking for verified escorts worldwide.',
        'meta_keywords': 'escort advertising, banner advertising, escort marketing, escort promotion, escort ads, escort directory advertising',
    }
    return render(request, 'banner.html', context)
