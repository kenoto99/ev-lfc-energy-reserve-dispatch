# Experiment L protocol (written on 24 December 2026, before any draw below was run)
Prompted by review comments on V21. It tests where the findings of Experiments I to K hold. No policy or reserve is selected here.
Findings under test. F1: at reserve 0.088 pu s remote dispatch adds cases below the 0.075 pu s floor to those of local control. F2: at reserve 0.150 pu s it adds none. F3: at reserve 0.150 pu s it lowers Eg relative to local control.
Draws. R: seed 598150, 480 draws, inputs of main Table 1. N: seed 598151, 240 near-limit draws, the same inputs with capacity 30 pu s and starting SOC alternating between 0.203 and 0.797.
Part 1, unequal areas (set R). Area 2 has rho times the rating of Area 1, with rho 0.5 or 2. On the common base its inertia, damping, inverse droop, frequency bias and turbine rate limit scale with rho. Its governor and turbine time constants are 0.15 and 0.50 s instead of 0.08 and 0.30 s. PI gains are unchanged. rho 1 with equal time constants is the reference. These are illustrative values. Policies: local, fixed, sigmoid, reserves 0.088 and 0.150 pu s at alpha 0.50 and g 0.125 pu/Hz.
Part 2, local gain and share (sets R and N, equal areas). g 0, 0.0625, 0.125, 0.250 pu/Hz by alpha 0, 0.15, 0.30, 0.50, 0.75, for reserves 0.088 and 0.150 pu s. Each cell is compared with alpha 0 at the same g.
Outcomes: added cases below the floor (below under the policy and not under local control), removed cases, cases at an SOC limit, Eg, throughput, Jy, peak.
A finding is reported as failing in a cell when the added count contradicts F1 or F2, or when the interval for F3 includes zero or lies above it.
All runs at 5 and 10 ms. Paired percentile bootstrap, 10,000 resamples, seed 598152, pointwise.
