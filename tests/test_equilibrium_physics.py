"""Independent identities and sensitivity checks for milestone 01 physics."""
import numpy as np
import pytest

from fred_control.plant import (
    OperatingPoint, equilibrium_diameter, equilibrium_flow,
    linearized_diameter, pulling_speed_for_diameter,
)


def test_unit_circle_area_case():
    # Unit speed through a unit-diameter circle requires area pi/4 per second.
    assert equilibrium_diameter(np.pi / 4, 1.0) == pytest.approx(1.0)


def test_known_conservation_and_scaling_cases():
    point = OperatingPoint(0.0005, 0.05)
    assert point.flow_m3_s == pytest.approx(9.817477042468104e-9)
    assert equilibrium_diameter(4 * point.flow_m3_s, point.pulling_speed_m_s) == pytest.approx(0.001)
    assert equilibrium_diameter(point.flow_m3_s, 4 * point.pulling_speed_m_s) == pytest.approx(0.00025)
    assert pulling_speed_for_diameter(point.flow_m3_s, 0.001) == pytest.approx(0.0125)


def test_mass_conservation_with_independent_circle_area():
    flow = np.array([1e-9, 1e-8, 3e-8])
    speed = np.array([0.02, 0.05, 0.08])
    diameter = equilibrium_diameter(flow, speed)
    recovered = np.pi * (diameter / 2)**2 * speed
    np.testing.assert_allclose(recovered, flow, rtol=1e-13, atol=0)


def test_local_derivatives_against_centered_differences():
    point = OperatingPoint(0.0005, 0.05)
    q, v = point.flow_m3_s, point.pulling_speed_m_s
    dq, dv = q * 1e-5, v * 1e-5
    fd_q = (equilibrium_diameter(q + dq, v) - equilibrium_diameter(q - dq, v)) / (2 * dq)
    fd_v = (equilibrium_diameter(q, v + dv) - equilibrium_diameter(q, v - dv)) / (2 * dv)
    assert point.sensitivity_flow == pytest.approx(float(fd_q), rel=1e-8)
    assert point.sensitivity_speed == pytest.approx(float(fd_v), rel=1e-8)
    assert point.sensitivity_flow > 0
    assert point.sensitivity_speed < 0


def test_local_linearization_error_is_second_order():
    point = OperatingPoint(0.0005, 0.05)
    def error(epsilon):
        v = point.pulling_speed_m_s * (1 + epsilon)
        return abs(float(equilibrium_diameter(point.flow_m3_s, v)
                         - linearized_diameter(point.flow_m3_s, v, point)))
    assert 3.8 < error(0.02) / error(0.01) < 4.2


def test_feasible_diameter_bound_direction():
    point = OperatingPoint(0.0005, 0.05)
    lo = equilibrium_diameter(point.flow_m3_s, 0.1)
    hi = equilibrium_diameter(point.flow_m3_s, 0.025)
    assert lo < point.diameter_m < hi


@pytest.mark.parametrize('invalid', [0, -1, np.nan, np.inf, -np.inf])
def test_reject_invalid_states_instead_of_clipping(invalid):
    for function, args in [
        (equilibrium_diameter, (invalid, 0.05)),
        (equilibrium_diameter, (1e-8, invalid)),
        (equilibrium_flow, (invalid, 0.05)),
        (equilibrium_flow, (0.0005, invalid)),
        (pulling_speed_for_diameter, (invalid, 0.0005)),
        (pulling_speed_for_diameter, (1e-8, invalid)),
        (OperatingPoint, (invalid, 0.05)),
        (OperatingPoint, (0.0005, invalid)),
    ]:
        with pytest.raises(ValueError):
            function(*args)


def test_array_member_invalidates_request():
    with pytest.raises(ValueError):
        equilibrium_diameter([1e-8, 0], 0.05)
    with pytest.raises(ValueError):
        OperatingPoint([0.0005, 0.0006], 0.05)
