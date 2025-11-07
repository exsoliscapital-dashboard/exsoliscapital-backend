from flask import Flask, jsonify

app = Flask(__name__)

@app.route('/api/health')
def health():
    return jsonify({"status": "ok", "message": "Server is running"})

@app.route('/')
def index():
    return jsonify({"message": "Exsolis Capital API", "version": "1.0"})

if __name__ == '__main__':
    print("✅ Server gestart op http://localhost:5000")
    print("📍 API beschikbaar op http://localhost:5000/api/health")
    app.run(debug=True, host='0.0.0.0', port=5000)
