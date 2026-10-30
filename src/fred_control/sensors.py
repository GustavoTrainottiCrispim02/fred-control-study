"""Causal measurement packets and acquisition-age freshness, without plant access."""
from dataclasses import dataclass
import math


@dataclass(frozen=True)
class SensorParameters:
    sample_period_s: float = 0.1
    processing_delay_s: float = 0.2
    stale_after_s: float = 0.4
    noise_std_m: float = 0.0
    bias_m: float = 0.0
    dropout_probability: float = 0.0

    def __post_init__(self):
        for name in ('sample_period_s', 'processing_delay_s', 'stale_after_s', 'noise_std_m', 'bias_m', 'dropout_probability'):
            value = float(getattr(self, name))
            if not math.isfinite(value):
                raise ValueError(f'{name} must be finite')
            object.__setattr__(self, name, value)
        if self.sample_period_s <= 0 or min(self.processing_delay_s, self.stale_after_s, self.noise_std_m) < 0:
            raise ValueError('Periods must be positive and delay/freshness/noise nonnegative')
        if not 0 <= self.dropout_probability <= 1:
            raise ValueError('dropout_probability must lie in [0,1]')


@dataclass(frozen=True)
class Measurement:
    sequence: int
    acquisition_time_s: float
    arrival_time_s: float
    diameter_m: float | None
    valid: bool
    reason: str = ''

    def __post_init__(self):
        if self.sequence < 0 or not all(math.isfinite(x) for x in (self.acquisition_time_s, self.arrival_time_s)):
            raise ValueError('Invalid measurement identity/timestamps')
        if self.acquisition_time_s < 0 or self.arrival_time_s < self.acquisition_time_s:
            raise ValueError('A measurement cannot arrive before acquisition')
        if self.valid:
            if self.diameter_m is None or not math.isfinite(self.diameter_m) or self.diameter_m <= 0:
                raise ValueError('A valid diameter must be positive and finite')
        elif self.diameter_m is not None:
            raise ValueError('Invalid packets must carry None, not a numeric diameter')


@dataclass(frozen=True)
class Observation:
    diameter_m: float | None
    valid: bool
    acquisition_time_s: float | None
    arrival_time_s: float | None
    age_s: float | None
    new_valid_measurement: bool
    last_packet_valid: bool | None


class SensorBuffer:
    def __init__(self, stale_after_s):
        if not math.isfinite(stale_after_s) or stale_after_s < 0:
            raise ValueError('stale_after_s must be finite and nonnegative')
        self.stale_after_s = stale_after_s
        self.latest_valid = None
        self.last_packet_valid = None
        self.consumed_sequence = None

    def receive(self, packet, now_s):
        if not math.isfinite(now_s):
            raise ValueError('Current time must be finite')
        if packet.arrival_time_s > now_s + 1e-12:
            raise ValueError('Future measurement delivered before arrival')
        self.last_packet_valid = packet.valid
        if packet.valid and (self.latest_valid is None or packet.sequence > self.latest_valid.sequence):
            self.latest_valid = packet

    def observation(self, now_s, consume=False):
        if not math.isfinite(now_s):
            raise ValueError('Current time must be finite')
        p = self.latest_valid
        if p is None:
            return Observation(None, False, None, None, None, False, self.last_packet_valid)
        age = now_s - p.acquisition_time_s
        if age < -1e-12:
            raise ValueError('Observation cannot precede acquisition')
        fresh = age <= self.stale_after_s + 1e-12
        new = fresh and p.sequence != self.consumed_sequence
        result = Observation(p.diameter_m if fresh else None, fresh,
                             p.acquisition_time_s, p.arrival_time_s, age, new, self.last_packet_valid)
        if consume and fresh:
            self.consumed_sequence = p.sequence
        return result


class CausalLowPass:
    """EMA on newly available acquisitions, with raw timestamps and stale reset.

    State is not iterated on duplicate held measurements. Only current/past
    observations are accepted. First fresh observation after reset passes through.
    """
    def __init__(self, tau_s):
        self.tau_s=float(tau_s)
        if not math.isfinite(self.tau_s) or self.tau_s < 0:
            raise ValueError('Filter time constant must be finite and nonnegative')
        self.value=None
        self.last_acquisition=None
        self.last_now=None
        self._telemetry={}

    def process(self, observation, now_s):
        from dataclasses import replace
        if not math.isfinite(now_s) or (self.last_now is not None and now_s < self.last_now-1e-12):
            raise ValueError('Filter call time must be finite and nondecreasing')
        self.last_now=now_s
        updated=False;reset=False
        if not observation.valid:
            self.value=None;self.last_acquisition=None
            result=observation
        else:
            y=observation.diameter_m
            acquired,arrived=observation.acquisition_time_s,observation.arrival_time_s
            if y is None or not math.isfinite(y) or y<=0 or acquired is None or arrived is None:
                raise ValueError('Fresh filter input needs positive finite value and timestamps')
            if not math.isfinite(acquired) or not math.isfinite(arrived) or acquired>arrived+1e-12 or arrived>now_s+1e-12:
                raise ValueError('Filter cannot use a future/unarrived measurement')
            if self.last_acquisition is None:
                self.value=float(y);self.last_acquisition=acquired
                updated=True;reset=True
            elif acquired < self.last_acquisition-1e-12:
                raise ValueError('Filter acquisition order moved backwards')
            elif acquired > self.last_acquisition+1e-12:
                delta=acquired-self.last_acquisition
                if self.tau_s==0:
                    self.value=float(y)
                else:
                    weight=-math.expm1(-delta/self.tau_s)
                    self.value += weight*(y-self.value)
                self.last_acquisition=acquired
                updated=True
            result=replace(observation,diameter_m=self.value)
        self._telemetry={'raw_observation_m':observation.diameter_m,
                         'filtered_observation_m':result.diameter_m,
                         'filter_updated':updated,'filter_initialized':reset,
                         'filter_tau_s':self.tau_s}
        return result

    def telemetry(self):
        return dict(self._telemetry)


def low_pass_characteristics(tau_s,sample_period_s):
    """Fixed-rate pole, low-frequency group delay and IID white variance ratio."""
    tau,h=float(tau_s),float(sample_period_s)
    if not math.isfinite(tau) or tau<0 or not math.isfinite(h) or h<=0:
        raise ValueError('Need nonnegative finite tau and positive finite sample period')
    if tau==0:
        return {'tau_s':0.0,'alpha':0.0,'group_delay_s':0.0,'white_variance_ratio':1.0}
    alpha=math.exp(-h/tau)
    one_minus=-math.expm1(-h/tau)
    return {'tau_s':tau,'alpha':alpha,'group_delay_s':h*alpha/one_minus,
            'white_variance_ratio':one_minus/(1+alpha)}
