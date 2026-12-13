"""Checks that the setup is correct. None of these look at delayed-gratification results.

  - each geodesic formula in metrics.py equals breadth-first-search distance on small arrays
  - dg_original matches the authors' function on hand-made traces
  - the driver terminates, records one swap per step, and respects frozen cells
"""
from __future__ import annotations

import itertools
import random
import sys
from collections import deque
from pathlib import Path

import numpy as np
import pytest

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import metrics  # noqa: E402


def bfs_dist(start, moves, goals):
    start = tuple(start)
    seen = {start: 0}
    q = deque([start])
    while q:
        s = q.popleft()
        if s in goals:
            return seen[s]
        for i, j in moves:
            t = list(s)
            t[i], t[j] = t[j], t[i]
            t = tuple(t)
            if t not in seen:
                seen[t] = seen[s] + 1
                q.append(t)
    raise AssertionError("goal unreachable")


@pytest.mark.parametrize("n", [3, 4, 5, 6])
def test_kendall_and_cayley_are_geodesics(n):
    adj = [(i, i + 1) for i in range(n - 1)]
    allp = list(itertools.combinations(range(n), 2))
    goal = {tuple(range(n))}
    for p in itertools.permutations(range(n)):
        assert metrics.kendall(np.array(p)) == bfs_dist(p, adj, goal)
        assert metrics.cayley(np.array(p)) == bfs_dist(p, allp, goal)


def _goal_adjacent(p, frozen):
    p = list(p)
    out, start = p[:], 0
    for i in range(len(p) + 1):
        if i == len(p) or i in frozen:
            out[start:i] = sorted(p[start:i])
            start = i + 1
    return tuple(out)


def _goal_any(p, frozen):
    p = list(p)
    free = [i for i in range(len(p)) if i not in frozen]
    vals = sorted(p[i] for i in free)
    out = p[:]
    for i, v in zip(free, vals):
        out[i] = v
    return tuple(out)


@pytest.mark.parametrize("n,frozen", [(5, {2}), (6, {1, 4}), (6, {0}), (6, {5, 2})])
def test_restricted_geodesics(n, frozen):
    adj = [(i, i + 1) for i in range(n - 1) if i not in frozen and i + 1 not in frozen]
    allp = [(i, j) for i, j in itertools.combinations(range(n), 2) if i not in frozen and j not in frozen]
    fp = np.array(sorted(frozen))
    for p in itertools.permutations(range(n)):
        assert metrics.kendall_restricted(np.array(p), fp) == bfs_dist(p, adj, {_goal_adjacent(p, frozen)})
        assert metrics.cayley_restricted(np.array(p), fp) == bfs_dist(p, allp, {_goal_any(p, frozen)})


def test_plain_counts():
    a = np.array([2, 0, 1, 3])
    assert metrics.descents(a) == 1
    assert metrics.hamming(a) == 3
    assert metrics.footrule(a) == 4


def _their_avg_wandering_range():
    """Load the authors' function from their analysis file without running its script part."""
    src = (HERE.parent / "third_party/cell_research/analysis/delay_gratification_analysis.py").read_text()
    body = src.split("def dedup")[1].split("def get_max_delay_gratification")[0]
    ns = {}
    exec("def dedup" + body.replace("print(", "(lambda *a, **k: None)("), ns)
    return ns["avg_wandering_range"]


def test_dg_original_matches_authors():
    theirs = _their_avg_wandering_range()
    rng = random.Random(0)
    for _ in range(500):
        trace = [rng.randint(0, 9) for _ in range(rng.randint(1, 40))]
        assert metrics.dg_original(trace) == pytest.approx(theirs(trace))


@pytest.mark.parametrize("algo", ["bubble", "insertion", "selection"])
@pytest.mark.parametrize("frozen_type,n_frozen", [("movable", 0), ("movable", 2), ("immovable", 2)])
def test_driver_runs(algo, frozen_type, n_frozen):
    import run_sorting
    values = list(np.random.default_rng(1).permutation(14))
    r = run_sorting.run_one(values, algo, n_frozen, frozen_type, seed=3, distinct_frozen=True, max_ticks=10**6)
    assert r["stopped"]
    assert sorted(r["final"].tolist()) == list(range(14))
    series = r["series"]["kendall"]
    assert len(series) == r["n_swaps"] + 1
    if frozen_type == "immovable":
        for pos in r["frozen_pos"]:
            assert r["final"][pos] == values[pos]
    if n_frozen == 0:
        assert r["final"].tolist() == list(range(14))
