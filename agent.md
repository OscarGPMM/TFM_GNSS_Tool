# GNSSense Developer Agent Guide

This document is compiled to provide any AI coding agent with the necessary context, architecture layout, and codebase patterns of the GNSSense project. Reading this first prevents redundant research, avoids scanning large files repeatedly, and saves tokens/costs.

---

## 🛰️ Project Overview

**GNSSense** is a real-time monitoring and analysis tool for GNSS receivers (supporting GPS, Galileo, BeiDou, and GLONASS). It connects to a GNSS source (USB serial, TCP socket, or simulation), logs raw NMEA sentences to an SQLite database via an ORM, and serves a dynamic Flask-based dashboard showcasing satellite counts, SNR levels, Dilution of Precision (DOP), positioning errors, and orbit predictions.

---

## 🏗️ Architecture & Component Flow

```mermaid
graph TD
    GNSS[GNSS Receiver Serial/TCP] -->|NMEA Sentences| Core[Core Loop Thread core.py]
    Core -->|Parses and computes DOP/Error| DB[(SQLite Database maindb.db)]
    Flask[Flask App GUI.py] -->|Reads status & history| DB
    Web[Web Dashboard JQuery/Google Charts] -->|REST API Requests| Flask
    Controller[Controller controller.py] <-->|Coordinates Threads/State| Core & Flask
```

### 1. Multi-threaded Execution Model
When the app launches via `main.py`:
- **Core Thread (`core.py`)**: Continuously polls the GNSS source. Parses standard NMEA sentences (GGA, GSV, GSA, GLL), performs coordinate conversions, computes errors against a reference station position, and persists raw data & telemetry history to the DB.
- **GUI Thread (`GUI.py`)**: Starts a Flask server hosting the web-based dashboard and exposing JSON API endpoints for AJAX requests.

### 2. State & Database Layer
- **SQLite Engine**: Handled via SQLAlchemy ORM.
- **Controller (`controller.py`)**: Acts as a synchronized bridge between the threads, protecting variables like `real_position` with thread-safe `Lock`s.
- **Storage Handler (`storage.py`)**: Manages SQLite query wrappers, instance transactions, inserts, deletes, and session flushing.

---

## 📂 Key Files & Directories

- [main.py](file:///home/oscar-gamallo/Documents/Uni/TFM/GNSSense-master/main.py): Application entrypoint. Manages serial/TCP connector selection and spawns parallel threads.
- [GUI.py](file:///home/oscar-gamallo/Documents/Uni/TFM/GNSSense-master/GUI.py): Flask router. Defines page endpoints and backend `/api/data/...` endpoints.
- [core.py](file:///home/oscar-gamallo/Documents/Uni/TFM/GNSSense-master/core.py): Main worker logic reading and parsing the NMEA stream in real-time.
- [controller.py](file:///home/oscar-gamallo/Documents/Uni/TFM/GNSSense-master/controller.py): Thread-safe state coordinator.
- [storage.py](file:///home/oscar-gamallo/Documents/Uni/TFM/GNSSense-master/storage.py): Database accessor APIs.
- [model.py](file:///home/oscar-gamallo/Documents/Uni/TFM/GNSSense-master/model.py): SQLAlchemy models (`Position`, `Error`, `GGA`, `GSA`, `GSV`, `GLL`, etc.) and NMEA helpers (e.g., `nmea2deg`).
- [dop.py](file:///home/oscar-gamallo/Documents/Uni/TFM/GNSSense-master/dop.py): Mathematical matrices calculations for Dilution of Precision (GDOP, PDOP, HDOP, VDOP, TDOP).
- **`templates/`**: HTML views utilizing Bootstrap. Extends [activetool.html](file:///home/oscar-gamallo/Documents/Uni/TFM/GNSSense-master/templates/activetool.html) for monitoring tools.
- **`static/`**: Client-side logic including Google Charts visualization files (`Const_graph.js`, `snr.js`, `table_sat.js`, etc.).

---

## 🗄️ Database & Telemetry Models

GNSSense stores data using two main formats: **current status** tables (only holding 1 row representing the latest state) and **historical tracking** tables (suffixed with `_h`, which accumulate telemetry points over time).

Key classes in `model.py`:
- `Position` / `Position_h`: Latitude, longitude, altitude, and geoid separation parsed from NMEA `GGA`.
- `Error` / `Error_h`: Horizontal, vertical, and Euclidean distance errors computed by comparing `Position` to the controller's target coordinates `real_position`.
- `GGA`, `GSA`, `GSV`, `GLL`: Raw NMEA message parsers and structures.

---

## 💡 Guidelines & Common Pitfalls for LLM Agents

When editing or debugging this codebase, adhere to these guidelines to ensure performance and cost efficiency:

### 1. Google Visualization & Refresh Loops (Avoid Page Jumps / Layout Shifts)
* **Problem**: Periodic visual refreshes (every 2s via `setTimeout(setupPage, 2000)`) can cause the viewport to scroll to the top if DOM structures collapse during updates.
* **Solution**: 
  - **Reuse chart/table instances**: Declare instances globally (e.g., `let googleChartInstance = null;`) and check if they exist before calling `new google.visualization...`. Only call `.draw()` on the existing instance.
  - **CSS Min-Height**: Always specify `min-height` on wrapper divs (e.g., `<div id="table_div" style="min-height: 200px;">`) to prevent height collapse during re-renders.

### 2. jQuery Success Callbacks (.done Duplicate Bug)
* **Problem**: The pattern `$.get(url, callback).done(callback)` executes the success handler twice (once as parameter, once via promise).
* **Solution**: Register it only once, e.g., `$.get(url).done(callback)`.

### 3. API Requests Optimization
* Do not make separate AJAX calls to the same endpoint in the same script iteration (e.g., fetching `/api/data/const` once for the chart and once for the table). Fetch it once in `setupPage()` and pass the shared response to all handlers.

### 4. SQLite Concurrency (Thread Safety)
* The database database file (`maindb.db`) is shared between the background monitoring loop and Flask server. Keep transactions atomic, do not keep sessions open indefinitely, and make sure thread access does not block the SQLite driver.

---

## 🚀 Execution & Testing

- To run: `python3 main.py`
- On startup, the terminal will prompt you to select connection mode:
  - `U` (Ublox USB serial connection on `/dev/ttyACM0` or `/dev/ttyACM1`)
  - `T` (TCP raw NMEA stream, default `192.168.1.101:1004`)
  - `N` (No connection/Simulated static page)
- Local dev dashboard is served at `http://127.0.0.1:5000/`.
