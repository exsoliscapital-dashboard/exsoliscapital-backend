import os
from dotenv import load_dotenv

load_dotenv()

api_key = os.getenv('KRAKEN_API_KEY')
private_key = os.getenv('KRAKEN_PRIVATE_KEY')

print("🔑 API Key:", api_key[:20] + "..." if api_key else "MISSING")
print("🔒 Private Key:", private_key[:20] + "..." if private_key else "MISSING")
print("🔒 Private Key lengte:", len(private_key) if private_key else 0)
print("🔒 Eindigt met ==:", private_key.endswith('==') if private_key else False)

# Test base64 decoding
if private_key:
    try:
        import base64
        decoded = base64.b64decode(private_key)
        print("✅ Private Key base64 decoding: SUCCESS")
        print("🔒 Decoded length:", len(decoded))
    except Exception as e:
        print("❌ Private Key base64 decoding: FAILED")
        print("❌ Error:", e)
