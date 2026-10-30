"""Independent estimator timing, analytic propagation and information checks."""
from dataclasses import replace
from pathlib import Path
import math
import shutil

import numpy as np
import pandas as pd
import pytest
from scipy.integrate import quad

from fred_control.sensors import Observation, SensorParameters
from fred_control.controllers import ConstantCommand
from fred_control.plant import PlantParameters, PlantState, OperatingPoint
from fred_control.simulation import SimulationConfig, generate_trace, run_simulation
from fred_control.virtual_sensor import VirtualSensorSettings, CausalVirtualSensor, advance_nominal_estimate
import fred_control.virtual_experiments as experiments

ROOT = Path(__file__).resolve().parents[1]


def obs(value=0.0005, acquired=0, arrived=0, valid=True, new=True):
    return Observation(value if valid else None, valid, acquired, arrived, arrived-acquired, new, valid)


def tick(estimator, t, observation, command=0.05):
    estimator.observe_applied_command(command, t)
    return estimator.process(observation, t)


def test_delayed_anchor_correction_matches_hand_exponential_and_ignores_duplicates():
    p = VirtualSensorSettings()
    estimator = CausalVirtualSensor('model', p)
    assert not tick(estimator, 0, obs(valid=False)).valid
    tick(estimator, 0.1, obs(valid=False))
    first = tick(estimator, 0.2, obs(0.0006, 0, 0.2))
    expected = 0.0005+0.5*0.0001*math.exp(-0.2/2)
    assert first.diameter_m == pytest.approx(expected, abs=1e-14)
    later = tick(estimator, 0.3, obs(0.0006, 0, 0.2, new=False))
    assert later.diameter_m == pytest.approx(0.0005+0.5*0.0001*math.exp(-0.3/2), abs=1e-14)
    assert not estimator.telemetry()['estimate_updated']
    assert first.diameter_m == pytest.approx(expected, abs=1e-14)  # issued output immutable


def test_nominal_model_propagation_matches_independent_quadrature_reference():
    p = VirtualSensorSettings()
    initial = (0.05, 0.0005)
    state = initial
    command, duration = 0.06, 0.8
    for _ in range(round(duration/p.integration_step_s)):
        state = advance_nominal_estimate(state, command, p)
    v = lambda t: command+(initial[0]-command)*math.exp(-t/p.tau_v_s)
    forcing = lambda t: math.exp(-(duration-t)/p.tau_d_s)*p.diameter_scale_m*math.sqrt(p.speed_scale_m_s/v(t))/p.tau_d_s
    expected_d = initial[1]*math.exp(-duration/p.tau_d_s)+quad(forcing, 0, duration, epsabs=1e-15)[0]
    assert state[0] == pytest.approx(v(duration), abs=1e-15)
    assert state[1] == pytest.approx(expected_d, abs=1e-12)


@pytest.mark.parametrize('mode', ['hold', 'model'])
def test_prediction_cap_is_anchor_age_inclusive_and_recovery_requires_fresh_anchor(mode):
    estimator = CausalVirtualSensor(mode, VirtualSensorSettings())
    first = tick(estimator, 0, obs(0.0006))
    for k in range(1, 12):
        result = tick(estimator, k*0.1, obs(valid=False))
        assert result.valid == (k <= 10)
        if k <= 10:
            assert result.acquisition_time_s == 0 and result.arrival_time_s == 0
            assert result.age_s == pytest.approx(k*0.1)
            assert estimator.telemetry()['estimate_is_prediction']
    restored = tick(estimator, 1.2, obs(0.00055, 1, 1.2))
    assert restored.valid and restored.acquisition_time_s == 1
    assert estimator.telemetry()['estimate_updated']
    assert first.valid


@pytest.mark.parametrize('kwargs', [{'correction_gain': 1.1}, {'maximum_prediction_age_s': -1}, {'tau_v_s': float('nan')}])
def test_invalid_virtual_settings_rejected(kwargs):
    with pytest.raises(ValueError):
        VirtualSensorSettings(**kwargs)


def test_future_unaligned_and_out_of_order_acquisitions_rejected():
    estimator = CausalVirtualSensor('model', VirtualSensorSettings())
    estimator.observe_applied_command(0.05, 0)
    with pytest.raises(ValueError, match='future'):
        estimator.process(obs(arrived=0.2), 0)
    estimator.process(obs(), 0)
    estimator.observe_applied_command(0.05, 0.1)
    with pytest.raises(ValueError, match='integer multiple'):
        estimator.process(obs(acquired=0.03, arrived=0.1), 0.1)
    estimator.process(obs(acquired=0.1, arrived=0.1), 0.1)
    estimator.observe_applied_command(0.05, 0.2)
    with pytest.raises(ValueError, match='backwards'):
        estimator.process(obs(acquired=0, arrived=0.2), 0.2)


def make_result(flow_shift=False):
    p = OperatingPoint(0.0005, 0.05)
    c = SimulationConfig(2, 0.02, 0.1, p.diameter_m, PlantState(0.05, p.diameter_m), PlantParameters(), SensorParameters())
    trace = generate_trace(c, p.flow_m3_s, seed=6601)
    valid = trace.valid.copy();valid[1:] = False
    flow = trace.flow_m3_s.copy()
    if flow_shift:
        flow[20:] *= 1.2
    return run_simulation(c, replace(trace, flow_m3_s=flow, valid=valid), ConstantCommand(0.05))


def test_replay_ignores_truth_and_future_outputs_cannot_change_published_prefix():
    result = make_result()
    settings = VirtualSensorSettings()
    original = experiments.replay_estimator(result, 'model', settings)
    changed = replace(result, state_log=result.state_log.copy())
    changed.state_log['true_diameter_m'] *= 10
    changed.state_log['actual_speed_m_s'] *= 2
    changed.state_log['flow_m3_s'] *= 3
    pd.testing.assert_frame_equal(original, experiments.replay_estimator(changed, 'model', settings))
    changed.state_log.loc[changed.state_log.time_s > 1, 'observed_diameter_m'] = 0.0009
    changed.state_log.loc[changed.state_log.time_s > 1, 'observation_valid'] = True
    changed.state_log.loc[changed.state_log.time_s > 1, 'measurement_acquisition_time_s'] = 1.0
    changed.state_log.loc[changed.state_log.time_s > 1, 'measurement_arrival_time_s'] = 1.1
    later = experiments.replay_estimator(changed, 'model', settings)
    pd.testing.assert_frame_equal(original[original.time_s <= 1], later[later.time_s <= 1])


def test_unobserved_flow_change_can_change_truth_without_changing_outage_estimates():
    a, b = make_result(), make_result(flow_shift=True)
    settings = VirtualSensorSettings()
    for mode in ['hold', 'model']:
        pd.testing.assert_frame_equal(experiments.replay_estimator(a, mode, settings), experiments.replay_estimator(b, mode, settings))
    assert abs(a.state_log.true_diameter_m.iloc[50]-b.state_log.true_diameter_m.iloc[50]) > 1e-5


def test_probe_zero_coverage_is_undefined_error_and_failed_prefix_is_retained():
    spec, base, point, settings, cases = experiments.virtual_inputs(ROOT)
    config, trace = cases[('over_age', 6301)]
    result = run_simulation(config, trace, experiments.probe_policy(spec, point, config.duration_s))
    hold, model = [experiments.replay_estimator(result, mode, settings) for mode in ['hold', 'model']]
    scored = experiments.score_probe(result, hold, model, spec, base, point)
    assert scored['probe_complete'] and scored['common_coverage_fraction'] == 0
    assert scored['hold_estimation_rmse_m'] is None and scored['estimation_rmse_difference_m'] is None
    result.manifest['status'] = 'failed'
    scored = experiments.score_probe(result, hold, model, spec, base, point)
    assert not scored['probe_complete'] and scored['common_coverage_fraction'] is None


def test_extension_trace_streams_are_replayable_and_seeds_are_disjoint():
    spec, base, point, settings, cases = experiments.virtual_inputs(ROOT)
    _, _, _, _, replay = experiments.virtual_inputs(ROOT)
    assert len(cases) == 24 and set(spec['seeds']).isdisjoint(base['seeds']+spec['development']['seeds'])
    for key, (_, trace) in cases.items():
        assert trace.digest() == replay[key][1].digest()
    assert cases[('mismatch', 6301)][0].plant.actuator_deadband_m_s == 0.0025
    assert settings.tau_v_s == 0.25 and settings.tau_d_s == 2  # design, not override


def test_extension_freeze_guard_does_not_overwrite_or_hide_modifications(tmp_path, monkeypatch):
    for name in experiments.EXTENSION_FILES:
        p = tmp_path/name;p.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(ROOT/name, p)
    monkeypatch.setattr(experiments, 'verify_evaluation_freeze', lambda root: None)
    monkeypatch.setattr(experiments, '__file__', str(tmp_path/'src/fred_control/virtual_experiments.py'))
    record = experiments.freeze_virtual_sensor(tmp_path)
    assert experiments.verify_virtual_sensor_freeze(tmp_path) == record
    with pytest.raises(FileExistsError):
        experiments.freeze_virtual_sensor(tmp_path)
    (tmp_path/'configs/virtual_sensor.json').write_text('{}')
    with pytest.raises(ValueError, match='changed'):
        experiments.verify_virtual_sensor_freeze(tmp_path)
