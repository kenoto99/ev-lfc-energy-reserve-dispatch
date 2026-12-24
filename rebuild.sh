#!/bin/bash
set -eu
export OPENBLAS_NUM_THREADS=1
export MATPLOTLIBRC="$PWD/matplotlibrc"
for dir in P6 P7; do
 (cd repro/$dir
 g++ -O3 -std=c++17 -fPIC -shared plant.cpp -o plant.so
 if [ "$dir" = P6 ]; then python factorial.py; else python sweep.py; python diagnostic.py; python paired.py; python center.py; python extended.py; python crossed.py; fi)
done
(cd repro/P10 && g++ -std=c++17 -O3 -fPIC -shared plant.cpp -o plant.so && python test.py && python stress.py && python analyze.py)
(cd repro/P11 && g++ -std=c++17 -O3 -fPIC -shared plant.cpp -o plant.so && python telemetry.py && python comparator.py && python audit.py && python graph.py)
python plots.py
(cd repro/P12 && g++ -std=c++17 -O3 -fPIC -shared plant.cpp -o plant.so && python stress.py && python verify.py)
python extras.py
python reference.py
python tables.py
(cd repro/P15 && g++ -O3 -std=c++17 -fPIC -shared plant.cpp -o plant.so && python experiment.py && python interpolate.py && python analyze.py && python regression.py)
(cd repro/P16 && python replay.py && python replay.py --confirm && python report.py)
(cd repro/P17 && g++ -std=c++17 -O3 -fPIC -shared plant.cpp -o plant.so && python experiment.py && python report.py && python ablation.py && python check.py)
(cd repro/P19 && g++ -std=c++17 -O3 -fPIC -shared ../P17/plant.cpp -o plant.so && python verify.py && python sensitivity.py)
(cd repro/P20 && python slope_sensitivity.py)
(cd repro/P21 && python comparators.py)
(cd repro/P22 && cp ../P17/run.py . && g++ -std=c++17 -O3 -fPIC -shared ../P17/plant.cpp -o plant.so && python local_only.py)
(cd repro/P23 && g++ -std=c++17 -O3 -fPIC -shared plant_workload.cpp -o plant.so && python workload.py)
(cd repro/P24 && g++ -std=c++17 -O3 -fPIC -shared plant_matched.cpp -o plant.so && python matched.py && python figures.py .)
(cd repro/P25 && g++ -std=c++17 -O3 -fPIC -shared plant_unequal.cpp -o plant.so && python robust.py)
python main_figures.py . .
