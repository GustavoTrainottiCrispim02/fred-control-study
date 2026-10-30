"""Capped causal hold/model estimates; no access to evaluation truth or flow."""
from dataclasses import dataclass
import math

from .sensors import Observation
from .simulation import grid_steps


@dataclass(frozen=True)
class VirtualSensorSettings:
    diameter_scale_m: float = 0.0005
    speed_scale_m_s: float = 0.05
    tau_v_s: float = 0.25
    tau_d_s: float = 2.0
    correction_gain: float = 0.5
    maximum_prediction_age_s: float = 1.0
    control_period_s: float = 0.1
    integration_step_s: float = 0.02
    minimum_speed_m_s: float = 0.025
    maximum_speed_m_s: float = 0.1

    def __post_init__(self):
        for key, value in vars(self).items():
            if not math.isfinite(value) or value <= 0:
                raise ValueError(f'{key} must be positive and finite')
        if self.correction_gain > 1 or self.minimum_speed_m_s >= self.maximum_speed_m_s:
            raise ValueError('Need gain <=1 and ordered speed bounds')
        if not self.minimum_speed_m_s <= self.speed_scale_m_s <= self.maximum_speed_m_s:
            raise ValueError('Design speed must lie inside design bounds')
        grid_steps(self.control_period_s, self.integration_step_s, 'model step')


def advance_nominal_estimate(state, command, settings):
    """Exact first-order speed stages with RK4 diameter, held nominal flow.

    This is model computation, never a read of the simulated plant state.
    """
    p = settings
    v, d = state
    if not p.minimum_speed_m_s <= command <= p.maximum_speed_m_s:
        raise ValueError('Reconstructed command outside design bounds')
    h = p.integration_step_s
    half = command+(v-command)*math.exp(-h/(2*p.tau_v_s))
    following = command+(v-command)*math.exp(-h/p.tau_v_s)
    # Q0=pi*d0²*v0/4, so nominal draw diameter=d0*sqrt(v0/v).
    f0 = p.diameter_scale_m*math.sqrt(p.speed_scale_m_s/v)
    fh = p.diameter_scale_m*math.sqrt(p.speed_scale_m_s/half)
    f1 = p.diameter_scale_m*math.sqrt(p.speed_scale_m_s/following)
    k1 = (f0-d)/p.tau_d_s
    k2 = (fh-d-h*k1/2)/p.tau_d_s
    k3 = (fh-d-h*k2/2)/p.tau_d_s
    k4 = (f1-d-h*k3)/p.tau_d_s
    diameter = d+h*(k1+2*k2+2*k3+k4)/6
    if not all(math.isfinite(x) and x > 0 for x in (following, diameter)):
        raise ValueError('Invalid model-prediction state')
    return following, diameter


class CausalVirtualSensor:
    def __init__(self, mode, settings):
        if mode not in {'hold', 'model'}:
            raise ValueError('Unknown virtual-sensor mode')
        self.mode, self.settings = mode, settings
        self.states = {0: (settings.speed_scale_m_s, settings.diameter_scale_m)}
        self.commands = {}
        self.tick = None
        self.last_acquisition = None
        self.last_arrival = None
        self.last_value = None
        self._telemetry = {}

    def _propagate(self, state, command):
        for _ in range(grid_steps(self.settings.control_period_s, self.settings.integration_step_s, 'model steps')):
            state = advance_nominal_estimate(state, command, self.settings)
        return state

    def observe_applied_command(self, limited_speed_m_s, now_s):
        p = self.settings
        if not math.isfinite(limited_speed_m_s) or not p.minimum_speed_m_s <= limited_speed_m_s <= p.maximum_speed_m_s:
            raise ValueError('Need finite limited command inside design bounds')
        if not math.isfinite(now_s) or now_s < 0:
            raise ValueError('Invalid estimator time')
        tick = grid_steps(now_s, p.control_period_s, 'controller time')
        if self.tick is None:
            if tick != 0:
                raise ValueError('Estimator callbacks must start at time zero')
        elif tick != self.tick+1:
            raise ValueError('Estimator callback must advance one controller interval')
        if tick > 0:
            self.commands[tick-1] = float(limited_speed_m_s)
            if self.mode == 'model':
                self.states[tick] = self._propagate(self.states[tick-1], limited_speed_m_s)
        self.tick = tick

    def process(self, observation, now_s):
        p = self.settings
        if self.tick is None or not math.isclose(now_s, self.tick*p.control_period_s, abs_tol=1e-10, rel_tol=0):
            raise ValueError('Supply the causal command callback before each estimate')
        updated = False
        if observation.valid:
            a, arrival, y = observation.acquisition_time_s, observation.arrival_time_s, observation.diameter_m
            if a is None or arrival is None or y is None or not all(math.isfinite(x) for x in (a, arrival, y)) or y <= 0:
                raise ValueError('Valid estimator observation needs positive diameter/timestamps')
            if a < 0 or a > arrival+1e-12 or arrival > now_s+1e-12:
                raise ValueError('Estimator cannot use future/unarrived observations')
            acquired_tick = grid_steps(a, p.control_period_s, 'acquisition time')
            if self.last_acquisition is not None and a < self.last_acquisition-1e-12:
                raise ValueError('Estimator acquisitions moved backwards')
            if self.last_acquisition is None or a > self.last_acquisition+1e-12:
                if self.mode == 'model':
                    speed, diameter = self.states[acquired_tick]
                    self.states[acquired_tick] = (speed, diameter+p.correction_gain*(y-diameter))
                    for k in range(acquired_tick, self.tick):
                        self.states[k+1] = self._propagate(self.states[k], self.commands[k])
                self.last_acquisition, self.last_arrival, self.last_value = float(a), float(arrival), float(y)
                updated = True
        age = None if self.last_acquisition is None else now_s-self.last_acquisition
        valid = age is not None and age <= p.maximum_prediction_age_s+1e-12
        value = (self.last_value if self.mode == 'hold' else self.states[self.tick][1]) if valid else None
        output = Observation(value, bool(valid), self.last_acquisition, self.last_arrival, age, updated, observation.last_packet_valid)
        self._telemetry = {'estimate_mode': self.mode, 'estimate_m': value, 'estimate_valid': bool(valid),
                           'estimate_age_s': age, 'estimate_updated': updated,
                           'raw_observation_valid': bool(observation.valid),
                           'estimate_is_prediction': bool(valid and not observation.valid),
                           'estimate_is_measurement': False}
        return output

    def telemetry(self):
        return dict(self._telemetry)


class VirtualSensingController:
    """Feed an explicitly identified capped estimate to the unchanged PI."""
    def __init__(self, controller, mode, settings):
        self.controller = controller
        self.estimator = CausalVirtualSensor(mode, settings)

    def observe_applied_command(self, limited_speed_m_s, now_s):
        self.controller.observe_applied_command(limited_speed_m_s, now_s)
        self.estimator.observe_applied_command(limited_speed_m_s, now_s)

    def __call__(self, observation, reference_m, now_s):
        return self.controller(self.estimator.process(observation, now_s), reference_m, now_s)

    def telemetry(self):
        return {**self.controller.telemetry(), **self.estimator.telemetry()}

    def describe(self):
        from dataclasses import asdict
        return {'type': 'PI_with_capped_virtual_sensor', 'mode': self.estimator.mode,
                'settings': asdict(self.estimator.settings), 'inner_controller': self.controller.describe(),
                'source_information': 'arrived raw observations and prior limited commands only',
                'flow_in_predictor': 'nominal design flow, not actual flow',
                'timestamps': 'newest accepted raw anchor, not a new physical acquisition',
                'history': 'internal replay never revises previously published estimates or commands'}
