# P25: Experiment L, unequal areas and the local gain by share grid (main article, Section 4.8; Supplement S10)
Run after P24 with GNU g++, from this folder:

    g++ -std=c++17 -O3 -fPIC -shared plant_unequal.cpp -o plant.so && python robust.py

The solver is the P24 plant with a relative rating and separate governor and turbine time constants for Area 2. PROTOCOL.md was written before the runs.
The script first repeats one archived P23 policy and stops if the compiler gives a different noise sequence.
Sets in the outputs: R, 480 draws (seed 598150); N, 240 near-limit draws (seed 598151). Model names give policy|relative rating, or gain|share|reserve.
Outputs: summary.csv (means, paired differences and intervals), numerics.csv, trials.csv.gz.
Archived run: Python 3.13.18, NumPy 2.5.3, pandas 3.0.5, Matplotlib 3.11.2, g++ (Ubuntu 13.3.0-6ubuntu2~24.04.2) 13.3.0.
