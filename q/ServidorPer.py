import socket
import threading

HOST = 'localhost'
PORT = 5000

def reenviar_app(mensaje):
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        s.connect(("localhost", 5001))
        s.sendall(mensaje.encode())
        respuesta = s.recv(2048).decode()
        return respuesta

def manejar_cliente(conn, addr):
    print(f"Conexión establecida con {addr}")
    with conn:
        while True:
            datos = conn.recv(1024).decode().strip()
            if not datos or datos.lower() == 'salir':
                print(f"Conexión cerrada con {addr}")
                break
            try:
                respuesta = reenviar_app(datos)
                conn.sendall((respuesta + "\n").encode())
            except Exception as e:
                conn.sendall((f"Error: {str(e)}\n").encode())

def iniciar_servidor():
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        s.bind((HOST, PORT))
        s.listen()
        print(f"Servidor Periférico escuchando en {HOST}:{PORT}")
        while True:
            conn, addr = s.accept()
            hilo = threading.Thread(target=manejar_cliente, args=(conn, addr))
            hilo.start()

iniciar_servidor()
