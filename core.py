"""
Función principal del sistema. El core_loop actua como el bucle de monitorización del sistema, 
leyendo, guardando y enviando toda la información recivida al resto del programa.
"""

import re
import time as tt
from model import LineManager, GGA, GLL, GSA, GSV, Position, Position_h, nmea2deg, Error, Error_h
from controller import Controller

def core_loop(c: Controller) -> None:
    """Bucle principal de gestión, análisis y procesamiento de la informacíon. 

    Cold start: https://portal.u-blox.com/s/question/0D52p00009oFeaWCAS/
    serial-communication-with-ublox-m8n-through-matlab
    Doc oficial: https://cdn.sparkfun.com/assets/f/7/4/3/5/PM-15136.pdf
    Empezamos a contar desde el momento que sabemos que el puerto esta conectado. El bucle principal
    de gestión principal que estamos usando se encarga de leer y guardar las recividas en nuestras 
    bases de datos.

    Args: 
        c (Controller): clase de interfaz para la gestion de los datos

    """

    print("GNSS active: ")
    time_to_save = 0

    # Line manager function import from model to manage the SV messages.
    lm = LineManager()

    # Deletion of the data base

    while 1:

        # Leemos todos los mensajes
        raw_line = c.get_gps_line()
        sp_line = raw_line.split(",")

        if re.match(r"\$G[PABLN]GLL", sp_line[0]):
            line = GLL(sp_line)

        # Los mensajes GSV nos aportan información sobre los satelites individuales. Posicion, snr
        # tipo de mensaje.

        elif re.match(r"\$G[PABLN]GSV", sp_line[0]):
            line = GSV(sp_line)

            const_tag = None
            if re.match(r"\$GPGSV", line.MID):
                const_tag = "GP"
            elif re.match(r"\$GAGSV", line.MID):
                const_tag = "GA"
            elif re.match(r"\$GBGSV", line.MID):
                const_tag = "GB"
            elif re.match(r"\$GLGSV", line.MID):
                const_tag = "GL"

            lm.manage_const_msg(const_tag, line, c.st.session, c.st.inspect, c.st.engine)


        # En esta parte del codigo obtenemos la informacion correspondiente a la posición y
        # la usamos para obtenr el error.
        elif re.match(r"\$G[PABLN]GGA", sp_line[0]):
            line = GGA(sp_line)
            position = Position(nmea2deg(line.Lat), line.Lat_Di, nmea2deg(line.Long),
                                line.Long_Di, line.OrtHeight, line.GeoidSep)

            position_h = Position_h(position)
            exist_tab_position = c.st.existence('Position')

            if exist_tab_position:
                old_position = c.st.session.query(Position).first()
                if not old_position:
                    c.st.add(position)
                else:
                    c.st.delete(old_position)
                    c.st.add(position)

                    if old_position.time_of_message == position.time_of_message:
                        pass
                    else:
                        c.st.add(position_h)


            else:
                c.st.add(position)
                c.st.add(position_h)

            error = Error(position, c._real_position)
            error_h = Error_h(error)

            exist_tab_error = c.st.existence('Errors')

            if exist_tab_error:
                old_error = c.st.session.query(Error).first()
                if not old_error:
                    c.st.add(error)
                else:
                    c.st.delete(old_error)
                    c.st.add(error)

            else:
                c.st.add(error)

            c.st.add(error_h)

        elif re.match(r"\$G[PABLN]GSA", sp_line[0]):
            line = GSA(sp_line)

        # Limpiamos de forma periodica toda la información que supere nuestro umbral de interes
        if (int(tt.time()) - time_to_save) > 10:
            c.st.data_cleaner()
            time_to_save = tt.time()
