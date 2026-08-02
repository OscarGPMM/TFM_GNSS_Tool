""" Modelo de recogida de variables globales
"""
import numpy as np
import math as mt
MAP_GNSS_TEMPLATE='static/map_gnss.html'
D_R = 2*np.pi/360
R_D = 360/(2*np.pi)
R = 6371

# Variables globales del elipsoide segun WGS-84:
Elip_a = 6_378_137.0 # Semi major axis[m]
Elip_f = 1/298.257_223_563
Elip_we = 7_292_115.0 * mt.pow(10,-11) # Velocidad angular de la tierra [rads / s] 
Elip_mu = 3_986_004.418 * mt.pow(10,8) # Constante gravitacional [m³ / s²]
Elip_c = 2.997_924_58 * mt.pow(10,8) # Velocidad de la luz

position = np.array([[0],[0],[0]])

# Posición real de referencia (casa, Madrid): 40°27'17.3"N 3°41'55.1"W,
# convertida de grados/minutos/segundos a grados decimales. La altitud (Z)
# viene de una consulta a una API de elevación (SRTM), no de una medición in situ.
REAL_POSITION_HOME = (40.45480556, -3.69863889, 719.0)  # (lat, long, height_m)