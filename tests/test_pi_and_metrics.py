"""Independent recurrence/clock/information and time-weighted metric checks."""
from dataclasses import replace
import numpy as np
import pandas as pd
import pytest

from fred_control.controllers import PISettings, PIController
from fred_control.sensors import Observation, SensorParameters
from fred_control.plant import OperatingPoint, PlantState, PlantParameters
from fred_control.simulation import SimulationConfig, generate_trace, run_simulation, SimulationResult
from fred_control.metrics import summarize_run


def obs(value=0.0005,now=0.0,valid=True):
    return Observation(value if valid else None,valid,now,now,0.0,valid,valid)


def controller():return PIController(PISettings(2,0.5))


def test_pi_hand_computed_error_integration_and_feedback_sign():
    pi=controller()
    assert pi(obs(),0.0005,0).requested_speed_m_s==pytest.approx(0.05)
    # normalized error=.1; I=.1*.5*.1=.005; u=.05*(1+.2+.005).
    decision=pi(obs(0.00055,0.1),0.0005,0.1)
    assert pi.integral==pytest.approx(0.005)
    assert decision.requested_speed_m_s==pytest.approx(0.06025)


def test_back_calculation_uses_previous_limited_command_and_known_units():
    pi=controller();pi(obs(),0.0005,0)
    previous=pi(obs(0.00055,0.1),0.0005,0.1).requested_speed_m_s
    pi.observe_applied_command(0.051,0.2)
    pi(obs(0.00055,0.2),0.0005,0.2)
    expected_aw=0.1*2*(0.051-previous)/0.05
    assert expected_aw==pytest.approx(-0.037)
    assert pi.integral==pytest.approx(0.005+0.005-0.037)
    assert pi.telemetry()['pi_aw_increment']==pytest.approx(expected_aw)


def test_missing_freezes_integral_holds_applied_and_recovery_is_bumpless():
    pi=controller();pi(obs(),0.0005,0)
    pi(obs(0.00055,0.1),0.0005,0.1)
    initial_i=pi.integral
    pi.observe_applied_command(0.052,0.2)
    missing=pi(obs(now=0.2,valid=False),0.0005,0.2)
    assert missing.held_due_to_missing and missing.requested_speed_m_s==0.052
    assert pi.integral==initial_i
    pi.observe_applied_command(0.052,0.3)
    restored=pi(obs(0.00058,0.3),0.0005,0.3)
    assert restored.requested_speed_m_s==0.052
    assert pi.integral==pytest.approx(0.052/0.05-1-2*(0.00058-0.0005)/0.0005)
    assert pi.telemetry()['pi_phase']=='recovery_alignment'
    assert pi.telemetry()['pi_aw_increment']==0


def test_first_valid_alignment_and_fresh_held_sample_policy():
    pi=controller()
    start=pi(obs(0.00055,0),0.0005,0)
    assert start.requested_speed_m_s==0.05
    held=replace(obs(0.00055,0.1),new_valid_measurement=False)
    second=pi(held,0.0005,0.1)
    assert second.requested_speed_m_s>0.05  # integrates still-fresh held data


def test_no_windup_tracking_term_when_disabled_and_clock_rejects_skips():
    pi=PIController(PISettings(2,0.5,antiwindup_per_s=0))
    pi(obs(),0.0005,0)
    pi(obs(0.00055,0.1),0.0005,0.1)
    pi.observe_applied_command(0.05,0.2)
    pi(obs(0.00055,0.2),0.0005,0.2)
    assert pi.integral==pytest.approx(0.01)
    with pytest.raises(ValueError,match='interval'):
        pi(obs(now=0.4),0.0005,0.4)


@pytest.mark.parametrize('kwargs',[{'kp':-1},{'ki_per_s':float('nan')},{'control_period_s':0},{'antiwindup_per_s':20}])
def test_invalid_pi_settings_rejected(kwargs):
    values={'kp':2,'ki_per_s':0.5};values.update(kwargs)
    with pytest.raises(ValueError):PISettings(**values)


def test_future_measurement_rejected_by_pi():
    pi=controller()
    future=Observation(0.0005,True,0,0.2,0,True,True)
    with pytest.raises(ValueError,match='future'):
        pi(future,0.0005,0.1)


def test_complete_loop_reaches_feasible_constant_flow_equilibrium():
    point=OperatingPoint(0.0005,0.05)
    c=SimulationConfig(30,0.02,0.1,point.diameter_m,PlantState(0.05,0.0005),
                       PlantParameters(),SensorParameters(noise_std_m=0))
    trace=generate_trace(c,point.flow_m3_s)
    flow=trace.flow_m3_s.copy();flow[100:]=1.1*point.flow_m3_s
    result=run_simulation(c,replace(trace,flow_m3_s=flow),PIController(PISettings(2,1)))
    assert result.manifest['status']=='success'
    assert abs(result.state_log.true_diameter_m.iloc[-1]-0.0005)<1e-6
    assert abs(result.state_log.limited_speed_m_s.iloc[-1]-0.055)<0.0002
    cl=result.controller_log
    # Callback receives the preceding held command, never the true actuator state.
    for _,row in cl.iterrows():
        before=result.state_log[result.state_log.time_s<row.time_s]
        expected=0.05 if before.empty else before.limited_speed_m_s.iloc[-1]
        assert row.previous_applied_speed_m_s==pytest.approx(expected)
    assert not hasattr(Observation,'actual_speed_m_s')


def metric_fixture(failed=False):
    log=pd.DataFrame({'time_s':[0,1,3,4],'true_diameter_m':[0.0005,0.00053,0.0005,0.0005],
                      'reference_m':[0.0005]*4,'actual_speed_m_s':[0.05]*4,'flow_m3_s':[1e-8]*4,
                      'limited_speed_m_s':[0.05,0.06,0.055,0.055],
                      'command_saturated':[False,True,False,False],
                      'applies_to_following_interval':[True,True,True,False]})
    manifest={'status':'failed' if failed else 'success','config':{'duration_s':4,
               'plant':{'minimum_speed_m_s':0.025,'maximum_speed_m_s':0.1},'initial_state':{'speed_m_s':0.05}}}
    return SimulationResult(log,pd.DataFrame(),manifest)


def test_metrics_weight_irregular_intervals_and_count_command_transitions():
    m=summarize_run(metric_fixture(),1e-5)
    assert m['tracking_rmse_m']==pytest.approx(np.sqrt(2*(3e-5)**2/4))
    assert m['out_of_tolerance_fraction']==pytest.approx(0.5)
    assert m['limited_command_movement_m_s']==pytest.approx(0.015)
    assert m['saturation_fraction']==pytest.approx(0.5)
    assert m['constraint_violation_count']==0 and m['failed_runs']==0


def test_metrics_partial_window_and_terminal_exclusion():
    m=summarize_run(metric_fixture(),1e-5,start_s=0.5,end_s=3.5)
    assert m['tracking_rmse_m']==pytest.approx(np.sqrt(2*(3e-5)**2/3))
    assert m['out_of_tolerance_fraction']==pytest.approx(2/3)
    assert m['limited_command_movement_m_s']==pytest.approx(0.015)


def test_failed_or_incomplete_run_never_gets_success_only_tracking_average():
    m=summarize_run(metric_fixture(failed=True),1e-5)
    assert m['failed_runs']==1 and m['tracking_rmse_m'] is None
    fixture=metric_fixture();fixture.state_log=fixture.state_log.iloc[:2]
    m=summarize_run(fixture,1e-5)
    assert m['failed_runs']==1 and m['tracking_rmse_m'] is None


def test_constraint_violation_counts_invalid_flow_not_saturated_requests():
    result=metric_fixture();result.state_log.loc[1,'flow_m3_s']=0
    assert summarize_run(result,1e-5)['constraint_violation_count']==1
    with pytest.raises(ValueError):summarize_run(metric_fixture(),0)
