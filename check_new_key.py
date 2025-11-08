import os
from dotenv import load_dotenv

load_dotenv()

private_key = os.getenv('KRAKEN_PRIVATE_KEY')
print("Nieuwe Private Key lengte:", len(private_key))
print("Eindigt met ==:", private_key.endswith('==') if private_key else False)

if private_key:
    # Controleer of lengte deelbaar is door 4
    if len(private_key) % 4 == 0:
        print("✅ Lengte is CORRECT (deelbaar door 4)")
        try:
            import base64
            decoded = base64.b64decode(private_key)
            print("✅ Base64 decoding: SUCCESS")
        except Exception as e:
            print("❌ Base64 decoding: FAILED -", e)
    else:
        print(f"❌ Lengte is FOUT: {len(private_key)} (moet deelbaar zijn door 4)")
