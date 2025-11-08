import os
import time
from dotenv import load_dotenv

load_dotenv()

print("🟢 Exsolis Capital - Kraken Trading Bot")
print("=" * 50)

# Check environment
api_key = os.getenv('KRAKEN_API_KEY')
private_key = os.getenv('KRAKEN_PRIVATE_KEY')

print(f"API Key: {'✅' if api_key else '❌'}")
print(f"Private Key: {'✅' if private_key else '❌'}")

if not api_key or not private_key:
    print("❌ API keys ontbreken in .env file")
    exit(1)

print("✅ Kraken API ready voor trading!")
print("🤖 Starting basic monitoring...")

# Simpele monitoring loop
counter = 0
try:
    while True:
        counter += 1
        print(f"[{counter}] Monitoring... {time.strftime('%H:%M:%S')}")
        time.sleep(10)
        
except KeyboardInterrupt:
    print("🛑 Trading bot gestopt")
