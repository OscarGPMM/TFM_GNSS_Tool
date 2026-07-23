"""Regression tests for NMEA coordinate conversion helpers in functions_monitor.py.

These pin down currently-correct behavior so later refactors of the GNSS math
(see CLAUDE.md's "GNSS domain notes") can be checked against a known-good
baseline instead of just "it changed."
"""
import pytest

from functions_monitor import lla2ecef, location, nmea2deg

# WGS-84 semi-major/semi-minor axes, matching the constants used inside
# lla2ecef/error_3d.
WGS84_A = 6378137.0
WGS84_B = 6356752.314245


class TestNmea2Deg:
    """nmea2deg converts NMEA (d)ddmm.mmmm to decimal degrees magnitude
    (sign/hemisphere is handled separately by `location`)."""

    def test_zero(self):
        assert nmea2deg(0) == pytest.approx(0.0)

    def test_whole_degree_no_minutes(self):
        # 1 deg 00.0000 min
        assert nmea2deg(100.0) == pytest.approx(1.0)

    def test_typical_latitude(self):
        # 40 deg 29.6000 min -> 40 + 29.6/60
        assert nmea2deg(4029.6000) == pytest.approx(40.493333333, abs=1e-9)

    def test_typical_longitude_magnitude(self):
        # 3 deg 27.8000 min
        assert nmea2deg(327.8000) == pytest.approx(3.463333333, abs=1e-9)


class TestLocation:
    """location() only applies the hemisphere sign (N/S, E/W)."""

    def test_north_east_unchanged(self):
        assert location(40.493, "N", 3.463, "E") == [40.493, 3.463]

    def test_south_flips_latitude(self):
        assert location(40.493, "S", 3.463, "E") == [-40.493, 3.463]

    def test_west_flips_longitude(self):
        assert location(40.493, "N", 3.463, "W") == [40.493, -3.463]

    def test_south_west_flips_both(self):
        assert location(40.493, "S", 3.463, "W") == [-40.493, -3.463]


class TestLla2Ecef:
    """lla2ecef takes lat/long in decimal degrees; these two points have
    exact, hand-derivable ECEF coordinates on the WGS-84 ellipsoid."""

    def test_equator_prime_meridian(self):
        # On the ellipsoid surface at (0, 0): ECEF = (a, 0, 0).
        x, y, z = lla2ecef(0.0, 0.0, 0.0)
        assert x == pytest.approx(WGS84_A, rel=1e-9)
        assert y == pytest.approx(0.0, abs=1e-6)
        assert z == pytest.approx(0.0, abs=1e-6)

    def test_north_pole(self):
        # At the pole, ECEF = (0, 0, b) by definition of the ellipsoid.
        x, y, z = lla2ecef(90.0, 0.0, 0.0)
        assert x == pytest.approx(0.0, abs=1e-6)
        assert y == pytest.approx(0.0, abs=1e-6)
        assert z == pytest.approx(WGS84_B, rel=1e-9)
