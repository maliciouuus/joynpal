#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Script pour déplacer les pays riches dans un dossier séparé
"""

import os
import shutil


def move_rich_countries():
    """
    Déplace les pays riches du dossier countries vers countries/pays_riches
    """

    # Liste des pays riches (même liste qu'avant)
    rich_countries = [
        # Europe Occidentale
        "France",
        "Germany",
        "United_Kingdom",
        "Italy",
        "Spain",
        "Netherlands",
        "Belgium",
        "Switzerland",
        "Austria",
        "Sweden",
        "Norway",
        "Denmark",
        "Finland",
        "Ireland",
        "Luxembourg",
        "Portugal",
        "Greece",
        # Europe Centrale/Orientale développée
        "Poland",
        "Czech_Republic",
        "Hungary",
        "Slovenia",
        "Slovakia",
        "Estonia",
        "Latvia",
        "Lithuania",
        "Croatia",
        # Amérique du Nord
        "United_States",
        "Canada",
        # Océanie
        "Australia",
        "New_Zealand",
        # Asie développée
        "Japan",
        "South_Korea",
        "Singapore",
        "Hong_Kong",
        "Taiwan",
        # Pays du Golfe/Moyen-Orient riches
        "United_Arab_Emirates",
        "Qatar",
        "Bahrain",
        "Saudi_Arabia",
        "Oman",
        # Petits pays riches
        "Monaco",
        "Andorra",
        "Malta",
        "Cyprus",
        "Iceland",
        # Autres pays développés
        "Israel",
        "Chile",
        "Uruguay",
    ]

    source_dir = "countries"
    target_dir = "countries/pays_riches"

    # Vérifier que le dossier source existe
    if not os.path.exists(source_dir):
        print(f"❌ Dossier {source_dir} non trouvé")
        return

    # Créer le dossier de destination
    if os.path.exists(target_dir):
        shutil.rmtree(target_dir)
    os.makedirs(target_dir)

    print(f"📁 Création du dossier: {target_dir}")
    print("🏆 Déplacement des pays riches...")
    print("=" * 50)

    moved_count = 0

    # Déplacer chaque pays riche
    for country in rich_countries:
        source_file = f"{source_dir}/{country}.txt"
        target_file = f"{target_dir}/{country}.txt"

        if os.path.exists(source_file):
            shutil.move(source_file, target_file)
            print(f"✅ {country.replace('_', ' ')} → déplacé")
            moved_count += 1
        else:
            print(f"⚠️  {country.replace('_', ' ')} - fichier non trouvé")

    # Compter les fichiers restants
    remaining_files = [f for f in os.listdir(source_dir) if f.endswith(".txt")]

    print("=" * 50)
    print(f"🎉 Déplacement terminé!")
    print(f"🏆 {moved_count} pays riches déplacés vers: {target_dir}")
    print(f"🌍 {len(remaining_files)} pays restants dans: {source_dir}")

    # Afficher quelques exemples de pays restants
    if remaining_files:
        print(f"\n🚫 Exemples de pays restants (non riches):")
        for i, filename in enumerate(remaining_files[:10]):
            country_name = filename.replace(".txt", "").replace("_", " ")
            print(f"   • {country_name}")
        if len(remaining_files) > 10:
            print(f"   • ... et {len(remaining_files) - 10} autres")


if __name__ == "__main__":
    print("🚀 Déplacement des pays riches...")
    print("=" * 50)
    move_rich_countries()
