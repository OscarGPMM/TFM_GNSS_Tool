"""Modulo donde van las clases del propagador
"""

import numpy as np
import re
from sv_prn_list import *
from entorno import *
from dataclasses import dataclass
# Definition of all the funciton and clases that are key for the aplication

# Propagator project

# Propagator class for the construction of the two main functions

class TLELines:
    """Clases del estilo TLE de las lineas para poder clasificarlas y usarlas.

    Esta clase nos sirve para traducir las lineas de TLE a un lenguaje simple
    serparado por identificadores usados en el propagador.

    Attributes:
        line0: Linea 0
        line1: Linea 0
        line2: Linea 2
    """
    def __init__(self, line0: str, line1: str, line2: str):
            self.line0 = line0.strip()
            self.line1 = line1
            self.line2 = line2

            # Parseo estándar TLE por posiciones exactas de caracteres
            self.catalog_number = line1[2:7].strip()
            self.security_classification = line1[7]
            self.international_designator = line1[9:17].strip()
            self.epoch = line1[18:32].strip()
            self.FTDoMM = line1[33:43].strip()       # Primera derivada del movimiento medio
            self.STDoMM = line1[44:52].strip()       # Segunda derivada
            self.BSTARDragTerm = line1[53:61].strip()
            self.efemeris_type = line1[62]
            self.element_number = line1[64:68].strip()

            self.inclination = float(line2[8:16])
            self.RAAN = float(line2[17:25])
            self.Eccentricity = float("." + line2[26:33]) # El TLE omite el punto decimal inicial
            self.Argument_of_perigee = float(line2[34:42])
            self.Mean_anomaly = float(line2[43:51])
            self.Mean_motion = float(line2[52:63])
            self.Revolution_at_epoch = int(line2[63:68])

class SatRawTheoricalPosition:
    def __init__(self, name: str, position: np.ndarray, velocity: np.ndarray):
        self.name = name
        self.position = np.asarray(position)  # Forzamos a que sea un array de NumPy
        self.velocity = np.asarray(velocity)

        @property
        def x(self): return self.position[0]
        @property
        def y(self): return self.position[1]
        @property
        def z(self): return self.position[2]
class SatLongLat:
    def __init__(self, Name, long, lat, sma):

        self.ID = Name
        self.lat = lat
        self.long = long
        self.sma = sma

        if 'GSAT' in Name:
            self.const = 'Galileo'
        elif 'GPS' in Name:
            self.const = 'GPS'
        elif 'BEIDOU' in Name:
            self.const ='BEIDOU'
        elif 'COSMOS' in Name:
            self.const ='COSMOS'
        elif 'QZS' in Name:
            self.const ='QZS'
        elif 'IRNSS' in Name:
            self.const ='IRNSS'
        else:
            self.const ='Other'

    def __repr__(self):
        return '< Satelite {} >'.format(self.ID)

@dataclass
class SatelliteAlmanacSemi:
    ID: str
    a: float = 0.0
    ecc: float = 0.0
    i: float = 0.0
    idot: float = 0.0
    delt_n: float = 0.0
    omega0: float = 0.0
    omegaDot: float = 0.0
    w: float = 0.0
    m0: float = 0.0
    def __init__(self, sat_id):
        self.ID = sat_id
        self.a = 0
        self.ecc = 0
        self.i = 0
        self.idot = 0
        self.delt_n = 0
        self.omega0 = 0
        self.omegaDot = 0
        self.w = 0
        self.m0 = 0
        self.af0 = 0
        self.af1 = 0
        self.iod = 0
        self.t0a = 0
        self.wna = 0
        self.statusE5a = 0
        self.statusE5b = 0
        self.statusE1B = 0
        self.c_uc = 0
        self.c_us = 0
        self.c_rc = 0
        self.c_rs = 0
        self.c_ic = 0
        self.c_is = 0

    def __repr__(self) -> str:
        return f'Satelite galileo {self.ID}'

class SatelliteAlmanacRads:
    def __init__(self, Sat_o: SatelliteAlmanacSemi):
        self.ID = Sat_o.ID # Idendtificacion del SVID
        self.a = (np.sqrt(29600000) + Sat_o.a) ** 2 # SMA en [m]
        self.ecc = Sat_o.ecc # Eccenctricidad []
        self.i = Sat_o.i * np.pi + 56 / 360 * 2 * np.pi # Inclinacion desde el
                                                    # punto de referancia [rads]
        self.omega0 = Sat_o.omega0 * np.pi  # Angulo de ascenso en [rads]
        self.omegaDot = Sat_o.omegaDot * np.pi # Variacion del angulo de ascenso [rads / s]
        self.w = Sat_o.w * np.pi # Argumento del pergigeo [rads]
        self.m0 = Sat_o.m0 * np.pi # Anomalia Mean en el momento de referencia [rads]
        self.af0 = Sat_o.af0    # Corrección del sesgo de truncado del reloj [s]
        self.af1 = Sat_o.af1    # Corrección del reloj lineal    [s]
        self.iod = Sat_o.iod    # Almanaque del momento de envio []
        self.t0a = Sat_o.t0a    # Almanaque del timepo de referencia [s]
        self.wna = Sat_o.wna    # Almanaque del numero de la semana de referencia [semana]
        self.statusE5a = Sat_o.statusE5a    # Estado de la señal E5a
        self.statusE5b = Sat_o.statusE5b    # Estado de la señal E5b
        self.statusE1B = Sat_o.statusE1B    # Estado de la señal E1B

        # Informacion fuera del almanaque pero dentrod e las efemerides:
        self.idot = Sat_o.idot
        self.delt_n = Sat_o.delt_n
        self.c_uc = Sat_o.c_uc
        self.c_us = Sat_o.c_us
        self.c_rc = Sat_o.c_rc
        self.c_rs = Sat_o.c_rs
        self.c_ic = Sat_o.c_ic
        self.c_is = Sat_o.c_is

    def __repr__(self) -> str:
        return f'Satelite galileo {self.ID}'

class SatProjection:
    """Información de observación local (Azimut, Elevación y PRN)."""
    def __init__(self, sat_name: str, sat_elev: float, sat_azimuth: float):
        self.name = str(sat_name)
        self.elev = sat_elev
        self.azim = sat_azimuth
        self.const = self.const_info()
        self.prn = self.extract_prn()

    def const_info(self) -> str:
        mapping = {'GPS': 'GP', 'COSMOS': 'GL', 'BEIDOU': 'GB', 'GALILEO': 'GA'}
        for key, code in mapping.items():
            if key in self.name.upper():
                return code
        return 'Nan'

    def extract_prn(self) -> str:
        # Validación segura contra fallos de Regex si no hay paréntesis
        match = re.search(r"\((.*?)\)", self.name)
        if not match:
            return 'Nan'
            
        prn_info = match.group(1).strip()

        if self.const == 'GP': return prn_info
        if self.const == 'GB': return prn_info
        if self.const == 'GL': return glo_sat_info_prn(prn_info)
        if self.const == 'GA': return gal_sat_info_prn(self.name)
        return 'Nan'

    def __repr__(self) -> str:
        return f'SatProjection {self.name} (El: {self.elev}°, Az: {self.azim}°)'
