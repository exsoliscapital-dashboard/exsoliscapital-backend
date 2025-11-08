import os
from dotenv import load_dotenv
import time
import hmac
import hashlib
import base64
import requests
import json

load_dotenv()

class KrakenTrader:
    def __init__(self):
        self.api_key = os.getenv('KRAKEN_API_KEY')
        self.private_key = os.getenv('KRAKEN_PRIVATE_KEY')
        self.base_url = "https://api.kraken.com"
        
    def get_balance(self):
        """Haal balans op"""
        return self._private_query('Balance')
    
    def get_ticker(self, pair='XXBTZEUR'):
        """Haal ticker prijs"""
        return self._public_query(f'Ticker?pair={pair}')
    
    def _private_query(self, endpoint, data=None):
        """Private API call"""
        if data is None:
            data = {}
            
        nonce = str(int(time.time() * 1000))
        data['nonce'] = nonce
        
        path = f'/0/private/{endpoint}'
        url = self.base_url + path
        
        postdata = json.dumps(data)
        encoded = (str(data['nonce']) + postdata).encode()
        message = path.encode() + hashlib.sha256(encoded).digest()
        
        signature = hmac.new(
            base64.b64decode(self.private_key),
            message,
            hashlib.sha512
        ).digest()
        
        headers = {
            'API-Key': self.api_key,
            'API-Sign': base64.b64encode(signature).decode(),
            'Content-Type': 'application/json'
        }
        
        try:
            response = requests.post(url, headers=headers, data=postdata)
            return response.json()
        except Exception as e:
            return {'error': str(e)}
    
    def _public_query(self, endpoint):
        """Public API call"""
        url = f"{self.base_url}/0/public/{endpoint}"
        try:
            response = requests.get(url)
            return response.json()
        except Exception as e:
            return {'error': str(e)}

if __name__ == '__main__':
    trader = KrakenTrader()
    
    print("🤖 Exsolis Capital Trading Bot")
    print("=" * 40)
    
    # Test connection
    balance = trader.get_balance()
    print("💰 Balance:", balance.get('result', 'Error'))
    
    # Test market data
    ticker = trader.get_ticker()
    print("📊 BTC/EUR:", ticker.get('result', 'Error'))
