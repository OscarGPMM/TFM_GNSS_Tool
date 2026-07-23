"""Shared test helpers for endpoint regression tests."""
import pytest
from sqlalchemy import create_engine

import controller
import GPS
import GUI
import model
import storage


def make_app(db_path):
    engine = create_engine(f"sqlite:///{db_path}")
    model.Base.metadata.create_all(bind=engine)
    st = storage.Storage(engine)
    c = controller.Controller(GPS.Empty(), st, "N")
    return GUI.init_gui(c), st


def wsgi_get(app, path):
    response = app.test_client().get(path)
    return response.status, response.data


@pytest.fixture
def empty_app(tmp_path):
    app, st = make_app(tmp_path / "empty.db")
    return app
