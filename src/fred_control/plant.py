"""Equilibrium drawing physics and assumed two-lag RK4 plant.

All arguments use SI units. Nonpositive/nonfinite states are rejected, never
silently clipped. The formulas assume equal density and circular final section.
"""

from dataclasses import dataclass
import numpy as np


def _positive_finite(value, name):
    array = np.asarray(value, dtype=float)
    if not np.all(np.isfinite(array)) or np.any(array <= 0):
        raise ValueError(f"{name} must be positive and finite in SI units")
    return array


def equilibrium_diameter(flow_m3_s, pulling_speed_m_s):
    """Return equilibrium diameter [m] from volumetric flow [m³/s], speed [m/s]."""
    flow = _positive_finite(flow_m3_s, "flow_m3_s")
    speed = _positive_finite(pulling_speed_m_s, "pulling_speed_m_s")
    with np.errstate(over="raise", invalid="raise", divide="raise", under="raise"):
        diameter = np.sqrt((4.0 / np.pi) * (flow / speed))
    return _positive_finite(diameter, "computed diameter")


def equilibrium_flow(diameter_m, pulling_speed_m_s):
    """Return equilibrium flow [m³/s] from diameter [m], linear speed [m/s]."""
    diameter = _positive_finite(diameter_m, "diameter_m")
    speed = _positive_finite(pulling_speed_m_s, "pulling_speed_m_s")
    with np.errstate(over="raise", invalid="raise", under="raise"):
        flow = (np.pi / 4.0) * diameter**2 * speed
    return _positive_finite(flow, "computed flow")


def pulling_speed_for_diameter(flow_m3_s, diameter_m):
    """Return required equilibrium pulling speed [m/s]; not a control policy."""
    flow = _positive_finite(flow_m3_s, "flow_m3_s")
    diameter = _positive_finite(diameter_m, "diameter_m")
    with np.errstate(over="raise", invalid="raise", divide="raise", under="raise"):
        speed = (4.0 / np.pi) * flow / diameter**2
    return _positive_finite(speed, "computed speed")


@dataclass(frozen=True)
class OperatingPoint:
    """A positive, scalar, illustrative equilibrium, without device calibration."""

    diameter_m: float
    pulling_speed_m_s: float

    def __post_init__(self):
        for name in ("diameter_m", "pulling_speed_m_s"):
            value = _positive_finite(getattr(self, name), name)
            if value.ndim != 0:
                raise ValueError(f"{name} must be a scalar")
            object.__setattr__(self, name, float(value))

    @property
    def flow_m3_s(self):
        return float(equilibrium_flow(self.diameter_m, self.pulling_speed_m_s))

    @property
    def sensitivity_flow(self):
        """∂d/∂Q = d0/(2Q0), units s/m²."""
        return self.diameter_m / (2.0 * self.flow_m3_s)

    @property
    def sensitivity_speed(self):
        """∂d/∂v = -d0/(2v0), units s."""
        return -self.diameter_m / (2.0 * self.pulling_speed_m_s)


def linearized_diameter(flow_m3_s, pulling_speed_m_s, point):
    """First-order Taylor approximation around an OperatingPoint, output [m].

    Reject nonphysical approximation outputs; do not use outside a local region.
    """
    flow = _positive_finite(flow_m3_s, "flow_m3_s")
    speed = _positive_finite(pulling_speed_m_s, "pulling_speed_m_s")
    diameter = (point.diameter_m + point.sensitivity_flow * (flow - point.flow_m3_s)
                + point.sensitivity_speed * (speed - point.pulling_speed_m_s))
    return _positive_finite(diameter, "linearized diameter")


@dataclass(frozen=True)
class PlantParameters:
    tau_v_s: float = 0.25
    tau_d_s: float = 2.0
    minimum_speed_m_s: float = 0.025
    maximum_speed_m_s: float = 0.1
    command_slew_m_s2: float | None = 0.05
    actuator_deadband_m_s: float = 0.0

    def __post_init__(self):
        for name in ('tau_v_s', 'tau_d_s', 'minimum_speed_m_s', 'maximum_speed_m_s'):
            value = float(_positive_finite(getattr(self, name), name))
            object.__setattr__(self, name, value)
        if self.maximum_speed_m_s <= self.minimum_speed_m_s:
            raise ValueError('Maximum speed must exceed minimum speed')
        if self.command_slew_m_s2 is not None:
            value = float(_positive_finite(self.command_slew_m_s2, 'command_slew_m_s2'))
            object.__setattr__(self, 'command_slew_m_s2', value)
        deadband = float(self.actuator_deadband_m_s)
        if not np.isfinite(deadband) or deadband < 0:
            raise ValueError('Actuator deadband must be finite and nonnegative')
        object.__setattr__(self, 'actuator_deadband_m_s', deadband)


@dataclass(frozen=True)
class PlantState:
    speed_m_s: float
    diameter_m: float

    def __post_init__(self):
        for name in ('speed_m_s', 'diameter_m'):
            value = float(_positive_finite(getattr(self, name), name))
            object.__setattr__(self, name, value)


@dataclass(frozen=True)
class LimitResult:
    requested_speed_m_s: float
    bounded_speed_m_s: float
    limited_speed_m_s: float
    saturated: bool
    rate_limited: bool


class CommandLimiter:
    def __init__(self, parameters, initial_speed_m_s):
        self.parameters = parameters
        self.previous = float(initial_speed_m_s)
        if not np.isfinite(self.previous) or not parameters.minimum_speed_m_s <= self.previous <= parameters.maximum_speed_m_s:
            raise ValueError('Initial limiter command must lie within assumed speed bounds')

    def apply(self, requested_speed_m_s, elapsed_s):
        requested, elapsed = float(requested_speed_m_s), float(elapsed_s)
        if not np.isfinite(requested) or not np.isfinite(elapsed) or elapsed < 0:
            raise ValueError('Command must be finite; elapsed time finite and nonnegative')
        p = self.parameters
        bounded = min(max(requested, p.minimum_speed_m_s), p.maximum_speed_m_s)
        limited = bounded
        if p.command_slew_m_s2 is not None:
            allowed = p.command_slew_m_s2 * elapsed
            limited = min(max(bounded, self.previous - allowed), self.previous + allowed)
        result = LimitResult(requested, bounded, limited, requested != bounded, abs(limited - bounded) > 1e-14)
        self.previous = limited
        return result


def advance_plant(state, limited_speed_m_s, flow_m3_s, dt_s, parameters):
    """One classical RK4 step with held command/flow and explicit domain checks."""
    dt = float(_positive_finite(dt_s, 'dt_s'))
    flow = float(_positive_finite(flow_m3_s, 'flow_m3_s'))
    command = float(_positive_finite(limited_speed_m_s, 'limited_speed_m_s'))
    p = parameters
    if not p.minimum_speed_m_s <= command <= p.maximum_speed_m_s:
        raise ValueError('Integrator command outside actuator bounds')

    def derivative(values):
        speed, diameter = map(float, values)
        _positive_finite([speed, diameter], 'integration state')
        error = command - speed
        # Hypothetical continuous dead zone; default zero recovers the design law.
        drive = np.sign(error)*max(abs(error)-p.actuator_deadband_m_s, 0.0) if p.actuator_deadband_m_s else error
        return np.array([drive/p.tau_v_s,
                         (float(equilibrium_diameter(flow, speed)) - diameter)/p.tau_d_s])

    x = np.array([state.speed_m_s, state.diameter_m])
    k1 = derivative(x)
    k2 = derivative(x + dt*k1/2)
    k3 = derivative(x + dt*k2/2)
    k4 = derivative(x + dt*k3)
    following = x + dt*(k1 + 2*k2 + 2*k3 + k4)/6
    next_state = PlantState(*following)
    if not p.minimum_speed_m_s - 1e-12 <= next_state.speed_m_s <= p.maximum_speed_m_s + 1e-12:
        raise ValueError('Numerical state violated actual-speed bounds; refine integration')
    return next_state
