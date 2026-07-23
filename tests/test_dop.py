"""Regression tests for DOP / elevation-azimuth math in dop.py.

dop_calculation() expects each row as [azimuth_deg, elevation_deg] - that's
the order GUI.py actually passes in
(`[satellite.azimuth, satellite.elevation]`), even though dop.py's own
docstring doesn't spell the order out.
"""
import math

import pytest

from dop import calculate_elevation_azimuth, dop_calculation


class TestCalculateElevationAzimuth:
    def test_satellite_directly_overhead(self):
        # Satellite on the same lat/lon as the ground point, far above it,
        # is a degenerate but exact case: elevation must be 90 degrees.
        elevation, azimuth = calculate_elevation_azimuth(
            sat_lat_deg=0.0, sat_lon_deg=0.0, sat_alt_km=20200.0,
            ground_lat_deg=0.0, ground_lon_deg=0.0,
        )
        assert elevation == pytest.approx(90.0, abs=1e-6)


class TestDopCalculation:
    def test_symmetric_four_satellite_geometry(self):
        """One satellite at zenith + three on the horizon 120 deg apart in
        azimuth is a standard, hand-verifiable DOP configuration: the
        resulting H^T H matrix is exactly block-diagonal, giving closed-form
        expected values:

            GDOP = sqrt(3)    ~ 1.7320508
            TDOP = sqrt(1/3)  ~ 0.5773503
            PDOP = sqrt(8/3)  ~ 1.6329932
            HDOP = sqrt(4/3)  ~ 1.1547005
            VDOP = sqrt(4/3)  ~ 1.1547005
        """
        satellites = [  # [azimuth_deg, elevation_deg]
            [0, 90],
            [0, 0],
            [120, 0],
            [240, 0],
        ]

        gdop, tdop, pdop, hdop, vdop = dop_calculation(satellites)

        assert gdop == pytest.approx(math.sqrt(3), rel=1e-6)
        assert tdop == pytest.approx(math.sqrt(1 / 3), rel=1e-6)
        assert pdop == pytest.approx(math.sqrt(8 / 3), rel=1e-6)
        assert hdop == pytest.approx(math.sqrt(4 / 3), rel=1e-6)
        assert vdop == pytest.approx(math.sqrt(4 / 3), rel=1e-6)

    def test_does_not_mutate_its_input(self):
        satellites = [[0, 90], [0, 0], [120, 0], [240, 0]]
        original = [row[:] for row in satellites]

        dop_calculation(satellites)

        assert satellites == original
