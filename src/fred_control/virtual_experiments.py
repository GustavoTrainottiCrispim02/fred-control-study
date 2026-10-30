"""Separate fixed-design probe and downstream virtual-sensor comparisons."""
from dataclasses import replace
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
from time import perf_counter

import numpy as np
import pandas as pd

from .controllers import PIController, PISettings, ScheduledCommand
from .plant import OperatingPoint, PlantParameters, PlantState
from .sensors import SensorParameters, Observation
from .simulation import SimulationConfig, generate_trace, run_simulation, grid_steps
from .evaluation import verify_evaluation_freeze, evaluation_metrics
from .virtual_sensor import VirtualSensorSettings, CausalVirtualSensor, VirtualSensingController


EXTENSION_FILES = ('configs/virtual_sensor.json', 'docs/VIRTUAL_SENSOR_PROTOCOL.md',
                   'src/fred_control/virtual_sensor.py', 'src/fred_control/virtual_experiments.py',
                   'configs/evaluation_freeze.json')


def digest(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def freeze_virtual_sensor(root):
    root = Path(root)
    verify_evaluation_freeze(root)
    record = {'protocol_version': 1, 'frozen_at_utc': datetime.now(timezone.utc).isoformat(),
              'files': {name: digest(root/name) for name in EXTENSION_FILES},
              'scope': 'optional 06 fixed design; original 05 remains unchanged'}
    with (root/'configs/virtual_sensor_freeze.json').open('x') as handle:
        handle.write(json.dumps(record, indent=2)+'\n')
    return record


def verify_virtual_sensor_freeze(root):
    root = Path(root)
    verify_evaluation_freeze(root)
    record = json.loads((root/'configs/virtual_sensor_freeze.json').read_text())
    if set(record['files']) != set(EXTENSION_FILES) or any(digest(root/name) != value for name, value in record['files'].items()):
        raise ValueError('Frozen extension files changed; disclose an amendment, do not overwrite the freeze')
    if Path(__file__).resolve() != (root/'src/fred_control/virtual_experiments.py').resolve():
        raise ValueError('Virtual-sensor import comes from another checkout')
    return record


def virtual_inputs(root, development=False):
    root = Path(root)
    spec = json.loads((root/'configs/virtual_sensor.json').read_text())
    base = json.loads((root/'configs/evaluation.json').read_text())
    point = OperatingPoint(**json.loads((root/'configs/nominal.json').read_text())['operating_point'])
    plant_settings = base['design_plant']
    settings = VirtualSensorSettings(diameter_scale_m=point.diameter_m, speed_scale_m_s=point.pulling_speed_m_s,
                                    tau_v_s=plant_settings['tau_v_s'], tau_d_s=plant_settings['tau_d_s'],
                                    correction_gain=spec['correction_gain'], maximum_prediction_age_s=spec['maximum_prediction_age_s'],
                                    control_period_s=spec['control_period_s'], integration_step_s=spec['dt_s'],
                                    minimum_speed_m_s=plant_settings['minimum_speed_m_s'], maximum_speed_m_s=plant_settings['maximum_speed_m_s'])
    seeds = spec['development']['seeds'] if development else spec['seeds']
    scenarios = [{'name': 'development_nominal', 'plant_overrides': {}, **spec['development']}] if development else spec['scenarios']
    old = {s['seed'] for s in json.loads((root/'configs/development.json').read_text())['scenarios']}
    old.update(x for s in json.loads((root/'configs/sensing_stress.json').read_text())['scenarios'] for x in s['seeds'])
    old.update(base['seeds'])
    if set(spec['seeds']) & (old | set(spec['development']['seeds'])):
        raise ValueError('Extension evaluation seeds must be new and separate from development')
    duration = spec['development']['duration_s'] if development else spec['duration_s']
    segments = spec['development']['flow_segments'] if development else spec['flow_segments']
    cases = {}
    for scenario in scenarios:
        plant = PlantParameters(**(plant_settings | scenario['plant_overrides']))
        sensor = SensorParameters(spec['sensor_period_s'], scenario['delay_s'], spec['stale_after_s'], scenario['noise_ratio']*point.diameter_m)
        config = SimulationConfig(duration, spec['dt_s'], spec['control_period_s'], point.diameter_m,
                                  PlantState(point.pulling_speed_m_s, point.diameter_m), plant, sensor)
        times = np.arange(config.intervals+1)*config.dt_s
        block = grid_steps(spec['flow_block_s'], config.dt_s, 'flow block')
        indices = (np.arange(config.intervals+1)//block)*block
        for seed in seeds:
            trace = generate_trace(config, point.flow_m3_s, seed=seed, flow_relative_std=spec['flow_jitter_relative_std'])
            multiplier = np.ones(config.intervals+1)
            for start, end, ratio in segments:
                multiplier[(times >= start-1e-12) & (times < end-1e-12)] = ratio
            flow = trace.flow_m3_s[indices]*multiplier
            valid = trace.valid.copy()
            if 'burst_s' in scenario:
                t = np.arange(config.sample_count)*config.sensor.sample_period_s
                start, end = scenario['burst_s']
                valid[(t >= start-1e-12) & (t < end-1e-12)] = False
            cases[(scenario['name'], seed)] = (config, replace(trace, flow_m3_s=flow, valid=valid))
    return spec, base, point, settings, cases


def replay_estimator(result, mode, settings):
    """Read only permitted raw observation/command fields; scoring is separate."""
    estimator = CausalVirtualSensor(mode, settings)
    rows = []
    log = result.state_log
    for index in np.flatnonzero(log.control_tick.to_numpy(bool)):
        row = log.iloc[index]
        command = settings.speed_scale_m_s if index == 0 else float(log.limited_speed_m_s.iloc[index-1])
        estimator.observe_applied_command(command, float(row.time_s))
        observation = Observation(row.observed_diameter_m if row.observation_valid else None, bool(row.observation_valid),
                                  row.measurement_acquisition_time_s, row.measurement_arrival_time_s,
                                  row.measurement_age_s, bool(row.new_valid_measurement), row.last_packet_valid)
        estimator.process(observation, float(row.time_s))
        rows.append({'time_s': row.time_s, 'simulated': True, **estimator.telemetry()})
    return pd.DataFrame(rows)


def metric_spec(spec, base):
    return base | {'duration_s': spec['duration_s'], 'metric_window_s': [0, spec['duration_s']]}


def score_probe(result, hold, model, spec, base, point):
    metrics = evaluation_metrics(result, metric_spec(spec, base), point)
    complete = not metrics['failed_runs'] and not metrics['constraint_violation_count']
    truth = result.state_log[result.state_log.control_tick][['time_s', 'true_diameter_m']].reset_index(drop=True)
    if not hold.estimate_valid.equals(model.estimate_valid):
        raise ValueError('Hold/model coverage masks must match for a fair probe comparison')
    start, end = spec['estimation_window_s']
    window = (hold.time_s >= start-1e-12) & (hold.time_s < end-1e-12)
    common = window & hold.estimate_valid & model.estimate_valid
    expected = grid_steps(end-start, spec['control_period_s'], 'estimation ticks')
    count = int(common.sum()) if complete else 0
    out = {'probe_complete': bool(complete), 'failed_runs': metrics['failed_runs'],
           'constraint_violation_count': metrics['constraint_violation_count'],
           'expected_estimation_ticks': expected, 'common_usable_ticks': count,
           'common_coverage_fraction': count/expected if complete else None,
           'raw_fresh_fraction': float(hold.loc[window, 'raw_observation_valid'].mean()) if complete else None}
    for mode, table in [('hold', hold), ('model', model)]:
        error = table.estimate_m-truth.true_diameter_m
        out[mode+'_estimation_rmse_m'] = float(np.sqrt(np.mean(error[common]**2))) if count else None
        prediction = common & table.estimate_is_prediction
        out[mode+'_prediction_only_ticks'] = int(prediction.sum()) if complete else 0
        out[mode+'_prediction_only_rmse_m'] = float(np.sqrt(np.mean(error[prediction]**2))) if complete and prediction.any() else None
    out['estimation_rmse_difference_m'] = out['model_estimation_rmse_m']-out['hold_estimation_rmse_m'] if count else None
    return out


def probe_policy(spec, point, duration):
    steps = tuple((t, ratio*point.pulling_speed_m_s) for t, ratio in spec['probe_command_ratios'] if t < duration)
    return ScheduledCommand(steps)


def run_virtual_development(root):
    spec, base, point, settings, cases = virtual_inputs(root, development=True)
    rows = []
    for (name, seed), (config, trace) in cases.items():
        result = run_simulation(config, trace, probe_policy(spec, point, config.duration_s),
                                run_id=f'dev06_{seed}', scenario=name, study_stage='virtual_sensor_interface_development_no_tuning')
        hold, model = [replay_estimator(result, mode, settings) for mode in ['hold', 'model']]
        dev_spec = spec | {'duration_s': config.duration_s, 'estimation_window_s': [2, config.duration_s]}
        rows.append({'scenario': name, 'seed': seed, **score_probe(result, hold, model, dev_spec, base, point)})
    return pd.DataFrame(rows)


def summarize_virtual(probes, primary, spec):
    pairs, summaries = [], []
    metrics = ['tracking_rmse_m', 'out_of_tolerance_fraction', 'limited_command_movement_m_s']
    for scenario in spec['scenarios']:
        name = scenario['name']
        probe = probes[probes.scenario == name]
        summary = {'scenario': name, 'seeds': len(spec['seeds']), 'probe_complete_count': int(probe.probe_complete.sum()),
                   'common_coverage_fraction_mean': float(probe.common_coverage_fraction.mean()) if probe.probe_complete.all() else None}
        for metric in ['hold_estimation_rmse_m', 'model_estimation_rmse_m', 'estimation_rmse_difference_m']:
            valid = probe.probe_complete.all() and probe[metric].notna().all()
            for stat in ['mean', 'min', 'max', 'std']:
                summary[metric+'_'+stat] = float(getattr(probe[metric], stat)()) if valid else None
        for seed in spec['seeds']:
            group = primary[(primary.scenario == name) & (primary.seed == seed)].set_index('policy')
            pair = group.loc[['hold_PI', 'model_PI']]
            eligible = not pair.failed_runs.sum() and not pair.constraint_violation_count.sum()
            row = {'scenario': name, 'seed': seed, 'pair_eligible': bool(eligible)}
            for metric in metrics:
                row[metric+'_difference'] = float(pair.loc['model_PI', metric]-pair.loc['hold_PI', metric]) if eligible else None
            pairs.append(row)
        current = pd.DataFrame(pairs)
        current = current[current.scenario == name]
        for metric in metrics:
            x = current[metric+'_difference']
            for stat in ['mean', 'min', 'max', 'std']:
                summary[metric+'_difference_'+stat] = float(getattr(x, stat)()) if current.pair_eligible.all() else None
        for label in spec['policies']:
            group = primary[(primary.scenario == name) & (primary.policy == label)]
            usable = not group.failed_runs.sum() and not group.constraint_violation_count.sum()
            for metric in metrics+['no_fresh_control_fraction', 'estimate_unavailable_fraction']:
                summary[label+'_'+metric+'_mean'] = float(group[metric].mean()) if usable and group[metric].notna().all() else None
            for metric in ['failed_runs', 'constraint_violation_count', 'regulation_criterion_failed', 'feedback_criterion_failed']:
                summary[label+'_'+metric+'_count'] = int(group[metric].fillna(False).sum())
                summary[label+'_'+metric+'_known'] = int(group[metric].notna().sum())
        summaries.append(summary)
    return pd.DataFrame(pairs), pd.DataFrame(summaries)


def run_virtual_evaluation(root):
    root = Path(root)
    start = perf_counter()
    frozen = verify_virtual_sensor_freeze(root)
    spec, base, point, settings, cases = virtual_inputs(root)
    probes, primary, estimates, results = [], [], {}, {}
    freeze_hash = digest(root/'configs/virtual_sensor_freeze.json')
    for (name, seed), (config, trace) in cases.items():
        probe = run_simulation(config, trace, probe_policy(spec, point, config.duration_s),
                               run_id=f'eval06_probe_{name}_{seed}', scenario=name, study_stage='fixed_virtual_sensor_probe')
        probe.manifest.update({'virtual_sensor_freeze_sha256': freeze_hash, 'extension_frozen_at_utc': frozen['frozen_at_utc']})
        results[(name, seed, 'probe')] = probe
        hold, model = [replay_estimator(probe, mode, settings) for mode in ['hold', 'model']]
        estimates[(name, seed, 'hold')], estimates[(name, seed, 'model')] = hold, model
        probes.append({'scenario': name, 'seed': seed, 'trace_sha256': trace.digest(),
                       **score_probe(probe, hold, model, spec, base, point)})
        for label in spec['policies']:
            policy = PIController(PISettings(**base['controller']))
            if label != 'raw_PI':
                policy = VirtualSensingController(policy, label.split('_')[0], settings)
            result = run_simulation(config, trace, policy, run_id=f'eval06_{name}_{seed}_{label}',
                                    scenario=name, study_stage='fixed_virtual_sensor_downstream')
            result.manifest.update({'virtual_sensor_freeze_sha256': freeze_hash, 'extension_frozen_at_utc': frozen['frozen_at_utc']})
            row = {'scenario': name, 'seed': seed, 'policy': label, 'trace_sha256': trace.digest(),
                   **evaluation_metrics(result, metric_spec(spec, base), point),
                   'estimate_unavailable_fraction': float((~result.controller_log.estimate_valid).mean()) if label != 'raw_PI' and result.manifest['status'] == 'success' else None,
                   'run_id': result.manifest['run_id'], 'failure_reason': result.manifest['failure_reason']}
            primary.append(row)
            results[(name, seed, label)] = result
    probes, primary = pd.DataFrame(probes), pd.DataFrame(primary)
    pairs, summary = summarize_virtual(probes, primary, spec)
    record = {'simulated': True, 'extension': 'optional fixed-design virtual sensor; original 05 unchanged',
              'probe_plant_runs': len(probes), 'downstream_plant_runs': len(primary), 'total_plant_runs': len(results),
              'seeds_per_scenario': len(spec['seeds']), 'frozen_at_utc': frozen['frozen_at_utc'],
              'virtual_sensor_freeze_sha256': freeze_hash, 'gains_or_estimator_retuned': False,
              'learned_model_fitted': False, 'runtime_s': perf_counter()-start}
    return spec, point, cases, probes, primary, pairs, summary, estimates, results, record


def save_virtual_records(directory, cases, probes, primary, pairs, summary, estimates, results, record):
    directory = Path(directory)
    directory.mkdir(parents=True, exist_ok=True)
    for name, table in [('probes', probes), ('primary', primary), ('paired_control', pairs), ('summary', summary)]:
        table.to_csv(directory/f'simulated_{name}.csv', index=False)
    (directory/'simulated_extension_record.json').write_text(json.dumps(record, indent=2, allow_nan=False)+'\n')
    (directory/'simulated_run_manifests.json').write_text(json.dumps([r.manifest for r in results.values()], indent=2, allow_nan=False)+'\n')
    for field in ['state_log', 'measurement_log', 'controller_log']:
        pd.concat([getattr(r, field).assign(run_id=r.manifest['run_id']) for r in results.values()], ignore_index=True).to_csv(
            directory/f'simulated_{field}s.csv.gz', index=False, compression={'method': 'gzip', 'mtime': 0})
    pd.concat([table.assign(scenario=key[0], seed=key[1], mode=key[2]) for key, table in estimates.items()], ignore_index=True).to_csv(
        directory/'simulated_probe_estimates.csv.gz', index=False, compression={'method': 'gzip', 'mtime': 0})
    traces = directory/'traces'
    traces.mkdir(exist_ok=True)
    for (name, seed), (_, trace) in cases.items():
        np.savez_compressed(traces/f'simulated_{name}_{seed}.npz', flow_m3_s=trace.flow_m3_s,
                            noise_m=trace.noise_m, bias_m=trace.bias_m, valid=trace.valid)
