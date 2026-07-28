# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project overview

GNSSense is a real-time monitoring and analysis tool for GNSS receivers (GPS, Galileo, BeiDou, GLONASS). A background thread reads NMEA sentences from a receiver (USB serial or TCP), parses/computes telemetry (position, DOP, error vs. a reference point), and persists it via SQLAlchemy to SQLite. A Flask app (`GUI.py`) serves a dashboard over that data. It's a solo master's thesis (TFM) project.

A companion file, [agent.md](agent.md), has a more detailed writeup of the monitoring subsystem's architecture and is kept as-is; this file is the canonical, up-to-date reference and also covers the propagation and NMEA-reader subsystems agent.md doesn't. [README.md](README.md) is the human-facing entry point (Spanish, with an English summary) for setup/usage — keep it in sync with the "Running the app" section below if that changes.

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

`main.py` **deletes and recreates `maindb.db` on every startup** (main.py:23-24) — there is no persisted history across runs.

There is no formatter configured in this repo. `doc/test_gui_tkinter.py` is an unrelated scratch file, not a test — don't treat it as a starting point.

`requirements.txt` pins `Flask-Uploads==0.2.1`, but the code actually uses `flask_wtf.file.FileField`/`FileRequired` (from Flask-WTF, already pinned separately) — Flask-Uploads itself isn't imported anywhere. Looks like dead dependency cruft, not a real requirement.

### Linting

```bash
ruff check .
```

Config is in `pyproject.toml`: a classic pyflakes+pycodestyle rule set (`E`, `F`), with `E501` (line-too-long) ignored — this codebase has long-standing very long lines, not worth a wholesale reformat just to adopt a linter. The entire repo is clean except `Ublox_controller.py` (intentionally kept, unused, as the reference for the real UBX hex commands needed to eventually implement `Controller.set_constellations`/`reset_ublox` for real — see `controller.py`).

### Tests

```bash
pytest
```

`tests/` covers the pure-math helpers that don't need Flask/SQLAlchemy/hardware (`functions_monitor.py`'s coordinate/error functions, `dop.py`, `functions_propagator.py`'s orbit math, `functions_nmea_reader.py`'s time/PRN logic), plus several `/api/data/*` endpoints.

The endpoint tests (`test_error_endpoints.py`, `test_dashboard_endpoints.py`, `test_data_contracts.py`) use shared helpers in `tests/conftest.py` (`make_app`, `wsgi_get`) built on Flask's real `test_client()`. Reuse those helpers for new endpoint tests rather than re-deriving app/DB setup.

**Don't exercise the real file-upload save path in tests.** `GUI.py`'s `UPLOAD_FOLDER` is intentionally an absolute path anchored to the script's directory (see Known pitfalls below), so a test that actually POSTs a file to `/nmeatool` or `/propagationtool` writes into *this real repo's* `static/uploaded_data/`, not a temp dir — happened twice while building this test suite and clobbered real tracked sample files (`nmea_file.nmea`, `gnss_tles`) both times. Test the surrounding logic (parsing, endpoints, DB) directly instead; if the upload+save path itself ever needs a test, mock `FileStorage.save`.

## Architecture

Three feature areas are served by the same Flask app (`GUI.py`), all built on the same NMEA ingestion/storage layer:

- **Monitor** (`/monitor/*`, `/api/data/*`) — the live dashboard: satellite counts/constellations, SNR, DOP, position error, map. This is the subsystem `agent.md` documents in depth.
- **Propagation tool** (`/propagationtool*`) — TLE/SGP4-based satellite orbit prediction and 2D/3D visualization (`functions_propagator.py`, `class_propagator.py`, using `sgp4`, `skyfield`, `astropy`, `pyvista`/`plotly`). TLEs are fetched from CelesTrak (`CELESTRAK_GNSS_TLE_URL` in `functions_propagator.py`) and cached at `GNSS_TLE_CACHE_FILE` (`static/uploaded_data/gnss_tles.txt`, gitignored); on fetch failure it falls back to whatever's cached.
- **NMEA reader/tool** (`/nmeatool/*`) — upload and replay/inspect historical raw NMEA logs (`functions_nmea_reader.py`). `satellites_nmea_reader`/`nmea_hist_number`/`nmea_hist_snr` are plain functions, not routes — they're only ever called internally from `nmea_tool()`, deliberately not exposed as standalone URLs (they required positional args no bare GET could supply).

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

- `dop.py`'s `dop_calculation()` expects each satellite row as **`[azimuth_deg, elevation_deg]`** (that's the order `GUI.py` actually passes: `[satellite.azimuth, satellite.elevation]`), even though the function's own docstring doesn't spell out the order. Verified in [tests/test_dop.py](tests/test_dop.py) against a hand-derived, closed-form 4-satellite geometry.
- **Fixed in Phase 2** (previously had known bugs, see git history / [tests/test_position_error.py](tests/test_position_error.py), [tests/test_coordinates.py](tests/test_coordinates.py)'s `TestLla2Ecef`): `error_2d()`, `error_3d()`, and `lla2ecef()` in `functions_monitor.py` all took `lat`/`long` in **decimal degrees** but `lla2ecef()` and `error_3d()` fed them straight into `math.sin`/`math.cos` without converting to radians first; `error_3d()` also had a `+`/`-` sign typo in `long_error`; `error_2d()` computed a proper ECEF-based error and then discarded it in favor of a formula with the `cos(lat)` scale factor on the wrong axis. All three now convert to radians internally and are covered by regression tests.
  - Note: none of this was ever visible on the dashboard — the displayed error values (`lat_err_m`/`long_err_m`, used by `Error_graph*.js`) come from `error_utm()` (a separate, correct implementation using the `utm` library), not from `error_2d`/`error_3d`. Their output (`error_x`/`error_y`/`error3`) was persisted/computed but never read by any endpoint or template. Still worth having fixed for correctness and in case it's wired up to a view later.
- `dop.py`'s `dop_calculation()` and `functions_monitor.py`'s `error_utm()` were already correct; no changes needed there.
- **Fixed in Phase 7** (propagator subsystem, see [tests/test_propagator.py](tests/test_propagator.py)): `functions_propagator.py`'s `rotation_matrix_propagation()` computed a proper local ENU-like triad (`pro_x`/`pro_y`/`pro_z`) but then discarded it, building the returned matrix from only two Euler rotations that leave rotation around the aligned axis (i.e. the azimuth reference) undetermined — azimuth was wrong for any observer off the Greenwich meridian (elevation was unaffected). Now builds the matrix directly from the normalized triad. Also in `extrapolate()`: true anomaly used `atan` instead of `atan2` (wrong whenever `cos(E)-e < 0`, "fixed up" by a conceptually-invalid heuristic that's now removed); the `r_k`/`u_k`/`i_k` harmonic-correction terms had a `cos`/`sin` mixup and (for `r_k`) a scale error — dormant today since almanac-derived satellites never set those coefficients nonzero, but live the moment real ephemeris data does; mean-motion correction was added inside the `sqrt` instead of after it.
- **Fixed in Phase 7** (NMEA-reader subsystem, see [tests/test_nmea_reader.py](tests/test_nmea_reader.py)): `functions_nmea_reader.py`'s `GGA_position_time()` re-derived NMEA degree/minute parsing ad hoc (a 2-digit slice) instead of reusing `nmea2deg()` — wrong for longitudes ≥100°/≤-100°; now calls `nmea2deg()` directly. `validator_el_az()` compared PRNs with substring containment (`in`) instead of equality, so e.g. PRN "1" spuriously matched "10"-"19".

### Known pitfalls (don't rediscover these by debugging)

- **SQLite is shared** between the core loop (one long-lived session) and Flask (a fresh short-lived session per request) — keep transactions short/atomic, don't hold sessions open. WAL mode is enabled on the engine (`main.py`) specifically so the core loop's writes don't block Flask's reads; don't remove that pragma without re-checking for lock contention.
- **Google Charts refresh loops** (`static/*.js`, polled via `setTimeout(..., 2000)`) will scroll the page to top if a chart/table DOM collapses mid-redraw. Keep chart/table instances in a global var and only call `.draw()` on the existing instance instead of recreating it; give wrapper divs a `min-height`.
- **jQuery**: `$.get(url, callback).done(callback)` fires the callback twice. Use one or the other, not both.
- Don't issue duplicate AJAX calls to the same endpoint within one refresh cycle — fetch once in `setupPage()` and share the response.
- All the `from X import *` chains in this codebase (`functions_monitor` → `model` → `GUI`, and `entorno`/`sv_prn_list` → `class_propagator`/`functions_propagator`) have been untangled into explicit imports. Watch for accidental re-export dependencies when doing this: e.g. `functions_nmea_reader.py` imported `SatProjection` *through* `functions_propagator.py` (which only had it because of its own now-removed import) rather than from its actual home, `class_propagator.py` — breaking silently the moment the unused-looking import was dropped. Check cross-module callers, not just the file you're editing, before removing an import that looks unused.
- **A "200 OK but wrong numbers" bug lived in `GUI.py`'s `data_cons_h()`** (`/api/data/const_h`): two independent `if` statements (not `if`/`elif`) double-counted whichever constellation's row arrived first at each new timestamp, desyncing that constellation's series by one slot against the other three. Endpoint bugs like this don't 500 and don't show up in casual testing — cross-check a chart's *data*, not just its HTTP status, when auditing an endpoint.
- File uploads (`/nmeatool`, `/propagationtool`'s almanac) save into `app.config['UPLOAD_FOLDER']`, which is an **absolute path anchored to `GUI.py`'s own directory** (not the process's cwd) — keep every read of an uploaded file (`functions_nmea_reader.read_lines()` included) anchored the same way, or reads/writes silently diverge depending on launch cwd.
