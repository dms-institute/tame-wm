"""Retrospective paired analysis of redundancy-to-synergy conversion in Pigozzi et al. (2025).

Separate from the four preregistered tests in PREDICTIONS.md.
Uses Pigozzi, Goldstein & Levin (2025, Communications Biology) published tables:
  final.txt        (808 biological GRN circuits across 19 BioModels)
  final_random.txt (1,888 randomized GRN circuits across 13 matched BioModels, seed=0)

Tests whether evolved biological GRNs convert training-phase redundancy into
post-training synergy (train -> test: d_synergy > 0 and d_redundancy < 0) and
finish test with positive integration balance (synergy.test > redundancy.test)
more consistently than randomized rewirings of the same 13 BioModel topologies.
"""

from __future__ import annotations

import argparse
import csv
import json
import math
from collections import defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
DEFAULT_DATA_DIR = Path(
    "/home/david/Projects/TAME_WM/tests/third_party/IntegratedInformationGeneRegulation"
)


def to_float(val: str | None) -> float:
    if val is None or val == "" or val.lower() == "nan":
        return math.nan
    return float(val)


def median(xs: list[float]) -> float:
    s = sorted(xs)
    n = len(s)
    return s[n // 2] if n % 2 else 0.5 * (s[n // 2 - 1] + s[n // 2])


def spearman(xs: list[float], ys: list[float]) -> float:
    n = len(xs)
    if n < 3:
        return math.nan

    def rank(vs: list[float]) -> list[float]:
        order = sorted(range(n), key=lambda i: vs[i])
        rk = [0.0] * n
        i = 0
        while i < n:
            j = i
            while j + 1 < n and vs[order[j + 1]] == vs[order[i]]:
                j += 1
            avg = 0.5 * (i + j) + 1.0
            for k in range(i, j + 1):
                rk[order[k]] = avg
            i = j + 1
        return rk

    rx, ry = rank(xs), rank(ys)
    mx, my = sum(rx) / n, sum(ry) / n
    num = sum((a - mx) * (b - my) for a, b in zip(rx, ry))
    den = math.sqrt(sum((a - mx) ** 2 for a in rx) * sum((b - my) ** 2 for b in ry))
    return num / den if den else 0.0


def exact_sign_test_p(wins: int, n: int) -> float:
    m = min(wins, n - wins)
    return min(1.0, sum(math.comb(n, i) for i in range(m + 1)) * (0.5**n) * 2.0)


def fisher_exact_2x2(a: int, b: int, c: int, d: int) -> float:
    n = a + b + c + d
    r1, r2, c1 = a + b, c + d, a + c

    def hypergeom(x: int) -> float:
        return math.comb(r1, x) * math.comb(r2, c1 - x) / math.comb(n, c1)

    p_obs = hypergeom(a)
    lo = max(0, c1 - r2)
    hi = min(r1, c1)
    return sum(hypergeom(x) for x in range(lo, hi + 1) if hypergeom(x) <= p_obs + 1e-12)


def summarize_table(path: Path) -> dict:
    with path.open("r", encoding="utf-8") as fh:
        rows = list(csv.DictReader(fh, delimiter=";"))

    d_syns: list[float] = []
    d_reds: list[float] = []
    flips = 0
    by_model: dict[int, list[tuple[float, float, float, float, float, float]]] = defaultdict(list)

    for r in rows:
        sr, st, ste = (
            to_float(r["synergy.relax"]),
            to_float(r["synergy.train"]),
            to_float(r["synergy.test"]),
        )
        rr, rt, rte = (
            to_float(r["redundancy.relax"]),
            to_float(r["redundancy.train"]),
            to_float(r["redundancy.test"]),
        )
        if not any(math.isnan(x) for x in (sr, st, ste, rr, rt, rte)):
            ds = ste - st
            dr = rte - rt
            d_syns.append(ds)
            d_reds.append(dr)
            flips += int(ds > 0 and dr < 0)
            by_model[int(r["model_id"])].append((sr, st, ste, rr, rt, rte))

    per_model = {}
    for mid, vals in sorted(by_model.items()):
        flip_rate = sum(
            1 for sr, st, ste, rr, rt, rte in vals if (ste - st) > 0 and (rte - rt) < 0
        ) / len(vals)
        per_model[str(mid)] = {
            "n_circuits": len(vals),
            "flip_rate": flip_rate,
            "median_balance_test": median([ste - rte for sr, st, ste, rr, rt, rte in vals]),
            "median_syn_retention": median([ste - sr for sr, st, ste, rr, rt, rte in vals]),
        }

    return {
        "n_circuits": len(d_syns),
        "n_models": len(per_model),
        "n_flips": flips,
        "flip_fraction": flips / len(d_syns),
        "spearman_dsyn_dred_train_to_test": spearman(d_syns, d_reds),
        "models_positive_balance_test": sum(
            1 for v in per_model.values() if v["median_balance_test"] > 0
        ),
        "models_majority_flip": sum(
            1 for v in per_model.values() if v["flip_rate"] > 0.5
        ),
        "per_model": per_model,
    }


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--data-dir",
        type=Path,
        default=HERE.parent / "third_party" / "IntegratedInformationGeneRegulation",
    )
    parser.add_argument(
        "--out",
        type=Path,
        default=HERE / "results" / "paired_flip_summary.json",
    )
    args = parser.parse_args()

    data_dir = args.data_dir if (args.data_dir / "final.txt").exists() else DEFAULT_DATA_DIR
    bio = summarize_table(data_dir / "final.txt")
    rnd = summarize_table(data_dir / "final_random.txt")

    shared = sorted(set(bio["per_model"]) & set(rnd["per_model"]), key=int)
    paired = {}
    for key in ("flip_rate", "median_balance_test", "median_syn_retention"):
        diffs = [
            bio["per_model"][m][key] - rnd["per_model"][m][key]
            for m in shared
        ]
        wins = sum(1 for d in diffs if d > 0)
        paired[key] = {
            "n_pairs": len(shared),
            "bio_gt_random": wins,
            "exact_two_sided_sign_p": exact_sign_test_p(wins, len(shared)),
            "median_paired_diff": median(diffs),
        }

    fisher_flip = fisher_exact_2x2(
        bio["models_majority_flip"],
        bio["n_models"] - bio["models_majority_flip"],
        rnd["models_majority_flip"],
        rnd["n_models"] - rnd["models_majority_flip"],
    )
    fisher_bal = fisher_exact_2x2(
        bio["models_positive_balance_test"],
        bio["n_models"] - bio["models_positive_balance_test"],
        rnd["models_positive_balance_test"],
        rnd["n_models"] - rnd["models_positive_balance_test"],
    )

    summary = {
        "analysis_type": "retrospective",
        "source": "Pigozzi, Goldstein & Levin (2025, Communications Biology)",
        "caveats": [
            "Retrospective analysis formulated after Test 4; separate from PREDICTIONS.md.",
            "final_random.txt contains a single rewiring seed (seed=0) across 13 matched BioModels.",
        ],
        "biological": bio,
        "random": rnd,
        "model_level_fisher_p": {
            "majority_flip": fisher_flip,
            "positive_balance_test": fisher_bal,
        },
        "paired_13_models": {
            "shared_model_ids": [int(m) for m in shared],
            "metrics": paired,
        },
    }

    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(json.dumps(summary, indent=2) + "\n", encoding="utf-8")
    print(
        f"Bio flip: {bio['n_flips']}/{bio['n_circuits']} ({100*bio['flip_fraction']:.1f}%), "
        f"Rand flip: {rnd['n_flips']}/{rnd['n_circuits']} ({100*rnd['flip_fraction']:.1f}%)"
    )
    print(
        f"Paired Bio>Rand flip: {paired['flip_rate']['bio_gt_random']}/{len(shared)} "
        f"(p={paired['flip_rate']['exact_two_sided_sign_p']:.6f}); "
        f"Escape redundancy trap: Bio {bio['models_positive_balance_test']}/{bio['n_models']} "
        f"vs Rand {rnd['models_positive_balance_test']}/{rnd['n_models']} (Fisher p={fisher_bal:.6f})"
    )


if __name__ == "__main__":
    main()
