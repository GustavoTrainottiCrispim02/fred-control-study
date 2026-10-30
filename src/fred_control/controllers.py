"""Command policies and normalized PI; no validated hardware controller."""
from dataclasses import dataclass
import math


@dataclass(frozen=True)
class CommandDecision:
    requested_speed_m_s: float
    held_due_to_missing: bool = False


@dataclass(frozen=True)
class ConstantCommand:
    speed_m_s: float

    def __call__(self, observation, reference_m, now_s):
        return CommandDecision(self.speed_m_s)

    def describe(self):
        return {'type': 'constant_open_loop', 'speed_m_s': self.speed_m_s}


@dataclass(frozen=True)
class ScheduledCommand:
    """Predefined (time, speed) steps: an open-loop verification input."""
    steps: tuple

    def __post_init__(self):
        steps = tuple((float(t), float(v)) for t, v in self.steps)
        if not steps or steps[0][0] != 0:
            raise ValueError('Schedule must begin at time zero')
        if not all(math.isfinite(t) and math.isfinite(v) for t, v in steps):
            raise ValueError('Schedule entries must be finite')
        if any(b[0] <= a[0] for a, b in zip(steps, steps[1:])):
            raise ValueError('Schedule times must increase strictly')
        object.__setattr__(self, 'steps', steps)

    def __call__(self, observation, reference_m, now_s):
        speed = self.steps[0][1]
        for t, value in self.steps:
            if t <= now_s + 1e-12:
                speed = value
            else:
                break
        return CommandDecision(speed)

    def describe(self):
        return {'type': 'scheduled_open_loop', 'steps_time_s_speed_m_s': self.steps}


class HoldOnMissing:
    """Hold last requested command while no fresh measurement is available.

    On recovery the wrapped policy resumes; plant-side slew limiting remains
    active. This is not an anti-windup/bumpless PI implementation.
    """
    def __init__(self, policy, initial_speed_m_s):
        if not math.isfinite(initial_speed_m_s) or initial_speed_m_s <= 0:
            raise ValueError('Initial held command must be positive/finite')
        self.policy = policy
        self.initial_speed_m_s = initial_speed_m_s
        self.last = initial_speed_m_s

    def __call__(self, observation, reference_m, now_s):
        if not observation.valid:
            return CommandDecision(self.last, True)
        decision = self.policy(observation, reference_m, now_s)
        if not isinstance(decision, CommandDecision) or not math.isfinite(decision.requested_speed_m_s):
            raise ValueError('Wrapped policy returned an invalid decision')
        self.last = decision.requested_speed_m_s
        return decision

    def describe(self):
        return {'type': 'hold_on_missing', 'initial_speed_m_s': self.initial_speed_m_s,
                'wrapped': self.policy.describe()}


@dataclass(frozen=True)
class PISettings:
    kp: float
    ki_per_s: float
    antiwindup_per_s: float = 2.0
    diameter_scale_m: float = 0.0005
    speed_scale_m_s: float = 0.05
    control_period_s: float = 0.1

    def __post_init__(self):
        for name in ('kp','ki_per_s','antiwindup_per_s','diameter_scale_m','speed_scale_m_s','control_period_s'):
            value = float(getattr(self,name))
            if not math.isfinite(value) or value < 0:
                raise ValueError(f'{name} must be finite and nonnegative')
            object.__setattr__(self,name,value)
        if min(self.diameter_scale_m,self.speed_scale_m_s,self.control_period_s) <= 0:
            raise ValueError('PI design scales and control period must be positive')
        if self.antiwindup_per_s*self.control_period_s > 1+1e-12:
            raise ValueError('Discrete tracking reset requires kaw*Tc <= 1')


class PIController:
    """Normalized PI with causal command tracking and explicit missing/recovery state.

    Only preceding limited commands are fed back; true actuator speed/flow/diameter
    are not inputs. See BASELINE_PI_PROTOCOL.md for the exact recurrence.
    """
    def __init__(self, settings):
        self.settings=settings
        self.integral=0.0
        self.previous_request=settings.speed_scale_m_s
        self.applied=settings.speed_scale_m_s
        self.last_call=None
        self.was_valid=False
        self.ever_valid=False
        self._telemetry={}

    def observe_applied_command(self, limited_speed_m_s, now_s):
        if not math.isfinite(limited_speed_m_s) or limited_speed_m_s <= 0 or not math.isfinite(now_s):
            raise ValueError('Applied command feedback must be positive/finite with a finite timestamp')
        self.applied=float(limited_speed_m_s)

    def __call__(self, observation, reference_m, now_s):
        p=self.settings
        if not math.isfinite(now_s) or now_s < 0 or not math.isfinite(reference_m) or reference_m <= 0:
            raise ValueError('Invalid PI time/reference')
        if self.last_call is not None and not math.isclose(now_s-self.last_call,p.control_period_s,rel_tol=0,abs_tol=1e-9):
            raise ValueError('PI call interval differs from declared control period')
        self.last_call=now_s
        error=None
        aw_increment=0.0
        if not observation.valid:
            phase='missing_hold'
            request=self.applied
            self.was_valid=False
        else:
            if observation.diameter_m is None or not math.isfinite(observation.diameter_m) or observation.diameter_m <= 0:
                raise ValueError('Valid PI observation must carry a positive finite diameter')
            if observation.arrival_time_s is None or observation.arrival_time_s > now_s+1e-12:
                raise ValueError('PI cannot use future/unarrived measurements')
            error=(observation.diameter_m-reference_m)/p.diameter_scale_m
            if not self.was_valid:
                phase='recovery_alignment' if self.ever_valid else 'startup_alignment'
                self.integral=self.applied/p.speed_scale_m_s-1-p.kp*error
                request=self.applied
            else:
                phase='tracking'
                aw_increment=p.control_period_s*p.antiwindup_per_s*(self.applied-self.previous_request)/p.speed_scale_m_s
                self.integral += p.control_period_s*p.ki_per_s*error + aw_increment
                request=p.speed_scale_m_s*(1+p.kp*error+self.integral)
            self.was_valid=True
            self.ever_valid=True
        self.previous_request=float(request)
        self._telemetry={'pi_phase':phase,'pi_error_normalized':error,
                         'pi_integral_normalized':self.integral,'pi_aw_increment':aw_increment,
                         'previous_applied_speed_m_s':self.applied}
        return CommandDecision(float(request),phase=='missing_hold')

    def telemetry(self):
        return dict(self._telemetry)

    def describe(self):
        from dataclasses import asdict
        return {'type':'normalized_PI','settings':asdict(self.settings),
                'initial_integral_normalized':0.0,'error_convention':'(observation-reference)/diameter_scale',
                'missing_policy':'freeze integral and hold previous limited command',
                'recovery_policy':'align integral to previous limited command, skip integration for that tick'}


class FilteredController:
    """One causal sensing wrapper; forwards command feedback to the same PI."""
    def __init__(self, controller, tau_s):
        from .sensors import CausalLowPass
        self.controller=controller
        self.filter=CausalLowPass(tau_s)

    def observe_applied_command(self, limited_speed_m_s, now_s):
        self.controller.observe_applied_command(limited_speed_m_s,now_s)

    def __call__(self, observation, reference_m, now_s):
        filtered=self.filter.process(observation,now_s)
        return self.controller(filtered,reference_m,now_s)

    def telemetry(self):
        return {**self.controller.telemetry(),**self.filter.telemetry()}

    def describe(self):
        return {'type':'PI_with_causal_low_pass','filter_tau_s':self.filter.tau_s,
                'initialization':'first fresh observation; reset on stale',
                'timestamps':'newest contributing raw acquisition/arrival, unchanged',
                'held_sample_policy':'update only for a new acquisition',
                'inner_controller':self.controller.describe()}
