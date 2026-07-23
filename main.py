"""Este modulo es el pincipal.

Este es el encargado de integrar los diferentes modulos de la aplicación para que operen
de forma conjunta y sin fallos. Aquí se definen los puertos usados para recivir la infomacion, 
los hilos lanzados para que haga las dos tareas de forma sistemática y el puerto de apertura 
de la aplicación.
"""
import socket
import threading
import os
import sys
import time
import logging
import serial
from sqlalchemy import create_engine, event
import controller
import model
import storage
import GUI
import GPS
from core import core_loop

if os.path.exists("maindb.db"):
    os.remove("maindb.db")
else:
    print("The file does not exist")

engine = create_engine("sqlite:///maindb.db", echo=False)

@event.listens_for(engine, "connect")
def _enable_wal_mode(dbapi_connection, connection_record):
    """Permite que el hilo core_loop escriba sin bloquear las lecturas de Flask.

    En modo journal por defecto (DELETE), SQLite bloquea a los lectores
    mientras haya una escritura en curso; con WAL, lectores y el único
    escritor pueden operar a la vez.
    """
    cursor = dbapi_connection.cursor()
    cursor.execute("PRAGMA journal_mode=WAL")
    cursor.close()

# Reciver position:
basedir = os.path.abspath(os.path.dirname(__file__))

logging.basicConfig()
logging.getLogger('sqlalchemy.engine').setLevel(logging.ERROR)
model.Base.metadata.create_all(bind=engine)

def gui_loop(c: controller.Controller):
    """Bucle de la GUI

    Este bucle se encarga de operar la parte de GUI de la aplicación, organizando las diferentes 
    secciones y realizando los calculos más superficiales.

    Args: 
        c: Controlador del GUI, sirve para definir la posición inicial.
 
    """
    app = GUI.init_gui(c)
    app.run()

def main() -> None:
    """Monitoriza la información.

    Recoge la información procedente del puerto correspondiente y opera el bucle de lectura
    para que no sea interrumpida. Pasa la informacion correspondiente a la base de datos o 
    al resto de modulos
    
    """
    gps = None  # Inicialización segura

    st = storage.Storage(engine)
    serial_port = ''
    # Aquí elegimos el tipo de conector
    active_monitoring = ''
    while active_monitoring not in ('U', 'T', 'N'):
        active_monitoring = input('Ublox USB --> U, TCP conexion --> T, No conexion --> N: ').upper()
        if active_monitoring not in ('U', 'T', 'N'):
            print("Opción no válida. Por favor, introduce U, T o N.")
    attempts = 0
    max_attempts = 50

    if active_monitoring == 'U':
        while attempts < max_attempts:
            try:
                if sys.platform == 'win32':
                    serial_port = "com15"
                elif sys.platform in ('linux', 'linux2'):
                    if os.path.exists("/dev/ttyACM0"):
                        serial_port = "/dev/ttyACM0"
                    else:
                        serial_port = "/dev/ttyACM1"
                print('---Intento de conexion con el puerto iniciada---')
                connector = serial.Serial(serial_port, baudrate=9600, timeout=1)
                print('---Conector con el puerto iniciada---')

                gps = GPS.SerialGPS(connector)
                print('---GPS Serial conectado---')

                break
            except serial.SerialException:
                attempts += 1
                time.sleep(0.1)  # 100ms es más sano para la CPU
        else:
            print("Error: No se pudo conectar al GPS tras varios intentos.")
            return  # Salimos de la función main para evitar que rompa más abajo

    elif active_monitoring == 'T':
        connector = socket.socket()
        connector.connect(('192.168.1.101', 1004))
        gps = GPS.TCP_GPS(connector)

    elif active_monitoring == 'N':
        gps = GPS.Empty()

    try:
        c = controller.Controller(gps, st, active_monitoring)

        if active_monitoring != 'N':
            main_thread = threading.Thread(target=core_loop, args=(c,))
            gui_thread = threading.Thread(target=gui_loop, args=(c,))

            main_thread.start()
            gui_thread.start()

            main_thread.join()
            gui_thread.join()

        else:
            gui_thread = threading.Thread(target=gui_loop, args=(c,))
            gui_thread.start()
            gui_thread.join()
    except Exception as e:
        print(f"Error inesperado en la ejecución del controlador: {e}")


    finally:
        if gps is not None:
            gps.close()


if __name__ == '__main__':
    main()

    