import resource
resource.setrlimit(resource.RLIMIT_AS, (100*1024*1024, 100*1024*1024))
from flask import Flask, jsonify, send_from_directory
from flask_cors import CORS
import requests
import hmac
import hashlib
import time
import os
from dotenv import load_dotenv

load_dotenv()

app = Flask(__name__)
CORS(app)  # Sta requests toe vanaf elke origin (voor development)

class BybitAPI:
    def __init__(self):
        self.api_key = os.getenv('BYBIT_API_KEY')
        self.api_secret = os.getenv('BYBIT_API_SECRET')
    
    def get_wallet_balance(self):
        if not self.api_key or not self.api_secret:
            return {"error": "Bybit API keys not configured"}
        
        try:
            timestamp = str(int(time.time() * 1000))
            params = {
                "api_key": self.api_key,
                "timestamp": timestamp
            }
            
            param_str = "&".join([f"{k}={v}" for k, v in sorted(params.items())])
            signature = hmac.new(
                bytes(self.api_secret, "utf-8"),
                param_str.encode("utf-8"),
                hashlib.sha256
            ).hexdigest()
            
            params["sign"] = signature
            
            response = requests.get(
                "https://api.bybit.com/v2/private/wallet/balance",
                params=params,
                timeout=10
            )
            
            if response.status_code == 200:
                return response.json()
            return {"error": f"HTTP {response.status_code}"}
            
        except Exception as e:
            return {"error": str(e)}
    
    def get_market_data(self, symbol="BTCUSDT"):
        try:
            response = requests.get(f"https://api.bybit.com/v2/public/tickers?symbol={symbol}")
            if response.status_code == 200:
                data = response.json()
                if data.get("ret_code") == 0 and data.get("result"):
                    return data["result"][0]
            return None
        except Exception as e:
            print(f"Market data error: {e}")
            return None

bybit_api = BybitAPI()

@app.route('/api/bybit/balance')
def bybit_balance():
    data = bybit_api.get_wallet_balance()
    return jsonify(data)

@app.route('/api/market/<symbol>')
def market_data(symbol):
    data = bybit_api.get_market_data(symbol)
    return jsonify(data)

@app.route('/api/health')
def health():
    return jsonify({"status": "ok"})

# Serve frontend (voor production zou je een aparte webserver gebruiken voor static files)
@app.route('/')
def index():
    return send_from_directory('../frontend', 'index.html')

@app.route('/<path:path>')
def serve_static(path):
    return send_from_directory('../frontend', path)

if __name__ == '__main__':
    app.run(debug=True, port=5000)
