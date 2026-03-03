#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Script pour générer un fichier CSV final au format taxonomy_export.csv
Combine tous les pays (riches + en développement) depuis les fichiers TXT
"""
import csv
import os
from pathlib import Path


def generate_final_taxonomy():
    """
    Génère un fichier CSV final combinant tous les pays et villes
    """
    print("🚀 Génération du fichier taxonomy final...")
    print("=" * 60)

    # Chemins des dossiers
    countries_dir = Path("countries")
    rich_countries_dir = Path("countries/pays_riches")
    output_file = "taxonomy_export_final.csv"

    # Liste pour stocker toutes les combinaisons pays-ville
    all_entries = []

    # Traiter les pays en développement
    print("📊 Traitement des pays en développement...")
    if countries_dir.exists():
        for txt_file in countries_dir.glob("*.txt"):
            country_name = process_country_file(txt_file, all_entries, "🌍")
            if country_name:
                print(f"   ✅ {country_name}")

    print(f"\n🏆 Traitement des pays riches...")
    # Traiter les pays riches
    if rich_countries_dir.exists():
        for txt_file in rich_countries_dir.glob("*.txt"):
            country_name = process_country_file(txt_file, all_entries, "🏆")
            if country_name:
                print(f"   ✅ {country_name}")

    # Trier par pays puis par ville
    all_entries.sort(key=lambda x: (x["Parent"], x["Child"]))

    # Écrire le fichier CSV
    print(f"\n📝 Écriture du fichier CSV...")
    with open(output_file, "w", newline="", encoding="utf-8") as csvfile:
        fieldnames = ["Parent", "Child"]
        writer = csv.DictWriter(csvfile, fieldnames=fieldnames)

        # Écrire l'en-tête
        writer.writeheader()

        # Écrire toutes les entrées
        for entry in all_entries:
            writer.writerow(entry)

    # Statistiques finales
    countries = set(entry["Parent"] for entry in all_entries)
    cities = len(all_entries)

    print(f"\n🎉 GÉNÉRATION TERMINÉE !")
    print(f"📄 Fichier créé : {output_file}")
    print(f"🌍 Pays total : {len(countries)}")
    print(f"🏙️ Villes total : {cities}")
    print(f"📊 Moyenne : {cities / len(countries):.1f} villes/pays")

    # Afficher un aperçu
    print(f"\n👀 APERÇU (10 premières lignes) :")
    print("-" * 40)
    for i, entry in enumerate(all_entries[:10]):
        print(f"   {entry['Parent']} → {entry['Child']}")
    if len(all_entries) > 10:
        print(f"   ... et {len(all_entries) - 10} autres lignes")


def process_country_file(txt_file, all_entries, emoji):
    """
    Traite un fichier TXT de pays et ajoute les entrées à la liste
    """
    try:
        with open(txt_file, "r", encoding="utf-8") as file:
            lines = file.readlines()

        if len(lines) < 3:
            return None

        # Le nom du pays est sur la première ligne
        country_name = lines[0].strip()

        # Les villes commencent à partir de la ligne 3 (après le pays et la ligne de séparation)
        cities = []
        for line in lines[2:]:
            city = line.strip()
            if city:  # Ignorer les lignes vides
                cities.append(city)

        # Ajouter toutes les combinaisons pays-ville
        for city in cities:
            all_entries.append({"Parent": country_name, "Child": city})

        return f"{country_name} ({len(cities)} villes)"

    except Exception as e:
        print(f"   ❌ Erreur avec {txt_file}: {e}")
        return None


if __name__ == "__main__":
    # Changer vers le bon répertoire
    script_dir = Path(__file__).parent
    os.chdir(script_dir)

    generate_final_taxonomy()
