#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Script pour vérifier quels pays riches du monde réel manquent complètement dans notre CSV
"""

import csv
import os


def check_missing_rich_countries():
    """
    Vérifie quels pays riches manquent complètement dans le CSV
    """

    # Liste complète des pays riches/développés du monde réel
    all_rich_countries = [
        # Europe Occidentale
        "France",
        "Germany",
        "United Kingdom",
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
        # Europe Centrale/Orientale
        "Poland",
        "Czech Republic",
        "Hungary",
        "Slovenia",
        "Slovakia",
        "Estonia",
        "Latvia",
        "Lithuania",
        "Croatia",
        "Bulgaria",
        "Romania",
        # Amérique du Nord
        "United States",
        "Canada",
        # Océanie
        "Australia",
        "New Zealand",
        # Asie développée
        "Japan",
        "South Korea",
        "Singapore",
        "Hong Kong",
        "Taiwan",
        # Pays du Golfe/Moyen-Orient riches
        "United Arab Emirates",
        "Qatar",
        "Bahrain",
        "Kuwait",
        "Saudi Arabia",
        "Oman",
        # Petits pays riches européens
        "Monaco",
        "Andorra",
        "Malta",
        "Cyprus",
        "Iceland",
        "Liechtenstein",
        "San Marino",
        "Vatican City",
        # Autres pays développés
        "Israel",
        "Chile",
        "Uruguay",
        "Turkey",
        # Grandes économies
        "China",
        "India",
        "Brazil",
        "Russia",
        "Mexico",
        "Argentina",
        "South Africa",
        # Caraïbes/Territoires riches
        "Bahamas",
        "Barbados",
        "Trinidad and Tobago",
        "Puerto Rico",
        "Virgin Islands",
        "Bermuda",
        "Cayman Islands",
        "Aruba",
        "Curacao",
        # Autres pays développés manqués potentiels
        "Brunei",  # Brunei - Très riche (pétrole)
        "Macao",  # Macao - Territoire riche
        "French Polynesia",  # Polynésie française - Territoire français
        "New Caledonia",  # Nouvelle-Calédonie - Territoire français
        "Guam",  # Guam - Territoire US
        "Greenland",  # Groenland - Territoire danois autonome
        "Faroe Islands",  # Îles Féroé - Territoire danois
        "Gibraltar",  # Gibraltar - Territoire britannique
        "Monaco",  # Déjà listé mais important
        "Jersey",  # Jersey - Dépendance britannique riche
        "Guernsey",  # Guernesey - Dépendance britannique riche
        "Isle of Man",  # Île de Man - Dépendance britannique
    ]

    # Lire les pays existants dans le CSV
    csv_file = "taxonomy_export.csv"
    existing_countries = set()

    if os.path.exists(csv_file):
        with open(csv_file, "r", encoding="utf-8") as file:
            reader = csv.DictReader(file)
            for row in reader:
                country = row["Parent"].strip()
                if country:
                    existing_countries.add(country)

    print("🔍 ANALYSE DES PAYS RICHES MANQUANTS DANS LE CSV")
    print("=" * 60)
    print(f"📊 Pays riches théoriques: {len(all_rich_countries)}")
    print(f"📊 Pays existants dans CSV: {len(existing_countries)}")

    # Trouver les pays manquants
    missing_countries = []

    for rich_country in all_rich_countries:
        # Vérifier différentes variantes du nom
        found = False
        variants = [
            rich_country,
            rich_country.replace(" ", "_"),
            rich_country.replace("_", " "),
        ]

        for variant in variants:
            if variant in existing_countries:
                found = True
                break

        if not found:
            missing_countries.append(rich_country)

    print(f"\n🚫 PAYS RICHES COMPLÈTEMENT MANQUANTS ({len(missing_countries)}):")
    print("-" * 50)

    if missing_countries:
        # Grouper par région
        europe_missing = [
            c
            for c in missing_countries
            if c
            in [
                "Liechtenstein",
                "San Marino",
                "Vatican City",
                "Jersey",
                "Guernsey",
                "Isle of Man",
                "Gibraltar",
                "Faroe Islands",
            ]
        ]
        asia_missing = [c for c in missing_countries if c in ["Brunei", "Macao"]]
        territories_missing = [
            c
            for c in missing_countries
            if c
            in [
                "French Polynesia",
                "New Caledonia",
                "Guam",
                "Greenland",
                "Bermuda",
                "Cayman Islands",
                "Aruba",
                "Curacao",
            ]
        ]

        if europe_missing:
            print("🇪🇺 EUROPE (micro-états et territoires):")
            for country in europe_missing:
                print(f"   • {country}")

        if asia_missing:
            print("\n🇦🇸 ASIE:")
            for country in asia_missing:
                print(f"   • {country}")

        if territories_missing:
            print("\n🏝️ TERRITOIRES/DÉPENDANCES:")
            for country in territories_missing:
                print(f"   • {country}")

        other_missing = [
            c
            for c in missing_countries
            if c not in europe_missing + asia_missing + territories_missing
        ]
        if other_missing:
            print("\n🌍 AUTRES:")
            for country in other_missing:
                print(f"   • {country}")
    else:
        print("✅ Aucun pays riche majeur manquant!")

    print(f"\n💡 RECOMMANDATIONS:")
    print("   • Les micro-états européens sont souvent exclus des bases de données")
    print("   • Les territoires d'outre-mer peuvent être inclus dans le pays principal")
    print("   • Certains pays peuvent avoir des noms différents dans le CSV")

    # Vérifier les pays existants qu'on pourrait avoir ratés
    print(f"\n🔍 VÉRIFICATION DES PAYS EXISTANTS:")
    potentially_rich = ["Kuwait", "Brunei", "Macao", "Bermuda"]
    for country in potentially_rich:
        if country in existing_countries:
            print(f"   ✅ {country} - EXISTE dans le CSV mais pas dans nos fichiers!")
        else:
            print(f"   ❌ {country} - N'existe pas dans le CSV")


if __name__ == "__main__":
    check_missing_rich_countries()
