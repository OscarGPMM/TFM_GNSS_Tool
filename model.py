# NMEA Class
import math

import numpy as np
from functions_monitor import error_2d, error_3d, error_utm, lla2ecef, location
from sqlalchemy import Column, String, Integer, Float
from sqlalchemy.ext.declarative import declarative_base
import time as tt

# Declarative base for the creation of database from the classes
Base = declarative_base()


# General classes of NMEA message
class GSV:
    def __init__(self, row):
        self.row = row
        self.MID = row[0]
        self.TNoM = row[1]
        self.NoM = row[2]
        self.TNoSVV = row[3]
        self.Sat_Info = []
        self.Check = row[-1]

        self.signalID = self.Check[0]

        if len(self.row)%2:
            "This selection is for the NMEA 4.11, and indicates the signal"
            if self.TNoSVV == '00':
                pass
            else:
                extra = row[4:-1]
                for i in range(len(extra) // 4):
                    if extra[4 * i]:
                        self.Sat_Info.append(extra[4 * i:4 * (i + 1)])                
        else: 

            if self.TNoSVV == '00':
                pass
            else:
                extra = row[4:]
                for i in range(len(extra) // 4):
                    if extra[4 * i]:
                        self.Sat_Info.append(extra[4 * i:4 * (i + 1)])                
                        if i==3: 
                            self.Sat_Info[-1][-1] = ''.join(self.Sat_Info[-1][-1].split('*')[0])

            self.signalID = 'A'

        
    def __repr__(self) -> str:
        return f'GSV line: {self.row}'


class GLL:
    def __init__(self, row):
        # ToM = Time of Message
        self.MID = row[0]
        self.Lat = row[1]
        self.Lat_Di = row[2]
        self.Long = row[3]
        self.Long_Di = row[4]
        self.UTC_pos = row[5]
        self.StatInd = row[6]
        # self.Check = row[7]


class GGA:
    def __init__(self, row):
        # ToM = Time of Message
        self.MID = row[0]
        self.UTC_pos = row[1]
        self.Lat = float(row[2] if row[2] else 0)
        self.Lat_Di = row[3]
        self.Long = float(row[4] if row[4] else 0)
        self.Long_Di = row[5]
        self.Quality = row[6]
        self.SVinUse = int(row[7] if row[7] else 0)
        self.HDOP = row[8]
        self.OrtHeight = float(row[9] if row[9] else 0)
        self.UnitsOfHeight = row[10]
        self.GeoidSep = float(row[11] if row[11] else 0)
        self.GeoidSepInMeter = row[12]
        self.AoDGPS = row[13]
        self.ReferenceStation = row[14]
        # self.Check = row[15]


class GSA:
    def __init__(self, row):
        # ToM = Time of Message
        self.PRNnumbers = []
        self.MID = row[0]
        index = 3
        while len(row[index]) and index < 16:
            self.PRNnumbers.append(row[index])
            index += 1

# General clases of NMEA messages with a time_stamp
class GSV_S(GSV):
    def __init__(self, row_time):
        self.ToM = row_time[-1]
        row = row_time[:-1]
        super().__init__(row)
        
class GLL_S(GLL):
    def __init__(self, row_time):
        self.ToM = row_time[-1]
        row = row_time[:-1]
        super().__init__(row)
       
class GGA_S(GGA):
    def __init__(self, row_time):
        self.ToM = row_time[-1]
        row = row_time[:-1]
        super().__init__(row)

class GSA_S(GSA):
    def __init__(self, row_time):
        self.ToM = row_time[-1]
        row = row_time[:-1]
        super().__init__(row)

   
       
# Classes to define the data to display
class RealPosition:
    def __init__(self, lat: float, long: float, height: float):
        self.real_lat = lat
        self.real_long = long
        self.real_height = height

    def __repr__(self) -> str:
        return f"{self.real_lat},{self.real_long},{self.real_height}"


class ErrorAux:
    def __init__(self, error_2d, error_3d):
        self.error_2d = error_2d
        self.error_3d = error_3d


class SkySatPosition:
    def __init__(self, elevation: float, azimuth: float):
        self.elevation = elevation
        self.azimuth = azimuth


class Position(Base):
    __tablename__ = 'Position'

    time_of_message = Column("Time", Integer, primary_key=True)
    lat = Column("Latitude", Float)
    long = Column("Longitude", Float)
    height = Column("Height", Float)

    def __init__(self, dg_lat: GGA, lat_direction: GGA, dg_long: GGA, long_direction: GGA, height: GGA, geoid: GGA):
        dg_lat = dg_lat
        dg_lon = dg_long
        pos2d = location(dg_lat, lat_direction, dg_lon, long_direction)
        self.lat = pos2d[0]
        self.long = pos2d[1]
        self.height = float(height) + float(geoid)
        self.time_of_message = int(tt.time())

    def get_position(self):
        return [self.long, self.lat, self.height]


class Error(Base):
    __tablename__ = 'Errors'
    lat_err_m = Column("Error Lat (m)", Float)
    long_err_m = Column("Error Long (m)", Float)
    height_error = Column("Height Long (m)", Float)
    error_x = Column("Error X(m)", Float)
    error_y = Column("Error Y(m)", Float)
    error_z = Column("Error Z(m)", Float)
    row_id = Column("ID", Integer, primary_key=True)
    time_of_message = Column('Time of message', Float)

    def __init__(self, p: Position, r_p: RealPosition):
        self.error2 = error_2d(p.lat, p.long, p.height, r_p.real_lat, r_p.real_long, r_p.real_height)
        self.error3 = error_3d(p.lat, p.long, p.height, r_p.real_lat, r_p.real_long, r_p.real_height)
        [self.error_x, self.error_y, self.error_z] = [self.error2[0], self.error2[1], self.error2[2]]
        self.pos_xyz = lla2ecef(p.lat, p.long, p.height)
        self.radio = math.sqrt(self.pos_xyz[0] ** 2 + self.pos_xyz[1] ** 2 + self.pos_xyz[2] ** 2)
        [self.lat_err_m, self.long_err_m] = error_utm(r_p.real_lat, r_p.real_long, p.lat, p.long)
        self.height_error = r_p.real_height - p.height
        self.row_id = 1
        self.time_of_message = tt.time()


class Error_h(Base):
    __tablename__ = 'Errors_h'
    lat_err_m_h = Column("Error Lat (m)", Float)
    long_err_m_h = Column("Error Long (m)", Float)
    height_error_h = Column("Height Long (m)", Float)
    error_x_h = Column("Error X(m)", Float)
    error_y_h = Column("Error Y(m)", Float)
    error_z_h = Column("Error Z(m)", Float)
    time_of_message = Column('Time', Float)
    time_key = Column('Time Key', Integer, primary_key=True)

    def __init__(self, er: Error):
        self.lat_err_m_h = er.lat_err_m
        self.long_err_m_h = er.long_err_m
        [self.error_x_h, self.error_y_h, self.error_z_h] = [er.error_x, er.error_y, er.error_z]
        self.time_of_message = er.time_of_message
        self.height_error_h = er.height_error
        self.time_key = int(self.time_of_message*1000)


# Information from the GSV messages for the linemanager

class Satellite(Base):
    __tablename__ = 'Satellites'

    const = Column("Constellation", String)
    prn = Column("PRN", String)
    prn_band = Column("Satellite ID", String, primary_key=True)
    band = Column("Band", String)
    elevation = Column("Elevation", Integer)
    azimuth = Column("Azimuth", Integer)
    snr = Column("SNR", Integer)
    signalID = Column("Specific Frecuency Band", String)
    time_of_message = Column("ToM", Float)

    def __init__(self, const, signal_ID, prn, elevation, azimuth, snr):
        self.const = const
        band = str(SignalID(const, signal_ID).frec)

        "Aqui pongo los diferentes canales de frecuencia"

        if self.const == 'GL':
            extra = 64

        elif self.const == 'GB':
            extra = 0

        elif self.const == 'GP':
            extra = 0

        elif self.const == 'GA':
            extra = 0

        if prn == '':

            self.prn_band = 'Unkown'
        else:  
            self.prn_band = str(int(prn) + extra) + band
        
        self.time_of_message = float(tt.time())
        self.prn = prn 
        self.band = str(band[0:2])
        self.signalID = band
        self.elevation = elevation
        self.azimuth = azimuth
        self.snr = snr

    def __repr__(self):
        return f'Satellite {self.prn} of {self.band}'

class Constellation(Base):
    __tablename__ = "Constellations"

    tag = Column("Constellation ID", String, primary_key=True)
    number = Column("Number of satellites", Integer)
    satellites_prn = Column("PRN number of satellites", String)

    def __init__(self, tag):
        self.satellites_prn = ''
        self.tag = tag
        self.number = 0


# Classes to create the historic data

class Position_h(Base):
    __tablename__ = 'Position_h'

    time_of_message = Column("Time", Integer, primary_key=True)
    lat = Column("Latitude", Float)
    long = Column("Longitude", Float)
    height = Column("Height", Float)

    def __init__(self, pos: Position):
        self.lat = pos.lat
        self.long = pos.long
        self.height = pos.height
        self.time_of_message = pos.time_of_message


class Satellite_h(Base):
    __tablename__ = 'Satellites_h'

    time_prn_band = Column("Time + prn", String, primary_key=True)
    time_of_message = Column("Time", Float)
    const = Column("Constellation", String)
    prn = Column("PRN", Integer)
    prn_band = Column("Satellite ID", Integer)
    band = Column("Band", String)
    elevation = Column("Elevation", Integer)
    azimuth = Column("Azimuth", Integer)
    snr = Column("SNR", Integer)

    def __init__(self, sat: Satellite):
        self.const = sat.const
        self.prn = sat.prn
        self.prn_band = sat.prn_band
        self.band = sat.band
        self.elevation = sat.elevation
        self.azimuth = sat.azimuth
        self.snr = sat.snr
        self.time_of_message = sat.time_of_message

        if sat.prn == '': 
            self.time_prn_band = str(self.prn) + str(self.time_of_message) + str(np.random.randint(1000)) + 'Not_prn'

        else: 
            self.time_prn_band = str(self.prn) + str(self.time_of_message) + str(self.prn_band)


class Constellation_h(Base):
    __tablename__ = "Constellations_h"

    time_const = Column("Time+const", String, primary_key=True)
    time_of_message = Column("Time", Integer)
    tag = Column("Constellation ID", String)
    number = Column("Number of satellites", Integer)
    satellites_prn = Column("PRN number of satellites", String)

    def __init__(self, const: Constellation):
        self.satellites_prn = const.satellites_prn
        self.tag = const.tag
        self.number = const.number
        self.time_of_message = int(tt.time())
        self.time_const = str(self.time_of_message) + str(self.tag)


# Line manager for GSV messages
class LineManager:

    def __init__(self):
        self.cons = None

    def manage_const_msg(self, const_tag, line, session, inspect, engine):
        inspector = inspect(engine)

        exist_tab_const = inspector.has_table('Constellations')
        const = Constellation(const_tag)
        const_h = Constellation_h(const)
        
        # Removing the not-up to date satellites
        overdone_sats = session.query(Satellite).filter((Satellite.time_of_message + 5)< tt.time()).all()
        
        if overdone_sats:
            for overdone_sat in overdone_sats: 
                session.delete(overdone_sat)
                
                #Eliminamos los satelites de las listas: 

                constellation_remove = session.query(Constellation).filter(Constellation.tag == f"{overdone_sat.const}").first()
                constellation_remove.satellites_prn = constellation_remove.satellites_prn.replace(str(overdone_sat.prn),'')
                constellation_remove.satellites_prn = constellation_remove.satellites_prn.replace(',,',',')
                
                if constellation_remove.satellites_prn[0]==',': 
                    constellation_remove.satellites_prn = constellation_remove.satellites_prn[1:]  


        if exist_tab_const:

            exist_const = session.query(Constellation).filter(Constellation.tag == f"{const_tag}").one_or_none()

            if not exist_const:
                exist_const = const
                session.add(exist_const)
        else:
            exist_const = const
            session.add(exist_const)

        last_const = session.query(Constellation_h).get(const_h.time_const)

        if not last_const:
            session.add(const_h)
            last_const = const_h

        for sat_info in line.Sat_Info:
            sat = Satellite(const_tag, line.signalID, *sat_info)
            sat_h = Satellite_h(sat)
            exist_tab_sat = inspector.has_table('Satellites')

            if exist_tab_sat:

                exist_sat = session.query(Satellite).filter(Satellite.prn_band == f"{sat.prn_band}").one_or_none()
                if exist_sat:
                    
                    exist_sat.elevation = sat.elevation
                    exist_sat.azimuth = sat.azimuth
                    exist_sat.snr = sat.snr
                    exist_sat.time_of_message = sat.time_of_message

                else:

                    session.add(sat)    
                    list_of_sat = list(set((exist_const.satellites_prn + ',' + sat.prn).split(',')))
                    exist_const.satellites_prn = ','.join(list_of_sat)

            else:
                
                session.add(sat)
                exist_const.satellites_prn = sat.prn
            session.add(sat_h)

        exist_const.satellites_prn = exist_const.satellites_prn.removeprefix(',')

        exist_const.number = len(list(set(exist_const.satellites_prn.split(','))))
        list_of_sat = list(set(exist_const.satellites_prn.split(',')))
        last_const.satellites_prn = ','.join(list_of_sat).replace(',,',',')

        last_const.number = len(list_of_sat)

        session.commit()

        session.close()


"Esta clase esta creada para organizar las señales "


class SignalID:
    def __init__(self, const, ID):
        self.const = const

        if ID == '0':
            chanel = 'All'
        else:
            if self.const == 'GP':
                # In case of non-defined
                if ID == 'A': 
                    chanel = 'L1'

                elif ID == '1':
                    chanel = 'L1CA'
                elif ID == '2':
                    chanel = 'L1PY'
                elif ID == '3':
                    chanel = 'L1M'
                elif ID == '4':
                    chanel = 'L2CP'
                elif ID == '5':
                    chanel = 'L2CM'
                elif ID == '6':
                    chanel = 'L2CL'
                elif ID == '7':
                    chanel = 'L5I'
                elif ID == '8':
                    chanel = 'L5Q'
                else:
                    chanel = 'Reserved'

            elif self.const == 'GL':
                if ID == 'A': 
                    chanel = 'G1'

                elif ID == '1':
                    chanel = 'G1CA'
                elif ID == '2':
                    chanel = 'G1P'
                elif ID == '3':
                    chanel = 'G2CA'
                elif ID == '4':
                    chanel = 'G2P'
                else:
                    chanel = 'Reserved'

            elif self.const == 'GA':
                if ID == 'A': 
                    chanel = 'E1'

                elif ID == '1':
                    chanel = 'E5a'
                elif ID == '2':
                    chanel = 'E5b'
                elif ID == '3':
                    chanel = 'E5a+b'
                elif ID == '4':
                    chanel = 'E6A'
                elif ID == '5':
                    chanel = 'E6BC'
                elif ID == '6':
                    chanel = 'E1A'
                elif ID == '7':
                    chanel = 'E1-BC'
                else:
                    chanel = 'Reserved'


            elif self.const == 'GB':
                if ID == 'A': 
                    chanel = 'B1'

                elif ID == '1':
                    chanel = 'B1I'
                elif ID == '2':
                    chanel = 'B1Q'
                elif ID == '3':
                    chanel = 'B1C'
                elif ID == '4':
                    chanel = 'B1A'
                elif ID == '5':
                    chanel = 'B2-a'
                elif ID == '6':
                    chanel = 'B2-b'
                elif ID == '7':
                    chanel = 'B2a+b'
                elif ID == '8':
                    chanel = 'B3I'
                elif ID == '9':
                    chanel = 'B3Q'
                elif ID == 'A':
                    chanel = 'B3A'
                elif ID == 'B':
                    chanel = 'B2I'
                elif ID == 'C':
                    chanel = 'B2Q'
                else:
                    chanel = 'Reserved'
        self.frec = chanel


"Esta clase esta creada para poner los satelites en paquetes en orden sin crear otra tabla"


class sat_cla:
    def __init__(self, prn_band, band, prn, time_of_message, const, snr):
        self.prn = int(prn)
        self.band = band
        self.prn_band = prn_band
        self.time_of_message = int(time_of_message)
        self.const = str(const)
        self.snr = int(snr)

# Clases para el lector de nmea
class sat_nmea:

    def __init__(self, const, signal_ID, ToM, prn, elevation, azimuth, snr):
        self.const = const
        band = str(SignalID(const, signal_ID).frec)

        "Aqui pongo las diferentes entradas del prn de los satelites"

        if self.const == 'GL':
            extra = 64

        elif self.const == 'GB':
            extra = 0

        elif self.const == 'GP':
            extra = 0

        elif self.const == 'GA':
            extra = 0

        if prn == '':

            self.prn_band = 'Unkown'
        else:  
            self.prn_band = str(int(prn) + extra) + band
        
        self.time_of_message = float(ToM)
        self.prn = str(int(prn) - extra)
        self.band = str(band[0:2])
        self.signalID = band
        self.elevation = elevation
        self.azimuth = azimuth
        self.snr = snr
        self.val = False

    def __repr__(self):
        return f'Satellite {self.prn} of {self.band}'
