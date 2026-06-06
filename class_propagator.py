"""Modulo donde van las clases del propagador
"""

import numpy as np
import re
from sv_prn_list import *
from entorno import *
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
    def __init__(self, line0, line1, line2):
        self.line0 = line0
        self.line1 = line1
        self.line2 = line2

        line1 = line1.split()
        line2 = line2.split()

        self.catalog_number = line2[1]
        self.security_classification = line1[1][-1]
        self.international_designator = line1[2]
        self.epoch = line1[3]
        self.FTDoMM = line1[4]
        self.STDoMM = line1[5]
        self.BSTARDragTerm = line1[6]
        self.efemeris_type = line1[7]
        self.element_number = line1[8]

        self.inclination = line2[2]
        self.RAAN = line2[3]
        self.Eccentricity = line2[4]
        self.Argument_of_perigee = line2[5]
        self.Mean_anomaly = line2[6]
        self.Mean_motion = line2[7][1:(len(line2[7])-3)]
        self.Revolution_at_epoch = line2[7][(len(line2[7])-2):-1]

class Sat_raw_theorical_position:
    def __init__(self, name, position, velocity):
        self.name = name
        self.position = position
        self.velocity = velocity

        self.position_x = position[0]
        self.position_y = position[1]
        self.position_z = position[2]

        self.velocity_x = velocity[0]
        self.velocity_y = velocity[1]
        self.velocity_z = velocity[2]

class Sat_long_lat:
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

class Satellite_Almanac_semi:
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

class Satellite_Almanac_rads:
    def __init__(self, Sat_o: Satellite_Almanac_semi):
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
    def __init__(self, sat_name: str, sat_elev: float, sat_azimuth: float):

        self.name = str(sat_name)
        self.elev = sat_elev
        self.azim = sat_azimuth
        self.const = self.const_info()
        self.prn  = self.prn()

    def const_info(self):
        if 'GPS' in self.name:
            const = 'GP'

        elif 'COSMOS' in self.name:
            const = 'GL'

        elif 'BEIDOU' in self.name:
            const = 'GB'

        elif 'GALILEO' in self.name:
            const = 'GA'

        else:
            const = 'Nan'

        return const

    def prn(self):
        if '(' in self.name:
            prn_info =  re.search(r"\((.*?)\)", self.name).group(1).strip()

            if self.const == 'GP':
                prn = prn_info

            elif self.const == 'GL':
                prn = glo_sat_info_prn(prn_info)

            elif self.const == 'GA':
                prn = gal_sat_info_prn(self.name)

            elif self.const == 'GB':
                prn = prn_info

            else:
                prn = 'Nan'

        else:
            prn = 'Nan'

        return prn
    def __repr__(self):
        return 'Satelite {}'.format(self.name)
