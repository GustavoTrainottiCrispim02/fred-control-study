"""Prespecified exploratory sensing matrix; no PI/filter optimization or evaluation."""
from dataclasses import replace
import hashlib
import json
from pathlib import Path
from time import perf_counter

import numpy as np
import pandas as pd

from .plant import OperatingPoint, PlantParameters, PlantState
from .sensors import SensorParameters
from .controllers import PISettings, PIController, FilteredController
from .simulation import SimulationConfig, generate_trace, run_simulation
from .metrics import summarize_run


def stress_inputs(root):
    root=Path(root)
    spec=json.loads((root/'configs/sensing_stress.json').read_text())
    nominal=json.loads((root/'configs/nominal.json').read_text())
    baseline=json.loads((root/'configs/baseline_pi.json').read_text())
    point=OperatingPoint(**nominal['operating_point'])
    verification=json.loads((root/'configs/verification.json').read_text())
    plant=PlantParameters(**nominal['candidate_dynamics'],
                          minimum_speed_m_s=nominal['provisional_speed_bounds']['minimum_m_s'],
                          maximum_speed_m_s=nominal['provisional_speed_bounds']['maximum_m_s'],
                          command_slew_m_s2=verification['command_slew_m_s2'])
    cases={}
    for scenario in spec['scenarios']:
        sensor=SensorParameters(spec['sensor_period_s'],scenario['delay_s'],spec['stale_after_s'],
                                scenario['noise_ratio']*point.diameter_m)
        config=SimulationConfig(spec['duration_s'],spec['dt_s'],spec['control_period_s'],point.diameter_m,
                                PlantState(point.pulling_speed_m_s,point.diameter_m),plant,sensor)
        for seed in scenario['seeds']:
            trace=generate_trace(config,point.flow_m3_s,seed=seed)
            times=np.arange(config.intervals+1)*config.dt_s
            flow=trace.flow_m3_s.copy()
            a,b,factor=spec['flow_pulse']
            flow[(times>=a-1e-12)&(times<b-1e-12)]=factor*point.flow_m3_s
            sample_times=np.arange(config.sample_count)*config.sensor.sample_period_s
            valid=trace.valid.copy()
            for lost in scenario.get('isolated_losses_s',[]):
                valid[np.isclose(sample_times,lost,rtol=0,atol=1e-12)]=False
            if 'burst_s' in scenario:
                start,end=scenario['burst_s']
                valid[(sample_times>=start-1e-12)&(sample_times<end-1e-12)]=False
            cases[(scenario['name'],seed)]=(config,replace(trace,flow_m3_s=flow,valid=valid))
    return spec,baseline,point,cases


def make_stress_policy(baseline,tau_s=0.0):
    pi=PIController(PISettings(baseline['kp'],baseline['ki_per_s'],baseline['antiwindup_per_s'],
                               baseline['diameter_scale_m'],baseline['speed_scale_m_s'],baseline['control_period_s']))
    return pi if tau_s==0 else FilteredController(pi,tau_s)


def run_sensing_development(root):
    start=perf_counter()
    root=Path(root)
    spec,baseline,point,cases=stress_inputs(root)
    baseline_hash=hashlib.sha256((root/'configs/baseline_pi.json').read_bytes()).hexdigest()
    rows=[];results={};all_results={}
    def execute(name,seed,config,trace,tau,stage):
        label='PI' if tau==0 else 'filtered_PI'
        result=run_simulation(config,trace,make_stress_policy(baseline,tau),
                              run_id=f'dev04_{name}_{seed}_tau{tau}',scenario=name,study_stage=stage)
        metrics=summarize_run(result,point.diameter_m*spec['tolerance_ratio'])
        unavailable=float((~result.controller_log.observation_valid).mean()) if len(result.controller_log) else None
        row={'scenario':name,'seed':seed,'policy':label,'filter_tau_s':tau,
             **metrics,'no_fresh_control_fraction':unavailable,
             'failure_reason':result.manifest['failure_reason'],
             'trace_sha256':trace.digest(),'run_definition_sha256':result.manifest['run_definition_sha256'],
             'baseline_settings_sha256':baseline_hash}
        all_results[(name,seed,label,tau)]=result
        return row,result
    for (name,seed),(config,trace) in cases.items():
        for tau in [0.0,spec['filter_tau_s']]:
            row,result=execute(name,seed,config,trace,tau,'exploratory_sensing_development')
            rows.append(row);results[(name,seed,row['policy'])]=result
    primary=pd.DataFrame(rows)
    paired=[]
    metrics_map={'tracking_rmse_m':'rmse_difference_m','limited_command_movement_m_s':'movement_difference_m_s',
                 'out_of_tolerance_fraction':'tolerance_fraction_difference'}
    for (name,seed),group in primary.groupby(['scenario','seed'],sort=False):
        base=group[group.policy=='PI'].iloc[0]
        filtered=group[group.policy=='filtered_PI'].iloc[0]
        eligible=bool(group.failed_runs.sum()==0 and group.constraint_violation_count.sum()==0)
        record={'scenario':name,'seed':seed,'pair_eligible':eligible,'failed_runs':int(group.failed_runs.sum()),
                'constraint_violation_count':int(group.constraint_violation_count.sum())}
        for metric,difference in metrics_map.items():
            record[difference]=float(filtered[metric]-base[metric]) if eligible else None
        paired.append(record)
    paired=pd.DataFrame(paired)
    summaries=[]
    for scenario in spec['scenarios']:
        name=scenario['name'];group=paired[paired.scenario==name]
        measurements=primary[primary.scenario==name]
        complete=bool(group.pair_eligible.all())
        entry={'scenario':name,'pairs':len(group),'complete_pairs':int(group.pair_eligible.sum()),
               'stochastic_noise':scenario['noise_ratio']>0,'failed_runs':int(group.failed_runs.sum()),
               'constraint_violation_count':int(group.constraint_violation_count.sum())}
        for metric in metrics_map.values():
            for stat in ['mean','min','max']:
                entry[metric+'_'+stat]=float(getattr(group[metric],stat)()) if complete else None
        for label in ['PI','filtered_PI']:
            values=measurements[measurements.policy==label]
            for metric in ['tracking_rmse_m','limited_command_movement_m_s','no_fresh_control_fraction']:
                entry[label+'_'+metric+'_mean']=float(values[metric].mean()) if complete else None
        summaries.append(entry)
    summary=pd.DataFrame(summaries)
    sensitivities=[]
    for name in ['clean','noise']:
        config,trace=cases[(name,4101)]
        for tau in spec['sensitivity_tau_s']:
            if tau in [0.0,spec['filter_tau_s']]:
                label='PI' if tau==0 else 'filtered_PI'
                row=primary[(primary.scenario==name)&(primary.seed==4101)&(primary.policy==label)].iloc[0].to_dict()
            else:
                row,_=execute(name,4101,config,trace,tau,'prespecified_filter_sensitivity_development')
            sensitivities.append(row)
    sensitivity=pd.DataFrame(sensitivities)
    record={'stage':'exploratory development; no independent evaluation',
            'primary_runs':len(primary),'unique_closed_loop_runs':len(all_results),
            'extra_sensitivity_runs':len(all_results)-len(primary),
            'main_filter_tau_s':spec['filter_tau_s'],'main_tau_chosen_before_results':True,
            'PI_gains_retuned':False,'baseline_settings_sha256':baseline_hash,
            'protocol_sha256':hashlib.sha256((root/'docs/SENSING_STRESS_PROTOCOL.md').read_bytes()).hexdigest(),
            'stress_config_sha256':hashlib.sha256((root/'configs/sensing_stress.json').read_bytes()).hexdigest(),
            'analysis_code_sha256':{name:hashlib.sha256(Path(__file__).with_name(name).read_bytes()).hexdigest()
                                    for name in ['stress_experiments.py','metrics.py']},
            'runtime_s':perf_counter()-start}
    return spec,baseline,point,cases,primary,paired,summary,sensitivity,results,all_results,record


def save_sensing_records(directory,primary,paired,summary,sensitivity,all_results,record):
    """Persist all metrics/manifests before plotting, including unsuccessful runs."""
    directory=Path(directory);directory.mkdir(parents=True,exist_ok=True)
    for name,table in [('primary',primary),('paired',paired),('summary',summary),('sensitivity',sensitivity)]:
        table.to_csv(directory/f'simulated_{name}.csv',index=False)
    (directory/'simulated_development_record.json').write_text(json.dumps(record,indent=2,allow_nan=False)+'\n')
    manifests=[result.manifest for result in all_results.values()]
    (directory/'simulated_run_manifests.json').write_text(json.dumps(manifests,indent=2,allow_nan=False)+'\n')
