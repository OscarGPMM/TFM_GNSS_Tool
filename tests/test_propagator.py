"""Regression tests for the orbit-propagation subsystem
(functions_propagator.py, class_propagator.py).

Three independent, verified bugs are pinned down here (see CLAUDE.md's GNSS
domain notes once Phase 8 lands): rotation_matrix_propagation's azimuth is
wrong for any observer off the Greenwich meridian, extrapolate()'s true
anomaly uses atan instead of atan2, and its r_k/u_k/i_k harmonic-correction
terms and mean-motion term have formula bugs (currently dormant since
almanac-derived satellites never populate those coefficients, but real
ephemeris data would trigger them).
"""
import math
import types

import numpy as np
import pytest

from dop import calculate_elevation_azimuth
from variables_enviroment import Elip_mu, Elip_we, R
from functions_propagator import extrapolate, in_view_satellites, rotation_matrix, solve_kepler


def _make_sat(**kw):
    """A minimal stand-in for SatelliteAlmanacRads: extrapolate() only
    accesses attributes, so a SimpleNamespace is enough and lets us pick
    exact, hand-chosen values instead of going through the almanac-parsing
    pipeline's unit conversions."""
    defaults = dict(
        t0a=0, m0=0, a=29_600_000.0, delt_n=0, ecc=0.0, w=0.0,
        c_uc=0, c_us=0, c_rc=0, c_rs=0, i=0.0, idot=0, c_ic=0, c_is=0,
        omega0=0.0, omegaDot=0.0,
    )
    defaults.update(kw)
    return types.SimpleNamespace(**defaults)


def _correct_state_vector(sat, time_prop):
    """Reference implementation of extrapolate()'s pipeline using the
    correct formulas, reusing the app's own (unbugged) solve_kepler and
    rotation_matrix helpers rather than re-deriving them."""
    t_k = time_prop - sat.t0a
    if t_k > 302400:
        t_k -= 604800
    elif t_k < -302400:
        t_k += 604800

    anomalia_media = sat.m0 + (math.sqrt(Elip_mu / sat.a ** 3) + sat.delt_n) * t_k
    anomalia_e = solve_kepler(anomalia_media, sat.ecc)
    v_k = math.atan2(
        math.sqrt(1 - sat.ecc ** 2) * math.sin(anomalia_e),
        math.cos(anomalia_e) - sat.ecc,
    )
    u_k = sat.w + v_k + sat.c_uc * math.cos(2 * (sat.w + v_k)) + sat.c_us * math.sin(2 * (sat.w + v_k))
    r_k = sat.a * (1 - sat.ecc * math.cos(anomalia_e)) \
        + sat.c_rc * math.cos(2 * (sat.w + v_k)) + sat.c_rs * math.sin(2 * (sat.w + v_k))
    i_k = sat.i + sat.idot * t_k \
        + sat.c_ic * math.cos(2 * (sat.w + v_k)) + sat.c_is * math.sin(2 * (sat.w + v_k))
    long_k = sat.omega0 + (sat.omegaDot - Elip_we) * t_k - Elip_we * sat.t0a

    _, _, long_r3 = rotation_matrix(-long_k)
    i_r1, _, _ = rotation_matrix(-i_k)
    _, _, u_r3 = rotation_matrix(-u_k)
    return long_r3 @ i_r1 @ u_r3 @ np.array([[r_k], [0], [0]])


class TestInViewSatellitesAzimuth:
    """rotation_matrix_propagation computes elevation correctly (it doesn't
    depend on the broken axes) but azimuth is wrong for any observer not on
    the Greenwich meridian. dop.calculate_elevation_azimuth (already
    verified correct in tests/test_dop.py) is used as the independent
    reference oracle."""

    def test_azimuth_matches_reference_off_greenwich(self):
        ground_lat, ground_lon = 40.0, 10.0
        sat_lat, sat_lon, sat_alt_km = 60.0, 10.0, 20200.0

        expected_el, expected_az = calculate_elevation_azimuth(
            sat_lat, sat_lon, sat_alt_km, ground_lat, ground_lon
        )
        sat = types.SimpleNamespace(sma=R + sat_alt_km, lat=sat_lat, long=sat_lon)
        [(_, actual_el, actual_az)] = in_view_satellites(
            f"{ground_lat},{ground_lon},-90", [sat]
        )

        assert actual_el == pytest.approx(expected_el, abs=0.1)
        assert actual_az % 360 == pytest.approx(expected_az % 360, abs=0.5)

    def test_azimuth_regression_at_greenwich_meridian(self):
        # This case already works today (lon=0) - guard against the fix
        # breaking it.
        ground_lat, ground_lon = 40.0, 0.0
        sat_lat, sat_lon, sat_alt_km = 60.0, 0.0, 20200.0

        expected_el, expected_az = calculate_elevation_azimuth(
            sat_lat, sat_lon, sat_alt_km, ground_lat, ground_lon
        )
        sat = types.SimpleNamespace(sma=R + sat_alt_km, lat=sat_lat, long=sat_lon)
        [(_, actual_el, actual_az)] = in_view_satellites(
            f"{ground_lat},{ground_lon},-90", [sat]
        )

        assert actual_el == pytest.approx(expected_el, abs=0.1)
        assert actual_az % 360 == pytest.approx(expected_az % 360, abs=0.5)


class TestExtrapolateTrueAnomaly:
    """extrapolate()'s true anomaly uses atan instead of atan2, which folds
    the result into (-pi/2, pi/2) - wrong whenever cos(E)-e < 0. Isolated
    from the (separately buggy) harmonic-correction terms by zeroing them
    and using t_k=0 to mask the mean-motion bug too."""

    def test_true_anomaly_matches_atan2_reference(self):
        sat = _make_sat(t0a=0, m0=2.5, ecc=0.5)
        actual = extrapolate(sat, time_prop=0)
        expected = _correct_state_vector(sat, time_prop=0)
        assert actual == pytest.approx(expected, abs=1.0)


class TestExtrapolateHarmonicCorrections:
    """r_k/u_k/i_k's Crc/Crs/Cuc/Cus/Cic/Cis correction terms are dormant
    today (almanac-only data never sets them nonzero) but are live-wrong:
    r_k scales them by the semi-major axis by mistake, and the *_s terms use
    cos() where they should use sin(). Isolated from the true-anomaly bug by
    using near-circular eccentricity in the safe (atan-agreeing) quadrant."""

    def test_harmonic_corrections_match_icd_formula(self):
        sat = _make_sat(
            t0a=0, m0=0.3, ecc=0.01, w=0.2,
            c_rc=1000.0, c_rs=2000.0, c_uc=0.05, c_us=0.08, c_ic=0.01, c_is=0.02,
        )
        actual = extrapolate(sat, time_prop=0)
        expected = _correct_state_vector(sat, time_prop=0)
        assert actual == pytest.approx(expected, abs=1.0)


class TestExtrapolateMeanMotion:
    """Delta-n (mean motion correction) is added inside the sqrt instead of
    after it. Dormant when t_k=0; this test uses a nonzero propagation time
    to exercise it, with near-circular eccentricity to avoid the (separate)
    true-anomaly bug contaminating the result."""

    def test_mean_motion_correction_applied_after_sqrt(self):
        sat = _make_sat(t0a=0, m0=0.3, ecc=0.01, delt_n=1e-8)
        actual = extrapolate(sat, time_prop=3600)
        expected = _correct_state_vector(sat, time_prop=3600)
        assert actual == pytest.approx(expected, abs=1.0)
