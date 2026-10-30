# Milestone 01: equilibrium physics and proposed dynamics

This is our reduced-order assumed model, inspired by FrED, without device calibration. Notebook 01 derives and checks equilibrium quantities; no transient simulator or controller experiment is implemented at this milestone. SI is used internally.

## 1. Conservation, with the equilibrium assumption made explicit

For a control volume with material inventory M [kg],

\[
\frac{dM}{dt}=\dot m_{in}-\dot m_{out}.
\]

At approximately steady drawing, inventory accumulation is negligible. With approximately uniform velocity across each cross-section,

\[
\rho_{in}A_{in}v_{in}=\rho_{out}A_{out}v_{out}.
\]

Equal density permits cancelling rho. Define volumetric throughput Q [m³/s] and final linear pulling speed v [m/s]. For a circular final section,

\[
Q=A_{out}v=\frac{\pi d_{eq}^{2}}4v,
\qquad d_{eq}(Q,v)=\sqrt{\frac{4Q}{\pi v}}.
\]

Dimensional check: (m³/s)/(m/s)=m²; square root yields m. At fixed Q, faster pulling spreads the same volume over greater length, reducing area and diameter. Density is not needed numerically after assuming it is equal. If density changes, the cancellation is invalid.

This is an equilibrium map, not a complete transient conservation model. Stored melt, cooling shrinkage, viscoelasticity, tension, necking, slip and spatial geometry can invalidate or modify it. Heater temperature does not uniquely determine Q. Feed-motor commands are not measured flow. This project initially treats Q as an independent disturbance.

## 2. Illustrative operating point and feasibility

Choose d0=0.0005 m and v0=0.05 m/s as analyst assumptions, then derive Q0=pi d0² v0/4=9.817477042468104e-9 m³/s. Display equivalents are 0.50 mm, 50 mm/s and approximately 0.5890486225 mL/min. Conversion: 1 m³=1e6 mL and 1 min=60 s.

At constant reference d0, the equilibrium command is v_cmd,0=v0; initial candidate plant state is (v,d)=(v0,d0). Actual flow and all parameters remain unmeasured.

For positive speed bounds v_min and v_max and known fixed flow Q,

\[
d_{min}=\sqrt{4Q/(\pi v_{max})},\qquad
d_{max}=\sqrt{4Q/(\pi v_{min})}.
\]

The provisional bounds 0.025–0.10 m/s imply an equilibrium diameter interval of approximately 0.353553–0.707107 mm at Q0. This is model feasibility only, not hardware capability or safety. With disturbed flow the interval changes. An arbitrary reference cannot always be met within limits.

For a given positive Q and target diameter r [m], the required equilibrium speed is 4Q/(pi r²). This inverse map is a diagnostic, not a controller with access to future/true disturbances.

## 3. Sensitivities and local approximation

\[
\frac{\partial d_{eq}}{\partial Q}=\frac{d_{eq}}{2Q}>0,
\qquad
\frac{\partial d_{eq}}{\partial v}=-\frac{d_{eq}}{2v}<0.
\]

At the operating point, a=d0/(2Q0) has units s/m² and b=-d0/(2v0)=-0.005 s. Therefore

\[
\Delta d_{eq}\simeq a\Delta Q+b\Delta v,
\qquad
\frac{\Delta d_{eq}}{d_0}\simeq\frac12\frac{\Delta Q}{Q_0}-\frac12\frac{\Delta v}{v_0}.
\]

These are local Taylor approximations. A 10% speed increase at constant Q gives the exact ratio 1/sqrt(1.1), or about a 4.65374% diameter decrease; the local approximation predicts 5%. Doubling speed gives a ratio 1/sqrt(2), not a halved diameter. Halving diameter at fixed Q requires quadrupling speed. A 10% flow increase at constant speed gives sqrt(1.1), about a 4.88088% increase. If Q and v scale by the same positive factor the equilibrium diameter is unchanged exactly.

## 4. Feedback sign and information boundary

Use e=y-r [m], where y is the available measured diameter and r is the reference. If y exceeds r, the fiber appears too thick and the controller should increase pulling speed. A future PI convention with positive coefficient magnitudes is

\[
u=v_0+K_p e+K_i\int e\,dt.
\]

Here u is commanded linear speed; Kp has units 1/s, and Ki has units 1/s². The negative plant sensitivity closes negative feedback. If instead e=r-y, the command correction must have the opposite sign. This sign explanation does not select gains, anti-windup or dropout policy, and does not prove stability. Those implementation choices belong to notebook 03.

The controller will use causal sensor outputs only. True simulated d and Q belong to plant/evaluation logs, unless an explicitly labeled ideal-information reference is designed later. No equilibrium inverse is silently granted true-flow access.

## 5. Candidate phenomenological lags, not measured FrED behavior

Let u_limited be the speed command after explicit saturation and future slew limiting:

\[
\tau_v\dot v=u_{limited}-v,\qquad
\tau_d\dot d=d_{eq}(Q,v)-d.
\]

tau_v approximates effective speed-setpoint response, potentially including an inner motor-speed loop. It is not a calibrated raw motor model. tau_d approximates relaxation of the lumped diameter variable toward its equilibrium value; it is not derived from a resolved melt/tension/cooling balance. These first-order lags are hypotheses for a tractable simulator. They do not enforce a full transient inventory balance by themselves.

Illustrative tau_v=0.25 s and tau_d=2 s are analyst assumptions. Do not infer them from reported camera FPS, apply a device-specific PID gain table, or interpret tau_d as an independently measured travel time. The two assumed open-loop poles are negative, but that does not establish sampled/delayed/saturated closed-loop stability.

Around the nominal equilibrium and away from limits,

\[
\begin{bmatrix}\Delta\dot v\\\Delta\dot d\end{bmatrix}
=\begin{bmatrix}-1/\tau_v&0\\b/\tau_d&-1/\tau_d\end{bmatrix}
\begin{bmatrix}\Delta v\\\Delta d\end{bmatrix}
+\begin{bmatrix}1/\tau_v\\0\end{bmatrix}\Delta u
+\begin{bmatrix}0\\a/\tau_d\end{bmatrix}\Delta Q.
\]

With zero initial deviations, Laplace variable s and ideal unsaturated continuous commands,

\[
\frac{\Delta d(s)}{\Delta u(s)}=\frac{b}{(\tau_v s+1)(\tau_d s+1)},
\qquad
\frac{\Delta d(s)}{\Delta Q(s)}=\frac{a}{\tau_d s+1}.
\]

There is no separately calibrated transport delay in these equations. Measurement processing delay will be explicit later; a transport-delay extension must identify a spatial state/location rather than duplicating a lag or sensor latency.

## 6. Dimensionless formulation

Let F=Q/Q0, V=v/v0, D=d/d0, U=u/v0, xi=t/tau_d and alpha=tau_v/tau_d. Since Q0=pi d0²v0/4,

\[
D_{eq}=\sqrt{F/V},\quad
\alpha\frac{dV}{d\xi}=U_{limited}-V,\quad
\frac{dD}{d\xi}=\sqrt{F/V}-D.
\]

Nominal F=V=D=U=1 and alpha=0.125. Small relative deviations satisfy delta_D_eq approximately (delta_F-delta_V)/2. Later sensing stresses can be specified as sigma_d/d0, theta_m/tau_d, T_sensor/tau_d, T_control/tau_d, dropout_duration/tau_d and filter_tau/tau_d. These ratios help interpret assumptions without implying physical calibration.

## 7. Linear versus angular speed

For a no-slip fixed-radius spool, v=r_spool omega_spool, with omega in rad/s. Convert rpm n to omega=2pi n/60. Gear ratios and effective radius must be known before converting motor rpm. If radius increases during winding, constant rpm does not imply constant linear speed. This study commands linear speed directly and initially omits radius evolution. No fixed radius has been silently selected.

## 8. Handoff to simulator milestone 02

Use positive (v0,d0), Q0 and equilibrium command v0 initially. Before integration, define time step, method, controller/sensor sample periods, event order, saturation/slew behavior, acquisition and arrival timestamps, validity flags, failure reasons and dropout recovery. A proposed independent check is the analytic first-order diameter response when Q and actual v are held constant: d(t)=d_eq+[d(0)-d_eq]exp(-t/tau_d). That check remains planned.

The equilibrium implementation already rejects zero/negative/nonfinite Q, v and d rather than applying epsilon clipping. Source context is in LITERATURE_MAP.md and FOCUSED_METHODS_REVIEW.md; chosen values and provenance are in ASSUMPTIONS_AND_PARAMETERS.md.

## Milestone 02 implementation status

The candidate two-lag equations above are now integrated with held inputs and classical RK4. Their analyst-assumed physical status has not changed. Event order, acquisition/arrival separation, discrete command slew and stale-data handling are specified in SIMULATOR_PROTOCOL.md before the implementation checks. DATA_DICTIONARY.md defines logs and the controller information boundary. Independent analytic/coupled-solver comparisons and convergence check implementation accuracy only, not hardware validity.
