"""Regression tests for frontend/backend data-contract bugs in GUI.py.

- data_cons() [/api/data/const_h]: a genuine "200 OK but wrong numbers" bug.
  Two independent `if` statements (not if/elif) double-count the first
  constellation seen at each new timestamp, which then desyncs that
  constellation's per-timestamp values by one slot against the other three.
- map_location() [/monitor/chart/map_location]: the OSM bbox's west/east
  longitude bounds are swapped, and the route 500s on an empty Position
  table (the normal state before the first GPS fix).
"""
import json

import model
from conftest import make_app, wsgi_get


def _make_const_h(tag, number, time_of_message):
    const = model.Constellation(tag)
    const.number = number
    row = model.Constellation_h(const)
    row.time_of_message = time_of_message
    row.time_const = f"{time_of_message}{tag}"
    return row


class TestConstHEndpoint:
    def test_each_constellation_count_is_recorded_once_per_timestamp(self, tmp_path):
        app, st = make_app(tmp_path / "const_h.db")

        t1, t2, t3 = 1000, 1010, 1020
        # GP arrives first each cycle, matching real insert order from
        # LineManager.manage_const_msg (one Constellation_h row per GSV
        # message, as they arrive).
        for t, gp, ga, gb, gl in [(t1, 5, 3, 2, 1), (t2, 6, 4, 3, 2), (t3, 7, 5, 4, 3)]:
            st.session.add(_make_const_h("GP", gp, t))
            st.session.add(_make_const_h("GA", ga, t))
            st.session.add(_make_const_h("GB", gb, t))
            st.session.add(_make_const_h("GL", gl, t))
        st.session.commit()

        status, body = wsgi_get(app, "/api/data/const_h")
        assert status.startswith("200")
        data = json.loads(body)

        assert len(data) == 3
        # GP counts must line up with their own timestamp (5, 6, 7), not be
        # shifted by one slot the way the duplicate-count bug produces
        # (5, 5, 6).
        gp_counts = [row[1] for row in data]
        assert gp_counts == [5, 6, 7]


class TestMapLocationEndpoint:
    def test_bbox_west_is_less_than_east(self, tmp_path):
        app, st = make_app(tmp_path / "map.db")
        st.session.add(model.Position(40.001, "N", 3.001, "W", 100.0, 0.0))
        st.session.commit()

        status, body = wsgi_get(app, "/monitor/chart/map_location")
        assert status.startswith("200")

        import re
        west, south, east, north = (
            float(x) for x in re.search(rb"bbox=([^\"&]+)", body).group(1).split(b"%2C")
        )
        assert west < east
        assert south < north

    def test_returns_200_before_first_fix(self, empty_app):
        # Regression test: this used to 500 (IndexError) because the fresh/
        # empty Position table is the normal state before the first fix.
        status, _ = wsgi_get(empty_app, "/monitor/chart/map_location")
        assert status.startswith("200")
