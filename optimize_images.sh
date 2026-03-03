#!/bin/bash
# Script pour optimiser les images volumineuses
# Nécessite: imagemagick, optipng, jpegoptim (ou alternatives)

echo "🖼️  Optimisation des images volumineuses..."

# Vérifier si les outils sont disponibles
if ! command -v convert &> /dev/null; then
    echo "⚠️  ImageMagick non trouvé. Installation recommandée:"
    echo "   sudo apt-get install imagemagick"
    echo "   ou: sudo yum install ImageMagick"
fi

# Images à optimiser
IMAGES=(
    "static/images/cardverify.png"
    "static/images/independent-escort.jpg"
    "static/images/member.jpg"
    "static/images/agency-escort.jpg"
)

# Créer un dossier de backup
BACKUP_DIR="static/images/backup_$(date +%Y%m%d_%H%M%S)"
mkdir -p "$BACKUP_DIR"

for img in "${IMAGES[@]}"; do
    if [ -f "$img" ]; then
        echo "📸 Optimisation de: $img"
        
        # Backup
        cp "$img" "$BACKUP_DIR/"
        
        # Obtenir la taille originale
        ORIGINAL_SIZE=$(stat -f%z "$img" 2>/dev/null || stat -c%s "$img" 2>/dev/null)
        ORIGINAL_SIZE_KB=$((ORIGINAL_SIZE / 1024))
        
        # Optimiser selon le type
        if [[ "$img" == *.png ]]; then
            # Optimiser PNG avec optipng (si disponible) ou convert
            if command -v optipng &> /dev/null; then
                optipng -o2 -quiet "$img"
            elif command -v convert &> /dev/null; then
                convert "$img" -strip -quality 85 "$img.tmp" && mv "$img.tmp" "$img"
            fi
        elif [[ "$img" == *.jpg ]] || [[ "$img" == *.jpeg ]]; then
            # Optimiser JPEG avec jpegoptim (si disponible) ou convert
            if command -v jpegoptim &> /dev/null; then
                jpegoptim --max=85 --strip-all "$img"
            elif command -v convert &> /dev/null; then
                convert "$img" -strip -quality 85 "$img.tmp" && mv "$img.tmp" "$img"
            fi
        fi
        
        # Obtenir la nouvelle taille
        NEW_SIZE=$(stat -f%z "$img" 2>/dev/null || stat -c%s "$img" 2>/dev/null)
        NEW_SIZE_KB=$((NEW_SIZE / 1024))
        REDUCTION=$((ORIGINAL_SIZE_KB - NEW_SIZE_KB))
        PERCENT=$((REDUCTION * 100 / ORIGINAL_SIZE_KB))
        
        echo "   ✅ $ORIGINAL_SIZE_KB Ko → $NEW_SIZE_KB Ko (réduction: $REDUCTION Ko, $PERCENT%)"
    else
        echo "   ⚠️  Fichier non trouvé: $img"
    fi
done

echo ""
echo "✅ Optimisation terminée!"
echo "📦 Backups sauvegardés dans: $BACKUP_DIR"

