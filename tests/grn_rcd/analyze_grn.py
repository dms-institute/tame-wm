"""Does RCD of a regulatory graph predict its memory, better than simple graph measures?

For each of the 35 BioModels networks: RCD (current definition, parameters from the
command line), C_D (alternative definition) and the baselines in rcd.baselines().
For the chosen outcome, with n = 35 networks:
  rho          Spearman correlation with the outcome
  p_perm       two-sided permutation p-value (shuffling the outcome)
  rho|n        partial Spearman, controlling for number of nodes
  rho|n,e      partial Spearman, controlling for number of nodes and edges
  loo_min/max  smallest and largest rho when any one network is left out
Then |rho| of RCD minus |rho| of each baseline, with a bootstrap 95% interval.

Writes results/grn_predictors.csv (one row per network) and results/grn_<outcome>.csv,
and prints the table. Refuses to run until PREDICTIONS.md is filled in (or --force).

Example:
  python analyze_grn.py --outcome total_memory
  python analyze_grn.py --outcome n_types --undirected --lmax 4
"""
from __future__ import annotations

import argparse
import csv
import json
import sys
from pathlib import Path

import numpy as np
from scipy import stats

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parent))
import outcomes as oc  # noqa: E402
import rcd  # noqa: E402
from prereg import check_predictions  # noqa: E402


def predictors(graphs, p: rcd.RCDParams):
    rows = {}
    for k, g in graphs.items():
        n, e = g["n"], [tuple(x) for x in g["edges"]]
        rows[int(k)] = {"rcd": rcd.rcd(n, e, p), "c_d": rcd.c_d(n, e, p), **rcd.baselines(n, e, p)}
    return rows


def _rank_resid(y, Z):
    y = stats.rankdata(y)
    Z = np.column_stack([np.ones(len(y))] + [stats.rankdata(z) for z in Z])
    beta, *_ = np.linalg.lstsq(Z, y, rcond=None)
    return y - Z @ beta


def partial_spearman(x, y, controls):
    return float(np.corrcoef(_rank_resid(x, controls), _rank_resid(y, controls))[0, 1])


def spearman(x, y):
    r = stats.spearmanr(x, y).statistic
    return 0.0 if np.isnan(r) else float(r)


def perm_p(x, y, rng, n_perm):
    r0 = abs(spearman(x, y))
    hits = sum(abs(spearman(x, rng.permutation(y))) >= r0 for _ in range(n_perm))
    return (hits + 1) / (n_perm + 1)


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--outcome", choices=oc.OUTCOMES, required=True)
    ap.add_argument("--graphs", default=str(HERE / "graphs.json"))
    ap.add_argument("--undirected", action="store_true")
    ap.add_argument("--linked", choices=["either", "forward"], default="either")
    ap.add_argument("--lmax", type=int, default=6)
    ap.add_argument("--self-loops", action="store_true")
    ap.add_argument("--scope", choices=["global", "local_mean"], default="global")
    ap.add_argument("--lmax-cd", type=int, default=4)
    ap.add_argument("--n-perm", type=int, default=10000)
    ap.add_argument("--n-boot", type=int, default=5000)
    ap.add_argument("--seed", type=int, default=20261119)
    ap.add_argument("--force", action="store_true")
    a = ap.parse_args(argv)
    stamp = check_predictions("grn", force=a.force)

    p = rcd.RCDParams(directed=not a.undirected, linked=a.linked, lmax=a.lmax,
                      self_loops=a.self_loops, scope=a.scope, lmax_cd=a.lmax_cd)
    graphs = json.loads(Path(a.graphs).read_text())
    pred = predictors(graphs, p)
    out = oc.outcomes()
    ids = sorted(pred)
    y = np.array([out[i][a.outcome] for i in ids])
    names = list(pred[ids[0]])
    X = {nm: np.array([pred[i][nm] for i in ids], dtype=float) for nm in names}
    rng = np.random.default_rng(a.seed)

    res_dir = HERE / "results"
    res_dir.mkdir(exist_ok=True)
    with open(res_dir / "grn_predictors.csv", "w", newline="") as fh:
        fh.write(f"# {stamp} params={p}\n")
        w = csv.writer(fh)
        w.writerow(["model"] + names + list(oc.OUTCOMES))
        for i in ids:
            w.writerow([i] + [pred[i][nm] for nm in names] + [out[i][o] for o in oc.OUTCOMES])

    rows = []
    for nm in names:
        x = X[nm]
        loo = [spearman(np.delete(x, k), np.delete(y, k)) for k in range(len(y))]
        rows.append({
            "predictor": nm, "rho": spearman(x, y), "p_perm": perm_p(x, y, rng, a.n_perm),
            "rho|n": partial_spearman(x, y, [X["n_nodes"]]) if nm != "n_nodes" else float("nan"),
            "rho|n,e": partial_spearman(x, y, [X["n_nodes"], X["n_edges"]])
            if nm not in ("n_nodes", "n_edges") else float("nan"),
            "loo_min": min(loo), "loo_max": max(loo),
        })

    boot = []
    idx = np.arange(len(y))
    for nm in names:
        if nm == "rcd":
            continue
        diffs = []
        for _ in range(a.n_boot):
            b = rng.choice(idx, len(idx), replace=True)
            diffs.append(abs(spearman(X["rcd"][b], y[b])) - abs(spearman(X[nm][b], y[b])))
        lo, hi = np.percentile(diffs, [2.5, 97.5])
        boot.append({"vs": nm, "abs_rho_rcd_minus_abs_rho_other": abs(spearman(X["rcd"], y)) - abs(spearman(X[nm], y)),
                     "ci_lo": lo, "ci_hi": hi})

    with open(res_dir / f"grn_{a.outcome}.csv", "w", newline="") as fh:
        fh.write(f"# {stamp} outcome={a.outcome} params={p}\n")
        w = csv.DictWriter(fh, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)
        fh.write("\n")
        w = csv.DictWriter(fh, fieldnames=list(boot[0]))
        w.writeheader()
        w.writerows(boot)

    print(stamp)
    print(f"outcome={a.outcome}  n={len(y)}  params={p}\n")
    print(f"{'predictor':>22} {'rho':>7} {'p_perm':>8} {'rho|n':>7} {'rho|n,e':>8} {'loo_min':>8} {'loo_max':>8}")
    for r in rows:
        print(f"{r['predictor']:>22} {r['rho']:7.3f} {r['p_perm']:8.4f} {r['rho|n']:7.3f} {r['rho|n,e']:8.3f} "
              f"{r['loo_min']:8.3f} {r['loo_max']:8.3f}")
    print(f"\n{'|rho_rcd| - |rho_other|':>34} {'est':>7} {'95% CI':>18}")
    for b in boot:
        print(f"{'vs ' + b['vs']:>34} {b['abs_rho_rcd_minus_abs_rho_other']:7.3f}   [{b['ci_lo']:6.3f}, {b['ci_hi']:6.3f}]")


if __name__ == "__main__":
    main()
