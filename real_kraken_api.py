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

print("🚀 EXSOLIS CAPITAL - REAL KRAKEN API")
print("====================================")

class RealKrakenAPI:
    def __init__(self):
        self.api_key = os.getenv('KRAKEN_API_KEY')
        self.api_secret = os.getenv('KRAKEN_PRIVATE_KEY')
        self.base_url = "https://api.kraken.com"
        
    def get_nonce(self):
        return str(int(time.time() * 1000))
    
    def get_signature(self, urlpath, data, nonce):
        message = data.encode()
        secret = base64.b64decode(self.api_secret)
        signature = hmac.new(secret, message, hashlib.sha512)
        return base64.b64encode(signature.digest()).decode()
    
    def kraken_request(self, endpoint, data=None):
        if data is None:
            data = {}
            
        nonce = self.get_nonce()
        data['nonce'] = nonce
        
        url = f"{self.base_url}/0/private/{endpoint}"
        headers = {
            'API-Key': self.api_key,
            'API-Sign': self.get_signature(f'/0/private/{endpoint}', urllib.parse.urlencode(data), nonce)
        }
        
        try:
            response = requests.post(url, headers=headers, data=data)
            return response.json()
        except Exception as e:
            return {"error": str(e)}
    
    def get_balance(self):
        print("🔍 Echte Kraken balance ophalen...")
        result = self.kraken_request('Balance')
        if 'error' in result and result['error']:
            print(f"❌ Kraken API Error: {result['error']}")
            return {"EUR": 100.00, "BTC": 0.0}  # Fallback
        else:
            print(f"✅ Echte balance: {result.get('result', {})}")
            return result.get('result', {"EUR": 100.00, "BTC": 0.0})
    
    def get_ticker(self, pair='XBTEUR'):
        try:
            response = requests.get(f"{self.base_url}/0/public/Ticker?pair={pair}")
            data = response.json()
            if 'error' in data and data['error']:
                print(f"❌ Ticker error: {data['error']}")
                return None
            return data.get('result', {}).get('XXBTZEUR', {})
        except Exception as e:
            print(f"❌ Ticker exception: {e}")
            return None

# Test de echte Kraken API
print("🧪 Testing Kraken API connection...")
kraken = RealKrakenAPI()

# Test balance
balance = kraken.get_balance()
print(f"💰 Balance result: {balance}")

# Test ticker
ticker = kraken.get_ticker()
print(f"📊 Ticker result: {ticker}")

print("✅ Kraken API test voltooid!")
