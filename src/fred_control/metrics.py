"""Time-weighted true-state metrics; simulation runs, not rows, are comparison units."""
import math
import numpy as np


def summarize_run(result, tolerance_m, start_s=0.0, end_s=None):
    if not math.isfinite(tolerance_m) or tolerance_m <= 0:
        raise ValueError('Tolerance must be positive/finite and explicitly assumed or specified')
    manifest=result.manifest
    end_s=float(manifest['config']['duration_s'] if end_s is None else end_s)
    start_s=float(start_s)
    if not all(math.isfinite(v) for v in (start_s,end_s)) or start_s < 0 or end_s <= start_s:
        raise ValueError('Invalid analysis window')
    log=result.state_log
    t=log.time_s.to_numpy(float)
    if len(t)<1 or not np.all(np.isfinite(t)) or np.any(np.diff(t)<=0):
        raise ValueError('Log times must be finite and strictly increasing')
    p=manifest['config']['plant']
    relevant=log[(log.time_s>=start_s-1e-12)&(log.time_s<end_s-1e-12)&log.applies_to_following_interval]
    invalid=(~np.isfinite(relevant.true_diameter_m)|(relevant.true_diameter_m<=0)
             |~np.isfinite(relevant.flow_m3_s)|(relevant.flow_m3_s<=0)
             |~np.isfinite(relevant.actual_speed_m_s)
             |(relevant.actual_speed_m_s<p['minimum_speed_m_s']-1e-12)
             |(relevant.actual_speed_m_s>p['maximum_speed_m_s']+1e-12))
    weights=np.maximum(0,np.minimum(t[1:],end_s)-np.maximum(t[:-1],start_s))
    coverage=float(weights.sum())
    failed=manifest['status']!='success' or not math.isclose(coverage,end_s-start_s,rel_tol=0,abs_tol=1e-9)
    out={'window_start_s':start_s,'window_end_s':end_s,'window_duration_s':end_s-start_s,
         'covered_duration_s':coverage,'tolerance_m':float(tolerance_m),'failed_runs':int(failed),
         'constraint_violation_count':int(invalid.sum()),'simulated':True}
    if failed:
        out.update({'tracking_rmse_m':None,'out_of_tolerance_fraction':None,
                    'limited_command_movement_m_s':None,'saturation_fraction':None})
        return out
    errors=log.true_diameter_m.to_numpy(float)[:-1]-log.reference_m.to_numpy(float)[:-1]
    if not np.all(np.isfinite(errors)):
        raise ValueError('Nonfinite true-state tracking errors in a successful run')
    rmse=float(np.sqrt(np.sum(weights*errors**2)/(end_s-start_s)))
    outside=float(np.sum(weights*(np.abs(errors)>tolerance_m))/(end_s-start_s))
    u=log.limited_speed_m_s.to_numpy(float)
    previous=np.r_[manifest['config']['initial_state']['speed_m_s'],u[:-1]]
    transitions=(t>=start_s-1e-12)&(t<end_s-1e-12)
    movement=float(np.sum(np.abs(u-previous)[transitions]))
    saturation=float(np.sum(weights*log.command_saturated.to_numpy(bool)[:-1])/(end_s-start_s))
    out.update({'tracking_rmse_m':rmse,'out_of_tolerance_fraction':outside,
                'limited_command_movement_m_s':movement,'saturation_fraction':saturation})
    return out
