"""Analizador DOP

Dada una entrada de satelites calcular su DOP en funcion de la geometria de la 
constelacion. En esta pagina solo estan las funciones usadas para el calculo de estas variables
"""

import math
import copy
import numpy as np

def calculate_elevation_azimuth(sat_lat_deg: float, sat_lon_deg: float, sat_alt_km: float,\
                                ground_lat_deg: float, ground_lon_deg: float):
    """Calcula la elevación y el azimut de los satélites en grados.

    Args:
        sat_lat_deg: Satellite latitude in degrees.
        sat_lon_deg: Satellite longitude in degrees.
        sat_alt_km: Satellite altitude in kilometers.
        ground_lat_deg: Ground point latitude in degrees.
        ground_lon_deg: Ground point longitude in degrees.

    Returns:
        elevation_deg: Elevación de los satélites en grados.
        azimuth_deg: Acimut de lso satélites en grados.
    """

    try:
        # Earth radius (km)
        r_earth = 6371.0

        # Convert degrees to radians
        sat_lat_rad = math.radians(sat_lat_deg)
        sat_lon_rad = math.radians(sat_lon_deg)
        ground_lat_rad = math.radians(ground_lat_deg)
        ground_lon_rad = math.radians(ground_lon_deg)

        # Calculate geocentric coordinates of ground station
        ground_x = r_earth * math.cos(ground_lat_rad) * math.cos(ground_lon_rad)
        ground_y = r_earth * math.cos(ground_lat_rad) * math.sin(ground_lon_rad)
        ground_z = r_earth * math.sin(ground_lat_rad)

        # Calculate geocentric coordinates of satellite
        sat_x = (r_earth + sat_alt_km) * math.cos(sat_lat_rad) * math.cos(sat_lon_rad)
        sat_y = (r_earth + sat_alt_km) * math.cos(sat_lat_rad) * math.sin(sat_lon_rad)
        sat_z = (r_earth + sat_alt_km) * math.sin(sat_lat_rad)

        # Calculate vector from ground station to satellite
        delta_x = sat_x - ground_x
        delta_y = sat_y - ground_y
        delta_z = sat_z - ground_z

        # Calculate local east, north, and up vectors
        east_x = -math.sin(ground_lon_rad)
        east_y = math.cos(ground_lon_rad)
        east_z = 0

        north_x = -math.sin(ground_lat_rad) * math.cos(ground_lon_rad)
        north_y = -math.sin(ground_lat_rad) * math.sin(ground_lon_rad)
        north_z = math.cos(ground_lat_rad)

        up_x = math.cos(ground_lat_rad) * math.cos(ground_lon_rad)
        up_y = math.cos(ground_lat_rad) * math.sin(ground_lon_rad)
        up_z = math.sin(ground_lat_rad)

        # Calculate east, north, and up components of the delta vector
        east = delta_x * east_x + delta_y * east_y + delta_z * east_z
        north = delta_x * north_x + delta_y * north_y + delta_z * north_z
        up = delta_x * up_x + delta_y * up_y + delta_z * up_z

        # Calculate elevation
        elevation_rad = math.atan2(up, math.sqrt(east**2 + north**2))
        elevation_deg = math.degrees(elevation_rad)

        # Calculate azimuth
        azimuth_rad = math.atan2(east, north)
        azimuth_deg = math.degrees(azimuth_rad)

        # Normalize azimuth to 0-360 degrees
        if azimuth_deg < 0:
            azimuth_deg += 360

        return elevation_deg, azimuth_deg

    except Exception as e:
        print(f"Error calculating elevation and azimuth: {e}")
        return 0,0

def dop_calculation(input_m) -> list:
    """Calculo de los diferentes DOPs que hay

    La información para estos calculos es de facil acceso en la web. Usamos la posición en vista
    de los satélites para calcular como de buena es su combinación en vista. Esto es interesante
    para comparalo con los datos SNR.

    Args:
        input_m: Conjunto o matriz de las posiciones de los satélites en vista

    Returns:
        Array (list): Esta array contine: 
            gdop (float):Error geométrico del DOP
            tdop (float):Error en tiempo del DOP
            pdop (float):Error en posición del DOP (Si el tdop es 0 entonces pdop = gdop)
            hdop (float):Error horizontal del DOP
            vdop (float):Error vertical del DOP
    """
    initial_m = copy.deepcopy(input_m)
    matrix = []

    for line in initial_m:
        line[0] = math.radians((0 if line[0] == '' else float(line[0])))
        line[1] = math.radians((0 if line[1] == '' else float(line[1])))

        matrix.append([math.sin(line[0])*math.cos(line[1]), math.cos(line[0])*math.cos(line[1]),\
                       math.sin(line[1]), 1])

    a_matrix = np.array(matrix)
    t_matrix = np.transpose(a_matrix)
    m_matrix = t_matrix.dot(a_matrix)
    cov = np.linalg.inv(m_matrix)
    sx = abs(cov[0,0])
    sy = abs(cov[1,1])
    sz = abs(cov[2,2])
    st = abs(cov[3,3])

    # DOPs
    gdop = np.sqrt(sx + sy + sz + st)
    tdop = np.sqrt(st)
    pdop = np.sqrt(sx + sy + sz)
    hdop = np.sqrt(sx + sy)
    vdop = np.sqrt(sz)


    return [float(gdop), float(tdop), float(pdop), float(hdop), float(vdop)]

def function_iterator(input_list: list) -> list:
    """Sirve para iterar el mejor de los valores. No en uso. 

    Las operaciones que hace esta función al final se pueden hacer directamente 
    con las matrices sin modificar. 

    Args:
        input_list (list): Lista de matrices que hay que considerar

    Returns: 
        final (float): DOP final de todas las combinaciones posibles
    
    """
    number_of_sats = len(input_list)

    total_list = copy.copy(input_list)
    result_matrix = []

    for i_0 in range(number_of_sats - 3):
        for n_1 in range(number_of_sats - 3):
            i_1 = n_1 + 1
            for n_2 in range(number_of_sats - 3):
                i_2 = n_2 + 2
                for n_3 in range(number_of_sats - 3):
                    i_3 = n_3 + 3

                    result_matrix.append(dop_calculation([total_list[i_0], total_list[i_1],\
                                                          total_list[i_2], total_list[i_3]]))

    limit = 20
    final = 0
    for solution in result_matrix:
        if solution[0] < limit:
            final = solution

    return final
