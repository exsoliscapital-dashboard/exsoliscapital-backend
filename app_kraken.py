from flask import Flask, jsonify
from flask_cors import CORS
import os
from dotenv import load_dotenv
import krakenex

load_dotenv()

app = Flask(__name__)
CORS(app)

class KrakenAPIClient:
    def __init__(self):
        self.api = krakenex.API()
        self.api.key = os.getenv('KRAKEN_API_KEY')
        self.api.secret = os.getenv('KRAKEN_PRIVATE_KEY')
    
    def get_balance(self):
        try:
            # Eenvoudige balance check
            balance = self.api.query_private('Balance')
            return {"status": "success", "balance": balance}
        except Exception as e:
            return {"error": str(e), "status": "error"}

kraken_client = KrakenAPIClient()

@app.route('/')
def home():
    return jsonify({"message": "Exsolis Capital Dashboard", "exchange": "Kraken"})

@app.route('/api/status')
def status():
    return jsonify({"status": "online", "exchange": "kraken"})

@app.route('/api/balance')
def balance():
    balance_info = kraken_client.get_balance()
    return jsonify(balance_info)

if __name__ == '__main__':
    print("🚀 Starting Exsolis Capital Kraken Dashboard...")
    print("📍 http://localhost:5000")
    app.run(debug=True, port=5000)
