"""Regression tests for the position-error math in functions_monitor.py
(error_2d, error_3d).

These used to be xfail(strict=True): they encoded the *correct* output for a
small, realistic position offset while the implementation had two known bugs
(see CLAUDE.md's "GNSS domain notes" / git history for the Phase 2 fix).
Both bugs are now fixed, so these are ordinary regression tests.
"""
import math

import pytest

from functions_monitor import error_2d, error_3d

# Same spherical Earth radius already used inside functions_monitor.py, kept
# consistent here rather than switching to a full WGS-84 ellipsoid model.
EARTH_RADIUS_M = 6378000.0

# A small, realistic ~100 m-scale position offset near Madrid (matches the
# ballpark of controller.py's hardcoded reference station).
LAT, LONG, HEIGHT = 40.001, -3.001, 101.5
REAL_LAT, REAL_LONG, REAL_HEIGHT = 40.0, -3.0, 100.0


def test_error_2d_matches_flat_earth_tangent_plane_formula():
    expected_north = EARTH_RADIUS_M * math.radians(LAT - REAL_LAT)
    expected_east = EARTH_RADIUS_M * math.cos(math.radians(LAT)) * math.radians(LONG - REAL_LONG)
    expected_height = HEIGHT - REAL_HEIGHT

    north, east, height_err = error_2d(LAT, LONG, HEIGHT, REAL_LAT, REAL_LONG, REAL_HEIGHT)

    assert north == pytest.approx(expected_north, rel=1e-3)
    assert east == pytest.approx(expected_east, rel=1e-3)
    assert height_err == pytest.approx(expected_height, rel=1e-3)


def test_error_3d_is_reasonable_for_a_small_offset():
    # A ~100 m-scale lat/long/height discrepancy should produce a 3D error
    # on the order of 100s of meters, not hundreds of kilometers.
    total_error = error_3d(LAT, LONG, HEIGHT, REAL_LAT, REAL_LONG, REAL_HEIGHT)

    assert 0 <= total_error < 1000
