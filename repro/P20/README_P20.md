# P20: sigmoid slope sensitivity (main article, Section 4.5; Supplement S6)
Run after P17 (needs ../P17/fine.csv and ../P17/plant.cpp): `python slope_sensitivity.py` from this folder.
The run is part of rebuild.sh.
It rebuilds the P17 plant with the sigmoid slope coefficient 5, 10 and 20, reruns the 240 exact-telemetry draws of Experiment I (seed 598120, 5 ms), asserts that slope 10 reproduces the archived sigmoid rows, and writes slope_summary.csv, slope_paired.csv and ../../tabSlope.tex. Intervals reuse the main-contrast resampling indices (seed 598121, 10,000 resamples).
