"""Frozen, paired synthetic evaluation; no tuning or stochastic draws in policies."""
from dataclasses import replace
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
from time import perf_counter

import numpy as np
import pandas as pd

from .plant import OperatingPoint, PlantParameters, PlantState
from .sensors import SensorParameters
from .controllers import PISettings, PIController, FilteredController
from .simulation import SimulationConfig, generate_trace, run_simulation, grid_steps
from .metrics import summarize_run


FROZEN_FILES = (
    'docs/EXPERIMENT_PROTOCOL.md', 'configs/evaluation.json', 'configs/nominal.json',
    'configs/baseline_pi.json', 'configs/development.json', 'configs/sensing_stress.json',
    'src/fred_control/evaluation.py', 'src/fred_control/plant.py',
    'src/fred_control/sensors.py', 'src/fred_control/controllers.py',
    'src/fred_control/simulation.py', 'src/fred_control/metrics.py',
)
METRICS = ('tracking_rmse_m', 'out_of_tolerance_fraction', 'limited_command_movement_m_s')


def sha256(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def freeze_evaluation(root):
    """Create once, before runs. Never overwrite an existing freeze."""
    root = Path(root)
    record = {'protocol_version': 1, 'frozen_at_utc': datetime.now(timezone.utc).isoformat(),
              'purpose': 'local pre-run scientific snapshot; not external preregistration',
              'files': {name: sha256(root/name) for name in FROZEN_FILES}}
    with (root/'configs/evaluation_freeze.json').open('x') as handle:
        handle.write(json.dumps(record, indent=2)+'\n')
    return record


def verify_evaluation_freeze(root):
    root = Path(root)
    record = json.loads((root/'configs/evaluation_freeze.json').read_text())
    if set(record['files']) != set(FROZEN_FILES):
        raise ValueError('Frozen scientific file set differs; disclose a protocol amendment')
    changed = [name for name, expected in record['files'].items() if sha256(root/name) != expected]
    if changed:
        raise ValueError('Frozen scientific files changed; do not overwrite the freeze: '+', '.join(changed))
    # An editable install is required: never verify one checkout and execute another.
    if Path(__file__).resolve() != (root/'src/fred_control/evaluation.py').resolve():
        raise ValueError('Evaluation import comes from another checkout; select the project environment')
    return record


def evaluation_inputs(root, dt_s=None):
    root = Path(root)
    spec = json.loads((root/'configs/evaluation.json').read_text())
    nominal = json.loads((root/'configs/nominal.json').read_text())
    baseline = json.loads((root/'configs/baseline_pi.json').read_text())
    stress = json.loads((root/'configs/sensing_stress.json').read_text())
    if any(spec['controller'][key] != baseline[key] for key in spec['controller']):
        raise ValueError('Evaluation PI must retain the development settings')
    if spec['filter_tau_s'] != stress['filter_tau_s']:
        raise ValueError('Evaluation filter must retain the main development constant')
    old_seeds = {s['seed'] for s in json.loads((root/'configs/development.json').read_text())['scenarios']}
    old_seeds.update(seed for s in stress['scenarios'] for seed in s['seeds'])
    if old_seeds.intersection(spec['seeds']) or len(set(spec['seeds'])) != len(spec['seeds']):
        raise ValueError('Evaluation seeds must be distinct and independent of development')
    point = OperatingPoint(**nominal['operating_point'])
    dt = spec['dt_s'] if dt_s is None else dt_s
    cases = {}
    for scenario in spec['scenarios']:
        plant = PlantParameters(**(spec['design_plant'] | scenario['plant_overrides']))
        sensor = SensorParameters(spec['sensor_period_s'], scenario['delay_s'], spec['stale_after_s'],
                                  scenario['noise_ratio']*point.diameter_m,
                                  dropout_probability=scenario['dropout_probability'])
        config = SimulationConfig(spec['duration_s'], dt, spec['control_period_s'], point.diameter_m,
                                  PlantState(point.pulling_speed_m_s, point.diameter_m), plant, sensor)
        times = np.arange(config.intervals+1)*config.dt_s
        block = grid_steps(spec['flow_jitter_block_s'], spec['dt_s'], 'flow block')
        parent_n = grid_steps(spec['duration_s'], spec['dt_s'], 'duration')
        # Grid indices are integers; preserve physical-time blocks under refinement.
        target_block = grid_steps(spec['flow_jitter_block_s'], dt, 'flow block')
        indices = (np.arange(config.intervals+1)//target_block)*block
        for seed in spec['seeds']:
            trace = generate_trace(config, point.flow_m3_s, seed=seed)
            flow_rng = np.random.Generator(np.random.PCG64(np.random.SeedSequence(seed, spawn_key=(2,))))
            parent_draws = flow_rng.standard_normal(parent_n+1)
            multiplier = np.ones(config.intervals+1)
            for start, end, factor in spec['flow_segments']:
                multiplier[(times >= start-1e-12) & (times < end-1e-12)] = factor
            flow = point.flow_m3_s*multiplier*(1+spec['flow_jitter_relative_std']*parent_draws[indices])
            valid = trace.valid.copy()
            if 'burst_s' in scenario:
                acquired = np.arange(config.sample_count)*spec['sensor_period_s']
                start, end = scenario['burst_s']
                valid[(acquired >= start-1e-12) & (acquired < end-1e-12)] = False
            cases[(scenario['name'], seed)] = (config, replace(trace, flow_m3_s=flow, valid=valid))
    return spec, point, cases


def make_evaluation_policy(spec, label):
    pi = PIController(PISettings(**spec['controller']))
    if label == 'PI':
        return pi
    if label == 'filtered_PI':
        return FilteredController(pi, spec['filter_tau_s'])
    raise ValueError('Unknown frozen policy')


def evaluation_metrics(result, spec, point):
    start, end = spec['metric_window_s']
    out = summarize_run(result, point.diameter_m*spec['tolerance_ratio'], start, end)
    log = result.state_log
    p = result.manifest['config']['plant']
    epsilon = spec['constraint_numerical_tolerance']
    active = log.applies_to_following_interval.to_numpy(bool)
    bad = np.zeros(len(log), dtype=bool)
    for field in ['true_diameter_m', 'flow_m3_s', 'actual_speed_m_s', 'limited_speed_m_s']:
        x = log[field].to_numpy(float)
        bad |= ~np.isfinite(x) | (x <= 0)
    for field in ['actual_speed_m_s', 'limited_speed_m_s']:
        x = log[field].to_numpy(float)
        bad |= (x < p['minimum_speed_m_s']-epsilon) | (x > p['maximum_speed_m_s']+epsilon)
    if p['command_slew_m_s2'] is not None:
        u = log.limited_speed_m_s.to_numpy(float)
        previous = np.r_[result.manifest['config']['initial_state']['speed_m_s'], u[:-1]]
        elapsed = np.r_[0.0, np.diff(log.time_s.to_numpy(float))]
        bad |= np.abs(u-previous) > p['command_slew_m_s2']*elapsed+epsilon
    in_window = (log.time_s >= start-1e-12) & (log.time_s < end-1e-12)
    out['constraint_violation_count'] = int((bad & active & in_window).sum())
    usable = not out['failed_runs'] and not out['constraint_violation_count']
    out['regulation_criterion_failed'] = bool(out['out_of_tolerance_fraction'] > spec['regulation_failure_outside_fraction_gt']) if usable else None
    controls = result.controller_log
    expected_ticks = grid_steps(spec['duration_s'], spec['control_period_s'], 'control ticks')
    coverage = not out['failed_runs'] and len(controls) == expected_ticks
    unavailable = float((~controls.observation_valid).mean()) if coverage else None
    out['no_fresh_control_fraction'] = unavailable
    out['feedback_criterion_failed'] = bool(unavailable > spec['feedback_failure_no_fresh_fraction_gt']) if coverage else None
    return out


def aggregate_evaluation(primary, spec):
    pairs = []
    for scenario in spec['scenarios']:
        for seed in spec['seeds']:
            group = primary[(primary.scenario == scenario['name']) & (primary.seed == seed)].set_index('policy')
            eligible = len(group) == 2 and set(group.index) == {'PI', 'filtered_PI'} and not group.failed_runs.sum() and not group.constraint_violation_count.sum()
            pair = {'scenario': scenario['name'], 'seed': seed, 'pair_eligible': bool(eligible)}
            for metric in METRICS:
                pair[metric+'_difference'] = float(group.loc['filtered_PI', metric]-group.loc['PI', metric]) if eligible else None
            pairs.append(pair)
    pairs = pd.DataFrame(pairs)
    summaries = []
    for scenario in spec['scenarios']:
        name = scenario['name']
        group = pairs[pairs.scenario == name]
        complete = bool(group.pair_eligible.all())
        row = {'scenario': name, 'pairs_expected': len(spec['seeds']), 'pairs_eligible': int(group.pair_eligible.sum())}
        for metric in METRICS:
            x = group[metric+'_difference']
            for stat, value in [('mean', x.mean()), ('sample_sd', x.std(ddof=1)), ('min', x.min()), ('max', x.max())]:
                row[metric+'_difference_'+stat] = float(value) if complete else None
            for sign, value in [('negative', (x < 0).sum()), ('zero', (x == 0).sum()), ('positive', (x > 0).sum())]:
                row[metric+'_difference_'+sign+'_count'] = int(value) if complete else None
        for label in ['PI', 'filtered_PI']:
            values = primary[(primary.scenario == name) & (primary.policy == label)]
            for metric in METRICS+('no_fresh_control_fraction', 'saturation_fraction'):
                row[label+'_'+metric+'_mean'] = float(values[metric].mean()) if complete else None
            for metric in ['failed_runs', 'constraint_violation_count', 'regulation_criterion_failed', 'feedback_criterion_failed']:
                row[label+'_'+metric+'_count'] = int(values[metric].fillna(False).sum())
                row[label+'_'+metric+'_known'] = int(values[metric].notna().sum())
        summaries.append(row)
    return pairs, pd.DataFrame(summaries)


def run_frozen_evaluation(root):
    start = perf_counter()
    root = Path(root)
    frozen = verify_evaluation_freeze(root)
    spec, point, cases = evaluation_inputs(root)
    rows, results, audit_results = [], {}, {}
    freeze_hash = sha256(root/'configs/evaluation_freeze.json')
    def execute(name, seed, label, config, trace, stage):
        result = run_simulation(config, trace, make_evaluation_policy(spec, label),
                                run_id=f'eval05_{name}_{seed}_{label}_{stage}', scenario=name,
                                study_stage=stage)
        result.manifest.update({'evaluation_freeze_sha256': freeze_hash,
                                'frozen_at_utc': frozen['frozen_at_utc'],
                                'evaluation_config_sha256': frozen['files']['configs/evaluation.json'],
                                'evaluation_code_sha256': frozen['files']['src/fred_control/evaluation.py']})
        row = {'scenario': name, 'seed': seed, 'policy': label,
               **evaluation_metrics(result, spec, point), 'run_id': result.manifest['run_id'],
               'trace_sha256': trace.digest(), 'failure_reason': result.manifest['failure_reason'],
               'run_definition_sha256': result.manifest['run_definition_sha256'],
               'evaluation_freeze_sha256': freeze_hash}
        return row, result
    for (name, seed), (config, trace) in cases.items():
        for label in ['PI', 'filtered_PI']:
            row, result = execute(name, seed, label, config, trace, 'frozen_primary_evaluation')
            rows.append(row)
            results[(name, seed, label)] = result
    primary = pd.DataFrame(rows)
    pairs, summary = aggregate_evaluation(primary, spec)
    audit = spec['numerical_audit']
    _, _, fine_cases = evaluation_inputs(root, audit['dt_s'])
    key = (audit['scenario'], audit['seed'])
    audit_rows = []
    for label in ['PI', 'filtered_PI']:
        config, trace = fine_cases[key]
        row, result = execute(*key, label, config, trace, 'prespecified_numerical_audit')
        audit_results[(*key, label)] = result
        coarse = primary[(primary.scenario == key[0]) & (primary.seed == key[1]) & (primary.policy == label)].iloc[0]
        entry = {'policy': label, 'scenario': key[0], 'seed': key[1], 'coarse_dt_s': spec['dt_s'], 'fine_dt_s': audit['dt_s'],
                 'failed_runs': row['failed_runs'], 'constraint_violation_count': row['constraint_violation_count']}
        passed = not row['failed_runs'] and not row['constraint_violation_count'] and not coarse.failed_runs and not coarse.constraint_violation_count
        for metric, threshold in zip(METRICS, ['rmse_difference_limit_m', 'outside_fraction_difference_limit', 'movement_difference_limit_m_s']):
            delta = abs(row[metric]-coarse[metric]) if passed else None
            entry[metric+'_absolute_discrepancy'] = delta
            entry[metric+'_limit'] = audit[threshold]
        entry['passed'] = bool(passed and all(entry[m+'_absolute_discrepancy'] <= entry[m+'_limit'] for m in METRICS))
        audit_rows.append(entry)
    record = {'simulated': True, 'stage': 'frozen independent synthetic evaluation',
              'frozen_at_utc': frozen['frozen_at_utc'], 'evaluation_freeze_sha256': freeze_hash,
              'primary_runs': len(primary), 'pairs': len(pairs), 'extra_numerical_audit_runs': len(audit_results),
              'gains_or_filter_retuned': False, 'runtime_s': perf_counter()-start,
              'numerical_audit_passed': bool(all(row['passed'] for row in audit_rows)),
              'scope': 'independent of development seeds; conditional on assumed models, not physical validation'}
    return spec, point, cases, primary, pairs, summary, pd.DataFrame(audit_rows), results, audit_results, record


def save_evaluation_records(directory, cases, primary, pairs, summary, audit, results, audit_results, record):
    """Persist all run-level metrics, failed/partial logs and traces before plots."""
    directory = Path(directory)
    directory.mkdir(parents=True, exist_ok=True)
    for name, table in [('primary', primary), ('paired', pairs), ('summary', summary), ('numerical_audit', audit)]:
        table.to_csv(directory/f'simulated_{name}.csv', index=False)
    (directory/'simulated_evaluation_record.json').write_text(json.dumps(record, indent=2, allow_nan=False)+'\n')
    all_results = list(results.values())+list(audit_results.values())
    (directory/'simulated_run_manifests.json').write_text(json.dumps([r.manifest for r in all_results], indent=2, allow_nan=False)+'\n')
    for field in ['state_log', 'measurement_log', 'controller_log']:
        table = pd.concat([getattr(r, field).assign(run_id=r.manifest['run_id']) for r in all_results], ignore_index=True)
        table.to_csv(directory/f'simulated_{field}s.csv.gz', index=False, compression={'method': 'gzip', 'mtime': 0})
    traces = directory/'traces'
    traces.mkdir(exist_ok=True)
    for (name, seed), (config, trace) in cases.items():
        np.savez_compressed(traces/f'simulated_{name}_{seed}.npz', flow_m3_s=trace.flow_m3_s,
                            noise_m=trace.noise_m, bias_m=trace.bias_m, valid=trace.valid)
