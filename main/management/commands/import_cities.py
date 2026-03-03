import csv
import os
from django.core.management.base import BaseCommand
from main.models import Country, City


class Command(BaseCommand):
    help = "Import cities from CSV file"

    def handle(self, *args, **options):
        csv_file_path = os.path.join(
            os.path.dirname(
                os.path.dirname(os.path.dirname(os.path.dirname(__file__)))
            ),
            "csv",
            "taxonomy_export.csv",
        )

        if not os.path.exists(csv_file_path):
            self.stdout.write(
                self.style.ERROR(f"CSV file not found at {csv_file_path}")
            )
            return

        # Lire le fichier CSV
        with open(csv_file_path, "r", encoding="utf-8") as csvfile:
            reader = csv.DictReader(csvfile)

            # Dictionnaire pour organiser les villes par pays
            cities_by_country = {}

            for row in reader:
                parent = row["Parent"].strip()
                child = row["Child"].strip()

                # Le parent est le pays, l'enfant est la ville
                if parent and child:
                    if parent not in cities_by_country:
                        cities_by_country[parent] = []
                        self.stdout.write(f"Found country: {parent}")

                    if child not in cities_by_country[parent]:
                        cities_by_country[parent].append(child)
                        self.stdout.write(f"  - Added city: {child} to {parent}")

        # Créer les pays et villes
        for country_name, cities in cities_by_country.items():
            # Créer ou récupérer le pays
            country, created = Country.objects.get_or_create(name=country_name)
            if created:
                self.stdout.write(f"Created country: {country_name}")

            # Créer les villes pour ce pays
            for city_name in cities:
                city, created = City.objects.get_or_create(
                    name=city_name, country=country
                )
                if created:
                    self.stdout.write(f"Created city: {city_name} in {country_name}")

        self.stdout.write(self.style.SUCCESS("Successfully imported all cities!"))
