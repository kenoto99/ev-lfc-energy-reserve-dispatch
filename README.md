# Energy-reserve-aware dispatch of electric vehicles for sampled two-area frequency control

Simulation code, synthetic scenario inputs, scenario-level outputs and table/figure scripts for the manuscript
"Energy-Reserve-Aware Dispatch of Electric Vehicles for Sampled Two-Area Frequency Control"
(K. Phanrattanachai, S. Sonasang, P. Prabpal). All inputs are synthetic. No vehicle, field or hardware-in-the-loop data are used.

## Requirements
g++ with C++17, Python 3 with numpy, scipy, pandas and matplotlib. Compiler and library versions can affect random
sequences and numerical tolerances. Run in a clean copy: `sha256sum -c SHA256SUMS`, then `bash rebuild.sh`.

## Layout
| Folder | Content |
|---|---|
| repro/P6 | Experiment A |
| repro/P7 | Experiments B and C |
| repro/P10 | Experiment D (reserve policies) |
| repro/P11 | Experiment E (telemetry and sigmoid comparator) |
| repro/P12 | Experiment F (variable report age) |
| repro/P15 | Experiment G (calibrated resource use) |
| repro/P16 | Experiment H (isolated command replay) |
| repro/P17 | Experiment I (240 paired closed-loop scenarios, seed 598120; intervals seed 598121) |
| repro/P19 | Step-size and classification checks |
| repro/P20 | Slope sensitivity of the adapted sigmoid (slopes 5, 10, 20) |
| repro/P21 | Threshold and linear-ramp comparators on the same 240 draws |

Root scripts `tables.py`, `plots.py`, `extras.py` and `reference.py` write the `tab*.tex` tables and the figure PDFs from the numerical outputs.
Further notes per experiment are in each folder (for example `repro/P20/README_P20.md` and `repro/P21/README_P21.md`).

## What is not included
The manuscript sources and the internal review notes are not part of this archive. The manuscript-consistency audit scripts that read them are omitted.
`old_verify.csv` is an archived negative control and is expected to fail its final assertion.

## Citation
Released under the MIT License (see `LICENSE`). See `CITATION.cff`. The version archived on Zenodo carries the DOI shown in the repository badge once the release is published.
