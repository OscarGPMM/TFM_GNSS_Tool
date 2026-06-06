import astropy
import astropy.coordinates
from astropy.time import Time
import requests
from bs4 import BeautifulSoup
from skyfield.sgp4lib import TEME_to_ITRF
from sgp4.api import Satrec
from sgp4.earth_gravity import wgs72
from sgp4.io import twoline2rv as TLE_checker
import datetime
import pandas as pd
import plotly.express as px
from pyvista import examples
import pyvista as pv
import numpy as np
import math as mt
import xml.etree.ElementTree as ET
import pyproj
import os
from sv_prn_list import *
from entorno import *
from class_propagator import TLELines, Sat_long_lat, Sat_raw_theorical_position, Satellite_Almanac_rads, Satellite_Almanac_semi, SatProjection
# Definition of all the funciton and clases that are key for the aplication

# Propagator functions

def Epoch_to_UTC(Epoch):
    year = int(Epoch[0:2])
    day = int(Epoch[2:5])
    day_fraction = float(Epoch[5:-1])
    hour = int(day_fraction*24)
    mins = int((day_fraction*24-hour)*60)
    seconds = day_fraction*24*60*60 - int(day_fraction*24*60-int(day_fraction))*60
    return [year,day,hour,mins,seconds]

def gregorian_to_julian(year, month, day, hour, minute, second):
    """Converts a Gregorian date to a Julian date.

    Args:
        year: The Gregorian year (e.g., 2023).
        month: The Gregorian month (1-12).
        day: The Gregorian day (1-31).

    Returns:
        The Julian date corresponding to the given Gregorian date.
    """


    if month <= 2:
        year -= 1
        month += 12

    a = int(year / 100)
    b = a - int(a / 4)
    c = int(year / 400)
    d = int((month + 1) * 30)
    e = int(day)
    jd_day = e - 2 + (b + c) + int(365.25 * (year - a)) + int(d)

    frac = ((second/60 + minute)/60 + hour)/24
    jd_day = jd_day + frac
    return jd_day

def extract_and_save_url_content(url, output_filename):
    """Coge y salva el contenido de la url

    Recoge la informacion de l API y la introduce en nuestro codigo

    Args:
        url: The URL of the webpage.
        output_filename: The name of the output text file.
    """
    try:
        response = requests.get(url)
        response.raise_for_status()  # Raise exception for unsuccessful requests
    except requests.exceptions.RequestException as e:
        print(f"An error occurred: {e}")
        return

    soup = BeautifulSoup(response.content, 'html.parser')

    # Choose the extraction method based on your needs:

    text_content = soup.get_text(strip=True)

    with open(output_filename, 'w') as file:
        file.write(text_content)

    print(f"Extracted content saved to: {output_filename}")

def cartesian_from_spherical(p):
    p = np.asanyarray(p,dtype=float)
    q = np.empty_like(p)
    r_sin_theta = p[...,0] * np.sin(p[..., 1])
    q[..., 0] = np.cos(p[..., 0]) * r_sin_theta
    q[..., 1] = np.sin(p[..., 2]) * r_sin_theta
    q[..., 2] = p[..., 0] * np.cos(p[..., 1])

    return q

def angle_between_2_vectors(v1,v2):

    unit_1 = v1 / np.linalg.norm(v1)
    unit_2 = v2 / np.linalg.norm(v2)

    return np.arccos(np.dot(unit_1, unit_2))

def project_vector_on_plane(vector, normal_plano):
    """
    Calcula la proyección ortogonal de un vector sobre un plano definido por su vector normal.

    Args:
        vector: Vector 3D a proyectar (lista o array de numpy de longitud 3).
        normal_plano: Vector normal del plano (lista o array de numpy de longitud 3).
                    Debe ser un vector no nulo.

    Returns:
        Un array de numpy representando la proyección del vector sobre el plano.
        Devuelve None si el vector normal es el vector cero.
    """
    v = np.array(vector)
    n = np.array(normal_plano)

    # Verificar si el vector normal es nulo
    if np.allclose(n, np.zeros(3)):
        print("Error: El vector normal del plano no puede ser el vector cero.")
        return None

    # Normalizar el vector normal (opcional pero recomendable
    # para estabilidad numérica)
    n_unitario = n / np.linalg.norm(n)

    # Calcular la proyección del vector sobre el vector normal
    proyeccion_sobre_normal = np.dot(v, n_unitario) * n_unitario

    # La proyección del vector sobre el plano es el vector original
    # menos su proyección sobre la normal
    proyeccion_sobre_plano = v - proyeccion_sobre_normal

    return proyeccion_sobre_plano

def in_view_satellites(position_selected, view_position):

    [lat,long, min_elevation_mask] = position_selected.split(',')
    [lat,long, min_elevation_mask] = [float(lat),float(long),float( min_elevation_mask)]
    [sat_list] = [view_position]

    position = astropy.coordinates.spherical_to_cartesian(R,lat*D_R,long*D_R)

    sats_in_view = []

    rot_mat = rotation_matrix_propagation(position)

    for sat in sat_list:
        sat_position = astropy.coordinates.spherical_to_cartesian(sat.sma,\
        sat.lat*D_R,sat.long*D_R)
        sat_distance = np.linalg.norm(sat_position)
        relative_position = np.array(sat_position) - np.array(position)
        relative_distance = np.linalg.norm(relative_position)

        elevation = 90 - angle_between_2_vectors(position, relative_position)*R_D

        perpendicular_plane = position

        projection_relative = np.matmul(project_vector_on_plane(relative_position,\
        perpendicular_plane), np.linalg.inv(rot_mat))

        azimuth = np.arctan2(projection_relative[1], projection_relative[2])
        azimuth = azimuth if azimuth > 0 else 2*np.pi + azimuth

        if (elevation > min_elevation_mask) and (relative_distance < sat_distance):
            sats_in_view.append([sat, np.round(elevation, 3), np.round(azimuth*R_D, 3)])

    return sats_in_view

def TLE_reader(file_path: str, JDtime: float):
    file = open(file_path,'r')
    file_lines = file.readlines()

    # Find the number of satellites
    number_of_sats = len(file_lines)/3
    assert((number_of_sats - int(number_of_sats)) == 0 )

    # Get the matrix to suport:
    elements = []
    satellite_list = []

    for n in range(int(number_of_sats)):
        element = TLELines(file_lines[n*3],file_lines[n*3+1],file_lines[n*3+2])
        elements.append(element)

    o = True
    i = True
    for sat in elements:

        assert TLE_checker(sat.line1, sat.line2, wgs72)
        satellite = Satrec.twoline2rv(sat.line1, sat.line2)
        e,r,v = satellite.sgp4(JDtime, 0.0)

        if i:
            stats = cartesian_to_spherical(r[0], r[1], r[2])
            i = False

        r,v = TEME_to_ITRF(JDtime,np.array(r),np.array(v))

        satellite_list.append(Sat_raw_theorical_position(sat.line0,r,v))

    return satellite_list

def cart2sph(x, y, z):
    x_plus_y = x ** 2 + y ** 2
    r = mt.sqrt(x_plus_y + z ** 2)  # r
    elev = 360*mt.atan2(z, mt.sqrt(x_plus_y))/(2*np.pi)  # theta
    az = 360*mt.atan2(y, x)/(2*np.pi)  # phi
    return r, elev, az

def cartesian_to_spherical(x, y, z):
    """
    Converts Cartesian coordinates (x, y, z) to spherical coordinates (r, theta, phi).

    Args:
        x: The x-coordinate.
        y: The y-coordinate.
        z: The z-coordinate.

    Returns:
        A tuple (r, theta, phi) representing the spherical coordinates, where:
        r: The radial distance.
        theta: The azimuthal angle (in radians, measured 
        from the positive x-axis, counterclockwise).
        phi: The polar angle (in radians, measured from the positive z-axis).
    """

    r = mt.sqrt(x**2 + y**2 + z**2)

    if r == 0:
        return 0, 0, 0  # Handle the origin case

    theta = mt.atan2(y, x)
    phi = mt.acos(z / r)

    return r, theta, phi

def propagator(time_given=0)-> list:
    """De un tiempo dado devuelve el estado de todos los satelites

    De un tiempo dado esta funcion obtiene de la base de datos celstrack 
    todos los elementos a estudiar 
    
    Args: 
        time_given (float): EL momento de estudio en el que queremos sacar los satelites
    Returns: Posicion de los satelites en efec y en lat-long
    """
    try:
        celestrack_url =\
        'https://celestrak.org/NORAD/elements/gp.php?GROUP=gnss&FORMAT=tle' 
        gnss_tle_filename = 'gnss_tles'
        extract_and_save_url_content(celestrack_url,gnss_tle_filename)
    except Exception as e:
        print('Uso del ultimo fichero disponible para el calculo de '\
        'la posicion del los satelites')
        pass

    # Times
    # Obtaining curerrent time in seconds
    # seconds_now = datetime.datetime.now(datetime.UTC).second +\
    # (datetime.datetime.now(datetime.UTC).minute + (datetime.datetime.now(datetime.UTC).hour +\
    # (datetime.datetime.weekday(datetime.datetime.today()) + 2)*24)*60)*60
 
    #Current day for georgian and fraction
    date_now = datetime.datetime.now(datetime.UTC)
    time_now = Time(date_now, format='datetime', scale='utc')

    # Data base for the satellites (ID,ECEF position, long-lat alt postition)

    sat_id = []
    constellation = []

    ecef_x = [] # Km
    ecef_y = [] # Km
    ecef_z = [] # Km

    sat_long = [] # º
    sat_lat = []  # º
    sat_sma = []  # Km

    if time_given == 0:
        timeuse = time_now
    else:
        time_given = ' '.join(time_given.split())
        timeuse = Time(time_given, format='iso', scale='utc')


    sat_list = TLE_reader(gnss_tle_filename, timeuse.jd)
    sat_longlat_class = []

    for satelites in sat_list :

        sat_id.append(satelites.name)

        # Clasifying the satellite in the different constellations
        if 'GSAT' in satelites.name:
            constellation.append('Galileo')
        elif 'GPS' in satelites.name:
            constellation.append('GPS')
        elif 'BEIDOU' in satelites.name:
            constellation.append('BEIDOU')
        elif 'COSMOS' in satelites.name:
            constellation.append('COSMOS')
        elif 'QZS' in satelites.name:
            constellation.append('QZS')
        elif 'IRNSS' in satelites.name:
            constellation.append('IRNSS')
        else:
            constellation.append('Other')

        ecef_x.append(satelites.position_x*1000)
        ecef_y.append(satelites.position_y*1000)
        ecef_z.append(satelites.position_z*1000)

        pos_es = cart2sph(satelites.position_x,satelites.position_y,satelites.position_z)

        sat_location = Sat_long_lat(satelites.name,pos_es[2],pos_es[1],pos_es[0])
        sat_longlat_class.append(sat_location)

        sat_long.append(sat_location.long)
        sat_lat.append(sat_location.lat)
        sat_sma.append(sat_location.sma)

    satellite_position = {
        'Sat_ID':sat_id,
        'Constellation':constellation,
        'ECEF_X':ecef_x,
        'ECEF_Y':ecef_y,
        'ECEF_Z':ecef_z,
        'Long':sat_long,
        'Lat':sat_lat,
        'SMA':sat_sma
    }

    return satellite_position, sat_longlat_class

    # Creation of the dataframe and the document to save the information

def create_html_map(Satellite_position: dict) -> None:

    position_table = pd.DataFrame(Satellite_position)
    position_table_fig = position_table
    fig = None
    fig = px.scatter_geo(position_table_fig,lat='Lat', lon='Long',\
    hover_name='Sat_ID', color='Constellation',color_discrete_map={"GPS": "#EF553B"},\
    title='Satellites Position',projection='natural earth')
    fig.update_traces(marker=dict(size=15))

    # create the .html to be renderize 
    with open(MAP_GNSS_TEMPLATE, 'w') as f:
        fig.write_html(f)

def get_inview_sats(Sat_longlat_class: dict, position_selected ):

    if position_selected == 0:
        sats_in_view = [0]
    else:
        sats_in_view = in_view_satellites(position_selected,Sat_longlat_class)
    return sats_in_view

def add_template_tags_map(html_file):

    """Adds template tags to a local HTML file, eliminating the first 2 lines.

    Args:
        html_file: Path to the local HTML file.
    """

    # Read the HTML content from the local file
    with open(html_file, 'r') as f:
        html_content = f.readlines()
        html_content = html_content[3:-2]  # Eliminate the first 3 and last 2 lines
        html_content = ''.join(html_content)
    # Parse the HTML content using BeautifulSoup
    soup = BeautifulSoup(html_content, 'html.parser')

    # Add the template tags
    soup.insert(0, BeautifulSoup('{% extends "base.html" %}', 'html.parser'))
    soup.insert(1, BeautifulSoup('{% block content %}', 'html.parser'))
    soup.insert(2, BeautifulSoup('<h1> Mapa de los satelites GNSS a {{on_time}}</h1>', 'html.parser'))

    script ='<div>{% if validator %}<h2>Tabla de satelites en vista </h2><br>'\
    '<table class="table">' \
    '<thead>' \
    '<tr>'\
    '<th scope="col">Satelite</th>'\
    '<th scope="col">Elevación</th>'\
    '<th scope="col">Acimut</th>'\
    '</tr>'\
    '</thead>'\
    '<tbody>'\
    '{% for element in satlist %}'\
    '<tr>'\
    '<td scope="row">{{element[0]}}</td>'\
    '<td scope="row">{{element[1]}}</td>'\
    '<td scope="row">{{element[2]}}</td>'\
    '</tr>'\
    '{% endfor %}'\
    '</tbody>'\
    '</table>'\
    '{% endif %}'\
    '</div>'
    soup.append(BeautifulSoup(script, 'html.parser'))
    soup.append(BeautifulSoup('{% endblock %}', 'html.parser'))

    with open(html_file, 'w') as f:
        f.write(str(soup))

def plot3d(fpath=os.path.join("templates","propagation","map_3d_gnss.html")):

    try:
        celestrack_url =\
        'https://celestrak.org/NORAD/elements/gp.php?GROUP=gnss&FORMAT=tle' # Link to obtain the data 
        gnss_tle_filename = 'gnss_tles'
        extract_and_save_url_content(celestrack_url,gnss_tle_filename)
    except Exception as e:
        print('Uso del ultimo fichero disponible para el calculo de' \
        'la posicion del los satelites')
        pass

    seconds_now = datetime.datetime.now(datetime.UTC).second +\
    (datetime.datetime.now(datetime.UTC).minute +\
    (datetime.datetime.now(datetime.UTC).hour +\
    (datetime.datetime.weekday(datetime.datetime.today()) + 2)*24)*60)*60

    # For the time, two options. You can select the time you want to see or you can use the current time wich is the default.
    time_selected = Time(datetime.datetime(2024,6,7,13,30,40))
    jd_selected = time_selected.jd

    #Current day for georgian and fraction 
    date_now = datetime.datetime.now(datetime.UTC)
    time_now = Time(date_now, format='datetime', scale='utc')
    jd_now = time_now.jd

    # Data base for the satellites (ID,ECEF position, long-lat alt postition)
    sat_id = []
    constellation = []

    ecef_x = [] # Km
    ecef_y = [] # Km
    ecef_z = [] # Km

    sat_long = [] # º
    sat_lat = []  # º
    sat_sma = []  # Km

    sat_list = TLE_reader(gnss_tle_filename, jd_now)
    sat_longlat_class = []
    for satelites in sat_list :

        sat_id.append(satelites.name)
        
        # Clasifying the satellite in the different constellations
        if 'GSAT' in satelites.name: 
            constellation.append('Galileo')
        elif 'GPS' in satelites.name: 
            constellation.append('GPS')
        elif 'BEIDOU' in satelites.name: 
            constellation.append('BEIDOU')
        elif 'COSMOS' in satelites.name: 
            constellation.append('COSMOS')
        elif 'QZS' in satelites.name: 
            constellation.append('QZS')
        elif 'IRNSS' in satelites.name: 
            constellation.append('IRNSS')
        else: 
            constellation.append('Other')

        
        ecef_x.append(satelites.position_x*1000)
        ecef_y.append(satelites.position_y*1000)
        ecef_z.append(satelites.position_z*1000)

        pos_es = cart2sph(satelites.position_x,satelites.position_y,satelites.position_z)
        
        """
        This one is not in use. I dont know why it fails.
        transformer = pyproj.Transformer.from_crs(
            {"proj":'geocent', "ellps":'WGS84', "datum":'WGS84'},
            {"proj":'latlong', "ellps":'WGS84', "datum":'WGS84'},
            )
        lon1, lat1, alt1 = transformer.transform(satelites.position_x,satelites.position_y,satelites.position_z)
        """
        sat_location = Sat_long_lat(satelites.name,pos_es[2],pos_es[1],pos_es[0])
        sat_longlat_class.append(sat_location)

        sat_long.append(sat_location.long)
        sat_lat.append(sat_location.lat)
        sat_sma.append(sat_location.sma)

    satellite_position = {
        'Sat_ID':sat_id,
        'Constellation':constellation,
        'ECEF_X':ecef_x,
        'ecef_y':ecef_y,
        'ECEF_Z':ecef_z,
        'Long':sat_long,
        'Lat':sat_lat,
        'SMA':sat_sma
    }

    center_position = []

    for n in range(len(satellite_position['Sat_ID'])):
        center_position.append([(-1*list(satellite_position['ECEF_X'])[n]),(-1*list(satellite_position['ECEF_Y'])[n]),list(satellite_position['ECEF_Z'])[n]])

    light = pv.Light()
    light.set_direction_angle(0, 0)

    earth = examples.planets.load_earth(radius = 6378100)
    earth_texture = examples.load_globe_texture()

    earth.translate((0.0,0.0,0.0))
    pl = pv.Plotter(lighting="none")

    cubemap = examples.download_cubemap_space_16k()

    _ = pl.add_actor(cubemap.to_skybox())

    pl.set_environment_texture(cubemap,True)

    # Para añadir luz
    # pl.add_light(light)
    pl.add_mesh(earth,texture=earth_texture, smooth_shading=True)

    satellite = pv.Sphere()
    pv.DataSetMapper(satellite)
    center_points = np.array(center_position)

    def callback_function(point, i ):
        center_points[i] = point

    pl.add_sphere_widget(callback_function,center_points,300000,color='red')
    pl.export_html(fpath)

def add_template_tags_map_3d(html_file):

    """Adds template tags to a local HTML file, eliminating the first 2 lines.

    Args:
        html_file: Path to the local HTML file.
    """

    # Read the HTML content from the local file
    with open(html_file, 'r') as f:
        html_content = f.readlines()
        html_content = html_content[7:-1]
        html_content = ''.join(html_content)

    # Parse the HTML content using BeautifulSoup
    soup = BeautifulSoup(html_content, 'html.parser')

    # Add the template tags
    script_before = '{% extends "base.html" %}{% block content %}<p>El mapa de arriba es una imagen 3D de la posicion de los satelites. Para obtener informacion sobre los satelites consultar la base de datos de propagacion</p>'

    soup.insert(0, BeautifulSoup(script_before, 'html.parser'))
  
    script_after ='<p>El mapa de arriba es una imagen 3D de la posicion de los satelites. Para obtener informacion sobre los satelites consultar la base de datos de propagacion</p>'
    soup.append(BeautifulSoup(script_after, 'html.parser'))

    soup.append(BeautifulSoup('{% endblock %}', 'html.parser'))

    # Write the modified HTML content to a new file
    with open(html_file, 'w') as f:
        f.write(str(soup))

def solve_kepler(m, e):
    "Find E such that M = E - e sin E."
    assert(0 <= e < 1), f'Fallo en la anomalia excenrica. e tiene que estar entre 0 y 1 y es {e}'
    # Número de vueltas: 

    n = 1 if m > 0 else -1
    m = m % (np.pi * 2)
    f = lambda anomalia_e: (anomalia_e - np.abs(e)*np.sin(anomalia_e) - m)
    anomalia_e = m
    tolerance = 1e-10 
    resto = 1
    while resto > tolerance: 
        anomalia_e = anomalia_e - (anomalia_e - np.abs(e) * np.sin(anomalia_e) -  m ) / (1 - np.abs(e) * np.cos(anomalia_e))
        resto = f(anomalia_e)
    return anomalia_e

def extrapolate(sat: Satellite_Almanac_rads,time_prop=3600):
    # Paso 1 Calculo del tiempo entre referencias
    t_k = time_prop - sat.t0a

    if t_k > 302400:
        t_k = t_k - 604800
    elif t_k < -302400:
        t_k = t_k + 604800

    # Paso 2: Calculo de la anomalia media
    anomalia_media = sat.m0 + (np.sqrt(Elip_mu / np.pow(sat.a,3) + sat.delt_n)) * t_k
    # Paso 3: Calculo de la anomalia excentrica 
    anomalia_e = solve_kepler(anomalia_media,sat.ecc)

    # Paso 4: Calculo de la anomalia verdadera
    
    v_k = np.arctan((np.sqrt(1 - mt.pow(sat.ecc, 2)) * np.sin(anomalia_e)) / (np.cos(anomalia_e) - sat.ecc))
     
    if ((np.sin(v_k)-np.sin(anomalia_e)) > 0.01) or ((np.cos(v_k)-np.cos(anomalia_e)) > 1):
        v_k = v_k + np.pi
        
    rest = abs(v_k) + abs(anomalia_e)

    if abs(v_k - anomalia_e) > 0.1 and abs(2*np.pi-rest) > 0.1: 
         v_k = np.pi + v_k
    assert np.sin(v_k)-np.sin(anomalia_e) < 0.01 and np.cos(v_k)-np.cos(anomalia_e), f'Anomalia verdadera: {v_k}, Anomalia Excentrica: {anomalia_e}, Anomalia media: {anomalia_media}'
    

    # Paso 5: Calculo de del argumeto de latitud 
    u_k = sat.w + v_k + sat.c_uc * np.cos(2 * (sat.w + v_k)) + sat.c_us * np.cos(2 * (sat.w + v_k))

    # Paso 6: Calculo de la distancia radial
    r_k = sat.a * (1 - sat.ecc * np.cos(anomalia_e) + sat.c_rc * np.cos(2 * (sat.w + v_k)) + sat.c_rs * np.cos(2 * (sat.w + v_k)))

    # Paso 7: Calculo de la inclinacion
    i_k = sat.i + sat.idot * t_k + sat.c_ic * np.cos(2 * (sat.w + v_k)) + sat.c_is * np.cos(2 * (sat.w + v_k))

    # Paso 8: Calculo de la Longitud del nodo ascendente
    long_k = sat.omega0 + (sat.omegaDot - Elip_we) * t_k - Elip_we * sat.t0a

    # Paso 9: Obtner las coordenadas en TRS con rotación: 
    long_r1, long_r2, long_r3 = rotation_matrix(-long_k)
    i_r1, i_r2, i_r3 = rotation_matrix(-i_k)
    u_r1, u_r2, u_r3 = rotation_matrix(-u_k)

    state_vector = np.dot(np.dot(np.dot(long_r3, i_r1), u_r3), np.array([[r_k],[0],[0]]))

    return state_vector

def cart2sph(x, y, z):
    x_plus_y = x ** 2 + y ** 2
    r = mt.sqrt(x_plus_y + z ** 2)  # r
    elev = 360 * mt.atan2(z, mt.sqrt(x_plus_y))/(2 * np.pi)  # theta
    az = 360 * mt.atan2(y, x)/(2 * np.pi)  # phi
    return r, elev, az

def rotation_matrix(theta):

    R1 = np.array([[1,0,0],[0,np.cos(theta),np.sin(theta)],[0,-np.sin(theta),np.cos(theta)]])
    
    R2 = np.array([[np.cos(theta), 0,-np.sin(theta)],[0,1,0],[np.sin(theta), 0, np.cos(theta)]])

    R3 = np.array([[np.cos(theta), np.sin(theta), 0],[-np.sin(theta), np.cos(theta), 0],[0, 0, 1]])

    return R1, R2, R3

def almanac_loader()-> None:
    """Archivo para cargar el almanac.
    
    Carga los archivos del almanac de Galileo obtenidos del gsc.

    Args: 

    Returns:
        Satellite_position:
            Un dicionario con toda la información sobre los satélites en coordenadas X,Y,Z
            y latitud, longitud, y altitud, con su correspondiente ID.

    """

    seconds_now = datetime.datetime.now(datetime.UTC).second + \
    (datetime.datetime.now(datetime.UTC).minute + (datetime.datetime.now(datetime.UTC).hour + \
    (datetime.datetime.weekday(datetime.datetime.today()) + 1)*24)*60)*60
    seconds_selected_time = seconds_now

    tree = ET.parse(os.path.join('static','uploaded_data','Almanac.xml'))
    root = tree.getroot()

    # Para hacer las listas correspondienes con pandas
    satellites_list = []

    # Cogemos todos los datos del almanaque en bruto y los ponemos en una tabla
    pd_raw_ID  = []
    pd_raw_a  = []
    pd_raw_ecc  = []
    pd_raw_i  = []
    pd_raw_omega0  = []
    pd_raw_omegaDot  = []
    pd_raw_w  = []
    pd_raw_m0  = []
    pd_raw_af0  = []
    pd_raw_af1  = []
    pd_raw_iod  = []
    pd_raw_t0a  = []
    pd_raw_wna  = []
    pd_raw_statusE5a  = []
    pd_raw_statusE5b  = []
    pd_raw_statusE1B  = []

    n = 0

    for stage in root:
        if stage.tag == 'body':
            for almanacs in stage:
                if almanacs.tag == 'Almanacs':
                    for almanac in almanacs:
                        if almanac.tag == 'svAlmanac':
                            for sat_info in almanac:
                                if sat_info.tag == 'SVID':
                                    sat = Satellite_Almanac_semi(sat_info.text)
                                    pd_raw_ID.append(sat_info.text)
                                if sat_info.tag == 'almanac':
                                    for data in sat_info:
                                        if data.tag == 'aSqRoot':
                                            sat.a = float(data.text)
                                            pd_raw_a.append(data.text)
                                        elif data.tag == 'ecc':
                                            sat.ecc = float(data.text)
                                            pd_raw_ecc.append(data.text)
                                        elif data.tag == 'deltai':
                                            sat.i = float(data.text)
                                            pd_raw_i.append(data.text)
                                        elif data.tag == 'omega0':
                                            sat.omega0 = float(data.text)
                                            pd_raw_omega0.append(data.text)
                                        elif data.tag == 'omegaDot':
                                            sat.omegaDot = float(data.text)
                                            pd_raw_omegaDot.append(data.text)
                                        elif data.tag == 'w':
                                            sat.w = float(data.text)
                                            pd_raw_w.append(data.text)
                                        elif data.tag == 'm0':
                                            sat.m0 = float(data.text)
                                            pd_raw_m0.append(data.text)
                                        elif data.tag == 'af0':
                                            sat.af0 = float(data.text)
                                            pd_raw_af0.append(data.text)
                                        elif data.tag == 'af1':
                                            sat.af1 = float(data.text)
                                            pd_raw_af1.append(data.text)
                                        elif data.tag == 'iod':
                                            sat.iod = float(data.text)
                                            pd_raw_iod.append(data.text)
                                        elif data.tag == 't0a':
                                            sat.t0a = float(data.text)
                                            pd_raw_t0a.append(data.text)
                                        elif data.tag == 'wna':
                                            sat.wna = float(data.text)
                                            pd_raw_wna.append(data.text)

                                if sat_info.tag == 'svFNavSignalStatus':
                                    for sat_data in sat_info:
                                        if sat_data.tag == 'statusE5a':
                                            sat.statusE5a = sat_data.text
                                            pd_raw_statusE5a.append(data.text)

                                if sat_info.tag == 'svINavSignalStatus':
                                    for sat_data in sat_info:
                                        if sat_data.tag == 'statusE5b':
                                            sat.statusE5b = sat_data.text
                                            pd_raw_statusE5b.append(data.text)
                                        if sat_data.tag == 'statusE1B':
                                            sat.statusE1B = sat_data.text
                                            pd_raw_statusE1B.append(data.text)


                        sat_rads = Satellite_Almanac_rads(sat)
                        satellites_list.append(sat_rads)

    sat_id = []

    ecef_x = []
    ecef_y = []
    ecef_z = []

    Sat_long = []
    Sat_lat = []
    Sat_alt = []

    for satelites in satellites_list :

        pos = extrapolate(satelites,seconds_selected_time)

        sat_id.append(satelites.ID)
        ecef_x.append(pos.item(0))
        ecef_y.append(pos.item(1))
        ecef_z.append(pos.item(2))

        pos_es = cart2sph(pos.item(0),pos.item(1),pos.item(2))

        transformer = pyproj.Transformer.from_crs(
            {"proj":'geocent', "ellps":'WGS84', "datum":'WGS84'},
            {"proj":'latlong', "ellps":'WGS84', "datum":'WGS84'},
            )
        lon1, lat1, alt1 = transformer.transform(pos.item(0),pos.item(1),pos.item(2))

        Sat_long.append(lon1)
        Sat_lat.append(lat1)
        Sat_alt.append(alt1)

    Satellite_position = {
        'Sat_ID':sat_id,
        'ECEF_X':ecef_x,
        'ECEF_Y':ecef_y,
        'ECEF_Z':ecef_z,
        'Long':Sat_long,
        'Lat':Sat_lat,
        'Alt':Sat_alt
    }
    Exentricity = []
    Semimajor_Axis = []
    Inclination = []
    Longitude_of_ascending_node= []
    Argument_of_periapsis= []
    Mean_anomlay = []

    return Satellite_position

def almanac_loader_show(time_selected):

    satellite_position = almanac_loader(time_selected)
    position_table = pd.DataFrame(satellite_position)
    position_table_fig = position_table
    position_table_fig['Color'] = 10
    fig = px.scatter_geo(position_table_fig,lat='Lat', lon='Long', hover_name='Sat_ID',color='Color',color_discrete_map='yellow',size='Color' , size_max=10, title='Galileo Satellites Position')
    fig.update_layout(geo=dict(bgcolor='blue'))
    fig.show()

def rotation_matrix_propagation(pos: np.array)-> np.array:
    """Determina la matriz de rotacion.

    Dado un vector generamos el sistema de coordenadas correspondiente para que 
    sea x el vector posision. Usamos la transformacion z,y,x, con giros alpha, beta y gamma

    Args: 
        pos (np.array):Vector del sistema de coordenadas


    Returns:
        rotation_matrix (np.array): Matriz de rotación a usar en los cambios de coordenadas
    """
    # Triedro generado por el vector
    pro_x = pos
    pro_z = project_vector_on_plane(np.array([0,0,10]), pos)
    pro_y = -np.cross(pro_x, pro_z)

    axis_x = np.array([1, 0, 0])
    axis_y = np.array([0, 1, 0])
    axis_z = np.array([0, 0, 1])

    def r_z(alpha: float) -> np.array: 
        return  np.array([[np.cos(alpha), -np.sin(alpha), 0], [np.sin(alpha), np.cos(alpha), 0], [0, 0, 1]])
    
    def r_y(beta: float) -> np.array: 
        return np.array([[np.cos(beta), 0, -np.sin(beta)],[0, 1, 0],[np.sin(beta), 0, np.cos(beta)]])
    
    def r_x(gamma: float) -> np.array:
        return np.array([[1, 0, 0], [0, np.cos(gamma), -np.sin(gamma)], [0, np.sin(gamma), np.cos(gamma)]])

    v_beta = project_vector_on_plane(pos, axis_y)
    beta = angle_between_2_vectors(v_beta, axis_x)

    beta = beta if (v_beta[2]) < 0 else (-beta)

    pro_x = np.linalg.matmul(r_y(beta), pro_x)

    alpha = -np.arctan2(pro_x[1], pro_x[0])

    pro_x = np.linalg.matmul(r_z(alpha), pro_x)

    rotation_matrix = np.linalg.matmul(r_z(alpha), r_y(beta))
    assert np.round(np.matmul(rotation_matrix, pos)[0], 3) == np.round(np.linalg.norm(pos), 3), f'Elemento de x {np.matmul(rotation_matrix, pos)[0]} no coincide con matriz rotada {np.linalg.norm(pos)}'
    return rotation_matrix

def main():
    # Pruebas de concepto
    # Aquí irian todos los asserts

    s = SatProjection('GPS nombre del satelite numero (13)', 12.4, 23.0)
    # rotation_matrix_propagation(np.array([3681, 2506, 4555]))

if __name__=='__main__':
    main()