# Start here: TAME World Model

This repo formalizes Michael Levin's Technological Approach to Mind Everywhere (TAME) framework in WMFS, with a differential-geometric account of problem spaces, goal-dynamics proofs, four preregistered tests on Levin-lab code and data, and a separate retrospective analysis. TAME claims are attributed to their published sources.

## Read in

1. [PAPER.md](PAPER.md): the working preprint and the argument.
2. [proofs/GoalDynamics.md](proofs/GoalDynamics.md) and [proofs/Communication.md](proofs/Communication.md): the derivations.
3. `TAME_WM/`: the machine-checked model (`definitions/`, `observations.jsonl`, `hypotheses.jsonl`).
4. [tests/PREDICTIONS.md](tests/PREDICTIONS.md): the preregistered predictions, then the test folders (`sorting_dg/`, `grn_rcd/`, `chimeric_clustering/`, `pigozzi_grn/`).

## Settled vs open

- **Settled:** the proofs in `proofs/` and the preregistered predictions, which are hashed into each results file so they cannot be edited after a run.
- **Open:** the next steps in PAPER.md section 6, including re-simulating GRN trajectories from BioModels SBML and testing the stress-separation readout on real time-lapse data.

## Setup

Use Python 3 with NumPy and SciPy. `TAME_support/simulate_stress_readings.py` simulates the four geometric stress readings; each folder under `tests/` has its own driver and instructions. Check the model with `wmfs check TAME_WM` from [world-model](https://git.dmsinstitute.org/DMSI/world-model). Analysis scripts refuse to run while a prediction section still has a TODO or no `Written on:` date.

## Good first tasks

1. Reproduce one of the four tests from its folder and confirm the recorded results.
2. Re-simulate the GRN models from BioModels SBML (PAPER.md section 6, item 2).
3. Check a step in `proofs/GoalDynamics.md` and report any gap.
4. Audit source attributions in `TAME_WM/observations.jsonl` against the cited papers.

## How to propose changes

1. Create a branch from `main`. Keep each change to one claim, proof or test.
2. For a new test, write and date its prediction in `tests/PREDICTIONS.md` before running anything.
3. Open a pull request against `main` on [DMSI Git](https://git.dmsinstitute.org/DMSI) with the commands you ran and their output.

## Who to ask

David (DMSI). Open an issue on DMSI Git for questions, or mention it in your pull request.
