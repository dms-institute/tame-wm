"""Test 4: Dynamical integration shift during associative learning in real vs. random GRNs.

Analyzes Pigozzi, Goldstein & Levin (2025, Communications Biology) published tables:
  third_party/IntegratedInformationGeneRegulation/final.txt        (808 circuits, 19 BioModels)
  third_party/IntegratedInformationGeneRegulation/final_random.txt (1,888 random GRN circuits)

Computes exact non-NaN coverage per measure, circuit-level shifts, model-clustered
shifts across the 19 independent BioModels (preventing pseudoreplication), and
biological-vs-random comparisons.
"""
from __future__ import annotations

import argparse
import csv
import json
import math
import sys
from collections import defaultdict
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
TESTS_DIR = HERE.parent
sys.path.insert(0, str(TESTS_DIR))
import prereg  # noqa: E402

MEASURES = ["synergy", "causation", "redundancy", "integrated", "emergence"]


def load_table(path: Path) -> list[dict[str, str]]:
    with path.open("r", encoding="utf-8") as fh:
        return list(csv.DictReader(fh, delimiter=";"))


def to_float(val: str | None) -> float:
    if val is None or val == "" or val.lower() == "nan":
        return math.nan
    try:
        return float(val)
    except ValueError:
        return math.nan


def boot_median_ci(arr: np.ndarray, n_boot: int = 10000, seed: int = 20261209):
    if len(arr) == 0:
        return None
    rng = np.random.default_rng(seed)
    idx = rng.integers(0, len(arr), size=(n_boot, len(arr)))
    meds = np.median(arr[idx], axis=1)
    return {
        "n": int(len(arr)),
        "median": float(np.median(arr)),
        "mean": float(np.mean(arr)),
        "frac_pos": float(np.mean(arr > 0)),
        "ci95": [float(np.percentile(meds, 2.5)), float(np.percentile(meds, 97.5))],
    }


def boot_diff_medians(a: np.ndarray, b: np.ndarray, n_boot: int = 10000, seed: int = 20261209):
    if len(a) == 0 or len(b) == 0:
        return None
    rng = np.random.default_rng(seed)
    ia = rng.integers(0, len(a), size=(n_boot, len(a)))
    ib = rng.integers(0, len(b), size=(n_boot, len(b)))
    diffs = np.median(a[ia], axis=1) - np.median(b[ib], axis=1)
    # Exact two-sided permutation / rank-biserial effect size (Mann-Whitney U)
    # Vectorized Mann-Whitney U via ranks
    combined = np.concatenate([a, b])
    order = np.argsort(combined)
    ranks = np.empty_like(order, dtype=np.float64)
    ranks[order] = np.arange(1, len(combined) + 1)
    # Handle ties with average rank
    _, inv, counts = np.unique(combined, return_inverse=True, return_counts=True)
    if np.any(counts > 1):
        sum_ranks = np.bincount(inv, weights=ranks)
        avg_ranks = sum_ranks / counts
        ranks = avg_ranks[inv]
    u = float(ranks[: len(a)].sum() - len(a) * (len(a) + 1) / 2.0)
    rb = 2.0 * u / (len(a) * len(b)) - 1.0  # +1 if all a > b, -1 if all a < b
    return {
        "diff_median_bio_minus_rand": float(np.median(a) - np.median(b)),
        "ci95": [float(np.percentile(diffs, 2.5)), float(np.percentile(diffs, 97.5))],
        "rank_biserial": float(rb),
    }


def wilcoxon_sign_test_p(arr: np.ndarray) -> float | None:
    """Exact two-sided sign-test p-value (zero external dependencies)."""
    nz = arr[arr != 0]
    n = len(nz)
    if n == 0:
        return None
    k = int(np.sum(nz > 0))
    m = min(k, n - k)
    p = sum(math.comb(n, i) for i in range(m + 1)) * (0.5 ** n) * 2.0
    return float(min(1.0, p))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument(
        "--repo",
        type=Path,
        default=Path.home() / "Projects" / "TAME_WM" / "tests" / "third_party" / "IntegratedInformationGeneRegulation",
    )
    ap.add_argument("--out", type=Path, default=HERE / "results")
    args = ap.parse_args()

    prereg_info = prereg.check_predictions("pigozzi")
    print(prereg_info)

    bio_rows = load_table(args.repo / "final.txt")
    rand_rows = load_table(args.repo / "final_random.txt")

    # Compute emergence = synergy + causation exactly as in upstream plotting.py::append_emergence
    for rows in (bio_rows, rand_rows):
        for r in rows:
            for ph in ("relax", "train", "test"):
                if math.isnan(to_float(r.get(f"emergence.{ph}"))):
                    s, c = to_float(r.get(f"synergy.{ph}")), to_float(r.get(f"causation.{ph}"))
                    if not (math.isnan(s) or math.isnan(c)):
                        r[f"emergence.{ph}"] = str(s + c)

    report = {
        "prereg": prereg_info,
        "bio_total_rows": len(bio_rows),
        "bio_models": sorted({r["model_id"] for r in bio_rows}),
        "rand_total_rows": len(rand_rows),
        "rand_seeds": len({r["seed"] for r in rand_rows}),
        "coverage": {},
        "measures": {},
    }

    for m in MEASURES:
        cov_bio = {ph: int(sum(not math.isnan(to_float(r.get(f"{m}.{ph}"))) for r in bio_rows)) for ph in ("relax", "train", "test")}
        cov_rand = {ph: int(sum(not math.isnan(to_float(r.get(f"{m}.{ph}"))) for r in rand_rows)) for ph in ("relax", "train", "test")}
        report["coverage"][m] = {"bio": cov_bio, "rand": cov_rand}

        m_res = {}
        for phase in ("train", "test"):
            bio_by_model: dict[str, list[float]] = defaultdict(list)
            bio_all = []
            for r in bio_rows:
                a, b = to_float(r.get(f"{m}.relax")), to_float(r.get(f"{m}.{phase}"))
                if not (math.isnan(a) or math.isnan(b)):
                    diff = b - a
                    bio_all.append(diff)
                    bio_by_model[r["model_id"]].append(diff)

            rand_by_seed: dict[str, list[float]] = defaultdict(list)
            rand_all = []
            for r in rand_rows:
                a, b = to_float(r.get(f"{m}.relax")), to_float(r.get(f"{m}.{phase}"))
                if not (math.isnan(a) or math.isnan(b)):
                    diff = b - a
                    rand_all.append(diff)
                    rand_by_seed[r["seed"]].append(diff)

            if not bio_all:
                m_res[f"{phase}_minus_relax"] = {"status": "no_valid_pairs"}
                continue

            bio_arr = np.asarray(bio_all, dtype=np.float64)
            rand_arr = np.asarray(rand_all, dtype=np.float64)
            bio_model_meds = np.asarray([np.median(v) for _, v in sorted(bio_by_model.items())], dtype=np.float64)
            rand_seed_meds = np.asarray([np.median(v) for _, v in sorted(rand_by_seed.items())], dtype=np.float64)

            m_res[f"{phase}_minus_relax"] = {
                "bio_circuit_level": boot_median_ci(bio_arr),
                "bio_model_clustered": {
                    **boot_median_ci(bio_model_meds),
                    "sign_test_p": wilcoxon_sign_test_p(bio_model_meds),
                    "per_model_medians": {k: float(np.median(v)) for k, v in sorted(bio_by_model.items())},
                },
                "rand_circuit_level": boot_median_ci(rand_arr),
                "rand_seed_clustered": boot_median_ci(rand_seed_meds),
                "bio_vs_rand_circuit": boot_diff_medians(bio_arr, rand_arr),
                "bio_vs_rand_clustered": boot_diff_medians(bio_model_meds, rand_seed_meds),
            }
        report["measures"][m] = m_res

    args.out.mkdir(parents=True, exist_ok=True)
    out_json = args.out / "pigozzi_summary.json"
    out_json.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    # Print compact view without per-model dump
    compact = json.loads(json.dumps(report))
    for m in MEASURES:
        for k, v in compact["measures"][m].items():
            if isinstance(v, dict) and "bio_model_clustered" in v:
                v["bio_model_clustered"].pop("per_model_medians", None)
    print(json.dumps(compact, indent=2))


if __name__ == "__main__":
    main()
