#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Script pour déplacer les pays riches oubliés
"""

import os
import shutil


def move_missing_rich_countries():
    """
    Déplace les pays riches qu'on a oubliés
    """

    # Pays riches oubliés qu'il faut déplacer
    missing_rich_countries = [
        # Europe de l'Est - Membres UE
        "Bulgaria",  # Bulgarie - Membre UE depuis 2007
        "Romania",  # Roumanie - Membre UE depuis 2007
        # Pays développés d'Asie/Moyen-Orient
        "Turkey",  # Turquie - Économie développée, membre G20
        # Pays du Golfe manqués
        # 'Kuwait' serait ici mais le fichier n'existe pas dans le CSV
        # Autres pays développés potentiels
        "South_Africa",  # Afrique du Sud - Économie la plus développée d'Afrique
        "Mexico",  # Mexique - Membre OCDE, économie développée
        "Argentina",  # Argentine - Économie relativement développée
        "Brazil",  # Brésil - Grande économie émergente, membre G20
        "Russia",  # Russie - Grande économie, membre G20
        "China",  # Chine - 2ème économie mondiale
        "India",  # Inde - Grande économie émergente
        # Pays des Caraïbes développés
        "Bahamas",  # Bahamas - PIB par habitant élevé
        "Barbados",  # Barbade - Pays développé des Caraïbes
        "Trinidad_And_Tobago",  # Trinité-et-Tobago - Riche en pétrole
        # Autres territoires riches
        "Puerto_Rico",  # Porto Rico - Territoire US développé
        "Virgin_Islands",  # Îles Vierges - Territoire développé
    ]

    source_dir = "countries"
    target_dir = "countries/pays_riches"

    print("🔍 Analyse des pays riches oubliés...")
    print("=" * 50)

    moved_count = 0

    # Déplacer chaque pays riche oublié
    for country in missing_rich_countries:
        source_file = f"{source_dir}/{country}.txt"
        target_file = f"{target_dir}/{country}.txt"

        if os.path.exists(source_file):
            shutil.move(source_file, target_file)
            print(f"✅ {country.replace('_', ' ')} → déplacé vers pays riches")
            moved_count += 1
        else:
            print(f"⚠️  {country.replace('_', ' ')} - fichier non trouvé")

    # Compter les fichiers restants
    remaining_files = [f for f in os.listdir(source_dir) if f.endswith(".txt")]
    rich_files = [f for f in os.listdir(target_dir) if f.endswith(".txt")]

    print("=" * 50)
    print(f"🎉 Déplacement des pays oubliés terminé!")
    print(f"🏆 {moved_count} pays supplémentaires déplacés")
    print(f"📊 Total pays riches: {len(rich_files)}")
    print(f"🌍 Pays restants: {len(remaining_files)}")

    # Afficher les pays restants (vraiment pauvres/en développement)
    if remaining_files:
        print(f"\n🚫 Pays vraiment en développement restants:")
        remaining_countries = [
            f.replace(".txt", "").replace("_", " ") for f in remaining_files
        ]
        remaining_countries.sort()

        for i, country in enumerate(remaining_countries):
            print(f"   • {country}")
            if i >= 15:  # Limiter l'affichage
                print(f"   • ... et {len(remaining_countries) - 16} autres")
                break


if __name__ == "__main__":
    print("🚀 Déplacement des pays riches oubliés...")
    print("=" * 50)
    move_missing_rich_countries()
