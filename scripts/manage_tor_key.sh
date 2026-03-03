#!/bin/bash

# 🔐 Tor Key Management Script
# ============================

TOR_KEY_FILE="tor_keys/hs_ed25519_secret_key"
TOR_KEY_BASE64_FILE="tor_private_key_base64.txt"

case "$1" in
    "generate")
        echo "🔑 Generating new Tor key..."
        mkdir -p tor_keys
        # Generate a dummy key (Tor will create the real one)
        touch "$TOR_KEY_FILE"
        echo "✅ Tor key placeholder created. Real key will be generated on first run."
        ;;
    
    "export")
        if [ -f "$TOR_KEY_FILE" ]; then
            echo "📤 Exporting Tor key to base64..."
            base64 -w 0 "$TOR_KEY_FILE" > "$TOR_KEY_BASE64_FILE"
            echo "✅ Key exported to $TOR_KEY_BASE64_FILE"
            echo "💡 You can use this for TOR_PRIVATE_KEY environment variable"
        else
            echo "❌ No Tor key found at $TOR_KEY_FILE"
        fi
        ;;
    
    "import")
        if [ -z "$2" ]; then
            echo "❌ Usage: $0 import <base64_key>"
            exit 1
        fi
        echo "📥 Importing Tor key from base64..."
        mkdir -p tor_keys
        echo "$2" | base64 -d > "$TOR_KEY_FILE"
        chmod 600 "$TOR_KEY_FILE"
        echo "✅ Tor key imported successfully"
        ;;
    
    "backup")
        if [ -f "$TOR_KEY_FILE" ]; then
            BACKUP_FILE="tor_key_backup_$(date +%Y%m%d_%H%M%S).key"
            cp "$TOR_KEY_FILE" "$BACKUP_FILE"
            echo "💾 Tor key backed up to $BACKUP_FILE"
        else
            echo "❌ No Tor key found to backup"
        fi
        ;;
    
    "status")
        echo "🔍 Tor Key Status:"
        if [ -f "$TOR_KEY_FILE" ]; then
            echo "✅ Key file exists: $TOR_KEY_FILE"
            echo "📊 File size: $(stat -c%s "$TOR_KEY_FILE") bytes"
            echo "🔒 Permissions: $(stat -c%a "$TOR_KEY_FILE")"
        else
            echo "❌ No key file found"
        fi
        
        if [ -f "$TOR_KEY_BASE64_FILE" ]; then
            echo "✅ Base64 export exists: $TOR_KEY_BASE64_FILE"
        fi
        ;;
    
    *)
        echo "🔐 Tor Key Management"
        echo "===================="
        echo "Usage: $0 {generate|export|import|backup|status}"
        echo ""
        echo "Commands:"
        echo "  generate  - Create placeholder for new Tor key"
        echo "  export    - Export existing key to base64 format"
        echo "  import    - Import key from base64 string"
        echo "  backup    - Create backup of current key"
        echo "  status    - Show current key status"
        echo ""
        echo "Examples:"
        echo "  $0 generate"
        echo "  $0 export"
        echo "  $0 import 'LS0tLS1CRUdJTi...'"
        echo "  $0 status"
        ;;
esac 