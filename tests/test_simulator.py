"""Independent analytic/timing/causality/constraint checks for the assumed simulator."""
from dataclasses import replace
import numpy as np
import pandas as pd
import pytest
from scipy.integrate import solve_ivp

from fred_control.plant import (PlantParameters, PlantState, OperatingPoint, CommandLimiter)
from fred_control.sensors import (SensorParameters, SensorBuffer, Measurement, Observation)
from fred_control.controllers import (ConstantCommand, ScheduledCommand, HoldOnMissing, CommandDecision)
from fred_control.simulation import (SimulationConfig, ExogenousTrace, generate_trace, run_simulation)

P = OperatingPoint(0.0005, 0.05)


def cfg(**changes):
    base = SimulationConfig(4, 0.02, 0.1, P.diameter_m,
                            PlantState(P.pulling_speed_m_s, P.diameter_m),
                            PlantParameters(), SensorParameters())
    return replace(base, **changes)


def run(c=None, policy=None, trace=None):
    c = c or cfg()
    return run_simulation(c, trace or generate_trace(c, P.flow_m3_s, seed=123),
                          policy or ConstantCommand(0.05), scenario='pytest_verification')


def test_equilibrium_is_stationary_and_terminal_has_no_extra_action():
    result = run()
    assert result.manifest['status'] == 'success'
    np.testing.assert_allclose(result.state_log.true_diameter_m, P.diameter_m, rtol=0, atol=1e-17)
    np.testing.assert_allclose(result.state_log.actual_speed_m_s, 0.05, rtol=0, atol=1e-16)
    assert len(result.state_log) == 201
    assert not result.state_log.iloc[-1].control_tick
    assert not result.state_log.iloc[-1].applies_to_following_interval


def test_constant_actual_speed_has_independent_exponential_diameter_solution():
    c = cfg(initial_state=PlantState(0.05, 0.00065))
    result = run(c)
    t = result.state_log.time_s.to_numpy()
    expected = 0.0005 + 0.00015*np.exp(-t/2)
    np.testing.assert_allclose(result.state_log.true_diameter_m, expected, rtol=0, atol=6e-14)


def independent_solution(times, command=0.06):
    def rhs(t, state):
        speed, diameter = state
        return [(command-speed)/0.25, (np.sqrt(4*P.flow_m3_s/(np.pi*speed))-diameter)/2]
    sol = solve_ivp(rhs, (0, times[-1]), [0.05,0.0005],t_eval=times,rtol=1e-11,atol=[1e-13,1e-15])
    assert sol.success
    return sol.y


def test_coupled_rk4_matches_independent_solver_and_motor_analytic_solution():
    c = cfg(plant=replace(PlantParameters(),command_slew_m_s2=None))
    result = run(c,ConstantCommand(0.06))
    t = result.state_log.time_s.to_numpy()
    reference = independent_solution(t)
    np.testing.assert_allclose(result.state_log.actual_speed_m_s,0.06-0.01*np.exp(-t/0.25),rtol=0,atol=3e-9)
    np.testing.assert_allclose(result.state_log.true_diameter_m,reference[1],rtol=0,atol=1e-10)
    assert result.state_log.true_diameter_m.iloc[-1] < P.diameter_m


def test_step_direction_without_instant_diameter_jump():
    c=cfg(plant=replace(PlantParameters(),command_slew_m_s2=None))
    result=run(c,ScheduledCommand(((0,0.05),(1,0.06))))
    log=result.state_log
    at_step=log[np.isclose(log.time_s,1)].iloc[0]
    assert at_step.true_diameter_m == pytest.approx(0.0005)
    assert at_step.actual_speed_m_s == pytest.approx(0.05)
    assert log.true_diameter_m.iloc[-1] < 0.0005


def test_slew_and_bounds_are_independent_flags_and_hold_between_control_ticks():
    c=cfg()
    result=run(c,ScheduledCommand(((0,0.05),(1,0.5))))
    log=result.state_log
    assert result.manifest['status']=='success'
    assert log.command_saturated.any() and log.command_rate_limited.any()
    assert log.limited_speed_m_s.between(0.025-1e-12,0.1+1e-12).all()
    assert np.max(np.abs(np.diff(log.limited_speed_m_s))) <= 0.05*0.02+1e-12
    assert log.actual_speed_m_s.between(0.025-1e-12,0.1+1e-12).all()
    changed=np.flatnonzero(np.abs(np.diff(log.requested_speed_m_s))>0)+1
    assert log.iloc[changed].control_tick.all()


def test_finite_slew_has_no_initial_jump():
    log=run(policy=ConstantCommand(0.1)).state_log
    assert log.limited_speed_m_s.iloc[0] == 0.05
    assert log.limited_speed_m_s.iloc[1] == pytest.approx(0.051)


@pytest.mark.parametrize('delay',[0,0.1,0.2])
def test_acquisition_arrival_alignment_and_sensor_value(delay):
    c=cfg(sensor=SensorParameters(processing_delay_s=delay,noise_std_m=0,bias_m=1e-6))
    result=run(c)
    packets=result.measurement_log
    np.testing.assert_allclose(packets.arrival_time_s-packets.acquisition_time_s,delay,atol=1e-12)
    np.testing.assert_allclose(packets.diameter_m,0.000501,rtol=0,atol=1e-15)
    log=result.state_log
    assert not log.loc[log.time_s < delay-1e-12,'observation_valid'].any()
    first=log.loc[log.observation_valid].iloc[0]
    assert first.time_s==pytest.approx(delay)
    assert first.measurement_acquisition_time_s==0
    assert packets.delivered_in_run.sum()==sum(packets.arrival_time_s <= c.duration_s+1e-12)


def test_invalid_packets_hold_fresh_value_then_stale_then_recover():
    buffer=SensorBuffer(0.4)
    buffer.receive(Measurement(0,0,0.2,0.0005,True),0.2)
    buffer.receive(Measurement(1,0.1,0.3,None,False,'dropout'),0.3)
    assert buffer.observation(0.3).valid
    assert buffer.observation(0.4).valid  # inclusive acquisition-age boundary
    stale=buffer.observation(0.42)
    assert not stale.valid and stale.diameter_m is None
    assert stale.age_s==pytest.approx(0.42)
    buffer.receive(Measurement(2,0.4,0.6,0.00049,True),0.6)
    assert buffer.observation(0.6).valid
    assert buffer.observation(0.6,consume=True).new_valid_measurement
    assert not buffer.observation(0.62).new_valid_measurement


def test_future_delivery_is_rejected_and_older_valid_packet_cannot_replace_newer():
    buffer=SensorBuffer(1)
    with pytest.raises(ValueError,match='Future'):
        buffer.receive(Measurement(0,0,0.2,0.0005,True),0.1)
    buffer.receive(Measurement(2,0.2,0.3,0.0006,True),0.3)
    buffer.receive(Measurement(1,0.1,0.4,0.0004,True),0.4)
    assert buffer.observation(0.4).diameter_m==0.0006


def test_hold_wrapper_never_feeds_missing_diameter_to_wrapped_policy():
    seen=[]
    class Recorder:
        def __call__(self,observation,reference_m,time_s):
            assert observation.valid and observation.diameter_m is not None
            assert not hasattr(observation,'true_diameter_m') and not hasattr(observation,'flow_m3_s')
            assert observation.arrival_time_s <= time_s+1e-12
            seen.append((time_s,observation))
            return CommandDecision(0.06)
        def describe(self):return {'type':'recording_test'}
    c=cfg()
    trace=generate_trace(c,P.flow_m3_s)
    valid=trace.valid.copy()
    sample_times=np.arange(c.sample_count)*c.sensor.sample_period_s
    valid[(sample_times>=1-1e-12)&(sample_times<1.6-1e-12)]=False
    trace=replace(trace,valid=valid)
    result=run(c,HoldOnMissing(Recorder(),0.05),trace)
    assert seen and result.state_log.held_due_to_missing.any()
    missing=result.state_log[(result.state_log.time_s>1.4)&(result.state_log.time_s<1.7)]
    assert not missing.observation_valid.any()
    assert np.isfinite(missing.requested_speed_m_s).all()
    assert result.state_log.loc[result.state_log.time_s>=1.8,'observation_valid'].any()


def test_nonpositive_sensor_reading_is_invalid_not_zero_or_clipped():
    c=cfg(sensor=SensorParameters(bias_m=-0.001))
    result=run(c)
    assert not result.measurement_log.valid.any()
    assert result.measurement_log.diameter_m.isna().all()
    assert not result.state_log.observation_valid.any()
    assert result.manifest['status']=='success'  # observation failure, not plant failure


def test_named_streams_do_not_change_each_other_and_trace_is_read_only():
    c=cfg(sensor=SensorParameters(noise_std_m=5e-6,dropout_probability=0.25))
    a=generate_trace(c,P.flow_m3_s,seed=99,flow_relative_std=0.01)
    b=generate_trace(replace(c,sensor=replace(c.sensor,dropout_probability=0.8)),P.flow_m3_s,seed=99,flow_relative_std=0.01)
    np.testing.assert_array_equal(a.noise_m,b.noise_m)
    np.testing.assert_array_equal(a.flow_m3_s,b.flow_m3_s)
    assert not np.array_equal(a.valid,b.valid)
    with pytest.raises(ValueError):a.noise_m[0]=0


def test_replay_and_trace_reuse_across_policies():
    c=cfg(sensor=SensorParameters(noise_std_m=5e-6))
    trace=generate_trace(c,P.flow_m3_s,seed=88)
    first=run(c,trace=trace)
    second=run(c,trace=trace)
    pd.testing.assert_frame_equal(first.state_log,second.state_log)
    pd.testing.assert_frame_equal(first.measurement_log,second.measurement_log)
    assert first.manifest['run_definition_sha256']==second.manifest['run_definition_sha256']
    other=run(c,ConstantCommand(0.06),trace)
    assert first.manifest['trace_sha256']==other.manifest['trace_sha256']


def test_future_exogenous_changes_cannot_change_earlier_outputs():
    c=cfg(sensor=SensorParameters(noise_std_m=5e-6))
    trace=generate_trace(c,P.flow_m3_s,seed=88)
    flow,noise=trace.flow_m3_s.copy(),trace.noise_m.copy()
    flow[np.arange(len(flow))*c.dt_s>=2]=P.flow_m3_s*1.2
    noise[np.arange(len(noise))*c.sensor.sample_period_s>=2]+=0.0001
    altered=replace(trace,flow_m3_s=flow,noise_m=noise)
    class Probe:
        # Untuned test-only response makes future observation use detectable.
        def __call__(self,observation,reference_m,time_s):
            return CommandDecision(0.05+10*(observation.diameter_m-reference_m))
        def describe(self):return {'type':'untuned_causality_test_probe','slope_per_s':10}
    a=run(c,HoldOnMissing(Probe(),0.05),trace)
    b=run(c,HoldOnMissing(Probe(),0.05),altered)
    pd.testing.assert_frame_equal(a.state_log[a.state_log.time_s<2].reset_index(drop=True),
                                  b.state_log[b.state_log.time_s<2].reset_index(drop=True))
    assert not np.allclose(a.state_log.requested_speed_m_s[a.state_log.time_s>2.4],
                           b.state_log.requested_speed_m_s[b.state_log.time_s>2.4])


def test_invalid_flow_is_retained_as_failed_run_with_partial_logs():
    c=cfg()
    trace=generate_trace(c,P.flow_m3_s)
    flow=trace.flow_m3_s.copy();flow[50]=0
    result=run(c,trace=replace(trace,flow_m3_s=flow))
    assert result.manifest['status']=='failed'
    assert result.manifest['failure_time_s']==pytest.approx(1)
    assert 'flow_m3_s' in result.manifest['failure_reason']
    assert result.state_log.iloc[-1].flow_m3_s==0
    assert len(result.state_log)==51


def test_nonfinite_command_is_recorded_as_failure_with_serializable_manifest():
    import json
    result=run(policy=ConstantCommand(float('nan')))
    assert result.manifest['status']=='failed'
    assert 'nonfinite command' in result.manifest['failure_reason']
    json.dumps(result.manifest,allow_nan=False)


def test_trace_dimensions_and_grid_misalignment_rejected_before_run():
    with pytest.raises(ValueError,match='integer multiple'):
        cfg(dt_s=0.03)
    with pytest.raises(ValueError,match='dimensions'):
        run(trace=replace(generate_trace(cfg(),P.flow_m3_s),noise_m=np.zeros(1)))


def test_time_step_convergence_against_independent_reference():
    errors=[]
    for dt in [0.1,0.05,0.025]:
        c=cfg(dt_s=dt,plant=replace(PlantParameters(),command_slew_m_s2=None))
        result=run(c,ConstantCommand(0.06))
        t=result.state_log.time_s.to_numpy()
        reference=independent_solution(t)
        errors.append(float(np.max(np.abs(result.state_log.true_diameter_m-reference[1]))))
    assert errors[0] > errors[1] > errors[2] > 0
    assert errors[0]/errors[1] > 8 and errors[1]/errors[2] > 8


def test_large_step_numerical_domain_failure_is_explicit():
    c=cfg(dt_s=1,control_period_s=1,sensor=SensorParameters(sample_period_s=1,processing_delay_s=0),
          plant=replace(PlantParameters(),command_slew_m_s2=None))
    result=run(c,ConstantCommand(0.1))
    assert result.manifest['status']=='failed'
    assert 'integration state' in result.manifest['failure_reason'] or 'Numerical state' in result.manifest['failure_reason']


def test_delay_greater_than_freshness_threshold_never_supplies_a_fresh_observation():
    c=cfg(sensor=SensorParameters(processing_delay_s=0.6,stale_after_s=0.4))
    result=run(c,HoldOnMissing(ConstantCommand(0.06),0.05))
    assert not result.state_log.observation_valid.any()
    assert result.state_log.held_due_to_missing.all()
    np.testing.assert_allclose(result.state_log.requested_speed_m_s,0.05)
