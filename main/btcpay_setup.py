"""
Script pour configurer BTCPay Server
"""
import btcpay.crypto
from btcpay import BTCPayClient
from decouple import config
from ecdsa import SigningKey, SECP256k1
import base64

# Configuration
BTCPAY_URL = config('BTCPAY_API_URL', default='https://btcpay.fucknroses.com')

# Générer une nouvelle clé privée
privkey = btcpay.crypto.generate_privkey()
print("\n=== Clé Privée Générée ===")
print(privkey)

# Générer la clé publique
signing_key = SigningKey.from_pem(privkey)
verifying_key = signing_key.get_verifying_key()
point = verifying_key.pubkey.point
x = point.x()
y = point.y()

# Format requis par BTCPay
public_key = '04' + hex(x)[2:].zfill(64) + hex(y)[2:].zfill(64)
print("\n=== Clé Publique (à copier dans BTCPay) ===")
print(public_key)

print("\n=== Instructions ===")
print("1. Allez dans BTCPay Server > Store Settings > Access Tokens")
print("2. Cliquez sur 'Create new token'")
print("3. Donnez un label (par exemple 'FuckNRoses Integration')")
print("4. Collez la clé publique ci-dessus dans le champ 'Public Key'")
print("5. Cliquez sur 'Submit'")
print("6. Copiez le token généré")

token = input("\nToken généré : ")

print("\n=== Configuration pour .env ===")
print("Ajoutez ces lignes à votre fichier .env :")
print(f"BTCPAY_API_URL={BTCPAY_URL}")

# Formater la clé privée en une seule ligne
privkey_oneline = privkey.replace('\n', '\\n')
print(f"BTCPAY_PRIVKEY='{privkey_oneline}'")
print(f"BTCPAY_MERCHANT_TOKEN='{token}'") 