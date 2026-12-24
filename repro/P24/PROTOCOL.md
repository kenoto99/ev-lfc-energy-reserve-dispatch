# Experiment K protocol (written on 24 December 2026, before any draw below was run)
Question: at equal mean EV throughput, how do the dispatch policies compare in generation deviation and remaining headroom?
Draws. Calibration: seed 598140, 240 draws, inputs of main Table 1. Validation V: seed 598141, 480 draws, same inputs. Validation C: seed 598142, 480 draws, initial SOC uniform on [0.2, 0.8], capacity 30, 60, 120 or 180 pu s.
Matching. For each policy, alpha is chosen on the calibration set so that mean delivered EV throughput equals that of the sigmoid at alpha 0.50. Alphas are frozen before V and C are run. Tolerance on V and C: 5% of the sigmoid mean. A policy outside the tolerance is reported as unmatched and is not refitted.
Primary contrast: reserve 0.150 pu s minus sigmoid, both at matched throughput, on V. Primary endpoint: absolute generation deviation Eg. Risk endpoint: cases below the 0.075 pu s floor.
Secondary: Jy, Ju, peak, Ja, time at the ramp limit, time below the floor, floors of 0.050 and 0.100 pu s, all other policies.
No margin for equivalence was justified, so intervals that include zero are not read as equivalence.
Exploratory, calibration set only: reserve by alpha grid; order delay by telemetry age grid.
Numerics: 5 and 10 ms for all validation runs, 2.5 ms for the first 120 draws of each validation set.
Traces: among V draws exposed below 0.075 pu s with reserve 0.088 at alpha 0.50 and not under local control, the draw whose exposure time is closest to the median.
Intervals: paired percentile bootstrap over scenarios, 10,000 resamples, seed 598143, pointwise.
