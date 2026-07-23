"""
Función principal del sistema. El core_loop actua como el bucle de monitorización del sistema, 
leyendo, guardando y enviando toda la información recivida al resto del programa.
"""

import time as tt
from model import LineManager, GGA, GLL, GSA, GSV, Position, Position_h, Error, Error_h
from functions_monitor import nmea2deg
from controller import Controller

def core_loop(c: Controller) -> None:
    """Bucle principal de gestión, análisis y procesamiento de la información en tiempo real."""

    print("🛰️ [CORE] Servidor de monitoreo GNSS activo.")
    time_to_save = tt.time()

    # Manejador de líneas para mensajes de satélites (GSV)
    lm = LineManager()

    while True:
        try:
            # 1. Lectura y decodificación segura del puerto/socket
            raw_line = c.get_gps_line()
            if not raw_line:
                tt.sleep(0.01)
                continue

            # Conversión de bytes a string si es necesario
            if isinstance(raw_line, bytes):
                str_line = raw_line.decode('utf-8', errors='ignore').strip()
            else:
                str_line = str(raw_line).strip()

            if not str_line.startswith('$'):
                continue  # No es una sentencia NMEA válida

            sp_line = str_line.split(",")
            header = sp_line[0]

            if len(header) < 6:
                continue

            # Extraemos el tipo de mensaje (ej: GGA, GSV, GLL)
            msg_type = header[3:6]

            # 2. Procesamiento de Sentencias NMEA por tipo
            if msg_type == "GLL":
                line = GLL(sp_line)

            elif msg_type == "GSV":
                line = GSV(sp_line)
                # Identificación rápida de la constelación
                const_tag = header[1:3]  # 'GP', 'GA', 'GB', 'GL'
                if const_tag in ("GP", "GA", "GB", "GL"):
                    lm.manage_const_msg(const_tag, line, c.st.session, c.st.inspect, c.st.engine)

            elif msg_type == "GGA":
                line = GGA(sp_line)
                if not line.Lat or not line.Long:
                    continue  # Saltamos si el GPS no tiene fix de posición aún

                # Conversión de coordenadas
                position = Position(
                    nmea2deg(line.Lat), line.Lat_Di, 
                    nmea2deg(line.Long), line.Long_Di, 
                    line.OrtHeight, line.GeoidSep
                )
                position_h = Position_h(position)

                # Transacción segura en Base de Datos
                try:
                    if c.st.existence('Position'):
                        old_position = c.st.session.query(Position).first()
                        if not old_position:
                            c.st.add(position)
                        else:
                            if old_position.time_of_message != position.time_of_message:
                                c.st.delete(old_position)
                                c.st.add(position)
                                c.st.add(position_h)
                    else:
                        c.st.add(position)
                        c.st.add(position_h)

                    # Cálculo del error usando la propiedad con Lock Seguro
                    error = Error(position, c.real_position)
                    error_h = Error_h(error)

                    if c.st.existence('Errors'):
                        old_error = c.st.session.query(Error).first()
                        if not old_error:
                            c.st.add(error)
                        else:
                            c.st.delete(old_error)
                            c.st.add(error)
                    else:
                        c.st.add(error)

                    c.st.add(error_h)
                    
                    # Confirmamos los cambios en SQLite de forma atómica
                    c.st.session.commit()

                except Exception as db_err:
                    c.st.session.rollback()
                    print(f"⚠️ [DB Error] Rollback ejecutado: {db_err}")

            elif msg_type == "GSA":
                line = GSA(sp_line)

            # 3. Mantenimiento periódico de la base de datos (Cada 10 segundos)
            current_time = tt.time()
            if (current_time - time_to_save) > 10.0:
                try:
                    c.st.data_cleaner()
                    c.st.session.commit()
                except Exception as clean_err:
                    c.st.session.rollback()
                    print(f"⚠️ [Cleanup Error] Rollback ejecutado: {clean_err}")
                time_to_save = current_time

        except Exception as e:
            print(f"🚨 [Core Loop Error]: {e}")
            tt.sleep(0.1) # Evita un bucle descontrolado si el error persiste

# import re
# import time as tt
# from model import LineManager, GGA, GLL, GSA, GSV, Position, Position_h, nmea2deg, Error, Error_h
# from controller import Controller

# def core_loop(c: Controller) -> None:
#     """Bucle principal de gestión, análisis y procesamiento de la informacíon. 

#     Cold start: https://portal.u-blox.com/s/question/0D52p00009oFeaWCAS/
#     serial-communication-with-ublox-m8n-through-matlab
#     Doc oficial: https://cdn.sparkfun.com/assets/f/7/4/3/5/PM-15136.pdf
#     Empezamos a contar desde el momento que sabemos que el puerto esta conectado. El bucle principal
#     de gestión principal que estamos usando se encarga de leer y guardar las recividas en nuestras 
#     bases de datos.

#     Args: 
#         c (Controller): clase de interfaz para la gestion de los datos

#     """

#     print("GNSS active: ")
#     time_to_save = 0

#     # Line manager function import from model to manage the SV messages.
#     lm = LineManager()

#     # Deletion of the data base

#     while 1:

#         # Leemos todos los mensajes
#         raw_line = c.get_gps_line()
#         if not raw_line:
#             continue

#         # Decodificar de bytes a str de forma segura
#         if isinstance(raw_line, bytes):
#             str_line = raw_line.decode('utf-8', errors='ignore').strip()
#         else:
#             str_line = raw_line.strip()

#         sp_line = str_line.split(",")
#         if sp_line[0].startswith('$G') and sp_line[0].endswith('GLL'):
#             line = GLL(sp_line)
#         # Los mensajes GSV nos aportan información sobre los satelites individuales. Posicion, snr
#         # tipo de mensaje.

#         elif re.match(r"\$G[PABLN]GSV", sp_line[0]):
#             line = GSV(sp_line)

#             const_tag = None
#             if re.match(r"\$GPGSV", line.MID):
#                 const_tag = "GP"
#             elif re.match(r"\$GAGSV", line.MID):
#                 const_tag = "GA"
#             elif re.match(r"\$GBGSV", line.MID):
#                 const_tag = "GB"
#             elif re.match(r"\$GLGSV", line.MID):
#                 const_tag = "GL"

#             lm.manage_const_msg(const_tag, line, c.st.session, c.st.inspect, c.st.engine)


#         # En esta parte del codigo obtenemos la informacion correspondiente a la posición y
#         # la usamos para obtenr el error.
#         elif re.match(r"\$G[PABLN]GGA", sp_line[0]):
#             line = GGA(sp_line)
#             position = Position(nmea2deg(line.Lat), line.Lat_Di, nmea2deg(line.Long),
#                                 line.Long_Di, line.OrtHeight, line.GeoidSep)

#             position_h = Position_h(position)
#             exist_tab_position = c.st.existence('Position')

#             if exist_tab_position:
#                 old_position = c.st.session.query(Position).first()
#                 if not old_position:
#                     c.st.add(position)
#                 else:
#                     c.st.delete(old_position)
#                     c.st.add(position)

#                     if old_position.time_of_message == position.time_of_message:
#                         pass
#                     else:
#                         c.st.add(position_h)


#             else:
#                 c.st.add(position)
#                 c.st.add(position_h)

#             error = Error(position, c._real_position)
#             error_h = Error_h(error)

#             exist_tab_error = c.st.existence('Errors')

#             if exist_tab_error:
#                 old_error = c.st.session.query(Error).first()
#                 if not old_error:
#                     c.st.add(error)
#                 else:
#                     c.st.delete(old_error)
#                     c.st.add(error)

#             else:
#                 c.st.add(error)

#             c.st.add(error_h)

#         elif re.match(r"\$G[PABLN]GSA", sp_line[0]):
#             line = GSA(sp_line)

#         # Limpiamos de forma periodica toda la información que supere nuestro umbral de interes
#         if (int(tt.time()) - time_to_save) > 10:
#             c.st.data_cleaner()
#             time_to_save = tt.time()
