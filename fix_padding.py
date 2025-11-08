import os
from dotenv import load_dotenv

load_dotenv()

private_key = os.getenv('KRAKEN_PRIVATE_KEY')
print("Huidige key lengte:", len(private_key))

# Probeer verschillende padding opties
fix_attempts = [
    private_key + "=",      # 88 chars
    private_key + "A=",     # 89 chars (niet ideaal)
    private_key[:-1],       # 86 chars (laatste = verwijderen)
    private_key[:-2] + "==" # 86 chars (laatste 2 verwijderen en == toevoegen)
]

for i, fixed_key in enumerate(fix_attempts):
    print(f"\n🔧 Poging {i+1}: {fixed_key[:20]}... (lengte: {len(fixed_key)})")
    try:
        import base64
        decoded = base64.b64decode(fixed_key)
        print(f"✅ SUCCESS - Lengte na decoding: {len(decoded)}")
        
        # Update .env met de werkende key
        with open('.env', 'r') as f:
            content = f.read()
        with open('.env', 'w') as f:
            f.write(content.replace(private_key, fixed_key))
        print("✅ .env bijgewerkt!")
        break
    except Exception as e:
        print(f"❌ FAILED: {e}")
