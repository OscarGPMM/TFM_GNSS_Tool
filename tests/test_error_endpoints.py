"""Regression tests for the /api/data/error* endpoints.

error_2d/error_3d (functions_monitor.py) feed model.Error/Error_h, which
these three routes expose. These tests exist so that fixing the GNSS math in
Phase 2 can't silently break the endpoints one layer up without a test
failing here - and so a fresh/empty database (the normal state before the
first GPS fix) doesn't 500 the dashboard.
"""
import json

import pytest

import model
from conftest import make_app, wsgi_get


def _seed_one_error(st):
    """Insert one Error/Error_h row, as core_loop would after a GGA fix."""
    position = model.Position(40.001, "N", 3.001, "W", 100.0, 0.0)
    real_position = model.RealPosition(40.0, -3.0, 100.0)
    error = model.Error(position, real_position)
    error_h = model.Error_h(error)
    st.session.add(error)
    st.session.add(error_h)
    st.session.commit()


@pytest.fixture
def seeded_app(tmp_path):
    app, st = make_app(tmp_path / "seeded.db")
    _seed_one_error(st)
    return app


class TestErrorEndpoint:
    def test_returns_200_with_empty_list_before_first_fix(self, empty_app):
        # Regression test: this used to 500 (AttributeError on None) because
        # the fresh/empty Errors table is the normal state until the
        # receiver reports its first position.
        status, body = wsgi_get(empty_app, "/api/data/error")
        assert status.startswith("200")
        assert json.loads(body) == []

    def test_returns_200_with_data_after_a_fix(self, seeded_app):
        status, body = wsgi_get(seeded_app, "/api/data/error")
        assert status.startswith("200")
        assert len(json.loads(body)) == 2


class TestErrorHistoryEndpoint:
    def test_returns_200_with_empty_list_before_first_fix(self, empty_app):
        status, body = wsgi_get(empty_app, "/api/data/error_h")
        assert status.startswith("200")
        assert json.loads(body) == []

    def test_returns_200_with_data_after_a_fix(self, seeded_app):
        status, body = wsgi_get(seeded_app, "/api/data/error_h")
        assert status.startswith("200")
        assert len(json.loads(body)) == 1


class TestErrorEvolutionEndpoint:
    def test_returns_200_with_empty_list_before_first_fix(self, empty_app):
        status, body = wsgi_get(empty_app, "/api/data/error_evolution")
        assert status.startswith("200")
        assert json.loads(body) == []

    def test_returns_200_with_data_after_a_fix(self, seeded_app):
        status, body = wsgi_get(seeded_app, "/api/data/error_evolution")
        assert status.startswith("200")
        assert len(json.loads(body)) == 1
