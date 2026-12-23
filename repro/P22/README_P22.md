# P22: local-only control on the Experiment I draws (main article, Section 4.3, Table 4)
Run after P17 with GNU g++, from this folder:

    cp ../P17/run.py . && g++ -std=c++17 -O3 -fPIC -shared ../P17/plant.cpp -o plant.so && python local_only.py

It sets the remote share to zero on the 240 draws (seed 598120) for the exact, full-availability and near-limit designs at 5 and 10 ms.
It stops if the compiler does not reproduce the archived P17 noise sequence. Paired intervals use seed 598121 and 10,000 resamples, as in P17.
Outputs: local_only.csv, local_only_summary.csv, local_only_paired.csv.
