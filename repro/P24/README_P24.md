# P24: Experiment K, matched EV throughput (main article, Section 4.7, Figure 4; Supplement S9)
Run after P23 with GNU g++, from this folder:

    g++ -std=c++17 -O3 -fPIC -shared plant_matched.cpp -o plant.so && python matched.py && python figures.py .

The solver is the P23 plant with two more headroom floors, the minimum headroom and an optional trace. PROTOCOL.md was written before the runs.
The script first repeats one archived P23 policy and stops if the compiler gives a different noise sequence.
Sets in the outputs: V, 480 draws (seed 598141); C, 480 draws with continuous initial SOC (seed 598142). Policies ending in _m use calibration.csv (seed 598140).
Outputs: calibration.csv, summary.csv, paired.csv, strata.csv, numerics.csv, grid.csv and latency.csv (exploratory, calibration draws), traces.csv, trials.csv.gz.
Figures: tradeoff.pdf (main Figure 4), forest.pdf (S7), surface.pdf (S8), traces.pdf (S9).
Archived run: Python 3.13.18, NumPy 2.5.3, pandas 3.0.5, Matplotlib 3.11.2, g++ (Ubuntu 13.3.0-6ubuntu2~24.04.2) 13.3.0.
