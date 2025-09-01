import socket
import threading
import sqlite3
import json

HOST = 'localhost'
PORT = 5001
DB_FILE = "satelites.db"

def registrar_satelite(partes):
    if len(partes) != 7:
        return "ERROR: Formato incorrecto. Use REGISTRAR_SAT;<nombre>;<tipo>;<sensores>;<lanzamiento>;<orbita>;<estado>"
    try:
        conn = sqlite3.connect(DB_FILE)
        cur = conn.cursor()
        sensores = json.dumps(partes[3].split(','))
        cur.execute("INSERT INTO satelites (nombre,tipo,sensores,lanzamiento,orbita,estado) VALUES (?,?,?,?,?,?)",
                    (partes[1], partes[2], sensores, partes[4], partes[5], partes[6]))
        conn.commit()
        conn.close()
        return f"Satélite {partes[1]} registrado correctamente."
    except Exception as e:
        return f"ERROR: {str(e)}"

def consultar_satelites():
    conn = sqlite3.connect(DB_FILE)
    cur = conn.cursor()
    cur.execute("SELECT id,nombre,tipo,estado FROM satelites")
    filas = cur.fetchall()
    conn.close()
    if not filas:
        return "No hay satélites registrados."
    return "\n".join([f"ID {f[0]} - {f[1]} ({f[2]}), estado: {f[3]}" for f in filas])

def registrar_mision(partes):
    if len(partes) != 6:
        return "ERROR: Formato incorrecto. Use REGISTRAR_MISION;<satelite_id>;<objetivo>;<zona>;<duracion>;<estado>"
    try:
        conn = sqlite3.connect(DB_FILE)
        cur = conn.cursor()
        cur.execute("INSERT INTO misiones (satelite_id,objetivo,zona,duracion,estado) VALUES (?,?,?,?,?)",
                    (int(partes[1]), partes[2], partes[3], partes[4], partes[5]))
        conn.commit()
        conn.close()
        return "Misión registrada correctamente."
    except Exception as e:
        return f"ERROR: {str(e)}"

def consultar_misiones():
    conn = sqlite3.connect(DB_FILE)
    cur = conn.cursor()
    cur.execute("""SELECT m.id,s.nombre,m.objetivo,m.zona,m.estado 
                   FROM misiones m JOIN satelites s ON m.satelite_id=s.id""")
    filas = cur.fetchall()
    conn.close()
    if not filas:
        return "No hay misiones registradas."
    return "\n".join([f"Misión {f[0]} - Satélite {f[1]} - {f[2]} en {f[3]} ({f[4]})" for f in filas])

def registrar_dato(partes):
    if len(partes) != 4:
        return "ERROR: Formato incorrecto. Use REGISTRAR_DATO;<satelite_id>;<tipo>;<contenido>"
    try:
        conn = sqlite3.connect(DB_FILE)
        cur = conn.cursor()
        cur.execute("INSERT INTO datos (satelite_id,tipo,contenido) VALUES (?,?,?)",
                    (int(partes[1]), partes[2], partes[3]))
        conn.commit()
        conn.close()
        return "Dato registrado correctamente."
    except Exception as e:
        return f"ERROR: {str(e)}"

def consultar_datos(partes):
    if len(partes) != 2:
        return "ERROR: Formato incorrecto. Use CONSULTAR_DATOS;<satelite_id>"
    try:
        conn = sqlite3.connect(DB_FILE)
        cur = conn.cursor()
        cur.execute("SELECT id,tipo,contenido FROM datos WHERE satelite_id=?", (int(partes[1]),))
        filas = cur.fetchall()
        conn.close()
        if not filas:
            return "No hay datos registrados para ese satélite."
        return "\n".join([f"Dato {f[0]} ({f[1]}): {f[2]}" for f in filas])
    except Exception as e:
        return f"ERROR: {str(e)}"

def manejar_cliente(conn, addr):
    print(f"Conexión establecida con {addr}")
    with conn:
        while True:
            datos = conn.recv(1024).decode().strip()
            if not datos or datos.lower() == 'salir':
                print(f"Conexión cerrada con {addr}")
                break
            partes = datos.split(';')
            comando = partes[0].upper()
            if comando == "REGISTRAR_SAT":
                respuesta = registrar_satelite(partes)
            elif comando == "CONSULTAR_SAT":
                respuesta = consultar_satelites()
            elif comando == "REGISTRAR_MISION":
                respuesta = registrar_mision(partes)
            elif comando == "CONSULTAR_MISIONES":
                respuesta = consultar_misiones()
            elif comando == "REGISTRAR_DATO":
                respuesta = registrar_dato(partes)
            elif comando == "CONSULTAR_DATOS":
                respuesta = consultar_datos(partes)
            else:
                respuesta = "ERROR: Comando no reconocido."
            conn.sendall((respuesta + "\n").encode())

def iniciar_servidor():
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        s.bind((HOST, PORT))
        s.listen()
        print(f"Servidor de Aplicación escuchando en {HOST}:{PORT}")
        while True:
            conn, addr = s.accept()
            hilo = threading.Thread(target=manejar_cliente, args=(conn, addr))
            hilo.start()

iniciar_servidor()
