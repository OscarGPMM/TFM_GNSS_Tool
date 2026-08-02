from flask import Flask, redirect, render_template_string, render_template, request
from flask_cors import CORS
import json
import math
import time
import model
import controller
import numpy as np
import time as im_time
from sqlalchemy.orm import Session
from functions_propagator import propagator, create_html_map, get_inview_sats , add_template_tags_map, plot3d, almanac_loader_show
from functions_monitor import split_list_by_distance, list_matrix_constructor, date_to_internal_time
from functions_nmea_reader import read_lines, convert_lines_to_clases, time_selecction, GSV_to_sat, GSV_to_sat_between, between_time_selecction, const_number_by_time, number_separation, average_snr, validator_el_az, GGA_position_time
from forms import PropagationInfo, BandSelection, PropagationAlmanac, InputNmea, SpNmea, RangeTimeNmea, InputAlmanac
from werkzeug.utils import secure_filename
import os
from datetime import datetime
from dop import dop_calculation
from variables_enviroment import MAP_GNSS_TEMPLATE

# TODO: Actualizar la función de verificacion para validar la posición del satelite en el sistema de monitorización

def init_gui(c: controller.Controller):
    # app = Flask(__name__, static_folder="gnss-dashboard", static_url_path="/gnss-dashboard")
    app = Flask(__name__)
    CORS(app)

    SECRET_KEY = os.urandom(32)
    app.config['SECRET_KEY'] = SECRET_KEY
    # Ruta absoluta y anclada al directorio del script: los puntos de lectura
    # (os.path.exists/open más abajo, y functions_nmea_reader.read_lines())
    # y de escritura (file_saved.save(...)) deben coincidir sin depender del
    # cwd del proceso en el momento de arrancar la app.
    app.config['UPLOAD_FOLDER'] = os.path.join(os.path.abspath(os.path.dirname(__file__)), 'static', 'uploaded_data')
    app.config['MAX_CONTENT_LENGTH'] = 20 * 1024 * 1024  # 20 MB por fichero subido

    @app.context_processor
    def inject_monitor_status():
        return {"monitor_disabled": c.active_monitoring == 'N'}


    # Paginas principales -----------------------------------------------------------------------------
    # Main Index 
    @app.route('/')
    @app.route('/index')
    def index():
        return render_template('index.html')

    # Paginas propagador -----------------------------------------------------------------------------
    @app.route('/propagationtool', methods=['GET','POST'])
    def propagation_tool():

        # Pagina de propagacion general de los mapas:
        # Iniciamos las fomas y los errores: 
        form_map = PropagationInfo(request.form)
        form_almanac = PropagationAlmanac(request.form)
        form_input_almanac = InputAlmanac()
        error = None

        # Si se envia y se cumplen todos los validadores se carga el mapa 
        if form_map.submit.data and ((form_map.validate() and (form_map.time_field.data and form_map.position_field.data)) or (form_map.activate_position.data and form_map.activate_time.data) or (form_map.activate_position.data and ('time_field' not in form_map.errors.keys() and form_map.time_field.data) or (form_map.activate_time.data and ('position_field' not in form_map.errors.keys() and form_map.position_field.data)))):
            return map_plot(form_map.activate_time.data, form_map.activate_position.data, form_map.time_field.data, form_map.position_field.data, form_map.in_view_sat_list.data)

        # Esto queda fuera de forma temporal porque para poder usarlo hay que desactivar otras funciones 
        # elif form_map.submit_3d.data:
        #     return map_plot_3d()
        
        elif form_almanac.submit_file.data and form_almanac.validate():
            file_saved = form_input_almanac.select_almanac_file.data
            file_saved.filename = 'Almanac.xml'
            file_saved.save(os.path.join(app.config['UPLOAD_FOLDER'], secure_filename(file_saved.filename)))
            almanac_loader_show(form_almanac.time_field.data)

        else: 
            error = []
            for errors in form_map.errors.values():
                error.append(errors[0])
            for errors in form_almanac.errors.values():
                error.append(errors[0])

        if os.path.exists(MAP_GNSS_TEMPLATE):
            print('Exist')
            os.remove(MAP_GNSS_TEMPLATE)
            if os.path.exists(MAP_GNSS_TEMPLATE):
                print('Does not exist')

        else:
            print("The file does not exist")
            print(os.getcwd())

        return render_template('propagation/propagationtool.html', title='Propagator interface',form=form_map, form_almanac=form_almanac, error=error, form_input_almanac=form_input_almanac)

    @app.route('/propagationtool/map')
    def map_plot(check_time,check_position,time,position,check_list):
        if check_time:
            time = 0

        if check_position:
            position = 0

        if time == 0:
            on_time = datetime.utcnow().strftime('%Y-%m-%d %H:%M:%S')
        else: 
            on_time = time

        [satlist_dict, sat_cla] = propagator(time)
        satlist_in_view = get_inview_sats(sat_cla, position)
        create_html_map(satlist_dict)


        add_template_tags_map(MAP_GNSS_TEMPLATE)

        with open(MAP_GNSS_TEMPLATE, 'r') as template:
            output = render_template_string(template.read(), validator=check_list, satlist=satlist_in_view, on_time=on_time)

        return output
    
    @app.route('/propagationtool/map3d')
    def map_plot_3d():

        plot3d()
        return render_template('propagation/map_3d_template.html')    

    # Paginas monitor -----------------------------------------------------------------------------
    @app.route("/location", methods=["GET"])
    def show_location():
        return str({"Location": c.get_data()})

    @app.route("/api/data2", methods=["GET"])
    def get_data():
        return str({"data": c.get_data()})

    @app.route("/api/error", methods=["GET"])
    def get_err():
        return str([x.__dict__ for x in c.get_data()])

    @app.route("/api/err", methods=["GET"])
    def get_mock_err():
        err = model.RealPosition(1, 2, 3)
        return err.__dict__

    # APIs of the end points

    @app.route("/api/sat")
    def get_satellites():

        satellites_dict = {}

        with Session(c.st.engine) as session:
            satellites = session.query(model.Satellite).all()
            satellites_dict = [{
                "const": sat.const,
                "prn": sat.prn,
                "elevation": sat.elevation,
                "azimuth": sat.azimuth,
                "snr": sat.snr,
                "band": sat.band,
                # TODO: implement verification against the propagator's predicted
                # sky position (see validator_el_az in functions_nmea_reader.py for
                # the equivalent already built for the NMEA reader tool).
                "ver": None
            } for sat in satellites]

        return json.dumps(satellites_dict)

    @app.route('/api/data/snr')
    def data_snr():

        data = []

        with Session(c.st.engine) as session:
            for sat in session.query(model.Satellite):
                if isinstance(sat.snr, int):
                    data.append([sat.prn, sat.snr, sat.const, sat.band, sat.elevation, sat.azimuth])

        # Dump object to string
        return json.dumps(data)

    @app.route('/api/data/snr_evolution')
    def data_snr_evolution():

        list_all_satellites = []

        with Session(c.st.engine) as session:
            for sat in session.query(model.Satellite_h).order_by(model.Satellite_h.time_of_message.asc()):
                if sat.snr != '':
                    list_all_satellites.append(model.sat_cla(sat.prn_band, sat.band, sat.prn, sat.time_of_message, sat.const, sat.snr))
        
        # In this function we get all the satellites divided by the time-stamp(Second term in the function)
        list_satellites_by_time = split_list_by_distance(list_all_satellites)

        data = list_matrix_constructor(list_satellites_by_time)

        return json.dumps(data)
   
    @app.route('/api/data/error')
    def data_error():

        data = []

        with Session(c.st.engine) as session:
            errors = session.query(model.Error).first()
            if errors is not None:
                data = [errors.lat_err_m, errors.long_err_m]

        # Dump object to string
        return json.dumps(data)

    @app.route('/api/data/error_h')
    def data_error_h():

        data = []
        number_historic = 4000
        with Session(c.st.engine) as session:
            for error in session.query(model.Error_h).order_by(model.Error_h.time_of_message.desc()).limit(number_historic).all():
                data.append([error.lat_err_m_h, error.long_err_m_h])

        # Dump object to string
        return json.dumps(data)

    @app.route('/api/data/error_evolution')
    def data_error_evolution():

        data = []
        number_historic = 4000
        with Session(c.st.engine) as session:
            for error in session.query(model.Error_h).order_by(model.Error_h.time_of_message.desc()).limit(number_historic).all():
                Normalize_error_latlong = math.sqrt(
                    round((error.lat_err_m_h ** 2), 5) + round((error.long_err_m_h ** 2), 5))
                Norminliize_error_cart = math.sqrt(
                    round((error.lat_err_m_h ** 2), 5) + round((error.long_err_m_h ** 2), 5) + round((error.error_z_h ** 2),5))
                data.append([error.time_of_message, Normalize_error_latlong, Norminliize_error_cart])

        for mat in data: 
            mat[0] = [time.gmtime(mat[0]).tm_hour +1, time.gmtime(mat[0]).tm_min, time.gmtime(mat[0]).tm_sec]
        # Dump object to string
        return json.dumps(data)

    @app.route('/api/data/const_h')
    def data_cons_h():

        const_h = []

        with Session(c.st.engine) as session:
            for const in session.query(model.Constellation_h):
                const_h.append([const.time_of_message, const.number, const.tag])

        time = []
        const_numbers = [[], [], [], []]
        for info in const_h:
            if info[0] not in time:
                time.append(info[0])
                #   [[GP],[GA],[GB],[GL]]
                if info[2] == 'GP':
                    const_numbers[0].append(info[1])
                if info[2] == 'GA':
                    const_numbers[1].append(info[1])
                if info[2] == 'GB':
                    const_numbers[2].append(info[1])
                if info[2] == 'GL':
                    const_numbers[3].append(info[1])

            else:

                if info[2] == 'GP':
                    const_numbers[0].append(info[1])
                if info[2] == 'GA':
                    const_numbers[1].append(info[1])
                if info[2] == 'GB':
                    const_numbers[2].append(info[1])
                if info[2] == 'GL':
                    const_numbers[3].append(info[1])

        data = []
        n = 0
        for const in const_numbers:
            if not const:
               const_numbers[n] = list(np.zeros(len(time), dtype=int))

            n = n + 1
        n = 0

        index = min(len(time), len(const_numbers[0]), len(const_numbers[1]), len(const_numbers[2]),
                    len(const_numbers[3]))

        for i in range(index):

            # Se le suma uno por la diferencia con el meridiano 
            data.append([[im_time.gmtime(time[i]).tm_hour + 1, im_time.gmtime(time[i]).tm_min, im_time.gmtime(time[i]).tm_sec ], const_numbers[0][i], const_numbers[1][i], const_numbers[2][i], const_numbers[3][i]])

        return json.dumps(data)

    @app.route('/api/data/const')
    def data_cons():

        data = []
        data_sats = []
        satellites = []
        prn_list = []
        per_constellation_sat = [[],[],[],[]] # GP, GA, GB, GL
        with Session(c.st.engine) as session:
            for const in session.query(model.Constellation):
                data_sats.append([const.tag, const.number])
            data.append(data_sats)
            for satellite in session.query(model.Satellite):
                if satellite.prn not in prn_list:
                    satellites.append(satellite) 
                    prn_list.append(satellite.prn)
            list_azimuth_elevation = [[satellite.azimuth, satellite.elevation] for satellite in satellites]
            Total_DOP = dop_calculation(list_azimuth_elevation) if len(list_azimuth_elevation) > 4 else [0, 0, 0, 0, 0]

            for sat in satellites:
                if sat.const == 'GP':
                    per_constellation_sat[0].append([sat.azimuth, sat.elevation])

                if sat.const == 'GA':
                    per_constellation_sat[1].append([sat.azimuth, sat.elevation])
            
                if sat.const == 'GB':
                    per_constellation_sat[2].append([sat.azimuth, sat.elevation])
            
                if sat.const == 'GL':
                    per_constellation_sat[3].append([sat.azimuth, sat.elevation])

            GP_DOP = dop_calculation(per_constellation_sat[0])  if len(per_constellation_sat[0]) > 4 else [0, 0, 0, 0, 0]
            GA_DOP = dop_calculation(per_constellation_sat[1])  if len(per_constellation_sat[1]) > 4 else [0, 0, 0, 0, 0]
            GB_DOP = dop_calculation(per_constellation_sat[2])  if len(per_constellation_sat[2]) > 4 else [0, 0, 0, 0, 0]
            GL_DOP = dop_calculation(per_constellation_sat[3])  if len(per_constellation_sat[3]) > 4 else [0, 0, 0, 0, 0]

            data.append([Total_DOP, GP_DOP, GA_DOP, GB_DOP, GL_DOP])

        return json.dumps(data)

    @app.route('/api/data/geo_position')
    def geo_position():
        data = []
        with Session(c.st.engine) as session:
            for position in session.query(model.Position_h).all():
                data.append([position.lat, position.long])
            length = len(data)
            lat1 = 0
            long1 = 0
            for pair in data:
                lat1 = lat1 + pair[0]
                long1 = long1 + pair[1]
            geo_p = [lat1 / length, long1 / length] if length else [0, 0]
        return json.dumps(geo_p)

    
    # Charts and app interfaces -----------------------------------------------------------------------------------
    @app.route("/monitor/chart/inicio", methods=['GET','POST'])
    def initial_page():
        # form_position = RealLocation(request.form)

        # if form_position.submit.data:   
        #     c.real_position = model.RealPosition(*[float(i) for i in form_position.position_field.data.split(",")]) 
        #     # # Alt a @property + @real_position.setter
        #     # c.set_real_position(model.RealPosition(*[float(i) for i in form_position.position_field.data.split(",")]))

        # return render_template('monitor/template_inicio.html', form = form_position)
        return render_template('monitor/template_sat_table.html')

    @app.route("/monitor/chart/snr", methods=['GET','POST'])
    def google_snr():

        form_GNSSelection = BandSelection(request.form)
        return render_template('monitor/template_snr.html', form = form_GNSSelection)
    
    @app.route("/monitor/chart/snr_evolution", methods=['GET','POST'])
    def google_snr_evolution():
        
        form_GNSSelection = BandSelection(request.form)
        return render_template('monitor/template_snr_evolution.html', form = form_GNSSelection)

    @app.route("/monitor/chart/const")
    def google_const():
        return render_template('monitor/template_const.html')

    @app.route("/monitor/chart/const_h")
    def google_const_h():
        return render_template('monitor/template_const_h.html')

    @app.route("/monitor/chart/error")
    def google_error():
        return render_template('monitor/template_error.html')

    @app.route("/monitor/chart/error_h")
    def google_error_h():
        return render_template('monitor/template_error_h.html')

    @app.route("/monitor/chart/error_evolution")
    def error_evolution():
        return render_template('monitor/template_error_evolution.html')

    @app.route("/monitor/chart/sat_list")
    def sat_list_table():
        return render_template('monitor/template_sat_table.html')

    @app.route("/monitor/chart/map_location")
    def map_location():
        with Session(c.st.engine) as session:
            position = session.query(model.Position).first()

            if position is None:
                # Normal state before the receiver's first GPS fix.
                location = [0, 0, 0]
            else:
                location = [round(position.lat, 6), round(position.long, 6), round(position.height, 6)]
            limits = [location[1] - 1, location[0] - 1, location[1] + 1, location[0] + 1]
        return render_template('monitor/template_map.html', location=location, limits=limits)

    # Controler -----------------------------------------------------------------------------------
    @app.route("/api/data", methods=["DELETE"])
    def delete_data():
        c.st.delete_all()
        return "", 200

    @app.route("/api/data/delete")
    def delete_data_by_get():
        c.st.delete_all()
        return "", 200

    @app.route("/api/ubx/cold_start")
    def ubx_cold_start():
        c.reset_ublox()
        return "", 200

    @app.route("/api/reset")
    def reset():
        c.reset_application()
        return "", 200

    # @app.route("/api/experimenta")
    # def exper():
    #     ...
    #     return Report()

    @app.errorhandler(404)
    def error_handler(e):
        return redirect("/")

    @app.route("/table/sat")
    def table_sat():

        return render_template('monitor/template_sat_table.html')

    @app.route("/controls/constellation/galileo")
    def control_galileo():

        c.set_constellations("Galileo")
        return "", 200

    @app.route("/controls/constellation/glonass")
    def control_glonass():

        c.set_constellations("Glonass")
        return "", 200

    @app.route("/controls/constellation/beidou")
    def control_BeiDou():

        c.set_constellations("BeiDou")
        return "", 200

    @app.route("/controls/constellation/gps")
    def control_gps():

        c.set_constellations("GPS")
        return "", 200

    # Paginas lector -----------------------------------------------------------------------------
        # NMEA tool 

    def _nmea_file_time_bounds(filepath):
        """Primer/último timestamp (segundos) del fichero NMEA subido.

        Devuelve (0, 0) si el fichero está vacío o la última/primera línea
        no tiene el campo numérico de timestamp esperado, en vez de dejar
        que el IndexError/ValueError tumbe la petición.
        """
        with open(filepath, 'r') as file:
            lines = file.readlines()

        if not lines:
            return 0, 0

        try:
            beg_time = float(lines[0].split(',')[-1]) / 1000
            end_time = float(lines[-1].split(',')[-1]) / 1000
        except ValueError:
            return 0, 0

        return beg_time, end_time

    @app.route('/nmeatool', methods=['GET','POST'])
    def nmea_tool():

        nmea_form = InputNmea()
        sp_form = SpNmea(request.form)
        range_form = RangeTimeNmea(request.form)

        beg_time = 0
        end_time = 0

        errors = None
        error = None

        nmea_file_path = os.path.join(app.config['UPLOAD_FOLDER'], 'nmea_file.nmea')

        if os.path.exists(nmea_file_path):
            beg_time, end_time = _nmea_file_time_bounds(nmea_file_path)

        # Nos metemos en el archivo para asegurar que los datos proprcionaodos cumplen con los requisitos
        if nmea_form.submit_file.data:
            file_saved = nmea_form.selected_nmea_file.data
            file_saved.filename = 'nmea_file.nmea'
            file_saved.save(os.path.join(app.config['UPLOAD_FOLDER'], secure_filename(file_saved.filename)))

            beg_time, end_time = _nmea_file_time_bounds(nmea_file_path)

        elif sp_form.submit_satellites.data and sp_form.validate() and os.path.exists(nmea_file_path):

            if (beg_time <= date_to_internal_time(sp_form.time_field.data) <= end_time):

                list_of_satellites = GSV_to_sat(time_selecction(convert_lines_to_clases(read_lines()), sp_form.time_field.data))
                [lat_p, long_p] = GGA_position_time(convert_lines_to_clases(read_lines(), 'GGA'), sp_form.time_field.data)
                # print('Tiempo en la aplicacion: ' + sp_form.time_field.data)
                # print('La posición del sistema es: ' + str(lat_p) + ',' + str(long_p) + ',' + '1')
                validator_el_az(list_of_satellites, sp_form.time_field.data , str(lat_p) + ',' + str(long_p) + ',' + '1')

                return satellites_nmea_reader(list_of_satellites, sp_form.time_field.data)

        elif range_form.submit_satellite_information_const.data and os.path.exists(nmea_file_path) and range_form.validate():
         
            if (beg_time <= date_to_internal_time(range_form.time_field_1.data) <= date_to_internal_time(range_form.time_field_2.data) <= end_time):
          
                list_of_sats = GSV_to_sat_between(between_time_selecction(convert_lines_to_clases(read_lines()), range_form.time_field_1.data, range_form.time_field_2.data))
             
                return nmea_hist_number(list_of_sats)
            
        elif range_form.submit_satellite_information_snr.data and range_form.validate() and os.path.exists(nmea_file_path) and (beg_time <= date_to_internal_time(range_form.time_field_1.data) <= date_to_internal_time(range_form.time_field_2.data) <= end_time):
           
            if (beg_time <= date_to_internal_time(range_form.time_field_1.data) <= date_to_internal_time(range_form.time_field_2.data) <= end_time):

                list_of_sats = GSV_to_sat_between(between_time_selecction(convert_lines_to_clases(read_lines()), range_form.time_field_1.data, range_form.time_field_2.data))
                return nmea_hist_snr(list_of_sats)

        else:
            error = []
            for errors in sp_form.errors.values():
                error.append(errors[0])
            for errors in range_form.errors.values():
                error.append(errors[0])


        return render_template('reader/input_nmea.html', form=nmea_form, form_sp=sp_form, form_range=range_form, error=error)

    # Not routed: only ever called internally, as plain functions, from
    # nmea_tool() above - registering them as separate @app.route endpoints
    # let any direct GET to these URLs crash with a TypeError (they require
    # positional args a bare route request never supplies).
    def satellites_nmea_reader(list_sat, tiempo):
        return render_template('reader/nmea_sp.html', sat_list=list_sat, tiempo=tiempo)

    def nmea_hist_number(list_of_sats):
        sats = number_separation(const_number_by_time(list_of_sats))
        for i in range(len(sats)):
            sats[i][0] = [im_time.gmtime(sats[i][0]).tm_hour, im_time.gmtime(sats[i][0]).tm_min, im_time.gmtime(sats[i][0]).tm_sec]
        return render_template('reader/nmea_hist_number.html', sats=sats)

    def nmea_hist_snr(list_of_sats):
        sats = average_snr(const_number_by_time(list_of_sats))
        for i in range(len(sats)):
            sats[i][0] = [im_time.gmtime(sats[i][0]).tm_hour, im_time.gmtime(sats[i][0]).tm_min, im_time.gmtime(sats[i][0]).tm_sec]

        return render_template('reader/nmea_hist_snr.html', sats=sats)

    return app



