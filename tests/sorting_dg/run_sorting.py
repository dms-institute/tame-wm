"""Run the Zhang-Goldstein-Levin cell-view sorting experiments and record distance traces.

The cells are the authors' own classes (third_party/cell_research, commit 1fd2bd5).
Their experiments run each cell as a thread, and every cell's compare-and-swap happens
inside one shared lock. Here no threads are started. At each tick one non-frozen cell is
picked uniformly at random and its move() is called, which is a random interleaving of
the same atomic moves. The stop rule is theirs (no_cells_should_move), checked every n ticks.

Frozen cells:
  movable    the code exactly as published: a frozen cell never starts a swap,
             but other cells can swap with it.
  immovable  their commented-out variant: swap() also refuses when the target is frozen.

After every swap the full array is snapshotted (as their StatusProbe does) and every
distance in metrics.py is computed on it. Output: one .npz per condition in --out.

Usage:
  python run_sorting.py --out results/raw            # paper settings: n=100, 100 reps
  python run_sorting.py --out /tmp/x --n 12 --reps 2 --frozen 0 1   # quick
"""
from __future__ import annotations

import argparse
import json
import os
import random
import sys
import threading
import time
from multiprocessing import Pool
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "third_party" / "cell_research"))
sys.path.insert(0, str(HERE))

from modules.multithread.BubbleSortCell import BubbleSortCell  # noqa: E402
from modules.multithread.InsertionSortCell import InsertionSortCell  # noqa: E402
from modules.multithread.SelectionSortCell import SelectionSortCell  # noqa: E402
from modules.multithread.CellGroup import CellGroup, GroupStatus  # noqa: E402
from modules.multithread.MultiThreadCell import CellStatus, MultiThreadCell  # noqa: E402
from modules.multithread.StatusProbe import StatusProbe  # noqa: E402

import metrics  # noqa: E402

CELL_CLASSES = {"bubble": BubbleSortCell, "insertion": InsertionSortCell, "selection": SelectionSortCell}

_original_swap = MultiThreadCell.swap


def _immovable_swap(self, target_position, skip_stats=False):
    target = self.cells[int(target_position[0])]
    if target.status == CellStatus.FREEZE:
        if not self.tried_to_swap_with_frozen:
            self.status_probe.count_frozen_cell_attempt()
            self.tried_to_swap_with_frozen = True
        return
    return _original_swap(self, target_position, skip_stats)


def set_frozen_type(kind: str) -> None:
    MultiThreadCell.swap = _immovable_swap if kind == "immovable" else _original_swap


def build(values, algo, n_frozen, rng: random.Random, distinct_frozen: bool):
    lock = threading.Lock()
    probe = StatusProbe()
    n = len(values)
    left, right = (0, 1), (n - 1, 1)
    cells = []
    cls = CELL_CLASSES[algo]
    for i, v in enumerate(values):
        # fresh lists: the classes use mutable default arguments shared across instances
        cells.append(cls(i + 1, v, lock, (i, 1), cells, left, right, probe,
                         disable_visualization=True, swapping_count=[0], export_steps=[]))
    group = CellGroup(cells, cells, 0, left, right, GroupStatus.ACTIVE, lock, 10**9, 10**9)
    for c in cells:
        c.group = group
    if distinct_frozen:
        idx = rng.sample(range(n), n_frozen)
    else:  # as published: random.randint with replacement, so duplicates are possible
        idx = [rng.randint(0, n - 1) for _ in range(n_frozen)]
    for i in idx:
        cells[i].set_cell_to_freeze()
    return cells, probe


def no_cells_should_move(cells) -> bool:  # theirs, verbatim logic
    for c in cells:
        if c.status == CellStatus.SLEEP:
            return False
        if c.status == CellStatus.ACTIVE and c.should_move():
            return False
    return True


def run_one(values, algo, n_frozen, frozen_type, seed, distinct_frozen, max_ticks):
    set_frozen_type(frozen_type)
    rng = random.Random(seed)
    random.seed(seed)  # their classes call the global random (bubble's left/right choice)
    cells, probe = build(values, algo, n_frozen, rng, distinct_frozen)
    frozen_pos = np.array(sorted({i for i, c in enumerate(cells) if c.status == CellStatus.FREEZE}), dtype=int)
    actors = [c for c in cells if c.status != CellStatus.FREEZE]
    n = len(cells)
    ticks, stopped = 0, False
    while ticks < max_ticks:
        for _ in range(n):
            rng.choice(actors).move()
            ticks += 1
        if no_cells_should_move(cells):
            stopped = True
            break
    init = np.array(values, dtype=int)
    snaps = [init] + [np.asarray(s, dtype=int) for s in probe.sorting_steps]
    restricted = frozen_pos if frozen_type == "immovable" else None
    names = list(metrics.DISTANCES) + (list(metrics.RESTRICTED) if restricted is not None else [])
    series = {k: np.empty(len(snaps), dtype=np.int32) for k in names}
    for t, a in enumerate(snaps):
        d = metrics.all_distances(a, restricted)
        for k in names:
            series[k][t] = d[k]
    return {
        "series": series,
        "initial": init,
        "final": snaps[-1],
        "frozen_pos": frozen_pos,
        "ticks": ticks,
        "stopped": stopped,
        "n_swaps": len(snaps) - 1,
        "frozen_attempts": probe.frozen_swap_attempts,
    }


def run_condition(args_tuple):
    algo, n_frozen, frozen_type, n, reps, seed, distinct_frozen, max_ticks, out = args_tuple
    rng = np.random.default_rng([seed, n_frozen, ["bubble", "insertion", "selection"].index(algo),
                                 0 if frozen_type == "movable" else 1])
    runs = []
    for r in range(reps):
        values = rng.permutation(n).tolist()  # same permutations across algorithms for a given rep
        runs.append(run_one(values, algo, n_frozen, frozen_type, int(rng.integers(2**31)),
                            distinct_frozen, max_ticks))
    keys = runs[0]["series"].keys()
    payload = {
        "meta": json.dumps({"algo": algo, "n_frozen": n_frozen, "frozen_type": frozen_type, "n": n,
                            "reps": reps, "seed": seed, "distinct_frozen": distinct_frozen,
                            "max_ticks": max_ticks}),
        "initial": np.stack([r["initial"] for r in runs]),
        "final": np.stack([r["final"] for r in runs]),
        "ticks": np.array([r["ticks"] for r in runs]),
        "stopped": np.array([r["stopped"] for r in runs]),
        "n_swaps": np.array([r["n_swaps"] for r in runs]),
        "frozen_attempts": np.array([r["frozen_attempts"] for r in runs]),
    }
    for r_i, r in enumerate(runs):
        payload[f"frozen_pos_{r_i}"] = r["frozen_pos"]
        for k in keys:
            payload[f"{k}_{r_i}"] = r["series"][k]
    path = Path(out) / f"{algo}_{frozen_type}_f{n_frozen}.npz"
    np.savez_compressed(path, **payload)
    return str(path), sum(not r["stopped"] for r in runs)


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--out", required=True)
    p.add_argument("--algos", nargs="+", default=["bubble", "insertion", "selection"])
    p.add_argument("--frozen", nargs="+", type=int, default=[0, 1, 2, 3, 4, 5])
    p.add_argument("--frozen-types", nargs="+", default=["movable", "immovable"])
    p.add_argument("--n", type=int, default=100)
    p.add_argument("--reps", type=int, default=100)
    p.add_argument("--seed", type=int, default=20261119)
    p.add_argument("--distinct-frozen", action="store_true",
                   help="sample frozen cells without replacement (published code allows duplicates)")
    p.add_argument("--max-ticks", type=int, default=5_000_000)
    p.add_argument("--jobs", type=int, default=max(1, (os.cpu_count() or 2) - 1))
    a = p.parse_args(argv)
    Path(a.out).mkdir(parents=True, exist_ok=True)
    jobs = [(algo, f, ft, a.n, a.reps, a.seed, a.distinct_frozen, a.max_ticks, a.out)
            for algo in a.algos for f in a.frozen for ft in a.frozen_types
            if not (f == 0 and ft == "immovable")]
    t0 = time.time()
    with Pool(a.jobs) as pool:
        for path, n_unstopped in pool.imap_unordered(run_condition, jobs):
            flag = f"  WARNING: {n_unstopped} runs hit --max-ticks" if n_unstopped else ""
            print(f"[{time.time() - t0:7.1f}s] wrote {path}{flag}", flush=True)


if __name__ == "__main__":
    main()
