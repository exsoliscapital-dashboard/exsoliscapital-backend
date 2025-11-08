import os
import base64
import binascii
from dotenv import load_dotenv

load_dotenv()

private_key = os.getenv('KRAKEN_PRIVATE_KEY')
print("Huidige private key lengte:", len(private_key))

# FORCEER base64 decoding - negeer padding errors
try:
    # Methode 1: Voeg padding toe tot het werkt
    for padding in ['', '=', '==', '===']:
        try:
            decoded = base64.b64decode(private_key + padding)
            print(f"✅ GEFORCEERD met padding '{padding}': SUCCESS")
            print(f"✅ Decoded length: {len(decoded)}")
            
            # Update .env met de werkende versie
            with open('.env', 'r') as f:
                content = f.read()
            with open('.env', 'w') as f:
                f.write(content.replace(private_key, private_key + padding))
            print("✅ .env bijgewerkt met gefixeerde key!")
            break
        except binascii.Error:
            continue
except Exception as e:
    print(f"❌ Force fix failed: {e}")

# Test de gefixte key
load_dotenv()  # Reload env
fixed_key = os.getenv('KRAKEN_PRIVATE_KEY')
print(f"🔧 Gefixte key lengte: {len(fixed_key)}")
