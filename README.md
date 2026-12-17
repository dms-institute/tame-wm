# TAME World Model (`tame-wm`)

A formalization of Michael Levin's **Technological Approach to Mind Everywhere (TAME)** framework in WMFS (World Model Format Specification), with four preregistered tests, mathematical models of goal selection, and a separate retrospective analysis. Part of the [Dynamical Motif Systems Institute](https://dmsinstitute.org).

New contributors: see [START_HERE.md](START_HERE.md).

## Attribution & Citation

This repository formalizes concepts, definitions, and empirical predictions from Michael Levin's TAME framework. All TAME claims are attributed directly to their published sources in `TAME_WM/observations.jsonl` and `TAME_WM/definitions/levin_tame.jsonl`, with separate translation records where mathematical formalizations differ or introduce rival hypotheses.

Primary reference:
- Levin, M. (2022). *Technological Approach to Mind Everywhere: An Experimentally-Grounded Framework for Understanding Diverse Bodies and Minds*. Frontiers in Systems Neuroscience, 16:768201. https://doi.org/10.3389/fnsys.2022.768201

## Contents

- **[`PAPER.md`](PAPER.md)** — Working preprint draft: *A Differential-Geometric Formalization of TAME: Intrinsic Problem-Space Metrics, Higher-Order Flows, and Four Preregistered Tests on Levin-Lab Benchmarks*.
- **`TAME_WM/`** — Machine-checked WMFS world model (`definitions/`, `observations.jsonl`, `hypotheses.jsonl`), including the differential-geometric problem-space, first/second-order cognitive flow ($\Phi_1, \Phi_2$), and operational integration definitions.
- **`TAME_support/`** — Scripts used to build, inspect, and simulate the four geometric stress readings (`simulate_stress_readings.py`).
- **`tests/`** — Four preregistered tests on Levin-lab code and data (`PREDICTIONS.md`, `sorting_dg/`, `grn_rcd/`, `chimeric_clustering/`, `pigozzi_grn/`).

## Goal dynamics and proofs

Start with [the paper](PAPER.md) for the argument and [the mathematical appendix](proofs/GoalDynamics.md) for the derivations. The [communication appendix](proofs/Communication.md) covers fixed-length instructions and independent repetitions.

- **Goal selection.** Two coupled memories can defend a reference that decays in isolation. The model predicts when this preference disappears as coupling changes.
- **Abstraction.** A higher-level description must preserve distinctions that future edits can expose. The appendix derives the minimum information needed to recover them.
- **Regeneration.** A [retrospective analysis](tests/regenerative_memory/REPORT.md) tests a binary outcome model against published planarian cohorts. The source data do not identify the biological mechanism or establish autonomous goal formation.

[Lean source](proofs/Dynamics.lean) verifies selected theorems using only Std. The WMFS checker validates the records and their dependencies. The new records use informal form and distinguish observations, model results and conjectures.

```bash
# From the repository root, tested with Lean 4.33.0-rc1
lean proofs/Dynamics.lean
# Python 3.10+ with pytest, no external datasets for these ten checks
python3 -m pytest -q tests/test_dynamics.py
```

## Checking the world model and running tests

```bash
# Check TAME_WM with the WMFS checker from world-model
python3 /path/to/world-model/tools/wmfs.py check TAME_WM

# For the full suite, first install the upstream inputs listed in tests/README.md
pytest tests/
```

## License

Code (`TAME_support/`, `tests/`, `proofs/*.lean`) is licensed under Apache-2.0 (`LICENSE`). World-model records and writing (`TAME_WM/`, `*.md`) are licensed under CC-BY-4.0 (`LICENSE-DATA.md`).
