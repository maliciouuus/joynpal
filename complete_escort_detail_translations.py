#!/usr/bin/env python3
"""
🏢 COMPLÈTE LES TRADUCTIONS ESCORT DETAIL
Remplit automatiquement les clés manquantes avec des traductions appropriées
"""
import json
from pathlib import Path

ESCORT_DETAIL_DIR = Path(__file__).parent / 'translations' / 'components' / 'escort_detail'

# Traductions manquantes pour chaque langue
TRANSLATIONS = {
    'en': {
        '30_minutes': '30 Minutes',
        'add_to_favorites': 'Add to Favorites',
        'already_reviewed': 'You have already reviewed this profile',
        'based_on': 'Based on',
        'be_first': 'Be the first to share your experience!',
        'body_art': 'Body Art',
        'contact_me': 'Contact Me',
        'creator': 'CREATOR',
        'cup_size': 'Cup Size',
        'favorited': 'Favorited',
        'fetish': 'Fetish',
        'finger_in_ass': 'Finger in Ass',
        'hair_length': 'Hair Length',
        'high_heels': 'High Heels',
        'i_can_host': 'I can host',
        'i_can_travel_to_you': 'I can travel to you',
        'incall': 'Incall',
        'languages': 'Languages',
        'lap_dance': 'Lap Dance',
        'latex': 'Latex',
        'leather': 'Leather',
        'line': 'Line',
        'lingerie': 'Lingerie',
        'location': 'Location',
        'log_in': 'Log In',
        'men': 'Men',
        'message_me': 'Message Me',
        'mym': 'MYM',
        'nationality': 'Nationality',
        'no_reviews_yet': 'No reviews yet',
        'onlyfans': 'OnlyFans',
        'oral_services': 'Oral Services',
        'oral_with_condom': 'Oral with Condom',
        'outcall': 'Outcall',
        'owo': 'OWO (Oral Without)',
        'phone': 'Phone',
        'physical_attributes': 'Physical Attributes',
        'piercings': 'Piercings',
        'please_login': 'Please log in to leave a review',
        'pornhub': 'Pornhub',
        'pse': 'PSE (Pornstar Experience)',
        'pubic_hair': 'Pubic Hair',
        'rating': 'Rating',
        'rates': 'Rates',
        'remove_from_favorites': 'Remove from Favorites',
        'reviews_count': 'review',
        'reviews_count_plural': 'reviews',
        'reviews_ratings': 'Reviews & Ratings',
        'rimming': 'Rimming',
        'role_play': 'Role Play',
        'rough_sex': 'Rough Sex',
        'sensual_massage': 'Sensual Massage',
        'service_areas': 'Service Areas',
        'service_types': 'Service Types',
        'services_for': 'Services For',
        'services_offered': 'Services Offered',
        'sex_toys': 'Sex Toys',
        'share_experience': 'Share your experience with',
        'show_performance': 'Show & Performance',
        'singing': 'Singing',
        'snapchat': 'Snapchat',
        'spanking': 'Spanking',
        'specialty': 'Specialty',
        'squirting': 'Squirting',
        'stockings': 'Stockings',
        'striptease': 'Striptease',
        'submission': 'Submission',
        'submit_review': 'Submit Review',
        'swallow': 'Swallow',
        'tattoos': 'Tattoos',
        'telegram': 'Telegram',
        'threesome_ffm': 'Threesome FFM',
        'threesome_mfm': 'Threesome MFM',
        'toys_accessories': 'Toys & Accessories',
        'toys_in_ass': 'Toys in Ass',
        'trans_tv': 'Trans/TV',
        'uniform': 'Uniform',
        'verified': 'VERIFIED',
        'verified_badge': 'VERIFIED',
        'verified_creator': 'VERIFIED CREATOR',
        'verified_review_plural': 'verified reviews',
        'verified_review_singular': 'verified review',
        'viber': 'Viber',
        'video': 'Video',
        'visit_profile': 'Visit Profile',
        'visit_site': 'Visit Site',
        'water_sports': 'Water Sports',
        'wechat': 'WeChat',
        'website': 'Website',
        'whatsapp': 'WhatsApp',
        'women': 'Women',
        'write_review': 'Write a Review',
        'your_experience': 'Your Experience',
        'group_sex': 'Group Sex (4+)',
    },
    'fr': {
        '30_minutes': '30 Minutes',
        'add_to_favorites': 'Ajouter aux Favoris',
        'already_reviewed': 'Vous avez déjà évalué ce profil',
        'based_on': 'Basé sur',
        'be_first': 'Soyez le premier à partager votre expérience!',
        'body_art': 'Art Corporel',
        'contact_me': 'Contactez-moi',
        'creator': 'CRÉATRICE',
        'cup_size': 'Bonnet',
        'favorited': 'En Favoris',
        'fetish': 'Fétichisme',
        'finger_in_ass': 'Doigt dans l\'Anus',
        'hair_length': 'Longueur de Cheveux',
        'high_heels': 'Talons Hauts',
        'i_can_host': 'Je peux recevoir',
        'i_can_travel_to_you': 'Je peux me déplacer',
        'incall': 'Chez moi',
        'languages': 'Langues',
        'lap_dance': 'Lap Dance',
        'latex': 'Latex',
        'leather': 'Cuir',
        'line': 'Line',
        'lingerie': 'Lingerie',
        'location': 'Localisation',
        'log_in': 'Se Connecter',
        'men': 'Hommes',
        'message_me': 'Envoyez-moi un message',
        'mym': 'MYM',
        'nationality': 'Nationalité',
        'no_reviews_yet': 'Aucun avis pour le moment',
        'onlyfans': 'OnlyFans',
        'oral_services': 'Services Oraux',
        'oral_with_condom': 'Oral avec Préservatif',
        'outcall': 'Déplacement',
        'owo': 'OWO (Oral sans)',
        'phone': 'Téléphone',
        'physical_attributes': 'Attributs Physiques',
        'piercings': 'Piercings',
        'please_login': 'Veuillez vous connecter pour laisser un avis',
        'pornhub': 'Pornhub',
        'pse': 'PSE (Expérience Pornstar)',
        'pubic_hair': 'Pilosité Pubienne',
        'rating': 'Note',
        'rates': 'Tarifs',
        'remove_from_favorites': 'Retirer des Favoris',
        'reviews_count': 'avis',
        'reviews_count_plural': 'avis',
        'reviews_ratings': 'Avis & Notes',
        'rimming': 'Anulingus',
        'role_play': 'Jeu de Rôle',
        'rough_sex': 'Sexe Brutal',
        'sensual_massage': 'Massage Sensuel',
        'service_areas': 'Zones de Service',
        'service_types': 'Types de Service',
        'services_for': 'Services Pour',
        'services_offered': 'Services Proposés',
        'sex_toys': 'Jouets Sexuels',
        'share_experience': 'Partagez votre expérience avec',
        'show_performance': 'Spectacle & Performance',
        'singing': 'Chant',
        'snapchat': 'Snapchat',
        'spanking': 'Fessée',
        'specialty': 'Spécialité',
        'squirting': 'Squirting',
        'stockings': 'Bas',
        'striptease': 'Striptease',
        'submission': 'Soumission',
        'submit_review': 'Soumettre l\'Avis',
        'swallow': 'Avaler',
        'tattoos': 'Tatouages',
        'telegram': 'Telegram',
        'threesome_ffm': 'Plan à Trois FFH',
        'threesome_mfm': 'Plan à Trois HFH',
        'toys_accessories': 'Jouets & Accessoires',
        'toys_in_ass': 'Jouets dans l\'Anus',
        'trans_tv': 'Trans/TV',
        'uniform': 'Uniforme',
        'verified': 'VÉRIFIÉE',
        'verified_badge': 'VÉRIFIÉE',
        'verified_creator': 'CRÉATRICE VÉRIFIÉE',
        'verified_review_plural': 'avis vérifiés',
        'verified_review_singular': 'avis vérifié',
        'viber': 'Viber',
        'video': 'Vidéo',
        'visit_profile': 'Visiter le Profil',
        'visit_site': 'Visiter le Site',
        'water_sports': 'Sports Aquatiques',
        'wechat': 'WeChat',
        'website': 'Site Web',
        'whatsapp': 'WhatsApp',
        'women': 'Femmes',
        'write_review': 'Écrire un Avis',
        'your_experience': 'Votre Expérience',
        'group_sex': 'Sexe en Groupe (4+)',
    },
}

# Copier les traductions FR vers les autres langues avec indication "TO TRANSLATE"
for lang in ['ru', 'he', 'ar']:
    TRANSLATIONS[lang] = {key: f"[{lang.upper()}] {val}" for key, val in TRANSLATIONS['fr'].items()}

def complete_translations():
    """Complète les fichiers JSON avec les traductions manquantes"""
    print("=" * 100)
    print("🔧 COMPLÉTION DES TRADUCTIONS ESCORT_DETAIL")
    print("=" * 100)
    
    for lang in ['en', 'fr', 'ru', 'he', 'ar']:
        json_file = ESCORT_DETAIL_DIR / f'{lang}.json'
        
        if not json_file.exists():
            print(f"⚠️  {lang.upper()}: fichier non trouvé")
            continue
        
        # Charger le fichier existant
        with open(json_file, 'r', encoding='utf-8') as f:
            data = json.load(f)
        
        # Compter les clés en MAJUSCULES (non traduites)
        uppercase_keys = [k for k, v in data.items() if v.isupper() or v.startswith('[')]
        
        # Compléter avec les traductions
        updated = 0
        for key in uppercase_keys:
            if key in TRANSLATIONS[lang]:
                data[key] = TRANSLATIONS[lang][key]
                updated += 1
        
        # Sauvegarder
        with open(json_file, 'w', encoding='utf-8') as f:
            json.dump(data, f, ensure_ascii=False, indent=2)
        
        print(f"✅ {lang.upper()}: {updated} traductions ajoutées")
    
    print("\n✅ Complétion terminée!")
    print("\n💡 Note: Les traductions RU/HE/AR sont préfixées avec [LANG] - à traduire manuellement")

if __name__ == '__main__':
    complete_translations()

