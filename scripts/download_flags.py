import requests
from pathlib import Path

# Créer le dossier flags s'il n'existe pas
flags_dir = Path("static/images/flags")
flags_dir.mkdir(parents=True, exist_ok=True)

# Liste des pays avec leurs codes ISO
COUNTRIES = {
    "albania": "al",
    "algeria": "dz",
    "andorra": "ad",
    "angola": "ao",
    "argentina": "ar",
    "australia": "au",
    "austria": "at",
    "azerbaijan": "az",
    "bahamas": "bs",
    "bahrain": "bh",
    "bangladesh": "bd",
    "barbados": "bb",
    "belarus": "by",
    "belgium": "be",
    "bolivia": "bo",
    "bosnia-and-herzegovina": "ba",
    "brazil": "br",
    "bulgaria": "bg",
    "cambodia": "kh",
    "cameroon": "cm",
    "canada": "ca",
    "chile": "cl",
    "china": "cn",
    "colombia": "co",
    "costa-rica": "cr",
    "cote-divoire": "ci",
    "croatia": "hr",
    "cuba": "cu",
    "cyprus": "cy",
    "czech-republic": "cz",
    "denmark": "dk",
    "dominican-republic": "do",
    "ecuador": "ec",
    "egypt": "eg",
    "el-salvador": "sv",
    "estonia": "ee",
    "ethiopia": "et",
    "fiji": "fj",
    "finland": "fi",
    "france": "fr",
    "georgia": "ge",
    "germany": "de",
    "ghana": "gh",
    "greece": "gr",
    "guatemala": "gt",
    "guyana": "gy",
    "haiti": "ht",
    "honduras": "hn",
    "hong-kong": "hk",
    "hungary": "hu",
    "iceland": "is",
    "india": "in",
    "indonesia": "id",
    "iran": "ir",
    "iraq": "iq",
    "ireland": "ie",
    "israel": "il",
    "italy": "it",
    "jamaica": "jm",
    "japan": "jp",
    "jordan": "jo",
    "kazakhstan": "kz",
    "kenya": "ke",
    "kosovo": "xk",
    "kyrgyzstan": "kg",
    "latvia": "lv",
    "lebanon": "lb",
    "libya": "ly",
    "liechtenstein": "li",
    "lithuania": "lt",
    "luxembourg": "lu",
    "macedonia": "mk",
    "malaysia": "my",
    "malta": "mt",
    "mexico": "mx",
    "moldova": "md",
    "monaco": "mc",
    "mongolia": "mn",
    "montenegro": "me",
    "morocco": "ma",
    "myanmar": "mm",
    "nepal": "np",
    "netherlands": "nl",
    "new-zealand": "nz",
    "nicaragua": "ni",
    "nigeria": "ng",
    "norway": "no",
    "oman": "om",
    "pakistan": "pk",
    "panama": "pa",
    "papua-new-guinea": "pg",
    "paraguay": "py",
    "peru": "pe",
    "philippines": "ph",
    "poland": "pl",
    "portugal": "pt",
    "puerto-rico": "pr",
    "qatar": "qa",
    "romania": "ro",
    "russia": "ru",
    "samoa": "ws",
    "saudi-arabia": "sa",
    "senegal": "sn",
    "serbia": "rs",
    "singapore": "sg",
    "slovakia": "sk",
    "slovenia": "si",
    "solomon-islands": "sb",
    "south-africa": "za",
    "south-korea": "kr",
    "spain": "es",
    "sri-lanka": "lk",
    "suriname": "sr",
    "sweden": "se",
    "switzerland": "ch",
    "taiwan": "tw",
    "tajikistan": "tj",
    "tanzania": "tz",
    "thailand": "th",
    "trinidad-and-tobago": "tt",
    "tunisia": "tn",
    "turkey": "tr",
    "turkmenistan": "tm",
    "ukraine": "ua",
    "united-arab-emirates": "ae",
    "united-kingdom": "gb",
    "united-states": "us",
    "uruguay": "uy",
    "uzbekistan": "uz",
    "vanuatu": "vu",
    "venezuela": "ve",
    "vietnam": "vn",
    "virgin-islands": "vi",
}


def download_flag(country_name, country_code):
    """Télécharge le drapeau SVG pour un pays donné"""
    url = f"https://flagcdn.com/w640/{country_code}.png"
    flag_path = flags_dir / f"{country_name}.png"

    try:
        response = requests.get(url)
        response.raise_for_status()

        with open(flag_path, "wb") as f:
            f.write(response.content)
        print(f"✓ Downloaded flag for {country_name}")
        return True
    except Exception as e:
        print(f"✗ Failed to download flag for {country_name}: {str(e)}")
        return False


def create_placeholder_flag():
    """Crée une image de drapeau par défaut"""
    placeholder_path = flags_dir / "placeholder-flag.png"

    # URL d'une image de drapeau générique grise
    placeholder_url = "https://upload.wikimedia.org/wikipedia/commons/thumb/b/b0/No_flag.svg/640px-No_flag.svg.png"

    try:
        response = requests.get(placeholder_url)
        response.raise_for_status()

        with open(placeholder_path, "wb") as f:
            f.write(response.content)
        print("✓ Created placeholder flag")
    except Exception as e:
        print(f"✗ Failed to create placeholder flag: {str(e)}")


def main():
    print("Starting flag download...")
    success_count = 0

    # Télécharger tous les drapeaux
    for country_name, country_code in COUNTRIES.items():
        if download_flag(country_name, country_code):
            success_count += 1

    # Créer le drapeau par défaut
    create_placeholder_flag()

    print(
        f"\nDownload complete! Successfully downloaded {success_count} flags out of {len(COUNTRIES)} countries."
    )


if __name__ == "__main__":
    main()
