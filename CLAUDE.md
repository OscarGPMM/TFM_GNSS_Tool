# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project overview

GNSSense is a real-time monitoring and analysis tool for GNSS receivers (GPS, Galileo, BeiDou, GLONASS). A background thread reads NMEA sentences from a receiver (USB serial or TCP), parses/computes telemetry (position, DOP, error vs. a reference point), and persists it via SQLAlchemy to SQLite. A Flask app (`GUI.py`) serves a dashboard over that data. It's a solo master's thesis (TFM) project.

A companion file, [agent.md](agent.md), has a more detailed writeup of the monitoring subsystem's architecture and is kept as-is; this file is the canonical, up-to-date reference and also covers the propagation and NMEA-reader subsystems agent.md doesn't.

New code, comments, and commit messages should be in English going forward, even though most existing docstrings/comments/commits in this repo are in Spanish.

## Running the app

```bash
source .venv/bin/activate   # venv already exists locally, not committed
pip install -r requirements.txt
python3 main.py
```

On startup it prompts interactively for a connection mode:
- **`N`** — no connection / simulated. **Use this for all development and debugging** — it needs no hardware.
- **`T`** — TCP raw NMEA stream, defaults to `192.168.1.101:1004`.
- **`U`** — real USB GNSS receiver. Requires a **QUESCAN QU99N (UBX-M9140-KB)** module physically connected, speaking NMEA 0183/UBX/RTCM, at 9600 baud on `/dev/ttyACM0` or `/dev/ttyACM1` (Linux) / `com15` (Windows). Only testable with that hardware attached — don't assume `U` works from code inspection alone.

The dashboard is served at `http://127.0.0.1:5000/`.

`main.py` **deletes and recreates `maindb.db` on every startup** (main.py:24-25) — there is no persisted history across runs.

There is no test suite and no linter/formatter configured in this repo. `testeo.py` and `doc/test_gui_tkinter.py` are unrelated scratch files, not tests — don't treat them as a starting point.

## Architecture

Three feature areas are served by the same Flask app (`GUI.py`), all built on the same NMEA ingestion/storage layer:

- **Monitor** (`/monitor/*`, `/api/data/*`) — the live dashboard: satellite counts/constellations, SNR, DOP, position error, map. This is the subsystem `agent.md` documents in depth.
- **Propagation tool** (`/propagationtool*`) — TLE/SGP4-based satellite orbit prediction and 2D/3D visualization (`functions_propagator.py`, `class_propagator.py`, using `sgp4`, `skyfield`, `astropy`, `pyvista`/`plotly`).
- **NMEA reader/tool** (`/nmeatool/*`) — upload and replay/inspect historical raw NMEA logs (`functions_nmea_reader.py`).

### Multi-threaded execution model (main.py)

- **Core thread** (`core.py`, `core_loop`) — continuously polls the GNSS source (`GPS.py`: `SerialGPS`, `TCP_GPS`, or `Empty` for `N` mode), parses NMEA sentences (GGA, GSV, GSA, GLL), computes position/error/DOP, and writes to the DB.
- **GUI thread** (`GUI.py`, `gui_loop`) — runs the Flask server.
- **`controller.Controller`** — thread-safe bridge between the two (e.g. `real_position` behind a `Lock`); constructed once in `main.py` and passed to both threads.
- **`storage.Storage`** — wraps the SQLAlchemy engine/session for queries, inserts, deletes.

### Data model (`model.py`)

Two shapes of table per telemetry type:
- **Current-status** tables (`Position`, `Error`, ...) hold exactly one row: latest state.
- **Historical** tables (suffixed `_h`, e.g. `Position_h`, `Error_h`) accumulate a time series.

Raw NMEA sentence parsers/structures: `GGA`, `GSA`, `GSV`, `GLL`. DOP math (GDOP/PDOP/HDOP/VDOP/TDOP) lives in `dop.py`.

## GNSS domain notes

Project-specific conventions (reference frame/datum, ellipsoid constants, TLE source, etc.) to be filled in as they come up during work — not guessed in advance.

### Known pitfalls (don't rediscover these by debugging)

- **SQLite is shared** between the core loop and Flask — keep transactions short/atomic, don't hold sessions open.
- **Google Charts refresh loops** (`static/*.js`, polled via `setTimeout(..., 2000)`) will scroll the page to top if a chart/table DOM collapses mid-redraw. Keep chart/table instances in a global var and only call `.draw()` on the existing instance instead of recreating it; give wrapper divs a `min-height`.
- **jQuery**: `$.get(url, callback).done(callback)` fires the callback twice. Use one or the other, not both.
- Don't issue duplicate AJAX calls to the same endpoint within one refresh cycle — fetch once in `setupPage()` and share the response.
