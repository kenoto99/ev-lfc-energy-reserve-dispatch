# P23: Experiment J, generator workload (main article, Section 4.6, Table 5; Supplement S8)
Run after P17 with GNU g++, from this folder:

    g++ -std=c++17 -O3 -fPIC -shared plant_workload.cpp -o plant.so && python workload.py

The solver is the P17 plant with added outputs for the generator reference and turbine power, and with the threshold and ramp policies of P21.
The script stops if the compiler does not reproduce the archived P17 noise sequence. PROTOCOL.md lists the endpoints and seeds.
Sets in the outputs: E, 240 draws of Experiment I (seed 598120); V, 480 draws (seed 598131); C, 480 draws with continuous initial SOC (seed 598132).
Policies ending in _m use the calibrated remote fraction in calibration.csv (seed 598130). Intervals use seed 598133 and 10,000 resamples.
Outputs: calibration.csv, summary.csv, paired.csv, trials.csv.gz.
