"""Bounded baseline development only; independent robustness evaluation comes later."""
from dataclasses import replace
import hashlib
import json
from pathlib import Path
import time

import numpy as np
import pandas as pd

from .plant import OperatingPoint, PlantParameters, PlantState
from .sensors import SensorParameters
from .controllers import ConstantCommand, PISettings, PIController
from .simulation import SimulationConfig, generate_trace, run_simulation
from .metrics import summarize_run


def development_cases(root):
    root=Path(root)
    spec=json.loads((root/'configs/development.json').read_text())
    nominal=json.loads((root/'configs/nominal.json').read_text())
    point=OperatingPoint(**nominal['operating_point'])
    plant=PlantParameters(**nominal['candidate_dynamics'],
                          minimum_speed_m_s=nominal['provisional_speed_bounds']['minimum_m_s'],
                          maximum_speed_m_s=nominal['provisional_speed_bounds']['maximum_m_s'],
                          command_slew_m_s2=0.05)
    cases={}
    for scenario in spec['scenarios']:
        sensor=SensorParameters(spec['sensor_period_s'],spec['processing_delay_s'],spec['stale_after_s'],
                                point.diameter_m*spec['noise_ratio_disturbed'] if scenario['noisy'] else 0)
        config=SimulationConfig(spec['duration_s'],spec['dt_s'],spec['control_period_s'],point.diameter_m,
                                PlantState(point.pulling_speed_m_s,point.diameter_m),plant,sensor)
        trace=generate_trace(config,point.flow_m3_s,seed=scenario['seed'])
        times=np.arange(config.intervals+1)*config.dt_s
        flow=trace.flow_m3_s.copy()
        for start,end,factor in scenario['flow_segments']:
            flow[(times>=start-1e-12)&(times<end-1e-12)]=factor*point.flow_m3_s
        cases[scenario['name']]=(config,replace(trace,flow_m3_s=flow))
    return spec,point,cases


def make_pi(spec,kp,ki_per_s):
    settings=PISettings(kp,ki_per_s,spec['antiwindup_per_s'],
                        spec['design_scales']['diameter_m'],spec['design_scales']['speed_m_s'],
                        spec['control_period_s'])
    return PIController(settings)


def tune_baseline(root):
    start=time.perf_counter()
    root=Path(root)
    spec,point,cases=development_cases(root)
    rows=[]
    candidate=0
    for kp in spec['kp_grid']:
        for ki in spec['ki_per_s_grid']:
            candidate+=1
            for name,(config,trace) in cases.items():
                result=run_simulation(config,trace,make_pi(spec,kp,ki),
                                      run_id=f'dev03_candidate{candidate}_{name}',scenario=name,
                                      study_stage='development_tuning')
                metrics=summarize_run(result,spec['tolerance_ratio']*point.diameter_m)
                eligible=not metrics['failed_runs'] and metrics['constraint_violation_count']==0
                objective=(metrics['tracking_rmse_m']/spec['design_scales']['diameter_m']
                           +spec['movement_weight']*metrics['limited_command_movement_m_s']/spec['design_scales']['speed_m_s']) if eligible else None
                rows.append({'candidate':candidate,'kp':kp,'ki_per_s':ki,'scenario':name,
                             'eligible':eligible,'objective':objective,**metrics,
                             'failure_reason':result.manifest['failure_reason'],
                             'trace_sha256':result.manifest['trace_sha256'],
                             'run_definition_sha256':result.manifest['run_definition_sha256']})
    detail=pd.DataFrame(rows)
    summaries=[]
    for number,group in detail.groupby('candidate',sort=True):
        good=bool(group.eligible.all())
        summaries.append({'candidate':int(number),'kp':float(group.kp.iloc[0]),
                          'ki_per_s':float(group.ki_per_s.iloc[0]),'eligible':good,
                          'mean_objective':float(group.objective.mean()) if good else None,
                          'failed_runs':int(group.failed_runs.sum()),
                          'constraint_violation_count':int(group.constraint_violation_count.sum())})
    ranking=pd.DataFrame(summaries).sort_values(['mean_objective','kp','ki_per_s'],na_position='last').reset_index(drop=True)
    eligible=ranking[ranking.eligible]
    if eligible.empty:
        folder=root/'reports/verification/simulated_03_no_eligible'
        folder.mkdir(parents=True,exist_ok=True)
        detail.to_csv(folder/'simulated_failed_tuning_runs.csv',index=False)
        ranking.to_csv(folder/'simulated_failed_tuning_ranking.csv',index=False)
        raise RuntimeError(f'No eligible PI candidate; all run/ranking rows retained at {folder}')
    best=eligible.iloc[0]
    record={'study_stage':'development only; no independent evaluation',
            'selected_kp':float(best.kp),'selected_ki_per_s':float(best.ki_per_s),
            'antiwindup_per_s':spec['antiwindup_per_s'],'mean_objective':float(best.mean_objective),
            'searched_candidates':len(ranking),'tuning_runs':len(detail),
            'winner_on_grid_edge':bool(best.kp in (min(spec['kp_grid']),max(spec['kp_grid']))
                                      or best.ki_per_s in (min(spec['ki_per_s_grid']),max(spec['ki_per_s_grid']))),
            'protocol_sha256':hashlib.sha256((root/'docs/BASELINE_PI_PROTOCOL.md').read_bytes()).hexdigest(),
            'development_config_sha256':hashlib.sha256((root/'configs/development.json').read_bytes()).hexdigest(),
            'analysis_code_sha256':{name:hashlib.sha256(Path(__file__).with_name(name).read_bytes()).hexdigest()
                                    for name in ['experiments.py','metrics.py']},
            'runtime_s':time.perf_counter()-start}
    return spec,point,cases,detail,ranking,record


def compare_selected(spec,point,cases,selection):
    rows=[];results={}
    for name,(config,trace) in cases.items():
        for label,policy in [('constant_command',ConstantCommand(point.pulling_speed_m_s)),
                             ('PI',make_pi(spec,selection['selected_kp'],selection['selected_ki_per_s']))]:
            result=run_simulation(config,trace,policy,run_id=f'dev03_{name}_{label}',
                                  scenario=name,study_stage='resubstitution_development_comparison')
            results[(name,label)]=result
            rows.append({'scenario':name,'policy':label,**summarize_run(result,spec['tolerance_ratio']*point.diameter_m),
                         'trace_sha256':trace.digest()})
    return pd.DataFrame(rows),results


def baseline_diagnostics(spec,point,cases,selection):
    config,trace=cases['flow_pulse']
    times=np.arange(config.intervals+1)*config.dt_s
    flow=np.full(config.intervals+1,point.flow_m3_s)
    for start,end,factor in spec['diagnostics']['infeasible_flow_segments']:
        flow[(times>=start-1e-12)&(times<end-1e-12)]=factor*point.flow_m3_s
    infeasible_trace=replace(trace,flow_m3_s=flow)
    sample_times=np.arange(config.sample_count)*config.sensor.sample_period_s
    valid=trace.valid.copy()
    start,end=spec['diagnostics']['dropout_acquisition_interval_s']
    valid[(sample_times>=start-1e-12)&(sample_times<end-1e-12)]=False
    dropout_trace=replace(trace,valid=valid)
    outputs={}
    for name,exogenous in [('infeasible_flow',infeasible_trace),('dropout_recovery',dropout_trace)]:
        result=run_simulation(config,exogenous,make_pi(spec,selection['selected_kp'],selection['selected_ki_per_s']),
                              run_id=f'dev03_diagnostic_{name}',scenario=name,study_stage='post_selection_development_diagnostic')
        outputs[name]=(config,exogenous,result)
    return outputs
