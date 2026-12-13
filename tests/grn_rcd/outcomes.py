"""Per-model memory results of Biswas, Clawson & Levin 2022, from third_party/GRN_ODE/ODE_New.mat.

Bin_Memory_Type is 35 x 8: for each model, the number of (UCS, R, CS) circuits assigned
each memory code by Clean_Results.m. Codes (from AL.m, Test_Pairing_Memory.m, Mem_Eval_US_R.m):
  1 UCS-based   2 pairing   3 transfer   4 associative (umbrella; the authors leave it out
  of their percentages)   5 long-recall associative   6 short-recall associative
  7 consolidation   8 no memory

The repo does not document ODE_New.mat. It is taken to be the paper's result file because
it is the only per-model memory table in the repo; check_against_paper() tests it against
the one per-model fact stated in the paper text (no memory in networks 3, 14, 17, 33).

Outcome variables (pick the primary one in PREDICTIONS.md before running):
  total_memory     circuits with any memory: codes 1, 2, 3, 5, 6, 7
  n_types          how many of codes 1, 2, 3, 5, 6, 7 occur at least once
  memory_fraction  total_memory / (total_memory + code 8)
  has_associative  code 4 > 0 (0/1)
"""
from __future__ import annotations

from pathlib import Path

import numpy as np
from scipy.io import loadmat

TP = Path(__file__).resolve().parent.parent / "third_party" / "GRN_ODE"
MEM_CODES = [1, 2, 3, 5, 6, 7]
OUTCOMES = ("total_memory", "n_types", "memory_fraction", "has_associative")


def memory_table() -> np.ndarray:
    return np.asarray(loadmat(str(TP / "ODE_New.mat"), simplify_cells=True)["Bin_Memory_Type"], dtype=float)


def outcomes() -> dict[int, dict[str, float]]:
    M = memory_table()
    out = {}
    for j, row in enumerate(M):
        mem = row[[c - 1 for c in MEM_CODES]]
        total = float(mem.sum())
        none = float(row[7])
        out[j + 1] = {
            "total_memory": total,
            "n_types": float((mem > 0).sum()),
            "memory_fraction": total / (total + none) if total + none else 0.0,
            "has_associative": float(row[3] > 0),
        }
    return out


def check_against_paper() -> tuple[bool, str]:
    no_mem = sorted(k for k, v in outcomes().items() if v["total_memory"] == 0)
    stated = [3, 14, 17, 33]
    return no_mem == stated, f"models with no memory in ODE_New.mat: {no_mem}; paper text: {stated}"
