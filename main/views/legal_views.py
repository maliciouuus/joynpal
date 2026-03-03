from main.templatetags.modular_json_translation import ModularTranslationSystem
from django.shortcuts import render
import logging

logger = logging.getLogger(__name__)


def terms_of_service(request):
    """Page des conditions d'utilisation"""
    return render(request, "terms-of-service.html")


def privacy_policy(request):
    """Page de politique de confidentialité"""
    return render(request, "privacy-policy.html")


def dispute_abuse(request):
    """Page de signalement des abus"""
    return render(request, "dispute-abuse.html")


def report_trafficking(request):
    """Page de signalement du trafic humain"""
    return render(request, "human-trafficking-report.html")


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

    return render(request, "faq.html", {"faq_data": faq_data})
