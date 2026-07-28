"""Clases de formas para la interfaz

En este modulo definimos las formas que usamos en las templates a traves del boostrap. 
Ya estan definidas las principales propiedades de las formas a traves de flask_wtf, wtforms...   
"""

from flask_wtf import FlaskForm
from wtforms import StringField, BooleanField, SubmitField
from wtforms.validators import Regexp
from flask_wtf.file import FileField, FileRequired, FileAllowed

class PropagationInfo(FlaskForm):
    """Forma de la información en la propagación. 
    """
    time_field = StringField('Momento de estudio',\
        validators=[Regexp('^$|[0-9]{4}-[0-9]{2}-[0-9]{2} +[0-9]{2}:[0-9]{2}:[0-9]*$',\
            message='Introduce el formato correcto en el tiempo del propagador general')])
    position_field = StringField('Posición ',\
        validators=[Regexp('^$|.*,.*,.*',\
            message='Introduzca el formato correcto en la posición del propagador general')])
    activate_time = BooleanField('Momento actual')
    activate_position = BooleanField('Posición no definida')
    in_view_sat_list = BooleanField('Mostrar satelites en vista')
    submit = SubmitField('Cargar mapa')
    submit_3d = SubmitField('Cargar mapa en 3D')

class PropagationAlmanac(FlaskForm):
    """Forma de propagación por almanac.
    """
    time_field = StringField('Momento de estudio ',\
        validators=[Regexp('[0-9]{4}-[0-9]{2}-[0-9]{2} +[0-9]{2}:[0-9]{2}:[0-9]*$',\
            message='Introduce el formato correcto en el tiempo del propagador de Almanac')])
    submit_file = SubmitField('Cargar Archivo ')

class RealLocation(FlaskForm):
    """Forma de selección de porsición
    """
    position_field = StringField('Establecer posicion ')
    submit = SubmitField('Enviar posicion')

class BandSelection(FlaskForm):
    """Forma de selección de bandas y sistemas de estudio
    """
    # Bands Galileo
    GalileoE1 = BooleanField('Galileo E1')
    GalileoE5 = BooleanField('Galileo E5')
    GalileoE6 = BooleanField('Galileo E6')
    GalileoOther = BooleanField('Galileo Otras')

    #Bands GPS
    GPSL1= BooleanField('GPS L1')
    GPSL2= BooleanField('GPS L2')
    GPSL5= BooleanField('GPS L5')
    GPSOther = BooleanField('GPS Otras')

    #Bands Beidou
    BeidouB1= BooleanField('Beidou B1')
    BeidouB2= BooleanField('Beidou B2')
    BeidouB3= BooleanField('Beidou B3')
    BeidouOther = BooleanField('Beidou Otras')

    #Bands Glonass
    GlonassG1 = BooleanField('Glonass G1')
    GlonassG2 = BooleanField('Glonass G2')
    GlonassG3 = BooleanField('Glonass G3')
    GlonassOther = BooleanField('Glonass Otras')
    submit = SubmitField('Cargar Bandas')

class InputAlmanac(FlaskForm):
    """Forma de elección del archivo del almanac de galileo
    """
    select_almanac_file = FileField(validators=[FileRequired()])

class InputNmea(FlaskForm):
    """Forma de elección del archivo de nmea
    """
    selected_nmea_file = FileField(validators=[
        FileRequired(),
        FileAllowed(['nmea', 'txt', 'log'], message='Solo se aceptan ficheros .nmea, .txt o .log'),
    ])
    submit_file = SubmitField('Cargar Archivo ')

class SpNmea(FlaskForm):
    """Forma de cargar información de satélites
    """
    time_field = StringField('Momento de estudio ',\
        validators=[Regexp('[0-9]{4}-[0-9]{2}-[0-9]{2} +[0-9]{2}:[0-9]{2}:[0-9]*$',\
            message='Introduce el formato correcto en el tiempo del propagador nmea')])
    submit_satellites = SubmitField('Cargar satélites ')

class RangeTimeNmea(FlaskForm):
    """Forma de carga de historicos de los satelites en vista del archivo NMEA
    """
    time_field_1 = StringField('Tiempo inicial',\
        validators=[Regexp('[0-9]{4}-[0-9]{2}-[0-9]{2} +[0-9]{2}:[0-9]{2}:[0-9]*$',\
            message='Introduce el formato correcto en el tiempo inicial')])
    time_field_2 = StringField('Tiempo final',\
        validators=[Regexp('[0-9]{4}-[0-9]{2}-[0-9]{2} +[0-9]{2}:[0-9]{2}:[0-9]*$',\
            message='Introduce el formato correcto en el tiempo final')])

    submit_satellite_information_const = SubmitField('Cargar número de satelites ')
    submit_satellite_information_snr = SubmitField('Cargar SNR medio por constelación ')
