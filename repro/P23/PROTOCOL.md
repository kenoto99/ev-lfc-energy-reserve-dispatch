# Experiment J protocol (written after viewing the 240 archived draws of seed 598120 and before any draw below was run)
Exploratory set: seed 598120, 240 draws. Calibration: seed 598130, 240 draws. Validation V: seed 598131, 480 draws, inputs of Table 1.
Validation C: seed 598132, 480 draws, initial SOC uniform on [0.2, 0.8] and capacity 30, 60, 120 or 180 pu s, other inputs of Table 1.
Primary contrast: reserve 0.088 pu s minus local-only. Workload endpoint: total turbine travel Jy (pu), Areas 1 and 2. Reserve endpoint: time below 0.075 pu s. Guardrail: peak.
Secondary: Ju, Eg, time at the ramp limit, Ja, EV throughput, all other policies.
Service match: on the calibration set choose alpha for each policy so that mean issued remote energy sum T|q| equals that of the sigmoid at alpha 0.50. Freeze, then run V and C.
Intervals: paired percentile bootstrap, 10,000 resamples, seed 598133, pointwise. Steps 5 and 10 ms.
