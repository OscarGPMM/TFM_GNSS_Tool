"""Regression tests for the NMEA-reader/upload subsystem
(functions_nmea_reader.py).

Three independent, verified bugs:
- GGA_position_time re-derives NMEA longitude parsing ad hoc and gets it
  wrong for longitudes >= 100 degrees (a 2-digit slice on a 3-digit field).
- GGA_position_time's "nearest match" refinement compares with abs() but
  updates the threshold with a signed difference, so it stops refining after
  the first match before the target time.
- validator_el_az compares PRNs with substring containment (`in`) instead of
  equality, causing false-positive validation matches (e.g. PRN "1" matches
  "10"-"19").
"""
import datetime
import types

import pytz

import functions_nmea_reader as fnr
from functions_monitor import nmea2deg
from model import sat_nmea

TIME_SELECTED = "2024-01-01 00:00:00"
_SECONDS = pytz.utc.localize(
    datetime.datetime.strptime(TIME_SELECTED, "%Y-%m-%d %H:%M:%S")
).timestamp()


def _gga_line(seconds_offset, lat, long, lat_di="N", long_di="E"):
    return types.SimpleNamespace(
        ToM=str((_SECONDS + seconds_offset) * 1000),
        Lat=lat, Lat_Di=lat_di, Long=long, Long_Di=long_di,
    )


class TestGGAPositionTimeLongitude:
    def test_longitude_over_100_degrees(self):
        # 105 deg 30.5' -> raw NMEA dddmm.mmmm = 10530.5
        line = _gga_line(0, lat=4029.6, long=10530.5)
        _, long_str = fnr.GGA_position_time([line], TIME_SELECTED)
        assert float(long_str) == nmea2deg(10530.5)

    def test_longitude_under_100_degrees_regression(self):
        # 5 deg 30.5' -> raw NMEA dddmm.mmmm = 530.5, already worked before
        line = _gga_line(0, lat=4029.6, long=530.5)
        _, long_str = fnr.GGA_position_time([line], TIME_SELECTED)
        assert float(long_str) == nmea2deg(530.5)


class TestGGAPositionTimeNearestMatch:
    def test_picks_the_closer_of_two_straddling_fixes(self):
        # line_before is 5s away, line_after is 2s away (closer) - the
        # closer one should win regardless of which is seen first.
        line_before = _gga_line(-5, lat=4000.0, long=300.0)
        line_after = _gga_line(2, lat=4100.0, long=400.0)
        lat_str, _ = fnr.GGA_position_time([line_before, line_after], TIME_SELECTED)
        assert float(lat_str) == nmea2deg(4100.0)


class TestValidatorElAzPrnComparison:
    def test_prn_1_does_not_match_prn_12(self, monkeypatch):
        # Avoid the real network-backed propagator(); feed a fixed in-view
        # satellite whose elevation/azimuth are within the 10-degree
        # tolerance, so only the PRN comparison determines the outcome.
        monkeypatch.setattr(fnr, "propagator", lambda t: (None, None))
        monkeypatch.setattr(
            fnr, "get_inview_sats",
            lambda sat_cla, pos: [("GPS BLOCK IIF (PRN 12)", 45, 100)],
        )

        sat_l = sat_nmea(const="GP", signal_ID="1", ToM="0", prn="1",
                          elevation=45, azimuth=100, snr=40)

        [result] = fnr.validator_el_az([sat_l], TIME_SELECTED, "40.0,-3.0,1")

        assert result.val is False
