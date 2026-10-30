"""Independent filter recurrence, timing and wrapped-controller causality checks."""
from dataclasses import replace
import math
import numpy as np
import pandas as pd
import pytest
from scipy.signal import lfilter

from fred_control.sensors import Observation,CausalLowPass,low_pass_characteristics,SensorParameters
from fred_control.controllers import PIController,PISettings,FilteredController
from fred_control.plant import OperatingPoint,PlantParameters,PlantState
from fred_control.simulation import SimulationConfig,generate_trace,run_simulation


def obs(value=0.0005,acquired=0,arrived=None,now=None,valid=True,new=True):
    arrived=acquired if arrived is None else arrived
    now=arrived if now is None else now
    return Observation(value if valid else None,valid,acquired,arrived,now-acquired,new,valid)


def test_hand_computed_step_and_duplicate_held_acquisition():
    filt=CausalLowPass(0.2)
    assert filt.process(obs(),0).diameter_m==0.0005
    first=filt.process(obs(0.0006,0.1),0.1)
    expected=0.0005+(1-math.exp(-0.1/0.2))*0.0001
    assert first.diameter_m==pytest.approx(expected,rel=0,abs=1e-16)
    duplicate=filt.process(obs(0.0006,0.1,now=0.2,new=False),0.2)
    assert duplicate.diameter_m==first.diameter_m
    assert not filt.telemetry()['filter_updated']


def test_regular_sequence_matches_independent_scipy_difference_equation():
    a=math.exp(-0.1/0.2)
    deviations=np.array([0,0,1,1,1,0,0,-0.5,0])*1e-4
    expected=0.0005+lfilter([1-a],[1,-a],deviations)
    filt=CausalLowPass(0.2)
    actual=[filt.process(obs(0.0005+x,j*0.1),j*0.1).diameter_m for j,x in enumerate(deviations)]
    np.testing.assert_allclose(actual,expected,rtol=0,atol=2e-19)


def test_actual_acquisition_gap_and_timestamps_are_preserved():
    filt=CausalLowPass(0.2)
    filt.process(obs(0.0005,0,0.2),0.2)
    incoming=obs(0.0006,0.3,0.5)
    result=filt.process(incoming,0.5)
    assert result.diameter_m==pytest.approx(0.0005+(1-math.exp(-1.5))*0.0001)
    assert replace(result,diameter_m=incoming.diameter_m)==incoming


def test_stale_input_resets_and_fresh_recovery_does_not_reuse_old_history():
    filt=CausalLowPass(0.2)
    filt.process(obs(0.0005),0)
    missing=obs(acquired=0,arrived=0,now=0.5,valid=False,new=False)
    assert filt.process(missing,0.5)==missing
    assert filt.value is None
    restored=filt.process(obs(0.0007,0.6),0.6)
    assert restored.diameter_m==0.0007 and filt.telemetry()['filter_initialized']


@pytest.mark.parametrize('tau',[-1,float('nan'),float('inf')])
def test_invalid_filter_settings_rejected(tau):
    with pytest.raises(ValueError):CausalLowPass(tau)


def test_future_and_reversed_acquisitions_are_rejected():
    with pytest.raises(ValueError,match='future'):
        CausalLowPass(0.2).process(obs(arrived=0.2),0.1)
    filt=CausalLowPass(0.2)
    filt.process(obs(acquired=0.2),0.2)
    with pytest.raises(ValueError,match='backwards'):
        filt.process(obs(acquired=0.1,arrived=0.3),0.3)


def test_filter_output_prefix_cannot_depend_on_future_samples():
    def process(values):
        f=CausalLowPass(0.2)
        return [f.process(obs(v,j*0.1),j*0.1).diameter_m for j,v in enumerate(values)]
    first=[0.0005,0.0006,0.00055,0.0007]
    second=first[:3]+[0.001]
    assert process(first)[:3]==process(second)[:3]


def test_characteristics_match_impulse_energy_and_phase_derivative():
    c=low_pass_characteristics(0.2,0.1);a=c['alpha']
    impulse=(1-a)*a**np.arange(200)
    assert c['white_variance_ratio']==pytest.approx(float(np.sum(impulse**2)),rel=1e-12)
    omega=1e-5
    response=(1-a)/(1-a*np.exp(-1j*omega))
    numerical_delay=-np.angle(response)/omega*0.1
    assert c['group_delay_s']==pytest.approx(numerical_delay,rel=1e-8)
    assert low_pass_characteristics(0,0.1)['white_variance_ratio']==1


def example_config():
    return SimulationConfig(4,0.02,0.1,0.0005,PlantState(0.05,0.0005),
                             PlantParameters(),SensorParameters(noise_std_m=5e-6))


def test_zero_tau_wrapper_is_exact_baseline_with_dropouts_and_callback():
    c=example_config();point=OperatingPoint(0.0005,0.05)
    trace=generate_trace(c,point.flow_m3_s,seed=4401)
    valid=trace.valid.copy();valid[10:16]=False
    trace=replace(trace,valid=valid)
    a=run_simulation(c,trace,PIController(PISettings(0.5,0.125)))
    b=run_simulation(c,trace,FilteredController(PIController(PISettings(0.5,0.125)),0))
    pd.testing.assert_frame_equal(a.state_log,b.state_log)
    for col in a.controller_log.columns:
        pd.testing.assert_series_equal(a.controller_log[col],b.controller_log[col])


def test_wrapper_does_not_make_over_age_data_fresh():
    c=replace(example_config(),sensor=SensorParameters(processing_delay_s=0.6,stale_after_s=0.4))
    trace=generate_trace(c,OperatingPoint(0.0005,0.05).flow_m3_s)
    result=run_simulation(c,trace,FilteredController(PIController(PISettings(0.5,0.125)),0.2))
    assert not result.state_log.observation_valid.any()
    assert not result.controller_log.filter_updated.any()
    np.testing.assert_allclose(result.state_log.requested_speed_m_s,0.05)


def test_stress_constructor_isolates_noise_delay_and_uses_exact_loss_times():
    from pathlib import Path
    from fred_control.stress_experiments import stress_inputs
    spec,baseline,point,cases=stress_inputs(Path(__file__).resolve().parents[1])
    clean_c,clean_t=cases[('clean',4101)]
    noise_c,noise_t=cases[('noise',4101)]
    delay_c,delay_t=cases[('delay',4101)]
    np.testing.assert_array_equal(clean_t.flow_m3_s,noise_t.flow_m3_s)
    np.testing.assert_array_equal(clean_t.flow_m3_s,delay_t.flow_m3_s)
    assert clean_c.sensor.processing_delay_s==noise_c.sensor.processing_delay_s
    assert clean_c.sensor.noise_std_m==delay_c.sensor.noise_std_m==0
    _,loss=cases[('isolated_loss',4101)]
    times=np.arange(clean_c.sample_count)*clean_c.sensor.sample_period_s
    np.testing.assert_allclose(times[~loss.valid],[6,10,14])
