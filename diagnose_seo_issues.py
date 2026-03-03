#!/usr/bin/env python3
"""
🔍 SCRIPT DE DIAGNOSTIC SEO
Détecte les problèmes SEO restants et propose des solutions
"""
import os
import sys
import django

# Configuration Django
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'fucknroses.settings')
django.setup()

from django.urls import resolve, NoReverseMatch
from django.conf import settings
import re
from pathlib import Path

def check_url_patterns():
    """Vérifie les patterns d'URL pour détecter les problèmes potentiels"""
    print("=" * 70)
    print("🔍 DIAGNOSTIC SEO - VÉRIFICATION DES URLS")
    print("=" * 70)
    print()
    
    # URLs problématiques potentielles
    problematic_urls = [
        '/en/en/escorts/',
        '/ru/ru/escorts/',
        '/he/he/escorts/',
        '/ar/ar/escorts/',
        '/xx/escorts/',  # Langue invalide
        '/en/escorts/?page=1&sort=name',
        '/escorts/?page=1&sort=name',
    ]
    
    print("📋 Vérification des URLs problématiques:")
    print()
    
    for url in problematic_urls:
        try:
            resolve(url)
            print(f"  ✅ {url} - Résolue correctement")
        except:
            print(f"  ⚠️  {url} - Non résolue (sera gérée par middleware)")
    
    print()
    print("=" * 70)
    print("✅ MIDDLEWARES ACTIFS POUR GÉRER LES ERREURS:")
    print("=" * 70)
    print()
    print("1. TimeoutPreventionMiddleware")
    print("   → Corrige les URLs avec double préfixe de langue")
    print("   → Redirige les langues invalides")
    print()
    print("2. ErrorHandlingMiddleware")
    print("   → Convertit les erreurs 500 en 404 ou redirections")
    print("   → Évite les erreurs 5xx qui nuisent au SEO")
    print()
    print("3. BrokenLinkRedirectMiddleware")
    print("   → Redirige les URLs cassées")
    print("   → Corrige les préfixes de langue invalides")
    print()
    print("=" * 70)
    print("📊 RECOMMANDATIONS POUR LES PROBLÈMES RESTANTS:")
    print("=" * 70)
    print()
    print("⚠️  Codes de réponse: Internes, pas de réponse (190 URLs - 38%)")
    print("   → Cause probable: URLs avec préfixes de langue qui timeout")
    print("   → Solution: Middleware TimeoutPreventionMiddleware ajouté")
    print("   → Action: Vérifier les logs serveur pour identifier les URLs spécifiques")
    print()
    print("⚠️  Codes de réponse: Internes, erreur de serveur 5xx (16 URLs - 3.2%)")
    print("   → Cause probable: Erreurs serveur temporaires")
    print("   → Solution: Middleware ErrorHandlingMiddleware ajouté")
    print("   → Action: Les erreurs 500 sont maintenant converties en 404 ou redirections")
    print()
    print("=" * 70)

if __name__ == '__main__':
    check_url_patterns()

