from flask import Flask, jsonify
app = Flask(__name__)

@app.route('/')
def hello():
    return jsonify({"message": "Hello World", "status": "success"})

if __name__ == '__main__':
    print("Starting simple Flask server...")
    app.run(host='127.0.0.1', port=5002, debug=False, use_reloader=False)
