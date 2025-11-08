import os
from dotenv import load_dotenv

load_dotenv()

private_key = os.getenv('KRAKEN_PRIVATE_KEY')
api_key = os.getenv('KRAKEN_API_KEY')

print("🔑 API Key lengte:", len(api_key) if api_key else "MISSING")
print("🔒 Private Key lengte:", len(private_key) if private_key else "MISSING")
print("🔒 Private Key eindigt met ==:", private_key.endswith('==') if private_key else False)

# Controleer of lengte deelbaar is door 4
if private_key and len(private_key) % 4 == 0:
    print("✅ Private Key lengte is CORRECT (deelbaar door 4)")
else:
    print("❌ Private Key lengte is FOUT (moet deelbaar zijn door 4)")
    
if private_key and len(private_key) not in [88, 92, 96, 100]:
    print("⚠️  Waarschuwing: Ongebruikelijke private key lengte")
