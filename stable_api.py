from flask import Flask, jsonify
import logging

# Zet logging aan
logging.basicConfig(level=logging.INFO)

app = Flask(__name__)

@app.route('/api/health')
def health():
    return jsonify({"status": "ok", "message": "Server is running"})

@app.route('/')
def index():
    return jsonify({"message": "Exsolis Capital API", "version": "1.0"})

if __name__ == '__main__':
    print("🚀 Starting stable server...")
    try:
        app.run(host='0.0.0.0', port=5000, debug=False)
    except Exception as e:
        print(f"❌ Server crash: {e}")
