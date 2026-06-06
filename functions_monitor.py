"""Funciones de monitorización 

Este modulo concentra casi todas las funciones de monitorización que realiza la aplicación. 
"""

import os
from statistics import mean
import time
import datetime
import math
import utm
import numpy as np
import pytz

# Functions that we can use to pinpoint a location
def location(lat: float, latdir: str, long: float, longdir: str) -> list:
    '''Localiza la posición

    Indica si la posicion esta en el este o en el oeste

    Args:
        lat (float): Latitud
        latdir (str): Dirección de la latitud
        long (float): Longitud
        longdir (str): Dirección de la longitud

    Returns:
        lat(float): Latitud con signo
        long(float): Longitud con signo
    '''
    if long and lat != '':

        if latdir == "S":
            lat = -lat
        if longdir == "W":
            long = -long

    return [lat, long]

def nmea2deg(pos: float) -> float:
    """

    :param pos: NMEA position in ((d)ddmm.mmmm)
    :return: parameter in degrees
    """
    pos_aux = pos / 100
    dd = int(pos_aux)
    mm = (pos_aux - dd) * 100
    return dd + (mm / 60)

# Error functions
def error_utm(real_lat: float, real_long: float, lat: float, long: float)-> list:
    """ Obtiene el error del sistema en longitud latitud

    Obtinene el error del sistema en longitud latitud de forma absoluta

    Args:
        real_lat (float): Latitud real
        real_long (float): Longitud real
        lat (float): Latitud dada
        long (float): Longitud dada

    Returns:
        error_position (list): lista de errores
    """

    utm_points = utm.from_latlon(np.array([lat, real_lat]), np.array([long,real_long]))
    east_err = utm_points[0][0]- utm_points[0][1]
    north_err = utm_points[1][0]- utm_points[1][1]
    error_position = [east_err,north_err]

    return error_position

def error_3d(lat, long, height, real_lat, real_long, real_height):
    """Error en 3 dimensiondes de latitud longitud y altura

    :param lat: latitude in degrees
    :param long: longitude in degrees
    :param height: height in meters
    :param real_lat: real latitude in degrees (Position already known)
    :param real_long: real longitude in degrees (Position already known)
    :param real_height: real height in meters
    :return: Error total
    """
    a = 6378137.0  # in meters
    b = 6356752.314245  # in meters
    if isinstance(lat, float) and isinstance(long, float):
        lat_error = abs(real_lat - lat)
        long_error = abs(real_long + long)

        r_lat = a * b / (math.sqrt(a ** 2 * math.sin(lat) ** 2 + b ** 2 * math.cos(lat) ** 2))
        r_long = -math.cos(lat) * r_lat
        lat_err_m = lat_error * (2 * math.pi * r_lat) / 360
        long_err_m = long_error * (2 * math.pi * r_long) / 360
        height_err_m = height - real_height
        total_error = math.sqrt(lat_err_m ** 2 + long_err_m ** 2 + height_err_m ** 2)
    else:
        total_error = ''
    return total_error


# Configuration commands
def average(lista: list, n=None) -> list:
    """Obtiene la media de la lista
    
    Args: 
        lista (list): Lista para hacer la media
        n: Número de estudio del sistema

    Returns: 
        ave (list): Lista de las medias
    """
    suma = 0

    if n:
        new_list = lista[0:n]

        for element in new_list:
            suma = suma + element
        ave = suma / n
    else:
        n = len(lista)
        for element in lista:
            suma = suma + element
        ave = suma / n

    return ave

def lla2ecef(lat, long, alt):
    """Cambio de sistema de referencia

    La función realiza un cambio del sistema de referencia de
    latitud-longitud-altitud al sistema ECEF

    Args:
        lat (float): Latitud
        long (float): Longitud
        alt (float): Altitud
    
    Returns: 
        posecef (list): Posicíon en el estado EFEC
    """
    a = 6378137.0  # in meters
    e = 0.081819190842622  # in meters
    n_anomaly = a / (math.sqrt(1 - e ** 2 * math.sin(lat) ** 2))

    x = (n_anomaly + alt) * math.cos(lat) * math.cos(long)
    y = (n_anomaly + alt) * math.cos(lat) * math.sin(long)
    z = ((1 - e ** 2) * n_anomaly + alt) * math.sin(lat)
    posecef = [x, y, z]

    return posecef

def error_2d(lat, long, height, real_lat, real_long, real_height):
    """Funcion del error en 2 dimensiones

    Coge los datos del error y te da el resultado del error en dos dimensiones
    aunque en realidad llega a las 3 dimensiones
    Args: 
        lat (float): Latitud
        long(float): Longitud
        height (float): Altura
        real_lat (float): Latitud real
        real_long(float): Longitud real
        real_height (float):Altura  real
            
    """

    lat = lat / 360 * 2 * math.pi
    long = long / 360 * 2 * math.pi
    real_lat = real_lat / 360 * 2 * math.pi
    real_long = real_long / 360 * 2 * math.pi
    n = 0

    if isinstance(lat, float) and isinstance(long, float):
        p1_ecef = lla2ecef(lat, long, height)
        p2_ecef = lla2ecef(real_lat, real_long, real_height)
        final_error = []

        for n in range(3):
            final_error.append((p2_ecef[n] - p1_ecef[n]))
    else:
        final_error = [0, 0, 0]

    error2 = [(lat-real_lat)*6378000*math.cos(abs(lat)), \
              (long - real_long)*6378000, height - real_height]

    return error2

# Modification of html
def html_initial_disabled(state):
    """desactiva el uso inicial del indice la pagina web

    Se encarga de que el indicador inicial de la pagina en la interfaz este
    desactivado
    """
    with open(os.path.join(os.getcwd(),'templates','base.html'), 'r') as html:

        text = html.readlines()
        if 'initial_page' in text[24]:
            print('HTML might be modified')
            if (state != 'N') and ('disabled' in text[24]):
                text[24] = text[24].replace('"nav-link disabled"', '"nav-link "')
            if (state == 'N') and ('disabled' not in text[24]):
                text[24] = text[24].replace('"nav-link "', '"nav-link disabled"')

    with open(os.path.join(os.getcwd(),'templates','base.html'), 'w') as html:

        html.writelines(text)

# Functions specific to monitoring GUI
def split_list_by_distance(input_list: list) -> list:
    """
    Splits a list into sublists based on a distance threshold.

    Args:
        input_list: The input list of numbers.
        distance_threshold: The minimum distance between consecutive numbers 
        to be considered in different sublists.

    Returns:
        A list of sublists, where each sublist contains numbers that are within 
        the distance threshold of each other.
    """

    result = []
    current_sublist = []
    prn_band_list = []
    for element in input_list:
        if not current_sublist or (element.prn_band not in prn_band_list):
            current_sublist.append(element)
            prn_band_list.append(element.prn_band)
        else:
            result.append(current_sublist)
            current_sublist = [element]
            prn_band_list = [element.prn_band]

    if current_sublist:
        result.append(current_sublist)

    return result

def list_matrix_constructor(list_satellites_by_time: list) -> list:
    """Construye toda la lista de satelites separandolas por tiempo

    Args:
        list_satellites_by_time (list): List of sat elements.

    Returns: 
        List (list): Lista de listas de por constelación.
        Delivery order: [[list_gps_L1, list_gps_L2, list_gps_L5, list_gps_other],
        [list_galileo_E1, list_galileo_E5, list_galileo_E6, list_galileo_other],
        [list_glonass_G1, list_glonass_G2, list_glonass_G3, list_glonass_other],
        [list_beidou_B1, list_beidou_B2, list_beidou_B3, list_beidou_other], time_list]

    """
    # List of constellations
    list_glonass = []
    list_galileo = []
    list_gps = []
    list_beidou = []

    time_list = []

    # Lista de bandas por constelacion:
    list_glonass_G1 = []
    list_glonass_G2 = []
    list_glonass_G3 = []
    list_glonass_other = []

    list_galileo_E1 = []
    list_galileo_E5 = []
    list_galileo_E6 = []
    list_galileo_other = []

    list_gps_L1 = []
    list_gps_L2 = []
    list_gps_L5 = []
    list_gps_other = []

    list_beidou_B1 = []
    list_beidou_B2 = []
    list_beidou_B3 = []
    list_beidou_other = []

    counter = 0
    for time_set in list_satellites_by_time:
        # Set of time
        time_list.append((time_set[0].time_of_message + time_set[-1].time_of_message)/2)

        list_gps.append([])
        list_galileo.append([])
        list_beidou.append([])
        list_glonass.append([])

        list_glonass_G1.append([])
        list_glonass_G2.append([])
        list_glonass_G3.append([])
        list_glonass_other.append([])

        list_galileo_E1.append([])
        list_galileo_E5.append([])
        list_galileo_E6.append([])
        list_galileo_other.append([])

        list_gps_L1.append([])
        list_gps_L2.append([])
        list_gps_L5.append([])
        list_gps_other.append([])

        list_beidou_B1.append([])
        list_beidou_B2.append([])
        list_beidou_B3.append([])
        list_beidou_other.append([])

        for satellite in time_set:
            if satellite.const == 'GP':
                list_gps[counter].append(satellite)

                if satellite.band == 'L1':
                    list_gps_L1[counter].append(satellite.snr)

                elif satellite.band == 'L2':
                    list_gps_L2[counter].append(satellite.snr)

                elif satellite.band == 'L5':
                    list_gps_L5[counter].append(satellite.snr)

                elif satellite.band == 'Re':
                    list_gps_other[counter].append(satellite.snr)


            elif satellite.const == 'GA':

                list_galileo[counter].append(satellite)
                if satellite.band == 'E1':
                    list_galileo_E1[counter].append(satellite.snr)

                elif satellite.band == 'E5':
                    list_galileo_E5[counter].append(satellite.snr)

                elif satellite.band == 'E6':
                    list_galileo_E6[counter].append(satellite.snr)

                elif satellite.band == 'Re':
                    list_galileo_other[counter].append(satellite.snr)


            elif satellite.const == 'GB':
                list_beidou[counter].append(satellite)

                if satellite.band == 'B1':
                    list_beidou_B1[counter].append(satellite.snr)

                elif satellite.band == 'B2':
                    list_beidou_B2[counter].append(satellite.snr)

                elif satellite.band == 'B3':
                    list_beidou_B3[counter].append(satellite.snr)

                elif satellite.band == 'Re':
                    list_beidou_other[counter].append(satellite.snr)


            elif satellite.const == 'GL':
                list_glonass[counter].append(satellite)

                if satellite.band == 'G1':
                    list_glonass_G1[counter].append(satellite.snr)

                elif satellite.band == 'G2':
                    list_glonass_G2[counter].append(satellite.snr)

                elif satellite.band == 'G3':
                    list_glonass_G3[counter].append(satellite.snr)

                elif satellite.band == 'Re':
                    list_glonass_other[counter].append(satellite.snr)
        counter +=1

    assert len(list_galileo_E1) == len(time_list) == counter,\
        f'Tamaño lista de bandas es {len(list_galileo_E1)},\
            Tamaño lista de tiempo es: {len(time_list)}'

    return [[[[(round(mean(l_bt), 3) if l_bt else 0) for l_bt in list_gps_L1],\
            [(round(mean(l_bt), 3) if l_bt else 0) for l_bt in list_gps_L2],\
            [(round(mean(l_bt), 3) if l_bt else 0) for l_bt in list_gps_L5],\
            [(round(mean(l_bt), 3) if l_bt else 0) for l_bt in list_gps_other]],
        [[(round(mean(l_bt), 3) if l_bt else 0) for l_bt in list_galileo_E1],\
            [(round(mean(l_bt), 3) if l_bt else 0) for l_bt in list_galileo_E5],\
            [(round(mean(l_bt), 3) if l_bt else 0) for l_bt in list_galileo_E6],\
            [(round(mean(l_bt), 3) if l_bt else 0) for l_bt in list_galileo_other]],\
        [[(round(mean(l_bt), 3) if l_bt else 0) for l_bt in list_glonass_G1],\
            [(round(mean(l_bt), 3) if l_bt else 0) for l_bt in list_glonass_G2],\
            [(round(mean(l_bt), 3) if l_bt else 0) for l_bt in list_glonass_G3],\
            [(round(mean(l_bt), 3) if l_bt else 0) for l_bt in list_glonass_other]],
        [[(round(mean(l_bt), 3) if l_bt else 0) for l_bt in list_beidou_B1],\
            [(round(mean(l_bt), 3) if l_bt else 0) for l_bt in list_beidou_B2],\
            [(round(mean(l_bt), 3) if l_bt else 0) for l_bt in list_beidou_B3],\
            [(round(mean(l_bt), 3) if l_bt else 0) for l_bt in list_beidou_other]]],
[[time.gmtime(t).tm_hour +1, time.gmtime(t).tm_min, time.gmtime(t).tm_sec] for t in time_list]]

def date_to_internal_time(time_given: str) -> str:
    """Convierte el timepo dado a timepo interno

    Convierte el tiempo dado en el formato indicado abajo a 
    el tiempo interno en UTC para poder compararlo e indicarlo.

    Args:
        time_given (str): Tiempo dado en formato string
    
    Returns: Tiempo dado en formato segundos desde epoch 
    """
    time_given = ' '.join(time_given.split())
    date_format = '%Y-%m-%d %H:%M:%S'

    time_date = datetime.datetime.strptime(time_given, date_format)
    utc_timezone = pytz.utc
    utc_datetime = utc_timezone.localize(time_date)
    return utc_datetime.timestamp()
