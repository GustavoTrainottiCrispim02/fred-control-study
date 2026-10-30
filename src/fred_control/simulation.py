"""Grid-aligned simulation with explicit acquisition/arrival/command event order."""
from dataclasses import asdict, dataclass, field
from datetime import datetime, timezone
import hashlib
import json
import math
import platform
from pathlib import Path
from time import perf_counter

import numpy as np
import pandas as pd

from .plant import (PlantParameters, PlantState, CommandLimiter, LimitResult, advance_plant)
from .sensors import SensorParameters, Measurement, SensorBuffer
from .controllers import CommandDecision


@dataclass(frozen=True)
class SimulationConfig:
    duration_s: float
    dt_s: float
    control_period_s: float
    reference_m: float
    initial_state: PlantState
    plant: PlantParameters
    sensor: SensorParameters

    def __post_init__(self):
        for name in ('duration_s', 'dt_s', 'control_period_s', 'reference_m'):
            value = float(getattr(self, name))
            if not math.isfinite(value) or value <= 0:
                raise ValueError(f'{name} must be positive and finite')
            object.__setattr__(self, name, value)
        for name, value in [('duration', self.duration_s), ('control period', self.control_period_s),
                            ('sensor period', self.sensor.sample_period_s), ('processing delay', self.sensor.processing_delay_s)]:
            grid_steps(value, self.dt_s, name)
        if self.control_period_s < self.dt_s or self.sensor.sample_period_s < self.dt_s:
            raise ValueError('Sampling/control periods must be at least dt')
        p = self.plant
        if not p.minimum_speed_m_s <= self.initial_state.speed_m_s <= p.maximum_speed_m_s:
            raise ValueError('Initial actual speed outside assumed bounds')

    @property
    def intervals(self):
        return grid_steps(self.duration_s, self.dt_s, 'duration')

    @property
    def sample_count(self):
        return self.intervals // grid_steps(self.sensor.sample_period_s, self.dt_s, 'sample period') + 1


def grid_steps(value_s, dt_s, label):
    ratio = value_s / dt_s
    nearest = round(ratio)
    if nearest < 0 or (value_s > 0 and nearest == 0) or not math.isclose(ratio, nearest, rel_tol=0, abs_tol=1e-9):
        raise ValueError(f'{label} must be an integer multiple of dt; no implicit rounding')
    return int(nearest)


@dataclass(frozen=True)
class ExogenousTrace:
    flow_m3_s: np.ndarray
    noise_m: np.ndarray
    bias_m: np.ndarray
    valid: np.ndarray
    seed_streams: dict

    def __post_init__(self):
        for name in ('flow_m3_s', 'noise_m', 'bias_m', 'valid'):
            value = np.array(getattr(self, name), dtype=bool if name == 'valid' else float, copy=True)
            if value.ndim != 1:
                raise ValueError(f'{name} trace must be one-dimensional')
            if name in ('noise_m', 'bias_m') and not np.all(np.isfinite(value)):
                raise ValueError(f'{name} trace must be finite')
            value.setflags(write=False)
            object.__setattr__(self, name, value)
        object.__setattr__(self, 'seed_streams', dict(self.seed_streams))

    def digest(self):
        h = hashlib.sha256()
        for name in ('flow_m3_s', 'noise_m', 'bias_m', 'valid'):
            a = getattr(self, name)
            h.update(name.encode())
            h.update(str((a.shape, a.dtype.str)).encode())
            h.update(a.tobytes())
        h.update(json.dumps(self.seed_streams, sort_keys=True).encode())
        return h.hexdigest()


def generate_trace(config, nominal_flow_m3_s, seed=0, flow_relative_std=0.0):
    """Pre-generate named independent streams; no drawing inside the event loop.

    Gaussian flow perturbations are not clipped. Invalid flow fails during a run.
    """
    if not isinstance(seed, (int, np.integer)) or seed < 0:
        raise ValueError('seed must be a nonnegative integer')
    if not math.isfinite(flow_relative_std) or flow_relative_std < 0:
        raise ValueError('flow_relative_std must be finite and nonnegative')
    if not math.isfinite(nominal_flow_m3_s) or nominal_flow_m3_s <= 0:
        raise ValueError('nominal flow must be positive/finite')
    streams = {name: {'seed': int(seed), 'spawn_key': [key]} for name, key in [('noise', 0), ('dropouts', 1), ('flow', 2)]}
    rngs = {name: np.random.Generator(np.random.PCG64(np.random.SeedSequence(seed, spawn_key=tuple(spec['spawn_key']))))
            for name, spec in streams.items()}
    s = config.sensor
    noise = rngs['noise'].normal(0, s.noise_std_m, config.sample_count)
    valid = rngs['dropouts'].random(config.sample_count) >= s.dropout_probability
    flow = nominal_flow_m3_s*(1 + flow_relative_std*rngs['flow'].standard_normal(config.intervals + 1))
    return ExogenousTrace(flow, noise, np.full(config.sample_count, s.bias_m), valid, streams)


@dataclass
class SimulationResult:
    state_log: pd.DataFrame
    measurement_log: pd.DataFrame
    manifest: dict
    controller_log: pd.DataFrame = field(default_factory=pd.DataFrame)


def run_simulation(config, trace, policy, run_id='verification', scenario='unspecified', study_stage='verification'):
    """Use a fresh policy object for each run; stateful policies are not reset here."""
    if len(trace.flow_m3_s) != config.intervals + 1 or any(len(getattr(trace, name)) != config.sample_count for name in ('noise_m', 'bias_m', 'valid')):
        raise ValueError('Trace dimensions do not match the configured physical grid')
    start = perf_counter()
    n, dt = config.intervals, config.dt_s
    acquisition_stride = grid_steps(config.sensor.sample_period_s, dt, 'sensor period')
    control_stride = grid_steps(config.control_period_s, dt, 'control period')
    delay_steps = grid_steps(config.sensor.processing_delay_s, dt, 'processing delay')
    state = config.initial_state
    limiter = CommandLimiter(config.plant, state.speed_m_s)
    buffer = SensorBuffer(config.sensor.stale_after_s)
    raw = state.speed_m_s
    limited = LimitResult(raw, raw, raw, False, False)
    held_due_to_missing = False
    pending, rows, packets, control_rows = {}, [], [], []
    status, failure_reason, failure_time = 'success', None, None
    for k in range(n + 1):
        time_s = k*dt
        control_tick = k < n and k % control_stride == 0
        if k % acquisition_stride == 0:
            j = k // acquisition_stride
            reading = state.diameter_m + trace.bias_m[j] + trace.noise_m[j]
            valid = bool(trace.valid[j]) and math.isfinite(reading) and reading > 0
            reason = '' if valid else ('dropout' if not trace.valid[j] else 'nonpositive_or_nonfinite_measurement')
            packet = Measurement(j, time_s, (k + delay_steps)*dt,
                                 float(reading) if valid else None, valid, reason)
            packet_row = asdict(packet)
            packet_row['delivered_in_run'] = False
            packet_row['simulated'] = True
            packets.append(packet_row)
            pending.setdefault(k + delay_steps, []).append((packet, packet_row))
        for packet, packet_row in pending.pop(k, []):
            buffer.receive(packet, time_s)
            packet_row['delivered_in_run'] = True
        observation = buffer.observation(time_s, consume=control_tick)
        row = {'time_s': time_s, 'true_diameter_m': state.diameter_m,
               'actual_speed_m_s': state.speed_m_s, 'flow_m3_s': float(trace.flow_m3_s[k]),
               'reference_m': config.reference_m, 'control_tick': control_tick,
               'applies_to_following_interval': k < n,
               'observed_diameter_m': observation.diameter_m, 'observation_valid': observation.valid,
               'measurement_acquisition_time_s': observation.acquisition_time_s,
               'measurement_arrival_time_s': observation.arrival_time_s, 'measurement_age_s': observation.age_s,
               'new_valid_measurement': observation.new_valid_measurement,
               'last_packet_valid': observation.last_packet_valid, 'failure_reason': None, 'simulated': True}
        try:
            if control_tick:
                if hasattr(policy, 'observe_applied_command'):
                    policy.observe_applied_command(limited.limited_speed_m_s, time_s)
                decision = policy(observation, config.reference_m, time_s)
                if not isinstance(decision, CommandDecision):
                    raise ValueError('Policy must return CommandDecision')
                raw = float(decision.requested_speed_m_s)
                if not math.isfinite(raw):
                    raise ValueError('Policy returned nonfinite command')
                held_due_to_missing = bool(decision.held_due_to_missing)
                diagnostic = policy.telemetry() if hasattr(policy, 'telemetry') else {}
                control_rows.append({'time_s':time_s,'requested_speed_m_s':raw,
                                     'observation_valid':observation.valid,
                                     'held_due_to_missing':held_due_to_missing,
                                     'simulated':True,**diagnostic})
            if k < n:
                limited = limiter.apply(raw, 0.0 if k == 0 else dt)
            row.update({'requested_speed_m_s': raw, 'bounded_speed_m_s': limited.bounded_speed_m_s,
                        'limited_speed_m_s': limited.limited_speed_m_s,
                        'command_saturated': limited.saturated if k < n else False,
                        'command_rate_limited': limited.rate_limited if k < n else False,
                        'held_due_to_missing': held_due_to_missing})
            rows.append(row)
            if k < n:
                state = advance_plant(state, limited.limited_speed_m_s, trace.flow_m3_s[k], dt, config.plant)
        except (ValueError, FloatingPointError, OverflowError) as error:
            status, failure_reason, failure_time = 'failed', f'{type(error).__name__}: {error}', time_s
            row['failure_reason'] = failure_reason
            if not rows or rows[-1] is not row:
                row.update({'requested_speed_m_s': raw, 'bounded_speed_m_s': limited.bounded_speed_m_s,
                            'limited_speed_m_s': limited.limited_speed_m_s, 'command_saturated': limited.saturated,
                            'command_rate_limited': limited.rate_limited, 'held_due_to_missing': held_due_to_missing})
                rows.append(row)
            break
    code_files = ['plant.py', 'sensors.py', 'controllers.py', 'simulation.py']
    code_hashes = {name: hashlib.sha256(Path(__file__).with_name(name).read_bytes()).hexdigest() for name in code_files}
    config_dict = asdict(config)
    policy_dict = _json_safe(policy.describe())
    identity = json.dumps({'config': config_dict, 'trace': trace.digest(), 'policy': policy_dict, 'code': code_hashes}, sort_keys=True, allow_nan=False)
    manifest = {'run_id': str(run_id), 'scenario': str(scenario), 'simulated': True,
                'status': status, 'failure_reason': failure_reason, 'failure_time_s': failure_time,
                'study_stage': str(study_stage),
                'config': config_dict, 'policy': policy_dict, 'seed_streams': trace.seed_streams,
                'trace_sha256': trace.digest(), 'code_sha256': code_hashes,
                'run_definition_sha256': hashlib.sha256(identity.encode()).hexdigest(),
                'integration_method': 'classical RK4, held inputs per base interval',
                'environment': {'python': platform.python_version(), 'platform': platform.platform(),
                                'numpy': np.__version__, 'pandas': pd.__version__},
                'recorded_at_utc': datetime.now(timezone.utc).isoformat(), 'runtime_s': perf_counter() - start,
                'scope': 'uncalibrated assumed-model run; no physical validation'}
    measurements = pd.DataFrame(packets)
    return SimulationResult(pd.DataFrame(rows), measurements, manifest, pd.DataFrame(control_rows))


def _json_safe(value):
    """Retain malformed numeric policy settings as explicit strings in failure manifests."""
    if isinstance(value, (float, np.floating)) and not np.isfinite(value):
        return str(value)
    if isinstance(value, dict):
        return {str(k): _json_safe(v) for k, v in value.items()}
    if isinstance(value, (tuple, list)):
        return [_json_safe(v) for v in value]
    if isinstance(value, np.generic):
        return value.item()
    return value


def save_simulation_result(result, trace, directory):
    """Save small explicitly simulated verification outputs and replay inputs."""
    directory = Path(directory)
    directory.mkdir(parents=True, exist_ok=True)
    result.state_log.to_csv(directory / 'simulated_state_log.csv', index=False)
    result.measurement_log.to_csv(directory / 'simulated_measurement_log.csv', index=False)
    result.controller_log.to_csv(directory / 'simulated_controller_log.csv', index=False)
    (directory / 'simulated_run_manifest.json').write_text(json.dumps(result.manifest, indent=2, allow_nan=False) + '\n')
    np.savez_compressed(directory / 'simulated_exogenous_trace.npz', flow_m3_s=trace.flow_m3_s,
                        noise_m=trace.noise_m, bias_m=trace.bias_m, valid=trace.valid)
