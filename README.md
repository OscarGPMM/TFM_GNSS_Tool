# GNSSense

## Summary (English)

GNSSense is a real-time GNSS receiver monitoring and analysis platform, built as a Master's thesis (TFM) in Aerospace Engineering at the Universidad Politécnica de Madrid (UPM). It connects to a GNSS receiver over USB serial or TCP (or runs in a simulated no-hardware mode), tracks satellite visibility and signal quality (SNR) across GPS, Galileo, BeiDou and GLONASS, computes positioning-accuracy metrics (DOP, horizontal/vertical error against a reference station), and serves it all through a Flask web dashboard. It also includes a satellite orbit propagation tool (TLE/SGP4) and a historical NMEA log reader/analyzer.

For architecture details and developer-facing notes, see [CLAUDE.md](CLAUDE.md).

---

## Descripción

GNSSense es una herramienta de monitorización y análisis en tiempo real de receptores GNSS (GPS, Galileo, BeiDou y GLONASS), desarrollada como Trabajo de Fin de Máster (TFM) en Ingeniería Aeroespacial en la Universidad Politécnica de Madrid (UPM).

La aplicación se conecta a un receptor GNSS por puerto serie USB o por TCP (o funciona en un modo simulado sin hardware), procesa en tiempo real las sentencias NMEA recibidas y expone toda la información a través de un panel web (dashboard) construido con Flask:

- **Monitorización en tiempo real**: número de satélites en vista, relación señal-ruido (SNR) por constelación y banda, Dilución de la Precisión (DOP: GDOP/PDOP/HDOP/VDOP/TDOP) y error de posicionamiento frente a una estación de referencia.
- **Propagador de órbitas**: predicción de la posición de los satélites a partir de TLEs (SGP4) y visualización 2D/3D.
- **Lector de NMEA**: carga y análisis de trazas NMEA históricas guardadas en fichero.

### Hardware compatible

El desarrollo y las pruebas se han realizado con un receptor **QUESCAN QU99N (u-blox UBX-M9140-KB)**, compatible con los protocolos NMEA 0183, UBX y RTCM.

### Requisitos

- Python 3.12
- Dependencias listadas en `requirements.txt`

### Instalación

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

### Ejecución

```bash
python3 main.py
```

Al arrancar, la aplicación pide elegir el modo de conexión:

- **`U`** — receptor GNSS real por USB (requiere el hardware conectado).
- **`T`** — conexión TCP a una fuente de sentencias NMEA en crudo.
- **`N`** — modo simulado, sin conexión ni hardware. Recomendado para desarrollo y pruebas.

El dashboard queda disponible en `http://127.0.0.1:5000/`.

### Tests

```bash
pytest
```

Cubre las funciones matemáticas críticas del sistema (conversión de coordenadas NMEA, cálculo de errores de posición, DOP) y varios endpoints de la API.

### Estructura del repositorio

- `main.py` — punto de entrada; lanza los hilos de monitorización y del servidor web.
- `core.py` — bucle de lectura y procesado de sentencias NMEA en tiempo real.
- `GUI.py` — aplicación Flask (rutas y API).
- `model.py` — modelos de datos (SQLAlchemy) y clases de sentencias NMEA.
- `functions_monitor.py`, `dop.py` — funciones matemáticas (coordenadas, error de posición, DOP).
- `functions_propagator.py`, `class_propagator.py` — propagador de órbitas (TLE/SGP4).
- `functions_nmea_reader.py` — lector de trazas NMEA históricas.
- `templates/`, `static/` — interfaz web (Jinja + Bootstrap + Google Charts).
- `tests/` — pruebas automatizadas (pytest).

Para más detalle sobre la arquitectura y las convenciones del proyecto, ver [CLAUDE.md](CLAUDE.md).

### Autor

Oscar Gamallo — TFM, Ingeniería Aeroespacial, UPM.
