import csv
import os
from django.core.management.base import BaseCommand
from django.conf import settings
from main.models import Country, City


class Command(BaseCommand):
    help = "Import countries and cities from taxonomy_export_final.csv"

    def add_arguments(self, parser):
        parser.add_argument(
            "--file",
            type=str,
            default="csv/taxonomy_export_final.csv",
            help="Path to the CSV file (default: csv/taxonomy_export_final.csv)",
        )
        parser.add_argument(
            "--clear",
            action="store_true",
            help="Clear existing countries and cities before import",
        )

    def handle(self, *args, **options):
        csv_file = os.path.join(settings.BASE_DIR, options["file"])

        if not os.path.exists(csv_file):
            self.stdout.write(self.style.ERROR(f"❌ File not found: {csv_file}"))
            return

        # Clear existing data if requested
        if options["clear"]:
            self.stdout.write("🗑️ Clearing existing countries and cities...")
            City.objects.all().delete()
            Country.objects.all().delete()
            self.stdout.write(self.style.SUCCESS("✅ Existing data cleared"))

        # Track statistics
        countries_created = 0
        cities_created = 0
        countries_cache = {}

        self.stdout.write(f"📂 Reading CSV file: {csv_file}")

        try:
            with open(csv_file, "r", encoding="utf-8") as file:
                reader = csv.DictReader(file)

                for row_num, row in enumerate(
                    reader, start=2
                ):  # Start at 2 because of header
                    country_name = row["Parent"].strip()
                    city_name = row["Child"].strip()

                    if not country_name or not city_name:
                        self.stdout.write(
                            self.style.WARNING(f"⚠️ Skipping empty row {row_num}")
                        )
                        continue

                    # Get or create country (use cache to avoid duplicate queries)
                    if country_name not in countries_cache:
                        country, created = Country.objects.get_or_create(
                            name=country_name
                        )
                        countries_cache[country_name] = country
                        if created:
                            countries_created += 1
                            self.stdout.write(f"🌍 Created country: {country_name}")
                    else:
                        country = countries_cache[country_name]

                    # Create city if it doesn't exist
                    city, created = City.objects.get_or_create(
                        name=city_name, country=country
                    )

                    if created:
                        cities_created += 1
                        if cities_created % 100 == 0:  # Progress indicator
                            self.stdout.write(f"🏙️ Created {cities_created} cities...")

        except Exception as e:
            self.stdout.write(self.style.ERROR(f"❌ Error reading CSV: {str(e)}"))
            return

        # Final statistics
        total_countries = Country.objects.count()
        total_cities = City.objects.count()

        self.stdout.write("\n" + "=" * 50)
        self.stdout.write(self.style.SUCCESS("🎉 IMPORT COMPLETED!"))
        self.stdout.write(f"📊 Countries created: {countries_created}")
        self.stdout.write(f"🏙️ Cities created: {cities_created}")
        self.stdout.write(f"🌍 Total countries in DB: {total_countries}")
        self.stdout.write(f"🏙️ Total cities in DB: {total_cities}")
        self.stdout.write("=" * 50)

        # Show some examples
        self.stdout.write("\n📋 Sample data:")
        for country in Country.objects.all()[:5]:
            city_count = country.cities.count()
            sample_cities = ", ".join([city.name for city in country.cities.all()[:3]])
            if city_count > 3:
                sample_cities += f" ... (+{city_count-3} more)"
            self.stdout.write(f"  🌍 {country.name}: {sample_cities}")
