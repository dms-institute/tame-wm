"""Test 3: Chimeric algotype clustering as kinematic drift segregation.

Uses Zhang, Goldstein & Levin (2023) upstream cell classes (third_party/cell_research,
commit 1fd2bd5) with single-lock random-order atomic interleaving. Tracks exact cell-type
clustering, spatial stratification |r(algotype, position)| at peak clustering, final
clustering after sorting completes, and Kendall geodesic delayed gratification.
"""
from __future__ import annotations

import argparse
import csv
import json
import random
import sys
import threading
import time
from multiprocessing import Pool
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
TESTS_DIR = HERE.parent
# Locate third_party/cell_research either in this tests dir or ~/Projects/TAME_WM/tests
for _cand in (
    TESTS_DIR / "third_party" / "cell_research",
    Path.home() / "Projects" / "TAME_WM" / "tests" / "third_party" / "cell_research",
):
    if _cand.is_dir():
        sys.path.insert(0, str(_cand))
        break
sys.path.insert(0, str(TESTS_DIR))
sys.path.insert(0, str(TESTS_DIR / "sorting_dg"))

import prereg  # noqa: E402
import metrics  # noqa: E402
from modules.multithread.BubbleSortCell import BubbleSortCell  # noqa: E402
from modules.multithread.InsertionSortCell import InsertionSortCell  # noqa: E402
from modules.multithread.SelectionSortCell import SelectionSortCell  # noqa: E402
from modules.multithread.CellGroup import CellGroup, GroupStatus  # noqa: E402
from modules.multithread.MultiThreadCell import CellStatus, MultiThreadCell  # noqa: E402
from modules.multithread.StatusProbe import StatusProbe  # noqa: E402

CELL_CLASSES = {
    "bubble": BubbleSortCell,
    "insertion": InsertionSortCell,
    "selection": SelectionSortCell,
}

PAIRS = [
    ("bubble_selection", "bubble", "selection"),
    ("bubble_insertion", "bubble", "insertion"),
    ("selection_insertion", "selection", "insertion"),
    ("bubble_bubble_ctrl", "bubble", "bubble"),
]


class TrackingProbe(StatusProbe):
    """Records both values and algotype labels (0/1) after every atomic swap."""
    def __init__(self, cells: list) -> None:
        super().__init__()
        self._cells = cells
        self.type_steps: list[np.ndarray] = []

    def record_sorting_step(self, snapshot):
        self.sorting_steps.append(np.asarray(snapshot, dtype=np.int16))
        self.type_steps.append(np.fromiter((c._chimeric_label for c in self._cells), dtype=np.int8, count=len(self._cells)))


def no_cells_should_move(cells) -> bool:
    for c in cells:
        if c.status == CellStatus.SLEEP:
            return False
        if c.status == CellStatus.ACTIVE and c.should_move():
            return False
    return True


def _run_one(args):
    pair_name, algo_a, algo_b, n, rep, base_seed, max_ticks = args
    seed = base_seed + rep * 997 + (abs(hash(pair_name)) % 100000)
    rng = random.Random(seed)
    random.seed(seed)

    values = list(range(n))
    rng.shuffle(values)
    labels = [0] * (n // 2) + [1] * (n - n // 2)
    rng.shuffle(labels)

    lock = threading.Lock()
    cells = []
    probe = TrackingProbe(cells)
    left, right = (0, 1), (n - 1, 1)
    for i, (v, lab) in enumerate(zip(values, labels)):
        cls = CELL_CLASSES[algo_a if lab == 0 else algo_b]
        cell = cls(
            i + 1, v, lock, (i, 1), cells, left, right, probe,
            disable_visualization=True, swapping_count=[0], export_steps=[],
        )
        cell._chimeric_label = lab
        cells.append(cell)

    group = CellGroup(cells, cells, 0, left, right, GroupStatus.ACTIVE, lock, 10**9, 10**9)
    for c in cells:
        c.group = group

    ticks, stopped = 0, False
    while ticks < max_ticks:
        for _ in range(n):
            rng.choice(cells).move()
            ticks += 1
        if no_cells_should_move(cells):
            stopped = True
            break

    init_vals = np.asarray(values, dtype=np.int16)
    init_labs = np.asarray(labels, dtype=np.int8)
    val_snaps = [init_vals] + probe.sorting_steps
    lab_snaps = [init_labs] + probe.type_steps

    # Compute clustering trajectory and peak spatial stratification
    idx = np.arange(n, dtype=np.float64)
    idx_z = idx - idx.mean()
    idx_norm = np.linalg.norm(idx_z)

    best_excess = -1.0
    best_step = 0
    best_pos_corr = 0.0
    for t, lab_arr in enumerate(lab_snaps):
        same_adj = float(np.mean(lab_arr[:-1] == lab_arr[1:]))
        excess = same_adj - 0.5
        if excess > best_excess:
            best_excess = excess
            best_step = t
            lf = lab_arr.astype(np.float64)
            lf_z = lf - lf.mean()
            denom = np.linalg.norm(lf_z) * idx_norm
            best_pos_corr = abs(float(np.dot(lf_z, idx_z) / denom)) if denom > 0 else 0.0

    final_lab = lab_snaps[-1]
    final_excess = float(np.mean(final_lab[:-1] == final_lab[1:])) - 0.5
    sorted_ok = bool(np.all(val_snaps[-1][:-1] <= val_snaps[-1][1:]))

    # Kendall geodesic delayed gratification along trajectory
    kendall_trace = np.array([metrics.kendall(v) for v in val_snaps], dtype=np.int32)
    k_eps = metrics.dg_episodes(kendall_trace)
    k_dg_ep = float(np.mean(k_eps)) if k_eps else 0.0
    desc_trace = np.array([metrics.descents(v) for v in val_snaps], dtype=np.int32)
    d_eps = metrics.dg_episodes(desc_trace)
    d_dg_ep = float(np.mean(d_eps)) if d_eps else 0.0
    k_back_frac = float(np.mean(np.diff(kendall_trace) > 0)) if len(kendall_trace) > 1 else 0.0

    # Shuffled-label null for |r(label, position)| at n
    shuf = final_lab.copy()
    rng_np = np.random.default_rng(seed + 17)
    rng_np.shuffle(shuf)
    sz = shuf.astype(np.float64) - shuf.mean()
    null_pos_corr = abs(float(np.dot(sz, idx_z) / (np.linalg.norm(sz) * idx_norm)))

    return {
        "pair": pair_name,
        "rep": rep,
        "stopped": stopped,
        "sorted_ok": sorted_ok,
        "n_swaps": len(val_snaps) - 1,
        "peak_step_frac": best_step / max(1, len(val_snaps) - 1),
        "peak_excess": best_excess,
        "final_excess": final_excess,
        "pos_corr_at_peak": best_pos_corr,
        "null_pos_corr": null_pos_corr,
        "kendall_dg_ep": float(k_dg_ep),
        "descents_dg_ep": float(d_dg_ep),
        "kendall_back_frac": k_back_frac,
    }


def boot_ci(vals, n_boot=5000, seed=42):
    arr = np.asarray(vals, dtype=np.float64)
    rng = np.random.default_rng(seed)
    idx = rng.integers(0, len(arr), size=(n_boot, len(arr)))
    means = arr[idx].mean(axis=1)
    return float(arr.mean()), float(np.percentile(means, 2.5)), float(np.percentile(means, 97.5))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--n", type=int, default=100)
    ap.add_argument("--reps", type=int, default=100)
    ap.add_argument("--seed", type=int, default=20261209)
    ap.add_argument("--max-ticks", type=int, default=2_000_000)
    ap.add_argument("--workers", type=int, default=8)
    ap.add_argument("--out", type=Path, default=HERE / "results")
    args = ap.parse_args()

    prereg_info = prereg.check_predictions("chimeric")
    print(prereg_info)
    t0 = time.time()

    jobs = [
        (pname, a, b, args.n, r, args.seed, args.max_ticks)
        for pname, a, b in PAIRS
        for r in range(args.reps)
    ]
    with Pool(processes=args.workers) as pool:
        rows = pool.map(_run_one, jobs)

    args.out.mkdir(parents=True, exist_ok=True)
    csv_path = args.out / "chimeric_runs.csv"
    with csv_path.open("w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=list(rows[0].keys()))
        w.writeheader()
        w.writerows(rows)

    summary = {
        "prereg": prereg_info,
        "n": args.n,
        "reps": args.reps,
        "seed": args.seed,
        "elapsed_s": round(time.time() - t0, 2),
        "pairs": {},
    }
    by_pair = {p[0]: [r for r in rows if r["pair"] == p[0]] for p in PAIRS}
    for pname, _, _ in PAIRS:
        pr = by_pair[pname]
        summary["pairs"][pname] = {
            "n_runs": len(pr),
            "sorted_frac": float(np.mean([r["sorted_ok"] for r in pr])),
            "mean_swaps": float(np.mean([r["n_swaps"] for r in pr])),
            "peak_excess_mean_ci": boot_ci([r["peak_excess"] for r in pr]),
            "final_excess_mean_ci": boot_ci([r["final_excess"] for r in pr]),
            "peak_step_frac_mean": float(np.mean([r["peak_step_frac"] for r in pr])),
            "pos_corr_at_peak_mean_ci": boot_ci([r["pos_corr_at_peak"] for r in pr]),
            "null_pos_corr_mean_ci": boot_ci([r["null_pos_corr"] for r in pr]),
            "kendall_dg_ep_mean_ci": boot_ci([r["kendall_dg_ep"] for r in pr]),
            "descents_dg_ep_mean_ci": boot_ci([r["descents_dg_ep"] for r in pr]),
            "kendall_back_frac_mean": float(np.mean([r["kendall_back_frac"] for r in pr])),
        }

    # Preregistered paired difference: Bubble+Selection minus Bubble+Insertion
    bs = np.array([r["peak_excess"] for r in by_pair["bubble_selection"]])
    bi = np.array([r["peak_excess"] for r in by_pair["bubble_insertion"]])
    si = np.array([r["peak_excess"] for r in by_pair["selection_insertion"]])
    bb = np.array([r["peak_excess"] for r in by_pair["bubble_bubble_ctrl"]])
    summary["comparisons"] = {
        "bubble_selection_minus_bubble_insertion_peak_excess": boot_ci(bs - bi),
        "selection_insertion_minus_bubble_insertion_peak_excess": boot_ci(si - bi),
        "bubble_selection_minus_ctrl_peak_excess": boot_ci(bs - bb),
        "bubble_insertion_minus_ctrl_peak_excess": boot_ci(bi - bb),
    }

    out_json = args.out / "chimeric_summary.json"
    out_json.write_text(json.dumps(summary, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    main()
