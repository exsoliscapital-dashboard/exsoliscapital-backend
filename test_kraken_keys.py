import os
import time
import requests
import json
import hmac
import hashlib
import base64
import urllib.parse
from dotenv import load_dotenv

load_dotenv()

print("🔐 KRAKEN API KEY TEST")
print("=====================")

class KrakenTester:
    def __init__(self):
        self.api_key = os.getenv('KRAKEN_API_KEY')
        self.api_secret = os.getenv('KRAKEN_PRIVATE_KEY')
        self.base_url = "https://api.kraken.com"
        
    def get_nonce(self):
        return str(int(time.time() * 1000))
    
    def get_signature(self, urlpath, data, nonce):
        postdata = urllib.parse.urlencode(data)
        encoded = (str(nonce) + postdata).encode()
        message = urlpath.encode() + hashlib.sha256(encoded).digest()
        mac = hmac.new(base64.b64decode(self.api_secret), message, hashlib.sha512)
        sigdigest = base64.b64encode(mac.digest())
        return sigdigest.decode()
    
    def test_connection(self):
        print(f"🔑 API Key: {self.api_key[:10]}...{self.api_key[-10:] if self.api_key else 'MISSING'}")
        print(f"🔒 Secret: {'✅' if self.api_secret else '❌'}")
        
        # Test public endpoint (geen auth nodig)
        try:
            response = requests.get(f"{self.base_url}/0/public/Time")
            public_data = response.json()
            print(f"🌐 Public API: {'✅' if 'error' not in public_data or not public_data['error'] else '❌'}")
            print(f"   Server time: {public_data.get('result', {}).get('unixtime', 'N/A')}")
        except Exception as e:
            print(f"🌐 Public API: ❌ ({e})")
        
        # Test private endpoint (auth nodig)
        if self.api_key and self.api_secret:
            nonce = self.get_nonce()
            data = {'nonce': nonce}
            urlpath = '/0/private/Balance'
            
            headers = {
                'API-Key': self.api_key,
                'API-Sign': self.get_signature(urlpath, data, nonce),
                'Content-Type': 'application/x-www-form-urlencoded'
            }
            
            try:
                response = requests.post(f"{self.base_url}{urlpath}", headers=headers, data=data)
                private_data = response.json()
                
                if private_data.get('error'):
                    print(f"🔐 Private API: ❌ {private_data['error']}")
                    if 'EAPI:Invalid key' in str(private_data['error']):
                        print("   ➡️ API key is ongeldig")
                    elif 'EAPI:Invalid signature' in str(private_data['error']):
                        print("   ➡️ Private key is ongeldig")
                    elif 'Permission denied' in str(private_data['error']):
                        print("   ➡️ Onvoldoende permissions")
                else:
                    print(f"🔐 Private API: ✅")
                    print(f"   Balance: {len(private_data.get('result', {}))} assets")
                    
            except Exception as e:
                print(f"🔐 Private API: ❌ ({e})")
        else:
            print("🔐 Private API: ❌ (Keys ontbreken)")

print("🧪 Testing Kraken API configuration...")
tester = KrakenTester()
tester.test_connection()
print("\n📋 Als er errors zijn:")
print("1. Ga naar https://www.kraken.com/u/security/api")
print("2. Maak nieuwe API keys aan")
print("3. Selecteer alle trading permissions")
print("4. Update .env file met nieuwe keys")
