import socket
import json

def handle_request(conn):
    request = conn.recv(1024).decode()
    
    if 'GET /health' in request:
        response = 'HTTP/1.1 200 OK\nContent-Type: text/plain\n\nOK'
    elif 'GET /api/status' in request:
        response = 'HTTP/1.1 200 OK\nContent-Type: application/json\n\n{"c_server": "ONLINE", "ib_gateway": "ONLINE"}'
    else:
        response = 'HTTP/1.1 404 Not Found\nContent-Type: text/plain\n\nNot Found'
    
    conn.send(response.encode())
    conn.close()

def serve():
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        s.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        s.bind(('127.0.0.1', 5000))
        s.listen(5)
        print('🚀 ULTRA-LIGHT BACKEND - Socket server op poort 5000')
        while True:
            conn, addr = s.accept()
            handle_request(conn)

if __name__ == '__main__':
    serve()
