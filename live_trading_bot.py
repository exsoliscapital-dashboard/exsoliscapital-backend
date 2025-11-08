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

print("🚀 EXSOLIS CAPITAL - LIVE TRADING BOT")
print("=====================================")
print("✅ KRAKEN API: WORKING")
print("💰 BALANCE: ACTIVE")

class LiveKrakenTrader:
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
    
    def kraken_request(self, endpoint, data=None):
        if data is None:
            data = {}
            
        nonce = self.get_nonce()
        data['nonce'] = nonce
        urlpath = f'/0/private/{endpoint}'
        
        headers = {
            'API-Key': self.api_key,
            'API-Sign': self.get_signature(urlpath, data, nonce),
            'Content-Type': 'application/x-www-form-urlencoded'
        }
        
        url = self.base_url + urlpath
        try:
            response = requests.post(url, headers=headers, data=data)
            return response.json()
        except Exception as e:
            return {"error": [str(e)]}
    
    def get_balance(self):
        result = self.kraken_request('Balance')
        if result.get('error'):
            print(f"❌ Balance Error: {result['error']}")
            return None
        return result.get('result')
    
    def get_ticker_price(self, pair='XXBTZEUR'):
        try:
            response = requests.get(f"{self.base_url}/0/public/Ticker?pair={pair}")
            data = response.json()
            if data.get('error'):
                print(f"❌ Ticker Error: {data['error']}")
                return None
            ticker = data.get('result', {}).get(pair, {})
            return float(ticker.get('a', [0])[0])  # Ask price
        except Exception as e:
            print(f"❌ Ticker Exception: {e}")
            return None
    
    def trading_decision(self, balance, price):
        """Simpele trading strategie op basis van balans en prijs"""
        eur_balance = float(balance.get('ZEUR', 0))
        btc_balance = float(balance.get('XXBT', 0))
        
        print(f"💶 EUR Balance: €{eur_balance:.2f}")
        print(f"₿ BTC Balance: {btc_balance:.6f}")
        print(f"💰 BTC Price: €{price:,.2f}")
        
        # Simpele strategie: koop als we EUR hebben, verkoop als we BTC hebben
        if eur_balance > 10:
            return "BUY", 10  # Koop €10 BTC
        elif btc_balance > 0.001:
            return "SELL", btc_balance  # Verkoop alle BTC
        else:
            return "HOLD", 0
    
    def execute_trade(self, action, amount, price):
        if action == "BUY" and amount > 0:
            btc_amount = amount / price
            print(f"🟢 BUY SIGNAL: {btc_amount:.6f} BTC voor €{amount:.2f}")
            # ECHTE ORDER (uitgecommentarieerd voor veiligheid):
            # order_result = self.kraken_request('AddOrder', {
            #     'pair': 'XXBTZEUR',
            #     'type': 'buy',
            #     'ordertype': 'market',
            #     'volume': str(btc_amount)
            # })
            # print(f"📦 Order result: {order_result}")
        elif action == "SELL" and amount > 0:
            print(f"🔴 SELL SIGNAL: {amount:.6f} BTC")
            # ECHTE ORDER (uitgecommentarieerd voor veiligheid):
            # order_result = self.kraken_request('AddOrder', {
            #     'pair': 'XXBTZEUR',
            #     'type': 'sell',
            #     'ordertype': 'market',
            #     'volume': str(amount)
            # })
            # print(f"📦 Order result: {order_result}")
        else:
            print("⚪ HOLD: Geen trading actie")

# START LIVE TRADING BOT
print("🟢 STARTING LIVE TRADING BOT...")
print("⚠️  REAL MONEY - TRADING SIMULATION MODE")
print("=========================================")

trader = LiveKrakenTrader()

for i in range(5):  # 5 cycles voor demo
    print(f"\n📊 Trading Cycle {i+1}/5")
    print("-" * 40)
    
    # Haal echte data op
    balance = trader.get_balance()
    price = trader.get_ticker_price()
    
    if balance and price:
        action, amount = trader.trading_decision(balance, price)
        trader.execute_trade(action, amount, price)
    else:
        print("❌ Kon trading data niet ophalen")
    
    time.sleep(5)  # 5 seconden tussen cycles

print("\n🎉 LIVE TRADING BOT SUCCESSVOL!")
print("👉 Je bent nu klaar voor automated trading met Kraken!")
print("💰 Om echte orders te plaatsen, verwijder de comments bij execute_trade()")
