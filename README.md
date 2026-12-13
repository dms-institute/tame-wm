# TAME World Model (`tame-wm`)

A formalization of Michael Levin's **Technological Approach to Mind Everywhere (TAME)** framework in WMFS (World Model Format Specification), together with preregistered empirical and simulation tests. Part of the [Dynamical Motif Systems Institute](https://dmsinstitute.org).

## Attribution & Citation

This repository formalizes concepts, definitions, and empirical predictions from Michael Levin's TAME framework. All TAME claims are attributed directly to their published sources in `TAME_WM/observations.jsonl` and `TAME_WM/definitions/levin_tame.jsonl`, with separate translation records where mathematical formalizations differ or introduce rival hypotheses.

Primary reference:
- Levin, M. (2022). *Technological Approach to Mind Everywhere: An Experimentally-Grounded Framework for Understanding Diverse Bodies and Minds*. Frontiers in Systems Neuroscience, 16:768201. https://doi.org/10.3389/fnsys.2022.768201

## Contents

- **[`PAPER.md`](PAPER.md)** — Working preprint draft: *A Differential-Geometric Formalization of TAME: Intrinsic Problem-Space Metrics, Higher-Order Flows, and Four Preregistered Tests on Levin-Lab Benchmarks*.
- **`TAME_WM/`** — Machine-checked WMFS world model (`definitions/`, `observations.jsonl`, `hypotheses.jsonl`), including the differential-geometric problem-space, first/second-order cognitive flow ($\Phi_1, \Phi_2$), and operational integration definitions.
- **`TAME_support/`** — Scripts used to build, inspect, and simulate the four geometric stress readings (`simulate_stress_readings.py`).
- **`tests/`** — Four preregistered tests on Levin-lab code and data (`PREDICTIONS.md`, `sorting_dg/`, `grn_rcd/`, `chimeric_clustering/`, `pigozzi_grn/`).

## Checking the world model and running tests

```bash
# Check TAME_WM with the WMFS checker from world-model
python3 /path/to/world-model/tools/wmfs.py check TAME_WM

# Run the test suites
pytest tests/
```

## License

Code (`TAME_support/`, `tests/`) is licensed under Apache-2.0 (`LICENSE`). World-model records and writing (`TAME_WM/`, `*.md`) are licensed under CC-BY-4.0 (`LICENSE-CC-BY-4.0`).
