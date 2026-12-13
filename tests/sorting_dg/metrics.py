"""Distances to the goal for self-sorting arrays, and delayed-gratification scores.

Every distance here is an *error*: 0 at the goal, larger is further away.
Arrays are permutations of 0..n-1, so the sorted goal is a[i] == i.

Distances
---------
descents        Zhang-Goldstein-Levin's monotonicity error: number of i with a[i] < a[i-1].
                This is the quantity their delayed-gratification analysis runs on
                (third_party/cell_research/analysis/delay_gratification_analysis.py).
hamming         Cells not in their final position (their get_sorting_score).
footrule        Spearman footrule, sum |a[i] - i| (their get_spearman_distance).
kendall         Number of inverted pairs. Equals the shortest-path distance to the goal
                in the graph whose moves are adjacent swaps (bubble and insertion cells).
cayley          n - (number of cycles). Equals the shortest-path distance to the goal in the
                graph whose moves are arbitrary swaps (selection cells swap at a distance).

Restricted versions, for immovable frozen cells (a frozen cell never moves, so the plain
sorted state may be unreachable). The goal is replaced by the closest reachable state,
defined as stated in each docstring. tests/test_metrics.py checks each formula against
breadth-first search on small arrays.
"""
from __future__ import annotations

import numpy as np


# ---------------------------------------------------------------- plain distances

def descents(a: np.ndarray) -> int:
    a = np.asarray(a)
    return int(np.count_nonzero(a[1:] < a[:-1]))


def hamming(a: np.ndarray) -> int:
    a = np.asarray(a)
    return int(np.count_nonzero(a != np.arange(len(a))))


def footrule(a: np.ndarray) -> int:
    a = np.asarray(a)
    return int(np.abs(a - np.arange(len(a))).sum())


def kendall(a: np.ndarray) -> int:
    a = np.asarray(a)
    return int(np.triu(a[:, None] > a[None, :], k=1).sum())


def _cycles(perm: np.ndarray) -> int:
    n = len(perm)
    seen = np.zeros(n, dtype=bool)
    c = 0
    for i in range(n):
        if not seen[i]:
            c += 1
            j = i
            while not seen[j]:
                seen[j] = True
                j = perm[j]
    return c


def cayley(a: np.ndarray) -> int:
    a = np.asarray(a)
    return int(len(a) - _cycles(a))


# ---------------------------------------------------------------- restricted distances

def kendall_restricted(a: np.ndarray, frozen_pos: np.ndarray) -> int:
    """Adjacent-swap moves, swaps touching a frozen position forbidden.

    Elements can then never cross a frozen cell, so each segment between frozen cells
    keeps its contents. Goal: every segment sorted. Distance: inversions inside segments.
    """
    a = np.asarray(a)
    frozen = set(int(p) for p in frozen_pos)
    total, start = 0, 0
    for i in range(len(a) + 1):
        if i == len(a) or i in frozen:
            if i - start > 1:
                total += kendall_values(a[start:i])
            start = i + 1
    return total


def kendall_values(v: np.ndarray) -> int:
    v = np.asarray(v)
    return int(np.triu(v[:, None] > v[None, :], k=1).sum())


def cayley_restricted(a: np.ndarray, frozen_pos: np.ndarray) -> int:
    """Arbitrary-swap moves, swaps touching a frozen position forbidden.

    Goal: the non-frozen values sorted into the non-frozen positions (frozen stay put).
    Distance: Cayley distance of that induced arrangement.
    """
    a = np.asarray(a)
    frozen = set(int(p) for p in frozen_pos)
    free = [i for i in range(len(a)) if i not in frozen]
    vals = a[free]
    ranks = np.empty(len(vals), dtype=int)
    ranks[np.argsort(vals, kind="stable")] = np.arange(len(vals))
    return int(len(vals) - _cycles(ranks))


DISTANCES = ("descents", "hamming", "footrule", "kendall", "cayley")
RESTRICTED = ("kendall_restricted", "cayley_restricted")


def all_distances(a: np.ndarray, frozen_pos: np.ndarray | None) -> dict[str, int]:
    out = {
        "descents": descents(a),
        "hamming": hamming(a),
        "footrule": footrule(a),
        "kendall": kendall(a),
        "cayley": cayley(a),
    }
    if frozen_pos is not None:
        out["kendall_restricted"] = kendall_restricted(a, frozen_pos)
        out["cayley_restricted"] = cayley_restricted(a, frozen_pos)
    return out


# ---------------------------------------------------------------- delayed gratification

def _dedup(arr):
    res = []
    for x in arr:
        if not res or res[-1] != x:
            res.append(x)
    return res


def _runs(arr):
    """Sums of consecutive same-sign changes (their get_discrepency_arr)."""
    arr = _dedup(list(arr))
    temp = [arr[i] - arr[i - 1] for i in range(1, len(arr))]
    if not temp:
        return [0]
    res, x = [], temp[0]
    for i in range(1, len(temp)):
        if temp[i - 1] * temp[i] > 0:
            x += temp[i]
        else:
            res.append(x)
            x = temp[i]
    res.append(x)
    return res


def dg_original(errors) -> float:
    """Their avg_wandering_range, copied with print statements removed.

    For each error increase d_up followed by a decrease d_down, it scores
    (|d_down| - d_up) / d_up. Note: the function returns the running SUM of these
    scores when it exits from inside the loop (the usual exit) and the mean only on
    the other exit. Kept as is so that the paper's numbers can be reproduced.
    """
    d_arr = _runs(errors)
    first = next((i for i in range(len(d_arr)) if d_arr[i] > 0), len(d_arr))
    res, n, i = 0.0, 0, first
    if i >= len(d_arr) - 1:
        return 0.0
    while i < len(d_arr):
        j = i + 1
        if not (j < len(d_arr)) or d_arr[j] > 0:
            return res
        res += (-(d_arr[j] + d_arr[i])) / d_arr[i]
        n += 1
        i += 2
    return 0.0 if n == 0 else res / n


def dg_episodes(errors) -> list[float]:
    """Same episodes as dg_original, returned as a list (no sum/mean ambiguity)."""
    d_arr = _runs(errors)
    first = next((i for i in range(len(d_arr)) if d_arr[i] > 0), len(d_arr))
    out, i = [], first
    while i + 1 < len(d_arr) and d_arr[i + 1] < 0:
        out.append((-(d_arr[i + 1] + d_arr[i])) / d_arr[i])
        i += 2
    return out


def backtracking(errors) -> dict[str, float]:
    """Plain summary of moves away from the goal under one distance."""
    e = np.asarray(errors, dtype=float)
    if len(e) < 2:
        return {"n_moves": 0, "n_away": 0, "frac_away": 0.0, "total_away": 0.0}
    d = np.diff(e)
    away = d > 0
    return {
        "n_moves": int(len(d)),
        "n_away": int(away.sum()),
        "frac_away": float(away.mean()),
        "total_away": float(d[away].sum()),
    }
