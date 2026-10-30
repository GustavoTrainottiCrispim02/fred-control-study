"""Independent structural-law references, freeze guard, paired/failure semantics."""
from dataclasses import replace
from pathlib import Path
import shutil

import numpy as np
import pandas as pd
import pytest

import fred_control.evaluation as evaluation
from fred_control.plant import PlantParameters, PlantState, OperatingPoint, advance_plant
from fred_control.controllers import PIController, PISettings
from fred_control.sensors import SensorParameters
from fred_control.simulation import SimulationConfig, generate_trace, run_simulation

ROOT = Path(__file__).resolve().parents[1]


@pytest.mark.parametrize('initial,command,sign', [(0.04, 0.06, 1), (0.06, 0.04, -1)])
def test_dead_zone_constant_command_matches_independent_exponential(initial, command, sign):
    p = PlantParameters(actuator_deadband_m_s=0.0025)
    state = PlantState(initial, 0.0005)
    duration, dt = 0.8, 0.005
    for _ in range(round(duration/dt)):
        state = advance_plant(state, command, 1e-8, dt, p)
    # Outside the residual band, the target is command - sign*delta.
    target = command-sign*p.actuator_deadband_m_s
    expected = target+(initial-target)*np.exp(-duration/p.tau_v_s)
    assert state.speed_m_s == pytest.approx(expected, abs=5e-11)


def test_dead_zone_holds_inside_band_and_default_recovers_original_law():
    state = PlantState(0.05, 0.0005)
    p = PlantParameters(actuator_deadband_m_s=0.0025)
    for command in [0.048, 0.05, 0.052]:
        assert advance_plant(state, command, 1e-8, 0.02, p).speed_m_s == state.speed_m_s
    no_band = PlantParameters()
    following = advance_plant(state, 0.06, 1e-8, 0.001, no_band)
    expected = 0.06+(0.05-0.06)*np.exp(-0.001/no_band.tau_v_s)
    assert following.speed_m_s == pytest.approx(expected, abs=1e-15)


@pytest.mark.parametrize('value', [-0.01, float('inf'), float('nan')])
def test_invalid_dead_zone_is_rejected(value):
    with pytest.raises(ValueError):
        PlantParameters(actuator_deadband_m_s=value)


def test_unseen_trace_replay_and_refinement_preserve_same_physical_inputs():
    spec, point, coarse = evaluation.evaluation_inputs(ROOT)
    _, _, replay = evaluation.evaluation_inputs(ROOT)
    _, _, fine = evaluation.evaluation_inputs(ROOT, 0.01)
    assert len(coarse) == 48
    assert set(spec['seeds']).isdisjoint({3101, 3102, 3103, 4101, 4102, 4103})
    for key, (config, trace) in coarse.items():
        assert trace.digest() == replay[key][1].digest()
        finer = fine[key][1]
        np.testing.assert_array_equal(trace.flow_m3_s, finer.flow_m3_s[::2])
        for field in ['noise_m', 'bias_m', 'valid']:
            np.testing.assert_array_equal(getattr(trace, field), getattr(finer, field))
        assert config.plant.actuator_deadband_m_s == (0.0025 if key[0] == 'deadband' else 0)
    assert coarse[('nominal', 51001)][1].digest() != coarse[('nominal', 51002)][1].digest()
    c, trace = coarse[('nominal', 51001)]
    stride = round(0.5/c.dt_s)
    np.testing.assert_allclose(trace.flow_m3_s[:stride], trace.flow_m3_s[0])
    burst_c, burst = coarse[('combined_sensing', 51001)]
    t = np.arange(burst_c.sample_count)*burst_c.sensor.sample_period_s
    assert not burst.valid[(t >= 10) & (t < 11.5)].any()


def test_freeze_refuses_overwrite_and_detects_scientific_changes(tmp_path, monkeypatch):
    for name in evaluation.FROZEN_FILES:
        destination = tmp_path/name
        destination.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(ROOT/name, destination)
    monkeypatch.setattr(evaluation, '__file__', str(tmp_path/'src/fred_control/evaluation.py'))
    record = evaluation.freeze_evaluation(tmp_path)
    assert evaluation.verify_evaluation_freeze(tmp_path) == record
    with pytest.raises(FileExistsError):
        evaluation.freeze_evaluation(tmp_path)
    (tmp_path/'configs/evaluation.json').write_text('{}\n')
    with pytest.raises(ValueError, match='changed'):
        evaluation.verify_evaluation_freeze(tmp_path)


def metric_spec():
    return {'metric_window_s': [0, 4], 'tolerance_ratio': 0.02,
            'regulation_failure_outside_fraction_gt': 0.25, 'feedback_failure_no_fresh_fraction_gt': 0.2,
            'constraint_numerical_tolerance': 1e-12, 'duration_s': 4, 'control_period_s': 0.1}


def metric_result():
    point = OperatingPoint(0.0005, 0.05)
    c = SimulationConfig(4, 0.02, 0.1, 0.0005, PlantState(0.05, 0.0005), PlantParameters(), SensorParameters())
    trace = generate_trace(c, point.flow_m3_s)
    return point, run_simulation(c, trace, PIController(PISettings(0.5, 0.125)))


def test_failure_categories_thresholds_and_command_constraints_are_distinct():
    point, result = metric_result()
    # Exactly one second outside on a uniform grid: 25% must pass.
    result.state_log.loc[result.state_log.time_s < 1, 'true_diameter_m'] = 0.00052
    row = evaluation.evaluation_metrics(result, metric_spec(), point)
    assert row['out_of_tolerance_fraction'] == pytest.approx(0.25)
    assert not row['regulation_criterion_failed'] and row['failed_runs'] == 0
    result.state_log.loc[50, 'true_diameter_m'] = 0.00052
    assert evaluation.evaluation_metrics(result, metric_spec(), point)['regulation_criterion_failed']
    result.state_log.loc[70, 'limited_speed_m_s'] = 0.12
    row = evaluation.evaluation_metrics(result, metric_spec(), point)
    assert row['constraint_violation_count'] >= 1
    assert row['regulation_criterion_failed'] is None and not row['failed_runs']
    result.manifest['status'] = 'failed'
    row = evaluation.evaluation_metrics(result, metric_spec(), point)
    assert row['failed_runs'] == 1 and row['tracking_rmse_m'] is None
    assert row['feedback_criterion_failed'] is None


def test_pairing_retains_regulation_failures_but_does_not_average_numeric_survivors():
    rows = []
    for seed in [1, 2]:
        for label in ['PI', 'filtered_PI']:
            rows.append({'scenario': 's', 'seed': seed, 'policy': label, 'failed_runs': 0,
                         'constraint_violation_count': 0, 'regulation_criterion_failed': True,
                         'feedback_criterion_failed': False, 'tracking_rmse_m': (3 if label == 'PI' else 2)*1e-5,
                         'out_of_tolerance_fraction': 0.5, 'limited_command_movement_m_s': 0.01,
                         'no_fresh_control_fraction': 0, 'saturation_fraction': 0})
    spec = {'scenarios': [{'name': 's'}], 'seeds': [1, 2]}
    primary = pd.DataFrame(rows)
    paired, summary = evaluation.aggregate_evaluation(primary, spec)
    assert paired.pair_eligible.all()  # poor regulation is retained, never excluded
    assert summary.PI_regulation_criterion_failed_count.iloc[0] == 2
    assert summary.tracking_rmse_m_difference_mean.iloc[0] == pytest.approx(-1e-5)
    primary.loc[3, 'failed_runs'] = 1
    primary.loc[3, 'tracking_rmse_m'] = None
    paired, summary = evaluation.aggregate_evaluation(primary, spec)
    assert paired.pair_eligible.sum() == 1
    assert pd.isna(summary.tracking_rmse_m_difference_mean.iloc[0])
    assert pd.isna(summary.PI_tracking_rmse_m_mean.iloc[0])
    assert summary.filtered_PI_failed_runs_count.iloc[0] == 1


def test_injected_invalid_flow_retains_partial_logs_and_null_metrics():
    point = OperatingPoint(0.0005, 0.05)
    c = SimulationConfig(4, 0.02, 0.1, point.diameter_m, PlantState(0.05, point.diameter_m), PlantParameters(), SensorParameters())
    trace = generate_trace(c, point.flow_m3_s)
    flow = trace.flow_m3_s.copy()
    flow[50] = -point.flow_m3_s
    result = run_simulation(c, replace(trace, flow_m3_s=flow), PIController(PISettings(0.5, 0.125)))
    row = evaluation.evaluation_metrics(result, metric_spec(), point)
    assert result.manifest['status'] == 'failed' and result.manifest['failure_time_s'] == 1
    assert len(result.state_log) == 51 and row['failed_runs'] == 1
    assert row['tracking_rmse_m'] is None and row['regulation_criterion_failed'] is None
    assert row['constraint_violation_count'] == 1
