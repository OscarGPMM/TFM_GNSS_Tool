"""Controlador de la monitorización y posición.

Este modulo se encarga del control de la aplicación y de la monitorización
creando la clase controller. Cuando se intentaba que sirviera para controlar también la 
configuración del ublox  se desarrollaron las funciónes, ahora obsoletas, para la configuración, 
el cold start y el reseteo. Ahora mismo solo controla la posición y el lector de lineas.
"""

# import codecs
from threading import Lock
import model
import storage
from typing import Any # O el módulo específico de tu GPS
from variables_enviroment import REAL_POSITION_HOME
class Controller:
    """Definición del contolador del sistema
    
    Es la calse que ayuda a conectar y controlar otros modulos del sistema. 

    Attributes: 
        gps: Opera el modulo gps
        st: Opera el modulo storage
        rp_lock: Gestiona la posición guardada
    """

    def __init__(self, gps: Any, st: storage.Storage, active_monitoring: str = 'N'):
        """
        Args:
            gps (serial.Serial): Conexión con los puertos usados
            st (storage.Storage): Conexión con el metodo de guardado
            active_monitoring (str): Modo de conexión elegido ('U', 'T' o 'N')
        """
        self.gps = gps
        self.st = st
        self.active_monitoring = active_monitoring
        self.rp_lock = Lock()
        self._real_position = model.RealPosition(*REAL_POSITION_HOME)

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

    def set_constellations(self, constellation: str) -> None:
        """Activa/desactiva una constelación en el receptor.

        No implementado todavía: la configuración real por UBX (ver los
        comandos en Ublox_controller.py) requiere poder escribir en el
        puerto serie, algo que GPS.py no expone aún. Por ahora solo registra
        la petición para que el endpoint no falle.
        """
        print(f"[TODO] set_constellations('{constellation}') sin implementar: no se ha escrito nada al receptor")

    def reset_ublox(self) -> None:
        """Envía un cold start al receptor u-blox.

        No implementado todavía, por el mismo motivo que set_constellations.
        """
        print("[TODO] reset_ublox() sin implementar: no se ha enviado ningún comando al receptor")

    def reset_application(self) -> None:
        """Reinicia el estado de la aplicación.

        No implementado todavía.
        """
        print("[TODO] reset_application() sin implementar")

