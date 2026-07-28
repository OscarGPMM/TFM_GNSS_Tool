"""Regression tests for /api/data/const and /api/data/geo_position.

Both used to crash on a fresh/empty database - the normal state before the
receiver has reported any satellites or positions yet:
  - /api/data/const: UnboundLocalError from a leftover debug print
    referencing the for-loop variable after the loop, plus dop_calculation()
    itself raising LinAlgError on an empty satellite list.
  - /api/data/geo_position: ZeroDivisionError averaging over zero rows.
"""
import json

import pytest

import model
from conftest import make_app, wsgi_get


def _seed_a_few_satellites(st):
    constellation = model.Constellation("GP")
    constellation.number = 2
    st.session.add(constellation)
    st.session.add(model.Satellite("GP", "1", "01", 45, 100, 40))
    st.session.add(model.Satellite("GP", "1", "02", 50, 150, 42))
    st.session.commit()


def _seed_a_few_positions(st):
    p1 = model.Position(40.000, "N", 3.000, "W", 100.0, 0.0)
    p2 = model.Position(40.002, "N", 3.002, "W", 102.0, 0.0)
    p2.time_of_message += 1  # Position_h's primary key is this timestamp
    st.session.add(model.Position_h(p1))
    st.session.add(model.Position_h(p2))
    st.session.commit()


@pytest.fixture
def satellites_app(tmp_path):
    app, st = make_app(tmp_path / "satellites.db")
    _seed_a_few_satellites(st)
    return app


@pytest.fixture
def positions_app(tmp_path):
    app, st = make_app(tmp_path / "positions.db")
    _seed_a_few_positions(st)
    return app


class TestConstEndpoint:
    def test_returns_200_before_any_satellite_is_seen(self, empty_app):
        status, body = wsgi_get(empty_app, "/api/data/const")
        assert status.startswith("200")
        data_sats, dops = json.loads(body)
        assert data_sats == []
        # Below the 5-satellite minimum for a DOP solution -> guarded to a
        # same-shaped [gdop,tdop,pdop,hdop,vdop]-of-zeros, not a bare 0
        # (which used to make Const_graph.js's array indexing silently
        # yield `undefined`).
        assert dops == [[0, 0, 0, 0, 0]] * 5

    def test_returns_200_with_a_few_satellites(self, satellites_app):
        status, body = wsgi_get(satellites_app, "/api/data/const")
        assert status.startswith("200")
        data_sats, dops = json.loads(body)
        assert data_sats == [["GP", 2]]
        assert dops == [[0, 0, 0, 0, 0]] * 5


class TestGeoPositionEndpoint:
    def test_returns_zero_before_any_position_is_seen(self, empty_app):
        status, body = wsgi_get(empty_app, "/api/data/geo_position")
        assert status.startswith("200")
        assert json.loads(body) == [0, 0]

    def test_returns_average_position(self, positions_app):
        status, body = wsgi_get(positions_app, "/api/data/geo_position")
        assert status.startswith("200")
        lat_avg, long_avg = json.loads(body)
        assert lat_avg == pytest.approx(40.001)
        assert long_avg == pytest.approx(-3.001)
