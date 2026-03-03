#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Script simple pour créer un fichier par pays à partir de taxonomy_export.csv
"""

import csv
import os
from collections import defaultdict


def create_country_files():
    """
    Lit taxonomy_export.csv et crée un fichier par pays
    """
    csv_file = "taxonomy_export.csv"

    if not os.path.exists(csv_file):
        print(f"❌ Fichier {csv_file} non trouvé")
        return

    # Dictionnaire pour stocker les villes par pays
    countries = defaultdict(list)

    # Lire le CSV
    with open(csv_file, "r", encoding="utf-8") as file:
        reader = csv.DictReader(file)
        for row in reader:
            country = row["Parent"].strip()
            city = row["Child"].strip()
            if country and city:
                countries[country].append(city)

    # Créer dossier de sortie
    output_dir = "countries"
    if not os.path.exists(output_dir):
        os.makedirs(output_dir)

    print(f"📁 Création des fichiers dans: {output_dir}/")

    # Créer un fichier par pays
    for country, cities in countries.items():
        cities.sort()  # Trier alphabétiquement

        # Nom de fichier sécurisé
        safe_name = country.replace(" ", "_").replace("/", "_").replace("\\", "_")
        filename = f"{output_dir}/{safe_name}.txt"

        # Écrire le fichier
        with open(filename, "w", encoding="utf-8") as file:
            file.write(f"{country}\n")
            file.write("-" * len(country) + "\n")
            for city in cities:
                file.write(f"{city}\n")

        print(f"✅ {country}: {len(cities)} villes")

    print(f"\n🎉 Terminé! {len(countries)} pays créés")


if __name__ == "__main__":
    create_country_files()
