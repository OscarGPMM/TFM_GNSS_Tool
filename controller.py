"""Controlador de la monitorización y posición.

Este modulo se encarga del control de la aplicación y de la monitorización
creando la clase controller. Cuando se intentaba que sirviera para controlar también la 
configuración del ublox  se desarrollaron las funciónes, ahora obsoletas, para la configuración, 
el cold start y el reseteo. Ahora mismo solo controla la posición y el lector de lineas.
"""

# import codecs
from threading import Lock
import model
import serial
import storage
from typing import Any # O el módulo específico de tu GPS
class Controller:
    """Definición del contolador del sistema
    
    Es la calse que ayuda a conectar y controlar otros modulos del sistema. 

    Attributes: 
        gps: Opera el modulo gps
        st: Opera el modulo storage
        rp_lock: Gestiona la posición guardada
    """

    def __init__(self, gps: Any, st: storage.Storage):
        """
        Args:  
            gps (serial.Serial): Conexión con los puertos usados
            st (storage.Storage): Conexión con el metodo de guardado
        """
        self.gps = gps
        self.st = st
        self.rp_lock = Lock()
        self._real_position = model.RealPosition(40.49324671, -3.46449102, 662.913)

    @property
    def real_position(self) -> model.RealPosition:
        """Gestión de la posición propiedad GET"""
        with self.rp_lock:
            return self._real_position

    @real_position.setter
    def real_position(self, real_position: model.RealPosition):
        """Gestión de la posición propiedad SET"""
        with self.rp_lock:
            print(f"Setting real position to {real_position}")
            self._real_position = real_position

    def get_gps_line(self) -> str:
        """Gestiona la salida de la linea de gps
        """
        line = self.gps.readline()
        return line

    def get_data(self):
        """Gestiona la selección de datos elegidos
        """
        return self.st.select()

    def save_data(self, data):
        """Gestiona la inserción de datos
        """
        self.st.insert(data)

