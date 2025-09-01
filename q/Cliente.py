import socket

HOST = 'localhost'
PORT = 5000

def iniciar_cliente():
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        s.connect((HOST, PORT))
        print("Conectado al servidor de satélites. Ingrese 'salir' para terminar.")
        print("Ejemplos:")
        print("  REGISTRAR_SAT;<nombre>;<tipo>;<sensores>;<lanzamiento>;<orbita>;<estado>")
        print("  CONSULTAR_SAT")
        print("  REGISTRAR_MISION;<satelite_id>;<objetivo>;<zona>;<duracion>;<estado>")
        print("  CONSULTAR_MISIONES")
        print("  REGISTRAR_DATO;<satelite_id>;<tipo>;<contenido>")
        print("  CONSULTAR_DATOS;1")

        while True:
            consulta = input("Ingrese comando: ")
            if consulta.lower() == 'salir':
                s.sendall(consulta.encode())
                print("Cerrando conexión...")
                break
            s.sendall(consulta.encode())
            respuesta = s.recv(4096).decode()
            print(f"Respuesta: \n{respuesta}")

iniciar_cliente()
