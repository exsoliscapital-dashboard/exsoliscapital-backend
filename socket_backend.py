import socket
import json

def handle_request(conn, path):
    if path == '/health':
        response = ('HTTP/1.1 200 OK\r\n'
                   'Content-Type: text/plain\r\n'
                   'Connection: close\r\n\r\n'
                   'OK')
    elif path == '/api/status':
        data = {'c_server': 'ONLINE', 'ib_gateway': 'ONLINE'}
        response = ('HTTP/1.1 200 OK\r\n'
                   'Content-Type: application/json\r\n'
                   'Connection: close\r\n\r\n'
                   + json.dumps(data))
    else:
        response = ('HTTP/1.1 404 Not Found\r\n'
                   'Content-Type: text/plain\r\n'
                   'Connection: close\r\n\r\n'
                   'Not Found')
    
    conn.send(response.encode())
    conn.close()

def serve():
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        s.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        s.bind(('127.0.0.1', 5000))
        s.listen(5)
        print('🚀 SOCKET BACKEND - Draait op 127.0.0.1:5000')
        
        while True:
            conn, addr = s.accept()
            try:
                data = conn.recv(1024).decode()
                lines = data.split('\n')
                if lines and 'GET' in lines[0]:
                    path = lines[0].split(' ')[1]
                    handle_request(conn, path)
            except Exception as e:
                print(f'Error: {e}')
            finally:
                conn.close()

if __name__ == '__main__':
    serve()
