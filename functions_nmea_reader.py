""" Functions for the nmea reader """
import os
import re
import datetime
import time
import pandas as pd
import pytz
from model import GSV_S, GSA_S, GGA_S, GLL_S, sat_nmea
from functions_propagator import propagator, get_inview_sats, SatProjection

def read_lines():
    """Lee las lineas generales recividas por el receptor

    Se encarga de leer las lineas del receptor, organizarlas e intentar calificarlas
    segun sus clases. solo devulelve las lineas
    """
    with open(file=os.path.join(os.getcwd(), 'static','uploaded_data','nmea_file.nmea'))\
    as nmea_file:
        lines = nmea_file.readlines()

    return lines

def convert_lines_to_clases(lines, type_line = 'GSV') -> list:
    """ Convierte las lineas a clases

    Convierte las lineas leidas a las clases definidas de las lineas para poder 
    obtener la información correspondiente.

    Args:
        lines: Lineas entrantes
        type_line: Define de que timpo son las lineas que queremos obtener

        Returns: 
            list_of_message_by_time: Lista de las lineas de la clase correspondiente
    """
    list_of_mesages_by_type = []

    for raw_line in lines:

        # Leemos todos los mensajes
        sp_line = raw_line.split(",")[1:]

        if re.match(r"\$G[PABLN]GLL", sp_line[0]) and type_line == 'GLL':
            list_of_mesages_by_type.append(GLL_S(sp_line))

        # This message is the one that give us the satellite information.
        # As it is the most complex message we take care of it individualy
        elif re.match(r"\$G[PABLN]GSV", sp_line[0]) and type_line == 'GSV':
            list_of_mesages_by_type.append(GSV_S(sp_line))


        elif re.match(r"\$G[PABLN]GGA", sp_line[0]) and type_line == 'GGA':
            list_of_mesages_by_type.append(GGA_S(sp_line))


        elif re.match(r"\$G[PABLN]GSA", sp_line[0]) and type_line == 'GSA':
            list_of_mesages_by_type.append(GSA_S(sp_line))

    return list_of_mesages_by_type

def time_selecction(lista: list, time_selected: str) -> list:
    """Selecciona el tiempo de los mensajes.

    Selecciona el tiempo de los mensajes para que obtenga aquellos
    más cercanos al momento de estudio. 

    Args:
        lista (list): Lista en la que vamos a buscar las lineas de información.
        time_selected (str): Momento en el que se estudia el tiempo.

    Returns:
        list_of_mesages_same_time: Lista de los mensajes en el tiempo más cercano seleccionado.
    """
    time_selected = datetime.datetime.strptime(time_selected, '%Y-%m-%d %H:%M:%S')
    utc_timezone = pytz.utc
    seconds_selected_time = utc_timezone.localize(time_selected).timestamp()
    dif_tom = seconds_selected_time
    ToM = 'No ha funcionado'
    list_of_mesages_same_time = []

    for mesage in lista:

        if abs( seconds_selected_time - float(mesage.ToM)/1000) < dif_tom:
            dif_tom = abs(seconds_selected_time - float(mesage.ToM)/1000)
            ToM = mesage.ToM

    for mesage in lista:
        if mesage.ToM == str(ToM):
            list_of_mesages_same_time.append(mesage)
            print(f'Tiempo: {time.gmtime(float(mesage.ToM)/1000)},\
                sat info: {mesage.Sat_Info}')


    print(f'Diferencia en tiempo: \
          {time.gmtime(float(list_of_mesages_same_time[0].ToM)/1000)}')

    return list_of_mesages_same_time

def between_time_selecction(lista: list, time_selected_1: str, time_selected_2: str) -> list:
    """Selecciona las listas de tiempo entre los dos tiempos seleccionados

    Selecciona todos los mensajes entre dos momentos definidos.
    Args:
        lista (list): Lista de mensajes totales de tipo seleccionado.
        time_selected_1 (str): Tiempo seleccionado anterior
        time_selected_2 (str): Tiempo seleccionado posterior

    Returns:
        list_of_mesages_same_time: Lista de mensajes en tiempo total
    """
    time_selected_1 = datetime.datetime.strptime(time_selected_1, '%Y-%m-%d %H:%M:%S')
    time_selected_2 = datetime.datetime.strptime(time_selected_2, '%Y-%m-%d %H:%M:%S')

    seconds_selected_time_1 = pytz.utc.localize(time_selected_1).timestamp()
    seconds_selected_time_2 = pytz.utc.localize(time_selected_2).timestamp()

    list_of_mesages_same_time = []
    v = True
    for mesage in lista:
        if v:
            v = False
        if seconds_selected_time_1 < float(mesage.ToM)/1000 < seconds_selected_time_2:
            list_of_mesages_same_time.append(mesage)

    return list_of_mesages_same_time

def GSV_to_sat(GSV_list: list) -> list:
    """Convierte la lista GSV a satelites

    Convierte la lista de GSV a los satelites y a su informacíon.

    Args:
        GSV_list (list): Lista de lineas GSV
    
    Returns: 
        sat_list (list): Lista de los satelites.
    """
    sat_list = []
    sat_list_prn_band = []
    for mesage in GSV_list:
        for sat in mesage.Sat_Info:
            # const, prn, band, snr, azimut, elevation
            satelite = sat_nmea(mesage.MID[1:3], re.match(r"^([^*]*)",\
                                mesage.Check).group(1), mesage.ToM, *sat)

            if satelite.prn_band not in sat_list_prn_band:

                sat_list_prn_band.append(satelite.prn_band)
                sat_list.append(satelite)

    return sat_list

def GSV_to_sat_between(GSV_list: list) -> list:
    """Convierte el los mensajes GSV a una lista con los satelites. 

    Convierte el GSV a una lista de satelites entre los dos tiempos dados

    Args:
        GSV_list (list): Lista de los satelites GSV

    Returns:
        sat_list: Lista de los satelites seleccionados.
    """
    sat_list = []
    for mesage in GSV_list:
        for sat in mesage.Sat_Info:
            # const, prn, band, snr, azimut, elevation
            satelite = sat_nmea(mesage.MID[1:3], re.match(r"^([^*]*)",\
                                mesage.Check).group(1), mesage.ToM, *sat)
            sat_list.append(satelite)

    return sat_list

def GGA_position_time(GGA_list: list, time_selected: str) -> list:
    """Selecciona los tipos de mensajes de posicion en el tiempo.

    Selecciona los mensajes GGA mas cercanos al timpor seleccionado.

    Args:
        GGA_list (list): Listas de los satelites GGA
        time_selected (str): Tiempo seleccionado

    Returns:
        location: Posicion mas cercana al momento seleccionado.
    """
    location = [0,0]
    time_selected = datetime.datetime.strptime(time_selected, '%Y-%m-%d %H:%M:%S')
    utc_timezone = pytz.utc
    seconds_selected_time = utc_timezone.localize(time_selected).timestamp()
    time_dif = 1000
    for line in GGA_list:

        if abs((float(line.ToM)/1000) - seconds_selected_time) <= time_dif:

            lat_degree = float(str(line.Lat + 10000)[1:3])
            long_degree = float(str(line.Long + 10000)[1:3])

            lat_mins = float(str(line.Lat + 10000)[3:])
            long_mins = float(str(line.Long + 10000)[3:])

            lat = str(lat_degree + lat_mins/60)
            long = str(long_degree + long_mins/60)

            if line.Lat_Di == 'S':
                lat = '-' + lat

            if line.Long_Di == 'W':
                long = '-' + long

            location = [lat, long]
            time_dif = float(line.ToM)/1000 - seconds_selected_time
    return location

def const_number_by_time(sat_list: list) -> list:
    """Recoge las constelaciones por numero en tiempo.

    Recoje todos los satelites en el tiempo selecionado agrupandolos en
    los grupos de tiempo.

    Args:
        sat_list (list): Lista de satelites para separar por grupos

    Returns:
        sat_num_list: Lista de listas de los satelites seleccionados en tiempo
    """
    # This function separate the satellites by constellation
    sat_num_list = []
    last_time = 0
    n=0

    for sat in sat_list:

        if abs(float(sat.time_of_message)-float(last_time)) < 700:
            sat_num_list[n].append(sat)
        else:
            sat_num_list.append([sat])
            n = len(sat_num_list) - 1

        last_time = sat.time_of_message
    return sat_num_list

def number_separation(list_of_list: list)-> list:
    """Agrupa los subgrupos de las listas

    Recoje los grupos de tiempo de los satelites y los organiza en subgrupos por constelacion

    Args:
        list_of_list (list): Lista de lista por tiempo
    
    Returns:
        time_sats: Lista de los satelites por tiemp y constelación.
    """
    time_sats = []
    for list_sats in list_of_list:

        gp = 0
        ga = 0
        gb = 0
        gl = 0

        for sat in list_sats:

            if sat.const == 'GP':
                gp +=1

            elif sat.const == 'GA':
                ga +=1

            elif sat.const == 'GB':
                gb +=1

            elif sat.const == 'GL':
                gl +=1

        time_sats.append([sat.time_of_message/1000, gp, ga, gb, gl])

    return time_sats

def average_snr(list_of_list: list) -> list:
    """Obtiene la media de los snr

    Realiza la media de la potencia snr por satelite y por constelación.

    Args:
        list_of_list (list): Lista de los satelites por tiempo y constelacion

    Returns:
        time_sats: Lista de los satelites por tiempo y media del snr.
    """
    time_sats = []

    for list_sats in list_of_list:

        gp = 0
        ga = 0
        gb = 0
        gl = 0

        gp_snr = 0
        ga_snr = 0
        gb_snr = 0
        gl_snr = 0

        for sat in list_sats:
            sat.snr = sat.snr if sat.snr else 0
            snr = float(sat.snr)

            if sat.const == 'GP'and snr != 0:
                gp_snr = gp_snr + snr
                gp +=1

            elif sat.const == 'GA'and snr != 0:
                ga_snr = ga_snr + snr
                ga +=1

            elif sat.const == 'GB'and snr != 0:
                gb_snr = gb_snr + snr
                gb +=1

            elif sat.const == 'GL'and snr != 0:
                gl_snr = gl_snr + snr
                gl +=1

        gp = gp if gp else 1
        ga = ga if ga else 1
        gb = gb if gb else 1
        gl = gl if gl else 1

        time_sats.append([sat.time_of_message/1000,\
        gp_snr/gp, ga_snr/ga, gb_snr/gb, gl_snr/gl])

    return time_sats

def validator_el_az(sat_list: list, time_of_propagation: str, position: str) -> list:
    """ Valida la lista de los satelites en vista
    
    Args:
        sat_list (list): Lista de los satelites en formato de clase Satelite
        time_of_propagation (str): Funcion de propagacion patara obtener los satelites en vista
        position (str): Posicion del sistema para el calculo de la posicón.
    Returns: 
        sat_list: Devuleve la lista de los satelites con su respectiva validación de posición
    """
    [ _ , sat_cla] = propagator(time_of_propagation)
    satlist_in_view = get_inview_sats(sat_cla, position)

    print(time_of_propagation, position)

    sat_l_prn = []
    sat_l_const = []
    sat_l_ele = []
    sat_l_azi = []

    sat_p_prn = []
    sat_p_const = []
    sat_p_ele = []
    sat_p_azi = []

    for sat_l in sat_list:
        sat_l_prn.append(sat_l.prn)
        sat_l_const.append(sat_l.const)
        sat_l_ele.append(sat_l.elevation)
        sat_l_azi.append(sat_l.azimuth)

    for sat_p in satlist_in_view:
        sat_p_c = SatProjection(sat_p[0], sat_p[1], sat_p[2])
        sat_p_prn.append(sat_p_c.prn)
        sat_p_const.append(sat_p_c.const)
        sat_p_ele.append(sat_p_c.elev)
        sat_p_azi.append(sat_p_c.azim)

    data_sat_l = pd.DataFrame({'PRN': sat_l_prn, 'Constelacion': sat_l_const,\
    'Elevación': sat_l_ele, 'Azimut': sat_l_azi})
    data_sat_p = pd.DataFrame({'PRN': sat_p_prn, 'Constelacion': sat_p_const,\
    'Elevación': sat_p_ele, 'Azimut': sat_p_azi})

    data_sat_l.to_csv('Tabla L')
    data_sat_p.to_csv('Tabla P')

    for sat_l in sat_list:
        for sat_p in satlist_in_view:
            assert type(sat_l) == sat_nmea, 'El satelite no es de la clase sat_nmea'
            sat_p = SatProjection(sat_p[0], sat_p[1], sat_p[2])

            if (sat_l.prn in sat_p.prn) and (sat_l.const == sat_p.const) and\
            (abs(float(sat_l.elevation) - float(sat_p.elev)) < 10) and\
            (abs(float(sat_l.azimuth) - float(sat_p.azim)) < 10):

                sat_l.val = True

    return sat_list
