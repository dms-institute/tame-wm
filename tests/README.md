# TAME tests

## Goal dynamics revision

From the root, run `python3 -m pytest -q tests/test_dynamics.py`. Individual scripts run directly with Python 3.10+ and assertions enabled. These checks are separate from the four historical tests in [PREDICTIONS.md](PREDICTIONS.md).

| Directory | Check |
|---|---|
| collective_regulation | Compensation under actuator clamps |
| goal_selection | Symmetry breaking, cancellation and isolated memories |
| goal_identification | Reference, sensor and actuator interventions |
| iterated_dynamics | Policy covers, block coding, predictive quotients and rule edits |
| memory_seeds | Trace reconstruction versus fixed-site recall |
| grounded_integration | Fixed habit, circular-inference delusion and grounded goal creation |
| regenerative_memory | Published aggregate rates, sensitivity and independent calculation |

The [analysis report](regenerative_memory/REPORT.md) documents retrospective choices. Python reproduces the example outputs, while [the Lean file](../proofs/Dynamics.lean) verifies a subset of the general statements.

## Historical experiments

The first two tests were preregistered in `PREDICTIONS.md`
(2026-11-25) and run. Results are recorded in the world models (2026-11-26):

- Test 1 (sorting): supported. Under the cells' own geodesic, delayed gratification is exactly 0
  for bubble and insertion. For selection, ~45% of moves go backward whether or not frozen cells
  are present. Recorded in `World_Model/TAME_WM`.
- Test 2 (GRN): against. Structural RCD adds nothing beyond network size or raw path count.
  Recorded in `World_Model/DMST_WM`, together with the follow-up: a state-dependent RCD
  measured before and after conditioning.

## Setup

```bash
cd tests
.venv/bin/python -m pytest -q -p no:warnings sorting_dg grn_rcd   # 25 setup checks
```

Install the packages in `requirements.txt` and provide the two upstream checkouts listed below for the historical setup checks.

## Test 1: Delayed gratification in self-sorting arrays (`sorting_dg/`)

Zhang, Goldstein & Levin 2023 report that self-sorting arrays temporarily move away from
sorted order to get around frozen cells ("delayed gratification"). Their score uses one distance
(adjacent pairs out of order). This test recomputes it on the same runs under several
distances, including the shortest-path distance in the space of moves each cell type can make.

```bash
cd sorting_dg
../.venv/bin/python run_sorting.py --out results/raw     # ~10 min on 11 cores
../.venv/bin/python analyze_sorting.py                    # needs PREDICTIONS.md filled in
```

- `run_sorting.py` drives the authors' cell classes (`third_party/cell_research`) with no
  threads, one atomic move at a time in random order. In their threaded version every
  compare-and-swap runs inside a single lock, so this is the same set of moves interleaved
  at random. `--frozen-types movable immovable` covers both kinds of frozen cell in the paper.
- `metrics.py` holds the distances and two scores: `dg_original` is the authors' function
  copied exactly, and `dg_episodes` gives the same episodes without its sum-or-mean quirk.
- `test_sorting.py` checks each shortest-path formula against breadth-first search, checks
  `dg_original` against the authors' code, and checks that the driver behaves correctly.

Not reproduced exactly: the timing of their real threads. Their published `.npy` traces
are not in the repo, so their exact numbers cannot be compared directly.

## Test 2: RCD and memory in gene regulatory networks (`grn_rcd/`)

Biswas, Clawson & Levin 2022 counted memory circuits in 35 BioModels ODE networks.
This test asks whether the RCD of each network's regulatory graph predicts its memory, and
whether it does better than size, density, cycle counts and raw path counts.

```bash
cd grn_rcd
../.venv/bin/python extract_graphs.py --validate          # already run; rebuilds graphs.json
../.venv/bin/python analyze_grn.py --outcome total_memory # needs PREDICTIONS.md filled in
```

- `extract_graphs.py` rebuilds the graphs from the authors' stored ODE equations using
  their edge rule. With their MATLAB substring matching it reproduces their saved degrees
  for all 35 networks. The default matches whole names instead, because substring matching
  treats `React1` as also matching `React10`–`React19`.
- `outcomes.py` reads their per-network memory table (`ODE_New.mat`). The file is
  undocumented. It matches the paper text on which networks have no memory (3, 14, 17, 33).
- `rcd.py` implements RCD (your current definition) and C_D, each open choice is a
  parameter, along with the baselines.
- `analyze_grn.py` reports Spearman correlations, permutation p-values, partial correlations
  controlling for size, leave-one-out ranges, and bootstrap intervals for RCD against each baseline.

Limits: there are only 35 networks. The authors' 500 random networks are not in the repo,
so the biological-versus-random comparison is not available. The model parameter files are
also missing, so the networks cannot be re-simulated, for example to test persuadability.

## Provenance

| | source | commit |
|---|---|---|
| `third_party/cell_research` | github.com/Zhangtaining/cell_research | 1fd2bd5 (2024-10-30) |
| `third_party/GRN_ODE` | github.com/wesleypclawson/GRN_ODE | aaa60c3 (2022-11-22) |
