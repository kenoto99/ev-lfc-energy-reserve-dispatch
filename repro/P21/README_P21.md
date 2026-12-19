# P21: simpler SOC-based comparators (V13, Section 9.5, Table 9)

Run from repro/P21 after P17 has produced fine.csv (needs g++ C++17, numpy, pandas):

    cd repro/P21 && python comparators.py

It rebuilds ../P17/plant.cpp with the sigmoid gain replaced by (a) a hard SOC threshold at 0.30 and at 0.40,
(b) a linear ramp from 0 at z=0.20 to 1 at z=0.50, and the unchanged sigmoid as a check. It reruns the 240
exact-telemetry draws of Experiment I (seed 598120, 5 ms, eta 0.95) and asserts that the sigmoid rerun
reproduces the archived rows. Paired intervals use seed 598121 and 10,000 resamples as in P17 and P20.
Outputs: comp_summary.csv, comp_paired.csv, ../../tabComp.tex. Thresholds 0.30 and 0.40 give identical
results on these draws (initial SOC 0.205, 0.5 or 0.795: 83, 82 and 75 draws), so tabComp.tex lists 0.30 only.
Add the line to rebuild.sh and the new files to SHA256SUMS when merging into the main package.
